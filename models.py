from flask_sqlalchemy import SQLAlchemy # Import SQLAlchemy from the Flask-SQLAlchemy package.SQLAlchemy helps us communicate with our database.
from datetime import datetime, timezone  # Import date and time utilities

db = SQLAlchemy()# Create a SQLAlchemy object called 'db'. This will be connected to our Flask application in app.py.

class User(db.Model):# create a class. db.model tells sqlalchemy this represents a table in database
    id = db.Column(
        db.Integer,
        primary_key=True # primary_key=True makes each user's ID unique.
    )
    username = db.Column(  # Create a 'username' column.
        db.String(80),     # String(80) allows a maximum of 80 characters.
        unique=True,       # unique=True prevents duplicate usernames.
        nullable=False     # nullable=False means a username is required.
    )
    email = db.Column(     # Create an 'email' column.
        db.String(120),    # String(120) allows up to 120 characters.
        unique=True,       # unique=True prevents duplicate email addresses.
        nullable=False     # nullable=False means an email address is required.
    )
    password_hash = db.Column(    # Create a column for the user's password hash.
        db.String(255),           # String(255) provides space for the hashed value.
        nullable=False
    )

class AnalysisHistory(db.Model):  # Create a table for email analysis history
    id = db.Column(db.Integer, primary_key=True)  # Unique analysis record ID
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)  # Link the record to a user
    suspicious = db.Column(db.Boolean, nullable=False)  # Store whether indicators were detected
    keyword_count = db.Column(db.Integer, default=0)  # Store the number of suspicious keywords
    suspicious_url_count = db.Column(db.Integer, default=0)  # Store the number of flagged URLs
    misleading_link_count = db.Column(db.Integer, nullable=False, default=0)  # Store the number of misleading hyperlinks
    analysed_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))  # Record the analysis time


class TrainingProgress(db.Model):  # Store user phishing training results
    id = db.Column(db.Integer, primary_key=True)  # Unique record ID
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)  # Link to user
    scenario_id = db.Column(db.String(100), nullable=False)  # Training scenario identifier
    score = db.Column(db.Integer, nullable=False)  # Score achieved
    max_score = db.Column(db.Integer, nullable=False)  # Maximum possible score
    completed_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))  # Completion time
    correct_answers = db.Column(db.Integer, nullable=True)  # Number of correct answers
    percentage = db.Column(db.Float, nullable=True)  # Percentage of correct answers
    level_achieved = db.Column(db.String(20), nullable=True)  # Highest difficulty reached
    assessment = db.Column(db.String(50), nullable=True)  # Final performance assessment
