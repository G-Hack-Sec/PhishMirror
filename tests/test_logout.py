
from bs4 import BeautifulSoup  # Extract CSRF tokens from HTML
from models import db, User  # Access the isolated test database
from werkzeug.security import generate_password_hash  # Hash test passwords


def create_test_user():  # Create a user in the isolated test database
    from app import app  # Import the Flask application

    with app.app_context():  # Provide context for SQLAlchemy
        user = User(  # Create a test account
            username="logoutuser",
            email="logout@example.com",
            password_hash=generate_password_hash("SecurePass123!")
        )
        db.session.add(user)  # Add the test user
        db.session.commit()  # Save to temporary SQLite
        user_id = user.id  # Store ID before closing context

    return user_id  # Return the ID rather than a detached database object


def get_csrf_token(client):  # Retrieve a valid CSRF token
    response = client.get("/login-page")  # Load login page
    assert response.status_code == 200  # Confirm page loads

    soup = BeautifulSoup(response.data, "html.parser")  # Parse HTML
    meta = soup.find("meta", attrs={"name": "csrf-token"})  # Find token
    assert meta is not None  # Confirm token exists
    return meta["content"]  # Return CSRF token


def login_test_user(client):  # Authenticate a test user
    user = create_test_user()  # Create account
    token = get_csrf_token(client)  # Retrieve CSRF token

    response = client.post(
        "/login",
        json={"email": "logout@example.com", "password": "SecurePass123!"},
        headers={"X-CSRFToken": token}
    )
    assert response.status_code == 200  # Confirm login succeeds
    return user


def test_successful_logout(client):  # OUT-001: Successful logout
    login_test_user(client)  # Authenticate first
    token = get_csrf_token(client)  # Retrieve token

    response = client.post("/logout", headers={"X-CSRFToken": token})
    assert response.status_code == 200  # Logout succeeds
    assert response.get_json()["message"] == "Logout successful"


def test_logout_clears_session(client):  # OUT-002: Session termination
    login_test_user(client)  # Authenticate user
    token = get_csrf_token(client)  # Retrieve token

    client.post("/logout", headers={"X-CSRFToken": token})  # Log out

    with client.session_transaction() as session:  # Inspect session
        assert "user_id" not in session  # User session removed


def test_dashboard_denied_after_logout(client):  # OUT-003: Protected access
    login_test_user(client)  # Authenticate user
    token = get_csrf_token(client)  # Retrieve token

    client.post("/logout", headers={"X-CSRFToken": token})  # End session
    response = client.get("/dashboard-page")  # Access protected page

    assert response.status_code in (302, 401, 403)  # Access denied or redirected


def test_logout_without_csrf(client):  # OUT-004: Missing CSRF token
    login_test_user(client)  # Authenticate user

    response = client.post("/logout")  # Submit without token
    assert response.status_code == 400  # CSRF rejects request


def test_logout_invalid_csrf(client):  # OUT-005: Invalid CSRF token
    login_test_user(client)  # Authenticate user

    response = client.post(
        "/logout",
        headers={"X-CSRFToken": "invalid-token"}
    )
    assert response.status_code == 400  # Reject invalid token


def test_logout_without_login(client):  # OUT-006: Unauthenticated logout
    token = get_csrf_token(client)  # Retrieve valid token

    response = client.post("/logout", headers={"X-CSRFToken": token})
    assert response.status_code == 200  # Logout remains idempotent
    assert response.get_json()["message"] == "Logout successful"
