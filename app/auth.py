"""Register, login, logout and session check."""

import hashlib
import os
import secrets
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from app.database import get_connection

# The token is saved in your home folder, not in the project.
# Another terminal can set MEDIA_REVIEW_SESSION_FILE to log in a second user.
SESSION_FILE = Path(
    os.environ.get("MEDIA_REVIEW_SESSION_FILE", Path.home() / ".media_review_session")
)


class AuthError(Exception):
    """An error message to show to the user."""

def valid_password(password):
    if len(password) < 8 or len(password) > 32:
        raise AuthError("Password should be in length 8 to 32")
    if password.strip() == "":
        raise AuthError("Password cant be empty")
    upper_flag = False
    for i in password:
        if i.isupper():
            upper_flag = True
            break
    if not upper_flag:
        raise AuthError("Password should have atleast 1 uppercase letter")
    special_flag = False
    for i in password:
        if not i.isalnum():
            special_flag = True
            break
    if not special_flag:
        raise AuthError("Password should have atleast 1 specialcase letter")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def register(username, password):
    """Create a new user and log them in."""
    if not username:
        raise AuthError("Enter a username")
    valid_password(password)

    conn = get_connection()
    try:
        with conn:
            conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, hash_password(password)),
            )
    except sqlite3.IntegrityError:
        raise AuthError("Username is already taken.")
    finally:
        conn.close()

    login(username, password)


def login(username, password):
    """Check the password, then create a session that lasts 12 hours."""
    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

        if user is None:
            raise AuthError("Invalid username or password.")
        if hash_password(password) != user["password_hash"]:
            raise AuthError("Invalid username or password.")

        token = secrets.token_hex(32)
        expires_at = datetime.now() + timedelta(hours=12)
        with conn:
            conn.execute(
                "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                (hash_token(token), user["id"], expires_at.isoformat()),
            )
    finally:
        conn.close()

    SESSION_FILE.write_text(token)


def get_current_user():
    """Return the logged-in user, or raise AuthError."""
    if not SESSION_FILE.exists():
        raise AuthError("Please log in.")

    conn = get_connection()
    try:
        user = conn.execute(
            """SELECT users.id, users.username
               FROM sessions JOIN users ON users.id = sessions.user_id
               WHERE sessions.token_hash = ? AND sessions.expires_at > ?""",
            (hash_token(SESSION_FILE.read_text()), datetime.now().isoformat()),
        ).fetchone()
    finally:
        conn.close()

    if user is None:
        raise AuthError("Please log in.")
    return user


def logout():
    """Delete the session and the token file."""
    get_current_user()  # raises an error if not logged in

    conn = get_connection()
    try:
        with conn:
            conn.execute(
                "DELETE FROM sessions WHERE token_hash = ?",
                (hash_token(SESSION_FILE.read_text()),),
            )
    finally:
        conn.close()

    SESSION_FILE.unlink()
