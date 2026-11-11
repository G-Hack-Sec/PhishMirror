
import unittest  # Import Python's built-in testing framework
from detection.parser import parse_email  # Import the email parser

class TestEmailParser(unittest.TestCase):  # Group email parsing tests

    def test_sender_and_subject(self):  # Check sender and subject extraction
        email = "From: sender@example.com\nSubject: Test Email\n\nHello"
        result = parse_email(email)
        self.assertEqual(result["sender"], "sender@example.com")
        self.assertEqual(result["subject"], "Test Email")

    def test_email_body(self):  # Check email body extraction
        email = "From: sender@example.com\nSubject: Test\n\nHello World"
        result = parse_email(email)
        self.assertIn("Hello World", result["body"])

    def test_url_extraction(self):  # Check URL extraction from plain text
        email = "From: sender@example.com\nSubject: Test\n\nVisit https://example.com/login"
        result = parse_email(email)
        self.assertIn("https://example.com/login", result["urls"])

    def test_misleading_html_link(self):  # Check misleading hyperlink detection
        email = """From: sender@example.com
Subject: Account Notice
MIME-Version: 1.0
Content-Type: text/html; charset=utf-8

<a href="https://phishing.example/login">https://www.paypal.com</a>"""
        result = parse_email(email)
        self.assertEqual(len(result["misleading_links"]), 1)

if __name__ == "__main__":  # Run tests when executed directly
    unittest.main()

