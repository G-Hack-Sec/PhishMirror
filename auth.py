
from models import db, User  # Import the database and User model
from werkzeug.security import generate_password_hash  # Import password hashing
from werkzeug.security import check_password_hash  # Verify passwords against stored hashes

def register_user(username, email, password):  # Define the registration function

    if not username or not email or not password:  # Check for missing information
        return {"error": "All fields are required"}, 400

    existing_user = User.query.filter(  # Search for an existing account
        (User.username == username) | (User.email == email)
    ).first()

    if existing_user:  # Prevent duplicate usernames or emails
        return {"error": "Username or email already exists"}, 409

    hashed_password = generate_password_hash(password)  # Hash the password securely

    new_user = User(  # Create a new user record
        username=username,
        email=email,
        password_hash=hashed_password
    )

    db.session.add(new_user)  # Add the user to the database session
    db.session.commit()  # Save the user to SQLite

    return {"message": "Registration successful"}, 201  # Return a success response


def login_user(email, password):  # Define the login verification function

    if not isinstance(email, str) or not isinstance(password, str):  # Validate input types
        return {"error": "Email and password are required"}, 400

    if not email or not password:  # Reject empty credentials
        return {"error": "Email and password are required"}, 400

    user = User.query.filter_by(email=email).first()  # Find the account by email

    if user is None:  # Check whether the account exists
        return {"error": "Invalid email or password"}, 401

    if not check_password_hash(user.password_hash, password):  # Verify the password
        return {"error": "Invalid email or password"}, 401

    return {"message": "Login successful", "user_id": user.id}, 200  # Return successful verification
