
import pytest  # Import testing framework

from training.training import (
    start_session,
    submit_answer,
    get_results
)


def make_question(question_id, difficulty):  # Create a sample question
    return {
        "id": question_id,
        "difficulty": difficulty,
        "options": {"A": "Phishing", "B": "Legitimate"},
        "correct_answer": "A",
        "feedback": {
            "A": "Correct answer.",
            "B": "Incorrect answer."
        }
    }


def answer_questions(session, difficulty, count):  # Submit correct answers
    for number in range(count):
        question = make_question(f"{difficulty}-{number}", difficulty)
        submit_answer(session, question, "A")


def test_session_initialisation():  # ADP-001: Initial session
    session = start_session()

    assert session["difficulty"] == "easy"
    assert session["score"] == 0
    assert session["answered"] == []
    assert session["finished"] is False


def test_correct_easy_answer():  # ADP-002: Easy scoring
    session = start_session()
    question = make_question("E1", "easy")

    result = submit_answer(session, question, "A")

    assert result["correct"] is True
    assert result["points_earned"] == 10
    assert session["score"] == 10
    assert session["correct_easy"] == 1


def test_incorrect_answer():  # ADP-003: Incorrect answer
    session = start_session()
    question = make_question("E1", "easy")

    result = submit_answer(session, question, "B")

    assert result["correct"] is False
    assert result["points_earned"] == 0
    assert session["score"] == 0
    assert session["correct_easy"] == 0


def test_unlock_normal():  # ADP-004: Easy to Normal
    session = start_session()
    answer_questions(session, "easy", 3)

    assert session["difficulty"] == "normal"
    assert session["correct_easy"] == 3
    assert session["score"] == 30


def test_unlock_hard():  # ADP-005: Normal to Hard
    session = start_session()
    answer_questions(session, "easy", 3)
    answer_questions(session, "normal", 4)

    assert session["difficulty"] == "hard"
    assert session["correct_normal"] == 4
    assert session["score"] == 110


def test_correct_hard_answer():  # ADP-006: Hard scoring
    session = start_session()
    answer_questions(session, "easy", 3)
    answer_questions(session, "normal", 4)

    question = make_question("H1", "hard")
    result = submit_answer(session, question, "A")

    assert result["points_earned"] == 30
    assert session["score"] == 140
    assert session["correct_hard"] == 1


def test_duplicate_answer_rejected():  # ADP-007: Prevent duplicate answers
    session = start_session()
    question = make_question("E1", "easy")
    submit_answer(session, question, "A")

    with pytest.raises(ValueError, match="already been answered"):
        submit_answer(session, question, "A")


def test_wrong_difficulty_rejected():  # ADP-008: Difficulty validation
    session = start_session()
    question = make_question("H1", "hard")

    with pytest.raises(ValueError, match="current difficulty"):
        submit_answer(session, question, "A")


def test_invalid_option_rejected():  # ADP-009: Answer validation
    session = start_session()
    question = make_question("E1", "easy")

    with pytest.raises(ValueError, match="Invalid answer option"):
        submit_answer(session, question, "Z")


def test_training_finishes_after_ten():  # ADP-010: Completion
    session = start_session()
    answer_questions(session, "easy", 3)
    answer_questions(session, "normal", 4)
    answer_questions(session, "hard", 3)

    assert len(session["answered"]) == 10
    assert session["finished"] is True
    assert session["score"] == 200


def test_answer_after_completion_rejected():  # ADP-011: Completed session
    session = start_session()
    answer_questions(session, "easy", 3)
    answer_questions(session, "normal", 4)
    answer_questions(session, "hard", 3)

    question = make_question("H4", "hard")

    with pytest.raises(ValueError, match="already finished"):
        submit_answer(session, question, "A")


def test_results_before_completion_rejected():  # ADP-012: Results validation
    session = start_session()

    with pytest.raises(ValueError, match="not finished"):
        get_results(session)


def test_final_results():  # ADP-013: Final assessment
    session = start_session()
    answer_questions(session, "easy", 3)
    answer_questions(session, "normal", 4)
    answer_questions(session, "hard", 3)

    results = get_results(session)

    assert results["score"] == 200
    assert results["maximum_score"] == 200
    assert results["percentage"] == 100
    assert results["correct_answers"] == 10
    assert results["assessment"] == "Good Awareness"
    assert results["level_achieved"] == "Hard"
