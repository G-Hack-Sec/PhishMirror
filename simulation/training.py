"""PhishMirror - Adaptive Phishing Awareness Training."""

import json
import random
from pathlib import Path

DATA_FILE = Path(__file__).with_name("scenarios.json")

TOTAL_QUESTIONS = 10
MAXIMUM_SCORE = 200

EASY_TO_UNLOCK_NORMAL = 3
NORMAL_TO_UNLOCK_HARD = 4

POINTS = {
    "easy": 10,
    "normal": 20,
    "hard": 30
}


def load_scenarios():
    """Load the question bank from JSON."""
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    if not isinstance(questions, list):
        raise ValueError("scenarios.json must contain a list.")

    return questions


def start_session():
    """Create a new training session."""
    return {
        "difficulty": "easy",
        "score": 0,
        "answered": [],
        "correct_easy": 0,
        "correct_normal": 0,
        "correct_hard": 0,
        "finished": False
    }


def get_next_question(questions, session):
    """Select an unanswered question at the current difficulty."""

    if session["finished"]:
        return None

    available = [
        q for q in questions
        if q["difficulty"] == session["difficulty"]
        and q["id"] not in session["answered"]
    ]

    if not available:
        raise ValueError(
            "No unanswered questions available at this difficulty."
        )

    return random.choice(available)


def check_answer(question, selected_answer):
    """Check whether the selected answer is correct."""

    selected_answer = selected_answer.strip().upper()

    if selected_answer not in question["options"]:
        raise ValueError("Invalid answer option.")

    return selected_answer == question["correct_answer"]


def submit_answer(session, question, selected_answer):
    """Record an answer, award points and adapt difficulty."""

    if session["finished"]:
        raise ValueError("Training session has already finished.")

    if question["id"] in session["answered"]:
        raise ValueError("This question has already been answered.")

    if question["difficulty"] != session["difficulty"]:
        raise ValueError(
            "Question does not match the current difficulty."
        )

    correct = check_answer(question, selected_answer)
    difficulty = question["difficulty"]

    earned = POINTS[difficulty] if correct else 0

    session["score"] += earned
    session["answered"].append(question["id"])

    if correct:
        if difficulty == "easy":
            session["correct_easy"] += 1

        elif difficulty == "normal":
            session["correct_normal"] += 1

        elif difficulty == "hard":
            session["correct_hard"] += 1

    # Adaptive progression
    # 3 correct Easy answers unlock Normal.
    if (
        session["difficulty"] == "easy"
        and session["correct_easy"] >= EASY_TO_UNLOCK_NORMAL
    ):
        session["difficulty"] = "normal"

    # 4 correct Normal answers unlock Hard.
    elif (
        session["difficulty"] == "normal"
        and session["correct_normal"] >= NORMAL_TO_UNLOCK_HARD
    ):
        session["difficulty"] = "hard"

    # End after exactly 10 questions.
    if len(session["answered"]) >= TOTAL_QUESTIONS:
        session["finished"] = True

    answer_key = selected_answer.strip().upper()

    return {
        "correct": correct,
        "points_earned": earned,
        "feedback": question["feedback"][answer_key],
        "correct_answer": question["correct_answer"],
        "score": session["score"],
        "finished": session["finished"]
    }


