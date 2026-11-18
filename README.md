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


## SQLite Database Schema

PhishMirror uses SQLite and Flask-SQLAlchemy to manage user accounts, store phishing analysis results and track users' progress during cybersecurity awareness training.

The database currently contains three tables:

- **User:** Stores registered users and their login details.
- **AnalysisHistory:** Stores phishing email analysis results.
- **TrainingProgress:** Records users' training scores and completed scenarios.

All three tables have been created and verified. The TrainingProgress table is ready for integration with the adaptive scoring component.

### 1. Database Structure

The diagram below shows how the three tables are connected.

```text
                         PHISHMIRROR
                        SQLite Database
                               |
                       +-----------------+
                       |      USER       |
                       +-----------------+
                       | id (PK)         |
                       | username        |
                       | email           |
                       | password_hash   |
                       +-----------------+
                               |
                         One-to-Many
                               |
                 +-------------+-------------+
                 |                           |
                 v                           v
       +----------------------+    +----------------------+
       |   ANALYSIS_HISTORY   |    |   TRAINING_PROGRESS  |
       +----------------------+    +----------------------+
       | id (PK)              |    | id (PK)              |
       | user_id (FK)         |    | user_id (FK)         |
       | suspicious           |    | scenario_id          |
       | keyword_count        |    | score                |
       | suspicious_url_count |    | max_score            |
       | misleading_link_count|    | completed_at         |
       | analysed_at          |    +----------------------+
       +----------------------+
```

**Key:**

- **PK (Primary Key):** A unique ID for each record.
- **FK (Foreign Key):** Connects a record to another table.
- **One-to-Many (1:N):** One user can have several analysis or training records.

### 2. Database Tables

#### 2.1 User Table (`user`)

This table stores user account details and supports the registration and login system.

| Column | Data Type | Description |
|---|---|---|
| `id` | Integer | Unique user ID (Primary Key) |
| `username` | String(80) | Unique username, required |
| `email` | String(120) | Unique email address, required |
| `password_hash` | String(255) | Hashed password, required |

Passwords are stored as hashes rather than plain text to help protect user credentials.

#### 2.2 Analysis History Table (`analysis_history`)

This table keeps a record of phishing emails analysed by users. Each record is linked to the user who carried out the analysis.

| Column | Data Type | Description |
|---|---|---|
| `id` | Integer | Unique analysis ID |
| `user_id` | Integer | Links the analysis to a user |
| `suspicious` | Boolean | Indicates whether suspicious indicators were detected |
| `keyword_count` | Integer | Number of suspicious keywords found |
| `suspicious_url_count` | Integer | Number of suspicious URLs found |
| `misleading_link_count` | Integer | Number of misleading links found |
| `analysed_at` | DateTime | Date and time of analysis |

This allows users to view their previous phishing analysis results through the history feature.

#### 2.3 Training Progress Table (`training_progress`)

This table records users' performance when completing phishing awareness training scenarios.

| Column | Data Type | Description |
|---|---|---|
| `id` | Integer | Unique training record ID |
| `user_id` | Integer | Links the result to a user |
| `scenario_id` | String(100) | Identifies the training scenario |
| `score` | Integer | Score achieved |
| `max_score` | Integer | Maximum possible score |
| `completed_at` | DateTime | Date and time the training was completed |

The table has been created, but it hasn't yet been connected to the adaptive scoring system being developed by Laximan.

### 3. Database Relationships

The tables are linked using foreign keys.

**User and AnalysisHistory (1:N)**

One user can analyse several phishing emails. Each analysis is stored as a separate record and linked to that user's account through `user_id`.

**User and TrainingProgress (1:N)**

One user can complete several training scenarios. Each completed scenario will have its own record containing the user's score and completion time.

These relationships allow PhishMirror to keep each user's analysis history and training progress separate.

### 4. Database Implementation

The database was developed using the following technologies:

| Technology | Purpose |
|---|---|
| SQLite | Stores the application data |
| Flask-SQLAlchemy | Defines and manages database models |
| Python | Handles backend functionality |
| Flask | Connects the database to the web application |

The database models are written in `models.py`, which is available on the `backend-G` branch.

The SQLite database is stored locally at:

`instance/phishmirror.db`

When adding the TrainingProgress model, I used `db.create_all()` to create the new table without changing the existing User and AnalysisHistory tables.

I also created a database backup before making the changes.

The database files are kept locally and are not uploaded to GitHub.

### 5. Database Testing and Verification

After creating the TrainingProgress model, I checked that it could be imported successfully and confirmed that all three tables existed in SQLite.

I then ran the existing backend tests to make sure the changes hadn't affected the application.

**Checks completed:**

- Verified the User table.
- Verified the AnalysisHistory table.
- Created and verified the TrainingProgress table.
- Checked that all three database models imported correctly.
- Backed up the existing database before making changes.
- Confirmed that Flask could connect to SQLite.
- Ran the existing automated backend tests.
- Committed and pushed the updated `models.py` to GitHub.

**Test results:**

| Test Category | Result |
|---|---|
| Email parser | Passed |
| Phishing analyser | Passed |
| Backend API | Passed |
| **Total** | **15 tests passed** |

All 15 existing tests passed after adding the new database model. This confirms that the changes haven't affected the functionality covered by those tests.

The TrainingProgress feature still needs its own functional tests once the adaptive scoring component is connected.

### 6. Current Progress and Next Steps

**Task 1.3.2 – Design SQLite Database Schema: Completed**

The three database tables have been designed, created and verified.

The User and AnalysisHistory tables are already used by the backend for authentication and phishing analysis history.

The TrainingProgress table is also in place, but it still needs to be connected to Laximan's adaptive scoring component.

The remaining work includes:

- Connecting the adaptive scoring system to TrainingProgress.
- Saving users' training results in the database.
- Allowing users to view their training progress.
- Testing the training functionality once it has been integrated.
- Adding any extra fields needed for tracking users' weaknesses and personalised training.

The database structure is now ready for the next stage of development. Any additional changes will be made as the remaining components are integrated.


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

## Running PhishMirror Locally

### Requirements
- Python 3.11 or later
- Git
- VS Code or another code editor

### Setup

1. Clone the repository and open the PhishMirror folder.
2. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

3. Activate the virtual environment on Windows:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Create a `.env` file in the project root and generate a unique secret key:

   ```powershell
   $secret = python -c "import secrets; print(secrets.token_hex(32))"
   Set-Content -Path .env -Value "SECRET_KEY=$secret"
   ```

6. Start the Flask application:

   ```powershell
   python app.py
   ```

7. Open the local address displayed in the terminal, normally `http://127.0.0.1:5000`.

### Running Tests

Install pytest if necessary:

```powershell
python -m pip install pytest
```

Run the test suite:

```powershell
python -m pytest tests/ -q
```

### Security

Each developer must generate their own `SECRET_KEY`. Never commit `.env` files, local databases or virtual environments to GitHub.

## Project Status

**In development**

University group software development project.
