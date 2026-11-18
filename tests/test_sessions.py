
from app import app  # Access Flask application
from models import db, User  # Access database and user model
from werkzeug.security import generate_password_hash  # Hash test password
from bs4 import BeautifulSoup  # Extract CSRF token


def test_session_persists_after_login(client):  # SES-003: Session persistence
    with app.app_context():  # Activate database context
        user = User(
            username="sessionuser",
            email="session@example.com",
            password_hash=generate_password_hash("SecurePass123!")
        )
        db.session.add(user)  # Add test user
        db.session.commit()  # Save user

    response = client.get("/login-page")  # Load login page
    soup = BeautifulSoup(response.data, "html.parser")  # Parse HTML
    token = soup.find("meta", attrs={"name": "csrf-token"})["content"]  # Extract CSRF

    response = client.post(
        "/login",
        json={"email": "session@example.com", "password": "SecurePass123!"},
        headers={"X-CSRFToken": token}
    )
    assert response.status_code == 200  # Login successful

    first_response = client.get("/dashboard")  # First authenticated request
    second_response = client.get("/dashboard")  # Second authenticated request

    assert first_response.status_code == 200  # First request authorised
    assert second_response.status_code == 200  # Session persists
    assert second_response.get_json()["username"] == "sessionuser"  # Correct user

def test_dashboard_without_login(client):  # SES-001: Unauthenticated access
    response = client.get("/dashboard")  # Request dashboard without logging in

    assert response.status_code == 401  # Access must be denied
    assert response.get_json()["error"] == "Login required"  # Check error message


def test_dashboard_with_invalid_user(client):  # SES-002: Invalid session user
    with client.session_transaction() as session:  # Access test session
        session["user_id"] = 99999  # Simulate a deleted or nonexistent user

    response = client.get("/dashboard")  # Request protected dashboard

    assert response.status_code == 401  # Access must be denied
    assert response.get_json()["error"] == "Login required"  # Check response

    with client.session_transaction() as session:  # Inspect session again
        assert "user_id" not in session  # Invalid session must be cleared


def test_session_invalidated_after_logout(client):  # SES-004: Session invalidation
    with app.app_context():  # Activate database context
        user = User(
            username="logoutsession",
            email="logoutsession@example.com",
            password_hash=generate_password_hash("SecurePass123!")
        )
        db.session.add(user)  # Add test user
        db.session.commit()  # Save user

    response = client.get("/login-page")  # Retrieve login page
    soup = BeautifulSoup(response.data, "html.parser")  # Parse HTML
    token = soup.find("meta", attrs={"name": "csrf-token"})["content"]  # Extract CSRF token

    response = client.post(
        "/login",
        json={"email": "logoutsession@example.com", "password": "SecurePass123!"},
        headers={"X-CSRFToken": token}
    )
    assert response.status_code == 200  # Confirm login

    response = client.get("/dashboard")  # Access dashboard
    assert response.status_code == 200  # Confirm authenticated access

    response = client.get("/login-page")  # Generate fresh CSRF token after login
    soup = BeautifulSoup(response.data, "html.parser")  # Parse HTML
    token = soup.find("meta", attrs={"name": "csrf-token"})["content"]  # Extract new token

    response = client.post(
        "/logout",
        headers={"X-CSRFToken": token}
    )
    assert response.status_code == 200  # Confirm logout

    response = client.get("/dashboard")  # Try accessing dashboard again
    assert response.status_code == 401  # Access must be denied

    with client.session_transaction() as session:  # Inspect session
        assert "user_id" not in session  # Authentication session removed


from datetime import timedelta  # Configure session lifetime
from flask.sessions import SecureCookieSessionInterface  # Access session serializer


def test_session_expires_after_30_minutes(client):  # SES-005: Session expiry
    with app.app_context():  # Activate database context
        user = User(
            username="expiryuser",
            email="expiry@example.com",
            password_hash=generate_password_hash("SecurePass123!")
        )
        db.session.add(user)  # Add test account
        db.session.commit()  # Save account
        user_id = user.id  # Capture user ID

    original_lifetime = app.config["PERMANENT_SESSION_LIFETIME"]  # Save setting

    try:
        app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)  # Set expiry

        serializer = SecureCookieSessionInterface().get_signing_serializer(app)  # Cookie signer
        expired_cookie = serializer.dumps(  # Generate a session cookie
            {"user_id": user_id, "_permanent": True}
        )

        # Simulate a session cookie that has exceeded its lifetime
        from unittest.mock import patch  # Mock the current time
        import time  # Access timestamps

        with patch("itsdangerous.timed.time", return_value=time.time() + 1860):
            client.set_cookie(app.config["SESSION_COOKIE_NAME"], expired_cookie)
            response = client.get("/dashboard")  # Attempt authenticated access

        assert response.status_code == 401  # Expired session rejected
        assert response.get_json()["error"] == "Login required"

    finally:
        app.config["PERMANENT_SESSION_LIFETIME"] = original_lifetime  # Restore setting
