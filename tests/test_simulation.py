
from bs4 import BeautifulSoup  # Extract CSRF tokens


def get_csrf_token(client):  # Retrieve a valid CSRF token
    response = client.get("/login-page")  # Load login page
    soup = BeautifulSoup(response.data, "html.parser")  # Parse HTML
    return soup.find("meta", attrs={"name": "csrf-token"})["content"]  # Return token


def start_training(client):  # Start a training session
    token = get_csrf_token(client)  # Retrieve CSRF token

    return client.post(
        "/api/training/start",
        headers={"X-CSRFToken": token}
    )


def test_training_starts_successfully(client):  # SIM-001: Start training
    response = start_training(client)  # Start session
    data = response.get_json()  # Read response

    assert response.status_code == 200  # Request successful
    assert data["message"] == "Training started"  # Confirm initiation
    assert data["difficulty"] == "easy"  # Initial difficulty


def test_training_question_structure(client):  # SIM-002: Question fields
    response = start_training(client)  # Start session
    question = response.get_json()["question"]  # Extract question

    required_fields = ["id", "difficulty", "context", "email", "question", "options"]

    for field in required_fields:  # Verify required fields
        assert field in question  # Field must exist


def test_training_does_not_reveal_answer(client):  # SIM-003: Answer protection
    response = start_training(client)  # Start session
    question = response.get_json()["question"]  # Extract question

    assert "correct_answer" not in question  # Correct answer hidden
    assert "answer" not in question  # Answer not exposed


def test_training_session_created(client):  # SIM-004: Session state
    response = start_training(client)  # Start training
    question = response.get_json()["question"]  # Retrieve question

    assert response.status_code == 200  # Training started

    with client.session_transaction() as session:  # Inspect session
        assert "training_progress" in session  # Progress stored
        assert session["current_question_id"] == question["id"]  # Question tracked


def test_answer_requires_login(client):  # SIM-005: Authentication required
    response = start_training(client)  # Initialise training
    question_id = response.get_json()["question"]["id"]  # Retrieve question ID
    token = get_csrf_token(client)  # Retrieve CSRF token

    response = client.post(
        "/api/training/answer",
        json={"question_id": question_id, "answer": "A"},
        headers={"X-CSRFToken": token}
    )

    assert response.status_code == 401  # Unauthenticated request denied
    assert response.get_json()["error"] == "Login required"


def test_answer_without_training(client):  # SIM-006: Training required
    with client.session_transaction() as session:  # Simulate authenticated user
        session["user_id"] = 1  # Set test user ID

    token = get_csrf_token(client)  # Retrieve CSRF token

    response = client.post(
        "/api/training/answer",
        json={"question_id": "test-id", "answer": "A"},
        headers={"X-CSRFToken": token}
    )

    assert response.status_code == 400  # Training not started
    assert response.get_json()["error"] == "Start training first"
