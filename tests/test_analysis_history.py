
from datetime import datetime, timedelta, timezone  # Create test timestamps
from app import app  # Import Flask application
from models import db, User, AnalysisHistory  # Import database models


def create_user(username):  # Create a test account
    with app.app_context():  # Activate database context
        user = User(
            username=username,
            email=f"{username}@example.com",
            password_hash="test-hash"
        )
        db.session.add(user)  # Add user
        db.session.commit()  # Save account
        return user.id  # Return user ID


def authenticate(client, user_id):  # Simulate an authenticated session
    with client.session_transaction() as session:  # Access test session
        session["user_id"] = user_id  # Set authenticated user ID


def create_record(user_id, suspicious=False, keywords=0, urls=0,
                  misleading=0, analysed_at=None):  # Create history record
    with app.app_context():  # Activate database context
        record = AnalysisHistory(
            user_id=user_id,
            suspicious=suspicious,
            keyword_count=keywords,
            suspicious_url_count=urls,
            misleading_link_count=misleading,
            analysed_at=analysed_at or datetime.now(timezone.utc)
        )
        db.session.add(record)  # Add record
        db.session.commit()  # Save record
        return record.id  # Return record ID


def test_history_requires_login(client):  # HIS-001: Authentication required
    response = client.get("/api/history")  # Request history without login

    assert response.status_code == 401  # Access denied
    assert response.get_json()["error"] == "Login required"


def test_empty_history(client):  # HIS-002: No previous analyses
    user_id = create_user("emptyuser")  # Create account
    authenticate(client, user_id)  # Authenticate user

    response = client.get("/api/history")  # Retrieve history

    assert response.status_code == 200  # Request successful
    assert response.get_json()["history"] == []  # Empty history


def test_history_returns_saved_record(client):  # HIS-003: Retrieve saved analysis
    user_id = create_user("historyuser")  # Create account
    record_id = create_record(user_id, True, 2, 1, 1)  # Save analysis
    authenticate(client, user_id)  # Authenticate user

    response = client.get("/api/history")  # Retrieve history
    history = response.get_json()["history"]  # Extract records

    assert response.status_code == 200  # Request successful
    assert len(history) == 1  # One saved record
    assert history[0]["id"] == record_id  # Correct record
    assert history[0]["suspicious"] is True  # Suspicious flag
    assert history[0]["keyword_count"] == 2  # Keyword count
    assert history[0]["suspicious_url_count"] == 1  # URL count
    assert history[0]["misleading_link_count"] == 1  # Misleading link count
    assert history[0]["analysed_at"]  # Timestamp included


def test_history_user_isolation(client):  # HIS-004: Prevent cross-user access
    user_a = create_user("usera")  # Create first user
    user_b = create_user("userb")  # Create second user
    record_a = create_record(user_a, True, 1)  # First user's record
    record_b = create_record(user_b, False)  # Second user's record

    authenticate(client, user_a)  # Authenticate first user
    response = client.get("/api/history")  # Retrieve first user's history
    ids = [item["id"] for item in response.get_json()["history"]]

    assert record_a in ids  # Own record visible
    assert record_b not in ids  # Other user's record hidden


def test_history_newest_first(client):  # HIS-005: Chronological ordering
    user_id = create_user("ordereduser")  # Create account
    now = datetime.now(timezone.utc)  # Current UTC time

    older_id = create_record(user_id, analysed_at=now - timedelta(days=2))
    newer_id = create_record(user_id, analysed_at=now)

    authenticate(client, user_id)  # Authenticate user
    response = client.get("/api/history")  # Retrieve history
    ids = [item["id"] for item in response.get_json()["history"]]

    assert ids == [newer_id, older_id]  # Newest record first


def test_history_limited_to_50(client):  # HIS-006: Record limit
    user_id = create_user("limituser")  # Create account

    for i in range(55):  # Create 55 records
        create_record(user_id, suspicious=(i % 2 == 0))

    authenticate(client, user_id)  # Authenticate user
    response = client.get("/api/history")  # Retrieve history
    history = response.get_json()["history"]

    assert response.status_code == 200  # Request successful
    assert len(history) == 50  # Maximum 50 records


def test_history_timestamp_format(client):  # HIS-007: ISO timestamp
    user_id = create_user("timeuser")  # Create account
    create_record(user_id)  # Create record
    authenticate(client, user_id)  # Authenticate user

    response = client.get("/api/history")  # Retrieve history
    timestamp = response.get_json()["history"][0]["analysed_at"]

    assert datetime.fromisoformat(timestamp)  # Valid ISO timestamp


def test_history_session_switch(client):  # HIS-008: Different user sessions
    user_a = create_user("switcha")  # Create first user
    user_b = create_user("switchb")  # Create second user
    record_a = create_record(user_a, True)  # First user's analysis
    record_b = create_record(user_b, False)  # Second user's analysis

    authenticate(client, user_a)  # Switch to first user
    response_a = client.get("/api/history")  # Retrieve first history

    authenticate(client, user_b)  # Switch to second user
    response_b = client.get("/api/history")  # Retrieve second history

    assert [r["id"] for r in response_a.get_json()["history"]] == [record_a]
    assert [r["id"] for r in response_b.get_json()["history"]] == [record_b]
