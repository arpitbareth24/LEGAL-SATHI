import hashlib
import secrets
from fastapi import Header, HTTPException
import database


def hash_password(password, salt=None):
    """PBKDF2-HMAC-SHA256 with a random per-user salt. No extra dependency
    needed since hashlib is part of the Python standard library."""
    if salt is None:
        salt = secrets.token_hex(16)
    pwd_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return pwd_hash, salt


def verify_password(password, salt, expected_hash):
    computed_hash, _ = hash_password(password, salt)
    return secrets.compare_digest(computed_hash, expected_hash)


def create_token_for_user(user_id):
    token = secrets.token_hex(32)
    database.create_session(token, user_id)
    return token


def get_current_user_id(authorization: str = Header(None)):
    """FastAPI dependency: reads 'Authorization: Bearer <token>', validates
    it against the sessions table, and returns the user_id — or raises 401."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header. Please log in.")

    token = authorization.split(" ", 1)[1].strip()
    user_id = database.get_user_id_by_token(token)

    if not user_id:
        raise HTTPException(status_code=401, detail="Session expired or invalid. Please log in again.")

    return user_id
