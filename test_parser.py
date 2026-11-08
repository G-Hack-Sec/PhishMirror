
from detection.parser import parse_email  # Import our email parser
from detection.analyser import analyse_email  # Import the phishing analyser
from detection.analyser import check_suspicious_urls  # Import the URL checker

sample_email = """From: security@fake-bank.com
To: customer@example.com
Subject: Urgent Account Verification

Dear Customer,

Your bank account has been suspended.
Click the link below to verify your account immediately.
https://verify-account.example.com/login
http://192.0.2.10/login
Regards,
Security Team
"""  # Create a sample phishing email

result = parse_email(sample_email)  # Parse the sample email

print("Sender:", result["sender"])  # Display the sender
print("Subject:", result["subject"])  # Display the subject
print("Body:", result["body"])  # Display the email body
print("URLs:", result["urls"])  # Display extracted links

analysis = analyse_email(result)  # Send the parsed email to the analyser

print("Suspicious:", analysis["suspicious"])  # Display whether suspicious language was found
print("Detected Keywords:", analysis["detected_keywords"])  # Display matched phrases
print("Keyword Count:", analysis["keyword_count"])  # Display the number of matches

test_urls = [
    "https://www.example.com/login",  # Normal domain URL
    "http://192.0.2.10/login",  # IP-based URL
    "https://trusted-bank.example@phishing.example/login"  # URL containing misleading user information
]

suspicious_links = check_suspicious_urls(test_urls)  # Analyse the sample URLs

print("Suspicious URLs:", suspicious_links)  # Display URLs using IP addresses
print("Flagged URLs:", analysis["suspicious_urls"])  # Display suspicious URLs found in the email
print("Flagged URL Count:", analysis["suspicious_url_count"])  # Display the number of flagged URLs