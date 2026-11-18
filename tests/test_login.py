
from bs4 import BeautifulSoup  # Parse HTML to retrieve CSRF tokens
from werkzeug.security import generate_password_hash  # Hash test passwords
from models import db, User  # Access the isolated test database
from app import app  # Access Flask application context

def create_test_user():  # Create a test account
    with app.app_context():  # Activate database context
        user = User(
            username="loginuser",
            email="login@example.com",
            password_hash=generate_password_hash("SecurePass123!")
        )
        db.session.add(user)  # Add user
        db.session.commit()  # Save user
        user_id = user.id  # Capture ID before context closes

    return user_id  # Return ID


def login_request(client, email, password):  # Send login with a valid CSRF token
    page = client.get("/login-page")  # Load login page
    assert page.status_code == 200  # Confirm page loads

    soup = BeautifulSoup(page.data, "html.parser")  # Parse HTML
    meta = soup.find("meta", attrs={"name": "csrf-token"})  # Locate CSRF token
    assert meta is not None  # Ensure token exists

    return client.post(  # Submit login credentials
        "/login",
        json={"email": email, "password": password},
        headers={"X-CSRFToken": meta["content"]}
    )


def test_successful_login(client):  # LOG-001: Valid credentials
    create_test_user()  # Create test account
    response = login_request(client, "login@example.com", "SecurePass123!")
    assert response.status_code == 200  # Login succeeds
    assert response.get_json()["message"] == "Login successful"


def test_incorrect_password(client):  # LOG-002: Wrong password
    create_test_user()
    response = login_request(client, "login@example.com", "WrongPassword")
    assert response.status_code == 401  # Reject incorrect password


def test_unknown_email(client):  # LOG-003: Unknown account
    response = login_request(client, "unknown@example.com", "SecurePass123!")
    assert response.status_code == 401  # Reject unknown account


def test_missing_email(client):  # LOG-004: Empty email
    response = login_request(client, "", "SecurePass123!")
    assert response.status_code == 400  # Reject missing email


def test_missing_password(client):  # LOG-005: Empty password
    response = login_request(client, "login@example.com", "")
    assert response.status_code == 400  # Reject missing password


def test_authenticated_session(client):  # LOG-006: Session creation
    user_id = create_test_user()
    response = login_request(client, "login@example.com", "SecurePass123!")
    assert response.status_code == 200  # Confirm successful login

    with client.session_transaction() as session:  # Inspect session
        assert session["user_id"] == user_id  # Verify correct user ID
        assert session.permanent is True  # Verify permanent session


def test_invalid_json(client):  # LOG-007: Malformed JSON
    page = client.get("/login-page")  # Generate CSRF token
    soup = BeautifulSoup(page.data, "html.parser")
    token = soup.find("meta", attrs={"name": "csrf-token"})["content"]

    response = client.post(  # Submit malformed JSON
        "/login",
        data="{invalid json",
        content_type="application/json",
        headers={"X-CSRFToken": token}
    )
    assert response.status_code == 400  # Reject malformed request


def test_login_without_csrf(client):  # LOG-008: Missing CSRF token
    response = client.post(  # Submit request without CSRF header
        "/login",
        json={"email": "login@example.com", "password": "SecurePass123!"}
    )
    assert response.status_code == 400  # Reject unprotected request
