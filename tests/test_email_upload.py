
import io  # Create files in memory for testing
from bs4 import BeautifulSoup  # Extract CSRF tokens
from app import app  # Import Flask application
from models import db, User  # Access test database
from werkzeug.security import generate_password_hash  # Hash test password


def login_test_user(client):  # Authenticate a test user
    with app.app_context():  # Activate database context
        user = User(
            username="uploaduser",
            email="upload@example.com",
            password_hash=generate_password_hash("SecurePass123!")
        )
        db.session.add(user)  # Add test account
        db.session.commit()  # Save account

    response = client.get("/login-page")  # Load login page
    soup = BeautifulSoup(response.data, "html.parser")  # Parse HTML
    token = soup.find("meta", attrs={"name": "csrf-token"})["content"]  # Get CSRF token

    response = client.post(
        "/login",
        json={"email": "upload@example.com", "password": "SecurePass123!"},
        headers={"X-CSRFToken": token}
    )
    assert response.status_code == 200  # Confirm successful login


def upload_email(client, filename, content):  # Submit an uploaded file
    response = client.get("/login-page")  # Generate CSRF token
    soup = BeautifulSoup(response.data, "html.parser")  # Parse HTML
    token = soup.find("meta", attrs={"name": "csrf-token"})["content"]  # Extract token

    return client.post(
        "/api/analyse",
        data={"file": (io.BytesIO(content), filename)},  # Simulate uploaded file
        headers={"X-CSRFToken": token},
        content_type="multipart/form-data"
    )


def test_valid_eml_upload(client):  # UPL-001: Valid .eml file
    login_test_user(client)  # Authenticate user

    email = b"From: security@example.com\nSubject: Urgent\n\nVerify your account."

    response = upload_email(client, "message.eml", email)  # Upload email

    assert response.status_code == 200  # Analysis successful
    assert response.get_json()["suspicious"] is True  # Phishing detected
    assert "urgent" in response.get_json()["detected_keywords"]


def test_legitimate_eml_upload(client):  # UPL-002: Legitimate email
    login_test_user(client)  # Authenticate user

    email = b"From: colleague@example.com\nSubject: Meeting\n\nSee you tomorrow."

    response = upload_email(client, "meeting.eml", email)

    assert response.status_code == 200  # Upload accepted
    assert response.get_json()["suspicious"] is False  # No indicators


def test_reject_non_eml_file(client):  # UPL-003: Unsupported extension
    login_test_user(client)  # Authenticate user

    response = upload_email(client, "document.txt", b"Hello world")

    assert response.status_code == 400  # File rejected
    assert response.get_json()["error"] == "Only .eml files are supported"


def test_reject_empty_eml_file(client):  # UPL-004: Empty file
    login_test_user(client)  # Authenticate user

    response = upload_email(client, "empty.eml", b"")

    assert response.status_code == 400  # Empty upload rejected
    assert response.get_json()["error"] == "Email file is empty"


def test_reject_oversized_eml_file(client):  # UPL-005: Size limit
    login_test_user(client)  # Authenticate user

    response = upload_email(client, "large.eml", b"A" * 100_001)

    assert response.status_code == 413  # File exceeds 100,000 bytes
    assert response.get_json()["error"] == "Email file exceeds the 100 KB limit"


def test_accept_uppercase_extension(client):  # UPL-006: Case-insensitive extension
    login_test_user(client)  # Authenticate user

    email = b"From: user@example.com\nSubject: Hello\n\nGood morning."

    response = upload_email(client, "MESSAGE.EML", email)

    assert response.status_code == 200  # Uppercase extension accepted


def test_upload_without_login(client):  # UPL-007: Authentication required
    response = upload_email(
        client,
        "message.eml",
        b"From: test@example.com\nSubject: Test\n\nHello."
    )

    assert response.status_code == 401  # Unauthenticated upload rejected
    assert response.get_json()["error"] == "Login required"


def test_upload_without_csrf(client):  # UPL-008: CSRF protection
    login_test_user(client)  # Authenticate user

    response = client.post(
        "/api/analyse",
        data={"file": (io.BytesIO(b"Test email"), "message.eml")},
        content_type="multipart/form-data"
    )

    assert response.status_code == 400  # Missing CSRF rejected
