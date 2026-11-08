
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



def check_suspicious_urls(urls):  # Analyse URLs for suspicious indicators
    suspicious_urls = []  # Store flagged URLs and explanations
    for url in urls:  # Examine each extracted URL
        try:  # Handle invalid URL formats
            parsed_url = urlsplit(url)  # Separate the URL into components
            hostname = parsed_url.hostname  # Extract the destination hostname
            if hostname is None:  # Skip URLs without a hostname
                continue
            reasons = []  # Store reasons why this URL is suspicious
            if parsed_url.scheme.lower() == "http":  # Check whether the URL uses unencrypted HTTP
                reasons.append("URL uses HTTP instead of HTTPS, so the connection is not encrypted")  # Explain the security risk
            if "@" in parsed_url.netloc:  # Check for misleading user information
                reasons.append("URL contains an @ symbol that may hide the real destination")
            try:  # Check whether the hostname is an IP address
                ipaddress.ip_address(hostname)  # Validate the IP address
                reasons.append("URL uses an IP address instead of a domain name")
            except ValueError:  # Hostname is not a valid IP address
                pass
            if reasons:  # Record URLs with suspicious indicators
                suspicious_urls.append({  # Store the URL and its explanations
                    "url": url,
                    "reasons": reasons
                })

        except ValueError:  # Skip URLs that cannot be parsed
            continue

    return suspicious_urls  # Return flagged URLs with explanations
