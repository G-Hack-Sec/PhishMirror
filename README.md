# PhishMirror

**Phishing Detection and Adaptive Cybersecurity Awareness Training Platform**

PhishMirror is a university group software development project designed to help users identify phishing emails and improve their cybersecurity awareness through interactive training.

## Project Features

- Phishing email analysis using pasted text or uploaded `.eml` files.
- Detection of suspicious senders, URLs and phishing language.
- Explainable phishing risk scores and security advice.
- Interactive phishing awareness training scenarios.
- Adaptive training based on user performance.
- User authentication and analysis history.

## Technology Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Version Control:** Git and GitHub

## Project Structure

```text
PhishMirror/
├── adaptive/          # Adaptive scoring and training logic
├── simulation/        # Phishing simulation scenarios
├── static/
│   ├── css/           # Stylesheets
│   └── js/            # Frontend JavaScript
├── templates/         # Flask HTML templates
├── detection/         # Email parsing and phishing detection
├── app.py             # Flask application
├── auth.py            # Authentication
├── models.py          # Database models
├── requirements.txt   # Python dependencies
└── README.md          # Project documentation
```

Some backend files currently exist only on the `backend-G` branch and will be integrated into `main` later.

## Team Responsibilities

| Team Member | Responsibility | GitHub Branch |
|---|---|---|
| G-Hack | Backend development and integration | `backend-G` |
| Jackie & Rawlings | Frontend HTML, CSS and JavaScript | `frontend-Jackie-Rolly` |
| Eunice | Phishing simulations | `simulations-Eunice` |
| Laximan | Adaptive scoring and training | `adaptive-developer-Laximan` |
| Claudia | Project coordination and documentation | `documentation-Claudia` |

## GitHub Collaboration Guidelines

1. Clone the shared PhishMirror repository.
2. Switch to your assigned development branch.
3. Pull the latest changes before starting work.
4. Save your files in the appropriate project folders.
5. Commit and push your changes to your assigned branch.
6. Use pull requests to integrate completed work into `main`.
7. Do not commit passwords, API keys, `.env` files or local databases.

### Common Git Commands

```bash
git fetch origin
git switch YOUR-BRANCH-NAME
git pull --ff-only origin YOUR-BRANCH-NAME
git status
git add PATH-TO-YOUR-FILES
git commit -m "Describe your changes"
git push origin YOUR-BRANCH-NAME
```

Replace `YOUR-BRANCH-NAME` with your assigned branch and `PATH-TO-YOUR-FILES` with the files or folders you changed.

## Integration

The Flask backend connects the phishing detection, simulation, adaptive training and frontend components. Completed features will be reviewed and merged into the `main` branch.

## Project Status

**In development**

University group software development project.
