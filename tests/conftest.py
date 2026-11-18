
import os  # Access environment variables
import pytest  # Import pytest fixtures

os.environ["TEST_DATABASE_URI"] = "sqlite://"  # Select in-memory SQLite before importing Flask

from app import app  # Import Flask application
from models import db  # Import database instance


@pytest.fixture
def client():  # Create an isolated test client
    app.config["TESTING"] = True  # Enable Flask testing mode

    with app.app_context():  # Access database configuration
        database_url = str(db.engine.url)  # Read active database URL

        if database_url != "sqlite://":  # Prevent resetting the main database
            raise RuntimeError("Safety check: refusing to reset a non-test database")

        db.session.remove()  # Clear previous database sessions
        db.drop_all()  # Reset temporary database tables
        db.create_all()  # Create fresh test tables

    test_client = app.test_client()  # Create client without keeping request contexts open

    yield test_client  # Provide client to pytest

    with app.app_context():  # Reopen context for cleanup
        db.session.remove()  # Remove database sessions
