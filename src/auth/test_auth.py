import unittest

from auth import is_valid_username, is_valid_password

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

if __name__ == "__main__":
    unittest.main()
