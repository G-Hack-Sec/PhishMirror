
from detection.analyser import analyse_email, check_suspicious_urls  # Import analyser functions


def test_detect_suspicious_keyword():  # ANA-001: Suspicious phrase
    email = {"subject": "Urgent action", "body": "Please respond.", "urls": []}
    result = analyse_email(email)  # Analyse email

    assert result["suspicious"] is True  # Phishing indicator found
    assert "urgent" in result["detected_keywords"]  # Keyword identified
    assert result["keyword_count"] == 1  # One unique phrase


def test_detect_multiple_keywords():  # ANA-002: Multiple indicators
    email = {
        "subject": "Account suspended",
        "body": "Verify your account. Immediate action required.",
        "urls": []
    }
    result = analyse_email(email)  # Analyse email

    assert result["keyword_count"] == 3  # Three phrases detected
    assert result["suspicious"] is True  # Suspicious email


def test_case_insensitive_keywords():  # ANA-003: Capitalisation
    email = {"subject": "PASSWORD EXPIRED", "body": "CLICK HERE", "urls": []}
    result = analyse_email(email)  # Analyse email

    assert result["keyword_count"] == 2  # Both phrases detected


def test_legitimate_email():  # ANA-004: No indicators
    email = {
        "subject": "Team meeting",
        "body": "The meeting starts at 10 AM.",
        "urls": ["https://example.com"]
    }
    result = analyse_email(email)  # Analyse email

    assert result["suspicious"] is False  # No indicators
    assert result["keyword_count"] == 0  # No suspicious phrases
    assert result["suspicious_url_count"] == 0  # No flagged URLs


def test_detect_http_url():  # ANA-005: Unencrypted URL
    result = check_suspicious_urls(["http://example.com/login"])  # Check URL

    assert len(result) == 1  # URL flagged
    assert "HTTP instead of HTTPS" in result[0]["reasons"][0]  # Explanation


def test_https_url_not_flagged():  # ANA-006: HTTPS URL
    result = check_suspicious_urls(["https://example.com/login"])  # Check URL

    assert result == []  # No rule triggered


def test_detect_ip_address_url():  # ANA-007: IP-based URL
    result = check_suspicious_urls(["https://192.0.2.10/login"])  # Check URL

    assert len(result) == 1  # URL flagged
    assert any("IP address" in reason for reason in result[0]["reasons"])


def test_detect_at_symbol_url():  # ANA-008: Misleading URL
    result = check_suspicious_urls(["https://example.com@fake.example.net/login"])

    assert len(result) == 1  # URL flagged
    assert any("@" in reason for reason in result[0]["reasons"])


def test_multiple_url_reasons():  # ANA-009: Combined indicators
    result = check_suspicious_urls(["http://user@192.0.2.10/login"])

    assert len(result) == 1  # One URL
    assert len(result[0]["reasons"]) == 3  # HTTP, @ symbol and IP


def test_detect_misleading_links():  # ANA-010: HTML link mismatch
    email = {
        "subject": "Information",
        "body": "Please read this message.",
        "urls": [],
        "misleading_links": [{
            "displayed_url": "https://example.com",
            "actual_url": "https://fake.example.net",
            "reason": "Displayed website address does not match the actual link destination"
        }]
    }
    result = analyse_email(email)  # Analyse email

    assert result["suspicious"] is True  # Mismatch detected
    assert result["misleading_link_count"] == 1  # One mismatch


def test_missing_optional_fields():  # ANA-011: Missing URL fields
    email = {"subject": "Hello", "body": "Good morning."}
    result = analyse_email(email)  # Analyse email

    assert result["suspicious"] is False  # No indicators
    assert result["suspicious_urls"] == []  # Default empty URLs
    assert result["misleading_links"] == []  # Default empty mismatches


def test_invalid_url_without_hostname():  # ANA-012: Malformed URL
    result = check_suspicious_urls(["https:///"])  # No hostname

    assert result == []  # URL skipped safely


def test_suspicious_url_count():  # ANA-013: Count flagged URLs
    email = {
        "subject": "Information",
        "body": "Please review.",
        "urls": ["http://example.com", "https://192.0.2.10", "https://example.com"]
    }
    result = analyse_email(email)  # Analyse email

    assert result["suspicious_url_count"] == 2  # Two flagged URLs
    assert result["suspicious"] is True  # Suspicious indicators found
