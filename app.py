from flask import Flask, request, jsonify, session, render_template, redirect # Import Flask and HTTP request/response tools/json/session
from models import db, User, AnalysisHistory, TrainingProgress  # Import the database and both models
from auth import register_user, login_user  # Import registration and login functions
import os  # Read configuration from environment variables
from models import db, User
from dotenv import load_dotenv  # Import the function that loads .env variables
from detection.parser import parse_email  # Import the email parser
from detection.analyser import analyse_email  # Import the phishing analyser
from models import User
from training.training import load_scenarios, start_session, get_next_question, submit_answer, get_results  # Import adaptive training functions
from datetime import timedelta
from flask_wtf.csrf import CSRFProtect, generate_csrf #Import CSRF protection and token generation


load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 128 * 1024  # Limit incoming HTTP request bodies to 128 KB
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]  # Sign Flask session cookies
app.config["SESSION_COOKIE_HTTPONLY"] = True  # Prevent JavaScript reading session cookies
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"  # Limit cross-site cookie sending
app.config["SESSION_COOKIE_SECURE"] = False  # Local HTTP development only
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)  # Session lifetime
app.config["SESSION_REFRESH_EACH_REQUEST"] = True  # Refresh permanent sessions
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("TEST_DATABASE_URI", "sqlite:///phishmirror.db")  # Use test DB when specified, otherwise main DB

csrf = CSRFProtect()  # Create the CSRF protection extension
csrf.init_app(app)  # Enable CSRF protection for Flask requests

@app.context_processor
def inject_csrf_token():
    return{"csrf_token": generate_csrf}

db.init_app(app)# Connect the database object to our Flask application.

with app.app_context():# Flask needs an application context when performing database operations outside a web request.
    db.create_all()# Create any database tables that do not exist yet.The User table is defined in models.py.

@app.route("/")  # Handle homepage requests
def home():
    logged_in = session.get("user_id") is not None  # Check whether user is logged in
    return render_template("index.html", logged_in=logged_in)  # Pass login status to HTML

@app.route("/login-page", methods=["GET"])  # Define the Login page route
def login_page():  # Handle requests to display the Login page
    return render_template("login.html")  # Load the Login HTML template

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
        session.clear()  # Clear previous session data
        session.permanent = True  # Enable Flask's configured session lifetime
        session["user_id"] = result["user_id"]  # Store authenticated user's ID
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



@app.route("/api/analyse", methods=["POST"])  # Phishing analysis API
def analyse():
    if session.get("user_id") is None:  # Require authentication
        return jsonify({"error": "Login required"}), 401
    if "file" in request.files:  # Check for uploaded .eml file
        uploaded_file = request.files["file"]  # Retrieve uploaded file
        if not uploaded_file.filename or not uploaded_file.filename.lower().endswith(".eml"):
            return jsonify({"error": "Only .eml files are supported"}), 400
        raw_bytes = uploaded_file.read(100_001)  # Read up to 100 KB plus one byte
        if len(raw_bytes) > 100_000:  # Enforce upload size limit
            return jsonify({"error": "Email file exceeds the 100 KB limit"}), 413
        if not raw_bytes:  # Reject empty files
            return jsonify({"error": "Email file is empty"}), 400
        raw_email = raw_bytes.decode("utf-8", errors="replace")  # Decode email content
    else:  # Handle existing pasted-email JSON requests
        data = request.get_json(silent=True)  # Read JSON body
        if not isinstance(data, dict):  # Validate JSON structure
            return jsonify({"error": "Invalid JSON data"}), 400
        raw_email = data.get("email")  # Extract email text
        if not isinstance(raw_email, str) or not raw_email.strip():
            return jsonify({"error": "Email content is required"}), 400
        if len(raw_email.encode("utf-8")) > 100_000:
            return jsonify({"error": "Email content exceeds the 100 KB limit"}), 413
    parsed_email = parse_email(raw_email)  # Parse sender, subject, body and URLs
    result = analyse_email(parsed_email)  # Run phishing detection

    history = AnalysisHistory(  # Save analysis history
        user_id=session["user_id"],
        suspicious=result["suspicious"],
        keyword_count=result["keyword_count"],
        suspicious_url_count=result["suspicious_url_count"],
        misleading_link_count=result["misleading_link_count"]
    )

    db.session.add(history)  # Add record
    db.session.commit()  # Save to SQLite

    return jsonify(result), 200  # Return detection results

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


