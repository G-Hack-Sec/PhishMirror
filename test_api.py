import os  # Access environment variables
import unittest  # Import Python's testing framework
os.environ["TEST_DATABASE_URI"] = "sqlite://"  # Use a temporary in-memory database

from app import app  # Import Flask after configuring the test database
from models import db, AnalysisHistory  # Import database tools

class TestPhishingAPI(unittest.TestCase):  # Group the API tests

    def setUp(self):  # Prepare a fresh database for each test
        self.app_context = app.app_context()  # Create the Flask application context
        self.app_context.push()  # Activate the Flask application context
        database_url = str(db.engine.url)  # Read the active database connection
        print(f"Active test database: {database_url}")  # Display the database currently connected
        if database_url != "sqlite://":  # Verify the database is temporary
            raise RuntimeError("Safety check failed: refusing to reset a non-test database")
        db.drop_all()  # Reset tables only in the temporary test database
        db.create_all()  # Create fresh tables for each test

        self.client = app.test_client()  # Create the Flask test client

    def tearDown(self):  # Clean up after each test
        db.session.remove()  # Close the database session
        self.app_context.pop()  # Release the application context


    def test_analyse_requires_login(self):  # Reject analysis requests from unauthenticated users
        response = self.client.post("/api/analyse", json={"email": "Test email"})
        self.assertEqual(response.status_code, 401)

    def test_analyse_invalid_json(self):  # Reject malformed JSON from an authenticated user
        with self.client.session_transaction() as session:
            session["user_id"] = 1
        response = self.client.post(
            "/api/analyse",
            data="{invalid json",
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)

    def test_analyse_empty_email(self):  # Reject empty email content
        with self.client.session_transaction() as session:
            session["user_id"] = 1
        response = self.client.post("/api/analyse", json={"email": ""})
        self.assertEqual(response.status_code, 400)


    def test_analysis_saved_to_database(self):  # Verify phishing analysis is saved correctly
        with self.client.session_transaction() as session:
            session["user_id"] = 1  # Simulate an authenticated test user

        email = """From: security@example.com
Subject: Account notification
MIME-Version: 1.0
Content-Type: text/html; charset=utf-8

<html>
<body>
<a href="https://phishing.example/login">https://www.paypal.com</a>
</body>
</html>"""

        response = self.client.post("/api/analyse", json={"email": email})  # Submit a phishing email
        self.assertEqual(response.status_code, 200)  # Confirm the API request succeeded

        result = response.get_json()  # Read the analysis response
        self.assertTrue(result["suspicious"])  # Confirm phishing indicators were detected
        self.assertEqual(result["misleading_link_count"], 1)  # Confirm the misleading link was detected

        history = db.session.query(AnalysisHistory).first()  # Retrieve the saved analysis
        self.assertIsNotNone(history)  # Confirm a database record exists
        self.assertEqual(history.misleading_link_count, 1)  # Confirm the correct count was saved


    def test_history_includes_misleading_links(self):  # Verify history returns misleading-link counts
        with self.client.session_transaction() as session:
            session["user_id"] = 1  # Simulate an authenticated user

        history = AnalysisHistory(  # Create a sample analysis record
            user_id=1,
            suspicious=True,
            keyword_count=0,
            suspicious_url_count=0,
            misleading_link_count=1
        )
        db.session.add(history)  # Add the record to the test database
        db.session.commit()  # Save the test record

        response = self.client.get("/api/history")  # Request the user's analysis history
        self.assertEqual(response.status_code, 200)  # Confirm the request succeeded

        records = response.get_json()["history"]  # Extract the returned records
        self.assertEqual(len(records), 1)  # Confirm one record was returned
        self.assertEqual(records[0]["misleading_link_count"], 1)  # Verify the new field

if __name__ == "__main__":  # Run tests when executed directly
    unittest.main()
