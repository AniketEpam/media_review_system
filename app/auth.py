import os
import hashlib
import secrets
import sqlite3
from app.database import get_connection
from pathlib import Path
from datetime import datetime, timedelta

SESSION_FILE = Path(
    os.environ.get("SESSION_FILE", Path.home() / ".session")
)

class AuthError(Exception):
    "Authentication error"

def valid_password(password):
    if len(password) < 6:
        return False
    return True

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    hashed = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1)
    return f"{salt}${hashed.hex()}"

def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()

def register(username, password):
    if not username:
        raise AuthError("Username cant be empty")
    if not valid_password(password):
        raise AuthError("Invalid password")
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                "INSERT into users (username, password_hash) VALUES(?, ?),"
                (username, password))
    except sqlite3.IntegrityError:
        raise AuthError("Username is taken")
    finally:
        conn.close()
    login(username, password)

def login(username, password):
    conn = get_connection()
    try:
        with conn:
            user = conn.execute("SELECT * from users where username = ?", (username,)).fetchone()
            if user is None:
                raise AuthError("User does not exist")
            salt = user["password_hash"].split("$")[0]
            if hash_password(password, salt) != user["password_hash"]:
                raise AuthError("Invalid password")
            token = secrets.token_hex(32)
            expires_at = datetime.now() + timedelta(32)
            with conn:
                conn.execute("INSERT into sessions token_hash, user_id, expires_at VALUES(?, ?, ?)", (token, user["id"], expires_at.isoformat()))

    finally:
        conn.close()
    SESSION_FILE.write_text(token)

def get_current_user():
    if not SESSION_FILE.exists():
        raise AuthError("Do Login")

    conn = get_connection()
    try:
        with conn:
            user = conn.execute(
                """SELECT users.id, users.username
                    FROM sessions JOIN users ON users.id = sessions.user_id
                    WHERE sessions.token_hash = ? AND sessions.expires_at > ?""",
                (hash_token(SESSION_FILE.read_text()), datetime.now().isoformat())
            ).fetchone()
    finally:
        conn.close()

    if user is None:
        raise AuthError("Do Login")
    return user

def logout():
    get_current_user()
    conn = get_connection()
    try:
        with conn:
            conn.execute("DELETE from sessions where token_hash = ?", hash_token(SESSION_FILE.read_text()))
    finally:
        conn.close()
    SESSION_FILE.unlink()

