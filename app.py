from flask import Flask, request, jsonify, session # Import Flask and HTTP request/response tools/json/session
from models import db, User, AnalysisHistory  # Import the database and both models
from auth import register_user, login_user  # Import registration and login functions
import os  # Read configuration from environment variables
from models import db, User
from dotenv import load_dotenv  # Import the function that loads .env variables
from detection.parser import parse_email  # Import the email parser
from detection.analyser import analyse_email  # Import the phishing analyser

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 128 * 1024  # Limit incoming HTTP request bodies to 128 KB
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]  # Sign Flask session cookies
app.config["SESSION_COOKIE_HTTPONLY"] = True  # Prevent JavaScript reading session cookies
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"  # Limit cross-site cookie sending
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("TEST_DATABASE_URI", "sqlite:///phishmirror.db")  # Use a test database when explicitly configured

db.init_app(app)# Connect the database object to our Flask application.

with app.app_context():# Flask needs an application context when performing database operations outside a web request.
    db.create_all()# Create any database tables that do not exist yet.The User table is defined in models.py.

@app.route("/")# This route handles requests to the homepage.

def home():   
    return "PhishMirror Backend and SQLite are Running!" # Send a simple message back to the browser.

@app.route("/register", methods=["POST"])  # Accept registration requests
def register():  # Define the registration function
    data = request.get_json(silent=True)  # Read JSON data from the request

    if not isinstance(data, dict):  # Check that JSON is valid
        return jsonify({"error": "Invalid JSON data"}), 400

    username = data.get("username")  # Get the username
    email = data.get("email")  # Get the email address
    password = data.get("password")  # Get the password
    result, status = register_user(username, email, password)  # Process registration
    return jsonify(result), status  # Return the result and HTTP status

@app.route("/login", methods=["POST"])  # Accept login requests
def login():  # Define the login endpoint
    data = request.get_json(silent=True)  # Read JSON submitted by the user
    if not isinstance(data, dict):  # Check that the request contains a JSON object
        return jsonify({"error": "Invalid JSON data"}), 400
    
    email = data.get("email")  # Extract the user's email address
    password = data.get("password")  # Extract the user's password
    result, status = login_user(email, password)  # Verify credentials using auth.py
  
    if status == 200:  # Check whether login succeeded
        session.clear()  # Clear any previous session data
        session["user_id"] = result["user_id"]  # Store the authenticated user's ID
    return jsonify(result), status  # Return the authentication result

@app.route("/dashboard", methods=["GET"])  # Define a protected dashboard endpoint
def dashboard():  # Handle dashboard requests
    user_id = session.get("user_id")  # Retrieve the logged-in user's ID
    if user_id is None:  # Check whether the user has a session
        return jsonify({"error": "Login required"}), 401
    user = db.session.get(User, user_id)  # Retrieve the user from SQLite
    if user is None:  # Handle accounts that no longer exist
        session.clear()  # Remove the invalid session
        return jsonify({"error": "Login required"}), 401
    return jsonify({  # Return the authenticated user's details
        "message": "Welcome to PhishMirror!",
        "username": user.username,
        "email": user.email
    }), 200


@app.route("/logout", methods=["POST"])  # Define the logout endpoint
def logout():  # Handle logout requests
    session.clear()  # Remove the user's session information
    return jsonify({"message": "Logout successful"}), 200  # Confirm logout


@app.route("/api/analyse", methods=["POST"])  # Create the phishing analysis API endpoint 
def analyse():  # Handle incoming email analysis requests
    if session.get("user_id") is None:  # Check whether the user is logged in
        return jsonify({"error": "Login required"}), 401
    data = request.get_json(silent=True)  # Read the submitted JSON data
    if not isinstance(data, dict):  # Check that the request contains a JSON object
        return jsonify({"error": "Invalid JSON data"}), 400
    raw_email = data.get("email")  # Extract the submitted email text
    if not isinstance(raw_email, str) or not raw_email.strip():  # Validate the email input
            return jsonify({"error": "Email content is required"}), 400
    if len(raw_email.encode("utf-8")) > 100_000:  # Limit email content to 100 KB
        return jsonify({"error": "Email content exceeds the 100 KB limit"}), 413  # Reject oversized submissions
    
    parsed_email = parse_email(raw_email)  # Extract the email information
    result = analyse_email(parsed_email)  # Analyse the phishing indicators

    # ! Todo: Risk scoring will be integrated when Laximan's scoring module is ready
    # ! Todo: The scoring module will use the phishing indicators in the result dictionary

    
    history = AnalysisHistory(  # Create a new analysis history record
        user_id=session["user_id"],  # Associate the result with the logged-in user
        suspicious=result["suspicious"],  # Save whether suspicious indicators were found
        keyword_count=result["keyword_count"],  # Save the number of suspicious phrases
        suspicious_url_count=result["suspicious_url_count"],  # Save the number of flagged URLs
        misleading_link_count=result["misleading_link_count"]  # Save the number of misleading hyperlinks
    )

    db.session.add(history)  # Add the new record to the database session
    db.session.commit()  # Save the record permanently in SQLite
    return jsonify(result), 200  # Send the analysis result to the frontend



@app.route("/api/history", methods=["GET"])  # Create the analysis history API
def get_history():  # Handle history requests
    user_id = session.get("user_id")  # Get the logged-in user's ID
    if user_id is None:  # Check whether the user is logged in
        return jsonify({"error": "Login required"}), 401
    records = AnalysisHistory.query.filter_by(user_id=user_id).order_by(
        AnalysisHistory.analysed_at.desc(),
        AnalysisHistory.id.desc()
    ).limit(50).all()  # Retrieve the user's latest 50 analysis records
    history = []  # Create a list for the results
    for record in records:  # Process each database record   
        history.append({  # Add the analysis details
            "id": record.id,
            "suspicious": record.suspicious,
            "keyword_count": record.keyword_count,
            "suspicious_url_count": record.suspicious_url_count,
            "misleading_link_count": record.misleading_link_count,
            "analysed_at": record.analysed_at.isoformat()
        })

    return jsonify({"history": history}), 200  # Return the history as JSON

if __name__ == "__main__":# Only start the development server when this file is executed directly. 
    app.run(debug=True)# Debug mode is only for local development.


    
