
from email import policy  # Use Python's modern email parsing rules
from email.parser import Parser  # Import the email parser
import re  # Import Python's regular expression library
from bs4 import BeautifulSoup  # Extract readable text and links from HTML emails



from email import policy  # Use Python's modern email parsing rules
from email.parser import Parser  # Import the email parser
from bs4 import BeautifulSoup  # Import Beautiful Soup for HTML parsing
import re  # Import Python's regular expression library


def parse_email(raw_email):  # Define a function to process an email

    email_message = Parser(policy=policy.default).parsestr(raw_email)  # Parse the email text

    sender = email_message.get("From", "")  # Extract the sender

    subject = email_message.get("Subject", "")  # Extract the subject

    body = email_message.get_body(preferencelist=("plain", "html"))  # Find plain-text or HTML content

    if body:  # Check whether an email body exists
        body_text = body.get_content()  # Extract the email content

    elif not email_message.is_multipart():  # Handle simple emails without MIME parts
        body_text = email_message.get_content()  # Extract content directly

    else:
        body_text = ""  # Handle emails without readable content

    html_content = body_text if body and body.get_content_type() == "text/html" else ""  # Identify HTML content

    if html_content:  # Check whether the email contains HTML

        soup = BeautifulSoup(html_content, "html.parser")  # Parse HTML without executing it

        html_urls = [link.get("href") for link in soup.find_all("a", href=True)]  # Extract HTML link destinations

        for element in soup(["script", "style"]):  # Find script and style elements
            element.decompose()  # Remove them from the readable text

        body_text = soup.get_text(separator=" ", strip=True)  # Extract readable email text

    else:
        html_urls = []  # No HTML links to extract

    text_urls = re.findall(r"https?://[^\s<>\"']+", body_text)  # Extract URLs from readable text

    html_urls = [
        url for url in html_urls
        if isinstance(url, str) and url.lower().startswith(("http://", "https://"))
    ]  # Keep only HTTP and HTTPS links

    for part in email_message.walk():  # Examine every part of the email
        if part.get_content_type() == "text/html" and part.get_content_disposition() != "attachment":  # Find HTML body parts
            html_part = part.get_content()  # Extract the HTML content
            soup = BeautifulSoup(html_part, "html.parser")  # Parse the HTML safely

            for link in soup.find_all("a", href=True):  # Examine HTML hyperlinks
                url = link.get("href")  # Extract the destination URL

                if isinstance(url, str) and url.lower().startswith(("http://", "https://")):  # Keep web links
                    html_urls.append(url)  # Add the link for phishing analysis

    urls = list(dict.fromkeys(text_urls + html_urls))  # Combine URLs and remove duplicates

    return {  # Return the extracted email information
        "sender": str(sender),  # Return the sender address
        "subject": str(subject),  # Return the email subject
        "body": body_text,  # Return the readable email content
        "urls": urls  # Return all extracted URLs
    }
