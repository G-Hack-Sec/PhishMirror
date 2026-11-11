
from app import app  # Import the Flask application
from models import User  # Import the User database model

with app.app_context():  # Enable Flask database access

    user = User.query.filter_by(username="testuser2").first()  # Retrieve the newly registered user

    if user:  # Check whether the user exists
        print("User ID:", user.id)  # Display the user's ID
        print("Username:", user.username)  # Display the username
        print("Email:", user.email)  # Display the email address
        print("Password Hash:", user.password_hash)  # Display the stored hash
    else:
        print("User not found")  # Display a message if no user exists
