
from detection.parser import parse_email, check_misleading_links  # Import parser functions


def test_extract_sender_and_subject():  # PAR-001: Email headers
    email = (
        "From: security@example.com\n"
        "Subject: Account Notification\n"
        "\n"
        "Your account is active."
    )

    result = parse_email(email)  # Parse email

    assert result["sender"] == "security@example.com"  # Check sender
    assert result["subject"] == "Account Notification"  # Check subject


def test_extract_plain_text_body():  # PAR-002: Plain-text email
    email = (
        "From: admin@example.com\n"
        "Subject: Test\n"
        "\n"
        "Please review your account."
    )

    result = parse_email(email)  # Parse email

    assert "Please review your account." in result["body"]  # Check body


def test_extract_url_from_plain_text():  # PAR-003: URL extraction
    email = (
        "From: security@example.com\n"
        "Subject: Security Alert\n"
        "\n"
        "Visit https://example.com/login to review your account."
    )

    result = parse_email(email)  # Parse email

    assert "https://example.com/login" in result["urls"]  # Check URL


def test_extract_html_links():  # PAR-004: HTML hyperlink extraction
    email = (
        "From: security@example.com\n"
        "Subject: Account Verification\n"
        "MIME-Version: 1.0\n"
        "Content-Type: text/html; charset=utf-8\n"
        "\n"
        '<html><body><a href="https://example.com/login">Verify account</a></body></html>'
    )

    result = parse_email(email)  # Parse HTML email

    assert "https://example.com/login" in result["urls"]  # Check destination
    assert "Verify account" in result["body"]  # Check readable text


def test_remove_duplicate_urls():  # PAR-005: Duplicate URL removal
    email = (
        "From: admin@example.com\n"
        "Subject: Links\n"
        "\n"
        "https://example.com https://example.com"
    )

    result = parse_email(email)  # Parse email

    assert result["urls"].count("https://example.com") == 1  # No duplicates


def test_detect_misleading_hyperlink():  # PAR-006: Link mismatch
    html = (
        '<a href="https://fake-login.example.net">'
        'https://www.example.com</a>'
    )

    result = check_misleading_links(html)  # Analyse hyperlink

    assert len(result) == 1  # One misleading link
    assert result[0]["displayed_url"] == "https://www.example.com"
    assert result[0]["actual_url"] == "https://fake-login.example.net"


def test_legitimate_hyperlink_not_flagged():  # PAR-007: Matching links
    html = (
        '<a href="https://example.com/login">'
        'https://example.com</a>'
    )

    result = check_misleading_links(html)  # Analyse hyperlink

    assert result == []  # No misleading link


def test_parse_email_reports_misleading_links():  # PAR-008: Integration
    email = (
        "From: security@example.com\n"
        "Subject: Verify Account\n"
        "MIME-Version: 1.0\n"
        "Content-Type: text/html; charset=utf-8\n"
        "\n"
        '<a href="https://fake-login.example.net">'
        'https://www.example.com</a>'
    )

    result = parse_email(email)  # Parse complete email

    assert len(result["misleading_links"]) == 1  # Mismatch detected
    assert result["misleading_links"][0]["actual_url"] == "https://fake-login.example.net"


def test_email_without_urls():  # PAR-009: No hyperlinks
    email = (
        "From: colleague@example.com\n"
        "Subject: Meeting\n"
        "\n"
        "Our meeting starts at 10 AM."
    )

    result = parse_email(email)  # Parse email

    assert result["urls"] == []  # No URLs
    assert result["misleading_links"] == []  # No mismatches


def test_ignore_non_http_links():  # PAR-010: Unsupported schemes
    email = (
        "From: admin@example.com\n"
        "Subject: Contact\n"
        "MIME-Version: 1.0\n"
        "Content-Type: text/html; charset=utf-8\n"
        "\n"
        '<a href="mailto:help@example.com">Email support</a>'
    )

    result = parse_email(email)  # Parse email

    assert result["urls"] == []  # Ignore mailto links
