
from email import policy  # Use Python's modern email parsing rules
from email.parser import Parser  # Import the email parser
import re  # Import Python's regular expression library


def parse_email(raw_email):  # Define a function to process an email

    email_message = Parser(policy=policy.default).parsestr(raw_email)  # Parse the email text

    sender = email_message.get("From", "")  # Extract the sender

    subject = email_message.get("Subject", "")  # Extract the subject

    body = email_message.get_body(preferencelist=("plain",))  # Find the plain-text body

    body_text = body.get_content() if body else ""  # Extract body text if available

    urls = re.findall(r"https?://[^\s<>\"']+", body_text)  # Extract HTTP and HTTPS URLs from the email body

    
    return{  # Return the extracted email information
        "sender": str(sender),
        "subject": str(subject),
        "body": body_text,
        "urls": urls  # Include extracted URLs
}

