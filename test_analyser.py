
import unittest  # Import Python's built-in testing framework
from detection.analyser import analyse_email, check_suspicious_urls  # Import phishing and URL analysis functions
class TestPhishingAnalyser(unittest.TestCase):  # Group the phishing detection tests

    def test_safe_email(self):  # Check that a normal email is not flagged
        email = {
            "subject": "Meeting tomorrow",
            "body": "Please attend the team meeting.",
            "urls": [],
            "misleading_links": []
        }
        result = analyse_email(email)  # Analyse the test email
        self.assertFalse(result["suspicious"])  # Confirm no phishing indicators were detected

    def test_suspicious_keyword(self):  # Check that suspicious phrases are detected
        email = {
            "subject": "Urgent account notice",
            "body": "Please verify your account.",
            "urls": [],
            "misleading_links": []
        }
        result = analyse_email(email)  # Analyse the test email
        self.assertTrue(result["suspicious"])  # Confirm the email is flagged
        self.assertGreater(result["keyword_count"], 0)  # Confirm at least one keyword was detected

    def test_misleading_link(self):  # Check that misleading hyperlinks trigger detection
        email = {
            "subject": "Account notification",
            "body": "Please review your account.",
            "urls": [],
            "misleading_links": [
                {
                    "displayed_url": "https://www.paypal.com",
                    "actual_url": "https://phishing.example/login",
                    "reason": "Displayed website address does not match the actual link destination"
                }
            ]
        }
        result = analyse_email(email)  # Analyse the test email
        self.assertTrue(result["suspicious"])  # Confirm the email is flagged
        self.assertEqual(result["misleading_link_count"], 1)  # Confirm one misleading link was detected


    def test_http_url(self):  # Check that an unencrypted HTTP link is flagged
        result = check_suspicious_urls(["http://example.com/login"])
        self.assertEqual(len(result), 1)  # Confirm one suspicious URL was detected

    def test_ip_address_url(self):  # Check that an IP address in a URL is flagged
        result = check_suspicious_urls(["https://192.0.2.10/login"])
        self.assertEqual(len(result), 1)  # Confirm one suspicious URL was detected

    def test_safe_https_url(self):  # Check that a normal HTTPS link is not flagged
        result = check_suspicious_urls(["https://www.example.com"])
        self.assertEqual(len(result), 0)  # Confirm no suspicious URL was detected


if __name__ == "__main__":  # Run tests when this file is executed directly
    unittest.main()