@app.route("/register-page", methods=["GET"])  # Create a URL for the registration page
def register_page():  # Define the function that handles this page
    return render_template("register.html")  # Load the registration HTML template



@app.route("/dashboard-page", methods=["GET"])  # Dashboard HTML route
def dashboard_page():
    user_id = session.get("user_id")  # Get logged-in user's ID
    if user_id is None:  # Check authentication
        return redirect("/login-page")  # Redirect unauthenticated users
    user = db.session.get(User, user_id)  # Retrieve user from SQLite
    if user is None:  # Check whether account exists
        session.clear()  # Clear invalid session
        return redirect("/login-page")  # Return to login
    return render_template("dashboard.html", username=user.username)  # Pass username to template


@app.route("/analyser-page", methods=["GET"])  # Email Analyser page
def analyser_page():
    if session.get("user_id") is None:  # Check whether user is logged in
        return redirect("/login-page")  # Redirect unauthenticated users
    user = db.session.get(User, session["user_id"])  # Retrieve logged-in user
    if user is None:  # Check whether account exists
        session.clear()  # Clear invalid session
        return redirect("/login-page")  # Redirect to login
    return render_template("analyser.html", username=user.username)  # Pass actual username


@app.route("/history-page", methods=["GET"])  # Analysis History page
def history_page():
    if session.get("user_id") is None:  # Check whether user is logged in
        return redirect("/login-page")  # Redirect unauthenticated users
    user = db.session.get(User, session["user_id"])  # Retrieve logged-in user
    if user is None:  # Check whether account exists
        session.clear()  # Clear invalid session
        return redirect("/login-page")  # Redirect to login
    return render_template("history.html", username=user.username)  # Pass actual username


@app.route("/simulation-page", methods=["GET"])  # Phishing Simulation page
def simulation_page():
    if session.get("user_id") is None:  # Check whether user is logged in
        return redirect("/login-page")  # Redirect unauthenticated users
    user = db.session.get(User, session["user_id"])  # Retrieve logged-in user
    if user is None:  # Check whether account exists
        session.clear()  # Clear invalid session
        return redirect("/login-page")  # Redirect to login
    return render_template("simulation.html", username=user.username)  # Pass actual username

@app.route("/training-page", methods=["GET"])  # Training Progress page
def training_page():
    if session.get("user_id") is None:  # Check whether user is logged in
        return redirect("/login-page")  # Redirect if not logged in

    user = db.session.get(User, session["user_id"])  # Get logged-in user from SQLite

    if user is None:  # Check whether user still exists
        session.clear()  # Clear invalid session
        return redirect("/login-page")  # Return to login

    return render_template("training.html", username=user.username)  # Display actual username

@app.route("/api/training/start", methods=["POST"])  # Start a training session
def start_training():
    questions = load_scenarios()  # Load the 30 phishing scenarios
    training_session = start_session()  # Initialise the training progress
    session["training_progress"] = training_session  # Store training progress in the Flask session
    question = get_next_question(questions, training_session)  # Select the first Easy question
    session["current_question_id"] = question["id"]  # Remember the question presented

    return jsonify({
        "message": "Training started",
        "difficulty": training_session["difficulty"],
        "question": {
            "id": question["id"],
            "difficulty": question["difficulty"],
            "context": question["context"],
            "email": question["email"],
            "question": question["question"],
            "options": question["options"]
        }
    })

