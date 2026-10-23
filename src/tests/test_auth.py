import json
import os
import tempfile
import unittest

from auth import (
    Account, AuthCode, AuthService, InvalidAccountsError, User, UserRepository, is_valid_password,
    is_valid_username, load_accounts,
)

ADMIN = next(a for a in load_accounts() if a.is_admin)

class TestIsValidUsername(unittest.TestCase):
    def test_exactly_eight_lowercase_is_valid(self):
        self.assertTrue(is_valid_username("abcdefgh"))

    def test_too_short_is_invalid(self):
        self.assertFalse(is_valid_username("abcdefg"))

    def test_too_long_is_invalid(self):
        self.assertFalse(is_valid_username("abcdefghi"))

    def test_uppercase_is_invalid(self):
        self.assertFalse(is_valid_username("Abcdefgh"))

    def test_digit_is_invalid(self):
        self.assertFalse(is_valid_username("abcdefg1"))

    def test_empty_is_invalid(self):
        self.assertFalse(is_valid_username(""))

class TestIsValidPassword(unittest.TestCase):
    def test_valid_password(self):
        self.assertTrue(is_valid_password("Abcdefg1!xyz"))

    def test_too_short_is_invalid(self):
        self.assertFalse(is_valid_password("Abcdefg1!xy"))

    def test_too_long_is_invalid(self):
        self.assertFalse(is_valid_password("Abcdefg1!xyzz"))

    def test_missing_uppercase_is_invalid(self):
        self.assertFalse(is_valid_password("abcdefg1!xyz"))

    def test_missing_lowercase_is_invalid(self):
        self.assertFalse(is_valid_password("ABCDEFG1!XYZ"))

    def test_missing_digit_is_invalid(self):
        self.assertFalse(is_valid_password("Abcdefgh!xyz"))

    def test_missing_special_char_is_invalid(self):
        self.assertFalse(is_valid_password("Abcdefg1xyzz"))

    def test_empty_is_invalid(self):
        self.assertFalse(is_valid_password(""))

