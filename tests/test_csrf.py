
from flask_wtf.csrf import generate_csrf  # Generate valid CSRF tokens


def test_missing_csrf_token(client):  # Test a POST request without a token
    response = client.post("/login", json={  # Submit login credentials without CSRF
        "email": "test@example.com",
        "password": "TestPassword123"
    })
    assert response.status_code == 400  # Flask should reject the request


def test_invalid_csrf_token(client):  # Test a deliberately invalid token
    response = client.post(  # Submit a request with an incorrect CSRF token
        "/login",
        json={"email": "test@example.com", "password": "TestPassword123"},
        headers={"X-CSRFToken": "invalid-token"}
    )
    assert response.status_code == 400  # Flask should reject the request



def test_valid_csrf_token(client):  # Verify a legitimate CSRF token is accepted
    response = client.get("/login-page")  # Load a page that generates a CSRF token
    assert response.status_code == 200  # Confirm the login page loads

    from bs4 import BeautifulSoup  # Parse the rendered HTML
    soup = BeautifulSoup(response.data, "html.parser")  # Read the page markup
    meta = soup.find("meta", attrs={"name": "csrf-token"})  # Find the CSRF meta tag
    assert meta is not None  # Confirm the token is present

    token = meta.get("content")  # Extract the generated token
    response = client.post(  # Submit invalid credentials with a valid CSRF token
        "/login",
        json={"email": "test@example.com", "password": "wrong-password"},
        headers={"X-CSRFToken": token}
    )
    assert response.status_code == 401  # Request passes CSRF and reaches authentication