@app.route("/api/training/answer", methods=["POST"])  # Submit a training answer
def submit_training_answer():
    if session.get("user_id") is None:  # Require login
        return jsonify({"error": "Login required"}), 401

    progress = session.get("training_progress")  # Retrieve saved progress
    if progress is None:  # Check that training has started
        return jsonify({"error": "Start training first"}), 400

    if progress["finished"]:  # Prevent answers after completion
        return jsonify({"error": "Training already finished"}), 400

    data = request.get_json(silent=True)  # Read submitted JSON safely
    if not isinstance(data, dict):  # Validate request structure
        return jsonify({"error": "Invalid JSON data"}), 400

    answer = data.get("answer")  # Get selected answer
    question_id = data.get("question_id")  # Get question identifier

    if not isinstance(answer, str) or not isinstance(question_id, str):  # Validate inputs
        return jsonify({"error": "Invalid answer or question ID"}), 400

    questions = load_scenarios()  # Load question bank
    question = next((q for q in questions if q["id"] == question_id), None)  # Find question

    if question is None:  # Reject unknown questions
        return jsonify({"error": "Question not found"}), 404

    if question_id != session.get("current_question_id"):  # Verify the presented question
        return jsonify({"error": "This question was not assigned"}), 400

    try:
        result = submit_answer(progress, question, answer)  # Check answer and update progress
    except ValueError as error:
        return jsonify({"error": str(error)}), 400  # Return validation error

    session["training_progress"] = progress  # Save updated training progress
    session.pop("current_question_id", None)  # Clear the answered question

    if progress["finished"]:  # Check whether the assessment is complete
        results = get_results(progress)  # Calculate final assessment

        record = TrainingProgress(  # Create a completed assessment record
            user_id=session["user_id"],  # Associate result with logged-in user
            scenario_id="adaptive-training",  # Identify the training assessment
            score=results["score"],  # Store weighted points earned
            max_score=results["maximum_score"],  # Store maximum weighted points
            correct_answers=results["correct_answers"],  # Store correct answer count
            percentage=(results["correct_answers"] / 10) * 100,  # Store answer accuracy
            level_achieved=results["level_achieved"],  # Store highest difficulty
            assessment=results["assessment"]  # Store final assessment
        )

        db.session.add(record)  # Stage the record for saving
        db.session.commit()  # Save the assessment to SQLite

        result["results"] = results  # Return final assessment to frontend
        result["next_question"] = None  # No further questions

    else:
        next_question = get_next_question(questions, progress)  # Select next question
        session["current_question_id"] = next_question["id"]  # Track assigned question

        result["next_question"] = {  # Return question without revealing its answer
            "id": next_question["id"],
            "difficulty": next_question["difficulty"],
            "context": next_question["context"],
            "email": next_question["email"],
            "question": next_question["question"],
            "options": next_question["options"]
        }
    return jsonify(result), 200  # Return feedback and next question

@app.route("/api/training/progress", methods=["GET"])  # Retrieve saved training results
def get_training_progress():
    if session.get("user_id") is None:  # Require authentication
        return jsonify({"error": "Login required"}), 401

    records = TrainingProgress.query.filter_by(
        user_id=session["user_id"]  # Retrieve only this user's results
    ).order_by(
        TrainingProgress.completed_at.desc(),
        TrainingProgress.id.desc()
    ).all()
    history = [  # Convert saved records into JSON
        {
            "id": record.id,
            "score": record.score,
            "max_score": record.max_score,
            "correct_answers": record.correct_answers,
            "percentage": record.percentage,
            "level_achieved": record.level_achieved,
            "assessment": record.assessment,
            "completed_at": record.completed_at.isoformat() if record.completed_at else None
        }
        for record in records
    ]
    return jsonify({
        "total_completed": len(history),  # Number of completed assessments
        "latest": history[0] if history else None,  # Most recent result
        "history": history  # All completed assessments
    }), 200

@app.route("/privacy")
def privacy_page():
    return render_template("privacy.html")

if __name__ == "__main__":# Only start the development server when this file is executed directly.
    app.run(debug=True)# Debug mode is only for local development.
