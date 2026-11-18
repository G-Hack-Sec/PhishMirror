# PhishMirror

**Phishing Detection and Adaptive Cybersecurity Awareness Training Platform**

PhishMirror is a university group software development project designed to help users recognise suspicious emails and improve their cybersecurity awareness through interactive, adaptive training.

The application combines rule-based phishing detection with practical training scenarios. Users can analyse emails, review suspicious indicators, receive security advice and practise identifying phishing attempts.

## Project Features

### 1. Phishing Email Detection
- Analyse pasted email text or uploaded `.eml` files.
- Extract email content, sender information and URLs.
- Identify suspicious keywords, URLs, IP-based links and misleading hyperlinks.
- Provide explainable detection results and security advice.
- Save analysis results to a user-specific history.

### 2. Adaptive Cybersecurity Training
- Interactive phishing awareness scenarios.
- A question-based training session.
- Adaptive difficulty based on user performance.
- Scoring, feedback and explanations.
- Training progress recorded in SQLite.
- Personalised learning based on performance.

### 3. User Management
- User registration and login.
- Secure password hashing.
- Flask session-based authentication.
- CSRF protection.
- Protected application routes and user-specific records.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite, Flask-SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |
| Email parsing | Python, BeautifulSoup |
| Authentication | Flask sessions, Werkzeug |
| Security | CSRF protection, password hashing |
| Testing | pytest |
| Version control | Git and GitHub |

## Project Structure

```text
PhishMirror/
├── detection/
│   ├── __init__.py
│   ├── analyser.py
│   └── parser.py
├── training/
│   ├── __init__.py
│   ├── scenarios.json
│   └── training.py
├── static/
│   ├── css/
│   ├── images/
│   └── js/
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── analyser.html
│   ├── history.html
│   ├── simulation.html
│   └── training.html
├── tests/
│   └── test_*.py
├── app.py
├── auth.py
├── models.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The application uses a modular structure to separate authentication, email analysis, training logic, frontend presentation and automated testing.

## How PhishMirror Works

### Email Analysis

1. The user logs in and submits email text or uploads an `.eml` file.
2. The parser extracts the email content and relevant indicators.
3. The analyser checks for suspicious language and URL characteristics.
4. The application returns detection results and security advice.
5. The analysis is recorded in the user's history.

PhishMirror uses **rule-based detection**, not a trained machine-learning model. Its results are intended to support phishing awareness rather than guarantee that an email is safe or malicious.

### Adaptive Training

1. The user starts a phishing awareness session.
2. The application presents phishing-related questions and scenarios.
3. Answers are evaluated and scored.
4. Difficulty adjusts according to performance.
5. Feedback explains the correct answers.
6. Training results are stored in the database.

The training system includes 30 scenarios in its scenario dataset and supports 10-question training sessions.

## SQLite Database

PhishMirror uses SQLite with Flask-SQLAlchemy to store user accounts, email analysis history and training progress.

### Database Tables

| Table | Purpose |
|---|---|
| `user` | Stores registered users and password hashes |
| `analysis_history` | Records email analysis results |
| `training_progress` | Stores training scores and completion information |

### Database Relationships

```text
                 USER
                   |
          +--------+--------+
          |                 |
          v                 v
   ANALYSIS_HISTORY   TRAINING_PROGRESS
```

One user can have multiple analysis records and multiple training records.

Database models are defined in `models.py`. Local database files are excluded from GitHub.

## Running PhishMirror Locally

### Requirements

- Python 3.11 or later
- Git
- VS Code or another code editor

### 1. Clone the Repository

```powershell
git clone https://github.com/G-Hack-Sec/PhishMirror.git
cd PhishMirror
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure the Secret Key

PhishMirror uses a Flask `SECRET_KEY` to sign session cookies.

Generate a unique key and create a local `.env` file:

```powershell
$secret = python -c "import secrets; print(secrets.token_hex(32))"
Set-Content -Path .env -Value "SECRET_KEY=$secret"
```

The application loads the key automatically using `python-dotenv`.

**Never upload your `.env` file or share your secret key.**

The repository includes `.env.example` as a configuration template.

### 5. Start the Application

```powershell
python app.py
```

Open the local address displayed in the terminal, normally:

`http://127.0.0.1:5000`

PhishMirror currently runs as a local development application and is not configured for public production deployment.

## Testing and Verification

PhishMirror uses pytest to test its backend functionality, authentication, phishing detection and adaptive training.

### Test Coverage

| Test Area | Test Cases |
|---|---:|
| CSRF protection | 3 |
| Registration | 7 |
| Login | 8 |
| Logout | 6 |
| Session management | 5 |
| Email parser | 10 |
| Phishing analyser | 13 |
| Email upload | 8 |
| Analysis history | 8 |
| Simulation API | 6 |
| Adaptive scoring | 13 |
| Training integration | 10 |
| **Total** | **97** |

### Latest Verified Test Result

**97 tests passed — 18 November 2026**

All 97 automated tests passed in the completed local integration.

To run the tests:

```powershell
python -m pip install pytest
python -m pytest tests/ -q
```

These results demonstrate that the functionality covered by the tests behaves as expected. They do not establish real-world phishing detection accuracy or prove that the application is free from security vulnerabilities.

## Team Responsibilities

| Team Member | Responsibility | Development Branch |
|---|---|---|
| G-Hack | Backend development, testing and integration | `backend-G` |
| Jackie & Rawlings | Frontend HTML, CSS and JavaScript | `frontend-Jackie-Rolly` |
| Eunice | Phishing simulation scenarios | `simulations-Eunice` |
| Laximan | Adaptive scoring and training | `adaptive-developer-Laximan` |
| Claudia | Scrum Master, project coordination and documentation | `documentation-Claudia` |

The team used GitHub branches to organise development work. The completed application was integrated through the `final-integration` branch and merged into `main` using pull request #4.

Earlier development branches and commits have been retained as evidence of the group's work.

## GitHub Collaboration Guidelines

1. Pull the latest `main` branch before starting new development.
2. Create a new feature branch from `main`.
3. Make and test changes locally.
4. Commit changes with descriptive messages.
5. Push the feature branch to GitHub.
6. Create a pull request for review and integration.
7. Do not commit credentials, `.env` files, databases or virtual environments.

### Common Git Commands

```bash
git switch main
git pull origin main
git switch -c feature-name
git status
git add .
git commit -m "Describe your changes"
git push -u origin feature-name
```

Existing development branches are retained for project history and collaboration evidence.

## Security and Limitations

PhishMirror incorporates password hashing, session authentication, CSRF protection and user-specific records.

However, the application has limitations:

- Rule-based phishing detection may produce false positives and false negatives.
- The analyser cannot guarantee that a message is legitimate or malicious.
- Training adapts through predefined scoring and difficulty rules rather than machine learning.
- The application is intended for educational use and local testing.
- Further security assessment and real-world evaluation would be needed before production deployment.

## Project Status

**Core application integrated and automated tests passing.**

- Backend integrated
- Frontend integrated
- Email detection implemented
- Adaptive training implemented
- SQLite integration completed
- 97 automated tests passed
- Pull request #4 merged into `main`

The remaining university assessment work includes evaluating results, documenting the development process and presenting evidence of teamwork, Agile/Scrum practices and testing.

---

**Project:** PhishMirror  
**Type:** UWL University Group Software Development Project  
**Repository:** https://github.com/G-Hack-Sec/PhishMirror  
**Last updated:** 18 November 2026