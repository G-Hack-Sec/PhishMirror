
# PhishMirror API Documentation
## Backend Overview
PhishMirror uses Python Flask for its backend, SQLite for data storage and JSON for communication between the frontend and backend.
The backend provides user authentication, phishing email analysis and analysis history.

## Local Development Server
Base URL: http://127.0.0.1:5000

## 1. Phishing Email Analysis

**Endpoint:** POST /api/analyse

**Authentication:** Required (Flask login session)

### Request
Content-Type: application/json
```json
{
  "email": "From: security@example.com\nSubject: Urgent\n\nPlease verify your account."
}
```
### Successful Response (HTTP 200)
```json
{
  "suspicious": true,
  "detected_keywords": [
    "urgent",
    "verify your account"
  ],
  "keyword_count": 2,
  "suspicious_urls": [],
  "suspicious_url_count": 0,
  "misleading_links": [],
  "misleading_link_count": 0
}
```

### Error Responses

- 400: Invalid JSON or missing email content
- 401: Login required
- 413: Email content exceeds the allowed size

### Notes for Frontend Developers

- Send the complete email text using the `email` JSON field.
- The user must be logged in before submitting an email.
- Include the existing Flask session cookie with requests.
- Display the `suspicious` result and individual detection indicators.
- `suspicious` is a Boolean, not a numerical risk score.
- Numerical risk scoring will be integrated separately with Laximan's module.
- The maximum email text size is 100,000 UTF-8 bytes.
```

