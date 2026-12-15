
import hashlib
import secrets

from .database import get_connection


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    )

    return salt + ":" + hashed.hex()


def verify_password(password, stored_password):
    try:
        salt, stored_hash = stored_password.split(":")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            200000
        )

        return new_hash.hex() == stored_hash

    except ValueError:
        return False


def create_user(username, password, role="Admin"):
    conn = get_connection()

    try:
        hashed_password = hash_password(password)

        conn.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, hashed_password, role)
        )

        conn.commit()
        return True

    except Exception:
        return False

    finally:
        conn.close()


def login_user(username, password):
    conn = get_connection()

    try:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if user and verify_password(password, user["password"]):
            return dict(user)

        return None

    finally:
        conn.close()
