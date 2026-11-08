
from app import app  # Import our Flask application
from models import db, User  # Import the database and User model
from werkzeug.security import generate_password_hash  # Import password hashing

with app.app_context():  # Enable database operations within Flask

    test_user = User(  # Create a new User object
        username="testuser",
        email="test@example.com",
        password_hash=generate_password_hash("TestPassword123!")
    )

    db.session.add(test_user)  # Add the user to the database session
    db.session.commit()  # Save the new user permanently

    print("Test user created successfully!")  # Confirm the operation
