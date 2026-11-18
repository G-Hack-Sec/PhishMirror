
from bs4 import BeautifulSoup  # Extract CSRF tokens from HTML
from werkzeug.security import check_password_hash  # Verify password hashing
from models import User  # Access registered users
from app import app  # Access Flask application context

def register(client, username, email, password):  # Reusable registration request
    page = client.get("/register-page")  # Load registration page
    assert page.status_code == 200  # Confirm page loads

    soup = BeautifulSoup(page.data, "html.parser")  # Parse HTML
    meta = soup.find("meta", attrs={"name": "csrf-token"})  # Find CSRF token
    assert meta is not None  # Confirm token exists

    return client.post(  # Submit registration request
        "/register",
        json={"username": username, "email": email, "password": password},
        headers={"X-CSRFToken": meta["content"]}
    )


def test_successful_registration(client):  # REG-001
    response = register(client, "testuser", "test@example.com", "SecurePass123!")
    assert response.status_code == 201  # Registration succeeds
    assert response.get_json()["message"] == "Registration successful"


def test_duplicate_email(client):  # REG-002
    register(client, "user1", "test@example.com", "SecurePass123!")
    response = register(client, "user2", "test@example.com", "SecurePass123!")
    assert response.status_code == 409  # Duplicate email rejected


def test_duplicate_username(client):  # REG-003
    register(client, "testuser", "first@example.com", "SecurePass123!")
    response = register(client, "testuser", "second@example.com", "SecurePass123!")
    assert response.status_code == 409  # Duplicate username rejected


def test_missing_required_field(client):  # REG-004
    response = register(client, "", "test@example.com", "SecurePass123!")
    assert response.status_code == 400  # Missing username rejected

def test_password_is_hashed(client):  # REG-005: Verify password hashing
    password = "SecurePass123!"  # Define test password
    register(client, "testuser", "test@example.com", password)  # Register user

    with app.app_context():  # Activate Flask database context
        user = User.query.filter_by(email="test@example.com").first()  # Find user
        assert user is not None  # Confirm user exists
        assert user.password_hash != password  # Password not stored in plaintext
        assert check_password_hash(user.password_hash, password)  # Verify password hash

def test_registration_without_csrf(client):  # REG-006
    response = client.post(  # Submit without CSRF token
        "/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "SecurePass123!"
        }
    )
    assert response.status_code == 400  # CSRF protection rejects request


def test_invalid_json(client):  # REG-007
    page = client.get("/register-page")  # Generate CSRF token
    soup = BeautifulSoup(page.data, "html.parser")
    token = soup.find("meta", attrs={"name": "csrf-token"})["content"]

    response = client.post(
        "/register",
        data="{invalid json",
        content_type="application/json",
        headers={"X-CSRFToken": token}
    )
    assert response.status_code == 400  # Invalid JSON rejected
