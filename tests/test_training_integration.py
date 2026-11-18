
import pytest  # Testing framework
from bs4 import BeautifulSoup  # Parse CSRF token
from app import app  # Flask application
from models import db, User, TrainingProgress  # Database models
from training.training import load_scenarios  # Training question bank


def csrf_token(client):  # Retrieve CSRF token
    response = client.get("/login-page")
    soup = BeautifulSoup(response.data, "html.parser")
    return soup.find("meta", attrs={"name": "csrf-token"})["content"]


def create_user():  # Create a database-backed test user
    with app.app_context():
        user = User(
            username="integrationuser",
            email="integration@example.com",
            password_hash="test-hash"
        )
        db.session.add(user)
        db.session.commit()
        return user.id


def authenticate(client):  # Set up an authenticated test session
    user_id = create_user()
    with client.session_transaction() as session:
        session["user_id"] = user_id
    return user_id


def start_training(client):  # Start assessment through API
    return client.post(
        "/api/training/start",
        headers={"X-CSRFToken": csrf_token(client)}
    )


def submit(client, question_id, answer):  # Submit answer through API
    return client.post(
        "/api/training/answer",
        json={"question_id": question_id, "answer": answer},
        headers={"X-CSRFToken": csrf_token(client)}
    )


def correct_answer(question_id):  # Look up answer in test question bank
    questions = load_scenarios()
    return next(
        question["correct_answer"]
        for question in questions
        if question["id"] == question_id
    )


def complete_training(client):  # Complete all 10 questions correctly
    response = start_training(client)
    assert response.status_code == 200

    question = response.get_json()["question"]

    for number in range(10):
        response = submit(
            client,
            question["id"],
            correct_answer(question["id"])
        )
        assert response.status_code == 200
        result = response.get_json()

        if number < 9:
            question = result["next_question"]

    return result


def test_valid_answer(client):  # INT-001: Submit a correct answer
    authenticate(client)
    response = start_training(client)
    question = response.get_json()["question"]

    result = submit(client, question["id"], correct_answer(question["id"]))

    assert result.status_code == 200
    assert result.get_json()["correct"] is True
    assert result.get_json()["points_earned"] == 10


def test_next_question_returned(client):  # INT-002: Question progression
    authenticate(client)
    question = start_training(client).get_json()["question"]

    result = submit(client, question["id"], correct_answer(question["id"]))
    data = result.get_json()

    assert result.status_code == 200
    assert data["next_question"] is not None
    assert data["next_question"]["id"] != question["id"]
    assert "correct_answer" not in data["next_question"]


def test_invalid_question_id(client):  # INT-003: Unknown question
    authenticate(client)
    start_training(client)

    response = submit(client, "unknown-question-id", "A")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Question not found"


def test_unassigned_question_rejected(client):  # INT-004: Question validation
    authenticate(client)
    current = start_training(client).get_json()["question"]

    other = next(
        question for question in load_scenarios()
        if question["id"] != current["id"]
    )

    response = submit(client, other["id"], other["correct_answer"])

    assert response.status_code == 400
    assert response.get_json()["error"] == "This question was not assigned"


def test_invalid_answer_rejected(client):  # INT-005: Invalid option
    authenticate(client)
    question = start_training(client).get_json()["question"]

    response = submit(client, question["id"], "INVALID")

    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid answer option."


def test_training_completion(client):  # INT-006: Complete assessment
    authenticate(client)
    result = complete_training(client)

    assert result["finished"] is True
    assert result["next_question"] is None
    assert result["results"]["correct_answers"] == 10
    assert result["results"]["score"] == 200
    assert result["results"]["percentage"] == 100


def test_completion_saved_to_database(client):  # INT-007: SQLite persistence
    user_id = authenticate(client)
    complete_training(client)

    with app.app_context():
        records = TrainingProgress.query.filter_by(user_id=user_id).all()

        assert len(records) == 1
        assert records[0].scenario_id == "adaptive-training"
        assert records[0].score == 200
        assert records[0].max_score == 200
        assert records[0].correct_answers == 10
        assert records[0].percentage == 100.0
        assert records[0].level_achieved == "Hard"
        assert records[0].assessment == "Good Awareness"
        assert records[0].completed_at is not None


def test_answer_after_completion_rejected(client):  # INT-008: Prevent reuse
    authenticate(client)
    complete_training(client)

    response = submit(client, "any-question", "A")

    assert response.status_code == 400
    assert response.get_json()["error"] == "Training already finished"


def test_no_record_before_completion(client):  # INT-009: Save only final results
    user_id = authenticate(client)
    question = start_training(client).get_json()["question"]
    submit(client, question["id"], correct_answer(question["id"]))

    with app.app_context():
        records = TrainingProgress.query.filter_by(user_id=user_id).all()
        assert len(records) == 0


def test_training_restart_resets_progress(client):  # INT-010: Restart session
    authenticate(client)
    question = start_training(client).get_json()["question"]
    submit(client, question["id"], correct_answer(question["id"]))

    response = start_training(client)

    assert response.status_code == 200
    assert response.get_json()["difficulty"] == "easy"

    with client.session_transaction() as session:
        assert session["training_progress"]["score"] == 0
        assert session["training_progress"]["answered"] == []
        assert session["training_progress"]["finished"] is False
