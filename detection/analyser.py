
import ipaddress  # Check whether an address is a valid IP address
from urllib.parse import urlsplit  # Extract the hostname from a URL

def analyse_email(email_data):  # Analyse the parsed email
    subject = email_data["subject"].lower()  # Convert the subject to lowercase
    body = email_data["body"].lower()  # Convert the message body to lowercase
    content = subject + " " + body  # Combine both fields for analysis
    suspicious_keywords = [  # Define common phishing phrases
        "urgent",
        "verify your account",
        "account suspended",
        "click here",
        "password expired",
        "immediate action"
    ]

    detected_keywords = []  # Store any matching phrases
    for keyword in suspicious_keywords:  # Check each suspicious phrase
        if keyword in content:  # Check whether the phrase appears
            detected_keywords.append(keyword)  # Record the match
        urls = email_data.get("urls", [])  # Retrieve URLs extracted by the parser
        suspicious_urls = check_suspicious_urls(urls)  # Check URLs for IP-based hostnames

    
    return {  # Return the combined phishing analysis
        "suspicious": len(detected_keywords) > 0 or len(suspicious_urls) > 0,  # Flag any detected indicator
        "detected_keywords": detected_keywords,  # List matching phishing phrases
        "keyword_count": len(detected_keywords),  # Count suspicious phrases
        "suspicious_urls": suspicious_urls,  # List URLs containing IP addresses
        "suspicious_url_count": len(suspicious_urls)  # Count flagged URLs
    }


def check_suspicious_urls(urls):  # Analyse URLs extracted from an email
    suspicious_urls = []  # Store URLs that contain suspicious indicators
    for url in urls:  # Examine each URL
        try:  # Handle URLs that may contain invalid data
            hostname = urlsplit(url).hostname  # Extract the URL hostname
            if hostname is None:  # Skip URLs without a hostname
                continue
            ipaddress.ip_address(hostname)  # Check whether the hostname is an IP address
            suspicious_urls.append(url)  # Record URLs that use an IP address
        except ValueError:  # Ignore hostnames that are not valid IP addresses
            continue
    return suspicious_urls  # Return URLs containing IP addresses