def get_results(session):
    """Calculate the final training assessment."""

    if not session["finished"]:
        raise ValueError("Training is not finished yet.")

    score = session["score"]

    # Performance assessment
    # These are prototype performance bands.

    if score < 80:
        assessment = "Needs Improvement"
        recommendation = (
            "Review the feedback and practise basic "
            "phishing warning signs."
        )

    elif score < 150:
        assessment = "Developing Awareness"
        recommendation = (
            "Good progress. Keep practising more "
            "subtle phishing scenarios."
        )

    else:
        assessment = "Good Awareness"
        recommendation = (
            "Strong performance. Continue checking "
            "messages carefully."
        )

    # Determine the highest level achieved.
    if session["correct_hard"] >= 2:
        level = "Hard"

    elif session["correct_normal"] >= NORMAL_TO_UNLOCK_HARD:
        level = "Normal"

    elif session["correct_easy"] >= EASY_TO_UNLOCK_NORMAL:
        level = "Easy"

    else:
        level = "Easy not passed"

    # Calculate the number of correct answers.
    correct_answers = (
        session["correct_easy"]
        + session["correct_normal"]
        + session["correct_hard"]
    )

    return {
        "score": score,
        "maximum_score": MAXIMUM_SCORE,
        "percentage": round(score / MAXIMUM_SCORE * 100),
        "correct_answers": correct_answers,
        "assessment": assessment,
        "level_achieved": level,
        "recommendation": recommendation
    }


def run_training():
    """Run the training in the terminal."""

    questions = load_scenarios()
    session = start_session()

    print("\n" + "=" * 55)
    print("PHISHMIRROR - PHISHING AWARENESS TRAINING")
    print("=" * 55)

    print(f"\nYou will answer {TOTAL_QUESTIONS} questions.")

    print("Easy = 10 points")
    print("Normal = 20 points")
    print("Hard = 30 points")

    print(f"Maximum score = {MAXIMUM_SCORE} points")

    print("\nAnswer 3 Easy questions correctly to unlock Normal.")
    print("Answer 4 Normal questions correctly to unlock Hard.")
    print("Incorrect answers earn 0 points and delay progression.")

    while not session["finished"]:

        question = get_next_question(questions, session)

        number = len(session["answered"]) + 1
        difficulty = question["difficulty"]

        print("\n" + "-" * 55)
        print(f"QUESTION {number} OF {TOTAL_QUESTIONS}")
        print(f"DIFFICULTY: {difficulty.upper()}")
        print(f"POINTS AVAILABLE: {POINTS[difficulty]}")
        print("-" * 55)

        # Display the email.
        email = question["email"]

        print(f"\nFrom: {email['sender_name']}")
        print(f"Email: {email['sender_email']}")

        # Display Reply-To if the email includes one.
        if email.get("reply_to"):
            print(f"Reply-To: {email['reply_to']}")

        print(f"Subject: {email['subject']}")
        print(f"\n{email['body']}")

        # Display Situation after the email.
        context = question.get("context", "")

        if context:
            print(f"\nSituation:\n{context}")

        # Display question and answer choices.
        print(f"\n{question['question']}\n")

        for key, option in question["options"].items():
            print(f"{key}. {option}")

        # Get a valid answer.
        while True:

            answer = input("\nYour answer: ").strip().upper()

            if answer in question["options"]:
                break

            print("Please enter a valid option.")

        # Submit answer and receive feedback.
        result = submit_answer(session, question, answer)

        print(
            "\n" + (
                "Correct!" if result["correct"]
                else "Incorrect."
            )
        )

        print(result["feedback"])

        # Show the correct answer if the learner was wrong.
        if not result["correct"]:

            correct_key = result["correct_answer"]

            print(
                "Correct answer:",
                question["options"][correct_key]
            )

        print(f"\nPoints earned: {result['points_earned']}")

        print(
            f"Current score: "
            f"{result['score']}/{MAXIMUM_SCORE}"
        )

    # Final results
    results = get_results(session)

    print("\n" + "=" * 55)
    print("TRAINING COMPLETED")
    print("=" * 55)

    print(
        f"\nFINAL SCORE: "
        f"{results['score']}/{results['maximum_score']}"
    )

    print(f"PERCENTAGE: {results['percentage']}%")

    print(
        f"CORRECT ANSWERS: "
        f"{results['correct_answers']}/{TOTAL_QUESTIONS}"
    )

    print(f"ASSESSMENT: {results['assessment']}")
    print(f"LEVEL ACHIEVED: {results['level_achieved']}")

    print(f"\n{results['recommendation']}")


if __name__ == "__main__":
    run_training()