class TestAccounts(unittest.TestCase):
    PW = "Abcdefg1!xyz"

    def setUp(self):
        self.auth = AuthService(UserRepository(":memory:"))

    def test_register_and_login(self):
        registered = self.auth.register("abcdefgh", self.PW)
        self.assertTrue(registered.ok)
        self.assertEqual(registered.user, User("abcdefgh", False, False))
        result = self.auth.login("abcdefgh", self.PW)
        self.assertTrue(result.ok)
        self.assertEqual(result.user, User("abcdefgh", False, False))

    def test_register_validation_codes(self):
        self.assertEqual(self.auth.register("short", self.PW).code, AuthCode.INVALID_USERNAME)
        self.assertEqual(self.auth.register("abcdefgh", "weak").code, AuthCode.INVALID_PASSWORD)

    def test_duplicate_username_rejected(self):
        self.auth.register("abcdefgh", self.PW)
        self.assertEqual(self.auth.register("abcdefgh", self.PW).code, AuthCode.USERNAME_TAKEN)

    def test_unknown_user_gives_generic_error(self):
        self.assertEqual(self.auth.login("nobodyxx", self.PW).code, AuthCode.INVALID_CREDENTIALS)

    def test_attempts_left_counts_down(self):
        self.auth.register("abcdefgh", self.PW)
        self.assertEqual(self.auth.login("abcdefgh", "wrong").attempts_left, 2)
        self.assertEqual(self.auth.login("abcdefgh", "wrong").attempts_left, 1)

    def test_three_failures_lock_account_even_for_correct_password(self):
        self.auth.register("abcdefgh", self.PW)
        for _ in range(2):
            self.auth.login("abcdefgh", "wrong")
        self.assertEqual(self.auth.login("abcdefgh", "wrong").code, AuthCode.ACCOUNT_JUST_LOCKED)
        result = self.auth.login("abcdefgh", self.PW)
        self.assertFalse(result.ok)
        self.assertEqual(result.code, AuthCode.ACCOUNT_LOCKED)

    def test_success_resets_failed_counter(self):
        self.auth.register("abcdefgh", self.PW)
        self.auth.login("abcdefgh", "wrong")
        self.auth.login("abcdefgh", "wrong")
        self.auth.login("abcdefgh", self.PW)
        self.auth.login("abcdefgh", "wrong")
        self.assertTrue(self.auth.login("abcdefgh", self.PW).ok)

    def test_admin_can_unlock(self):
        self.auth.register("abcdefgh", self.PW)
        for _ in range(3):
            self.auth.login("abcdefgh", "wrong")
        self.assertTrue(self.auth.unlock_user("abcdefgh"))
        self.assertTrue(self.auth.login("abcdefgh", self.PW).ok)

    def test_list_users_shows_locked_status(self):
        self.auth.register("abcdefgh", self.PW)
        self.auth.lock_user("abcdefgh")
        users = {u.username: u for u in self.auth.list_users()}
        self.assertTrue(users["abcdefgh"].locked)
        self.assertNotIn(ADMIN.username, users)

    def test_reset_password_replaces_old_and_unlocks(self):
        self.auth.register("abcdefgh", self.PW)
        for _ in range(3):
            self.auth.login("abcdefgh", "wrong")
        result = self.auth.reset_password("abcdefgh", "Zyxwvut9#abc")
        self.assertEqual(result.code, AuthCode.PASSWORD_RESET)
        self.assertEqual(self.auth.login("abcdefgh", self.PW).code, AuthCode.INVALID_CREDENTIALS)
        self.assertTrue(self.auth.login("abcdefgh", "Zyxwvut9#abc").ok)

    def test_reset_password_rejects_weak_password_unknown_user_and_admin(self):
        self.auth.register("abcdefgh", self.PW)
        self.assertEqual(self.auth.reset_password("abcdefgh", "weak").code, AuthCode.INVALID_PASSWORD)
        self.assertTrue(self.auth.login("abcdefgh", self.PW).ok)
        self.assertEqual(self.auth.reset_password("nobodyxx", self.PW).code, AuthCode.NO_SUCH_USER)
        self.assertEqual(self.auth.reset_password(ADMIN.username, self.PW).code,
                         AuthCode.NO_SUCH_USER)
        self.assertTrue(self.auth.login(ADMIN.username, ADMIN.password).ok)

    def test_lock_user_unknown_or_admin_returns_false(self):
        self.assertFalse(self.auth.lock_user("nobodyxx"))
        self.assertFalse(self.auth.lock_user(ADMIN.username))

    def test_admin_never_locked(self):
        for _ in range(5):
            self.auth.login(ADMIN.username, "wrong")
        result = self.auth.login(ADMIN.username, ADMIN.password)
        self.assertTrue(result.user.is_admin)


    def test_services_do_not_share_state(self):
        other = AuthService(UserRepository(":memory:"))
        self.auth.register("abcdefgh", self.PW)
        self.assertNotIn("abcdefgh", [u.username for u in other.list_users()])

    def test_hardcoded_accounts_can_log_in(self):
        for account in load_accounts():
            result = self.auth.login(account.username, account.password)
            self.assertTrue(result.ok, account.username)
            self.assertEqual(result.user.is_admin, account.is_admin)

    def test_existing_accounts_are_not_overwritten_on_restart(self):
        repo = UserRepository(":memory:")
        user = next(a for a in load_accounts() if not a.is_admin)
        AuthService(repo).reset_password(user.username, self.PW)
        restarted = AuthService(repo)
        self.assertTrue(restarted.login(user.username, self.PW).ok)

    def test_custom_accounts(self):
        auth = AuthService(UserRepository(":memory:"), [Account("zzzzzzzz", self.PW)])
        self.assertEqual([u.username for u in auth.list_users()], ["zzzzzzzz"])

    def test_invalid_accounts_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "accounts.json")
            for bad in ([{"username": "short", "password": self.PW}], [{"username": "abcdefgh"}], {}):
                with open(path, "w") as f:
                    json.dump(bad, f)
                with self.subTest(bad), self.assertRaises(InvalidAccountsError):
                    load_accounts(path)

if __name__ == "__main__":
    unittest.main()
