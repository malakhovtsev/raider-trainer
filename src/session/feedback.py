from enum import Enum

class Difficulty(Enum):
    """The user's answer to "Was the workout easy or hard?" after a workout."""

    EASY = "easy"
    HARD = "hard"

ADVICE = {
    Difficulty.EASY: "Nice work! Next time, add a set or increase the weight when you plan your workout.",
    Difficulty.HARD: "Good effort! Next time, try fewer sets or a lighter weight when you plan your workout.",
}

def workout_advice(difficulty: Difficulty) -> str:
    """Display-ready advice for the feedback screen, based on how the workout felt."""
    return ADVICE[difficulty]
