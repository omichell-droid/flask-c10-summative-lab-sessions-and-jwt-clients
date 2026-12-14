from functools import wraps

from flask import session

from config import db
from models import User


def current_user():
    user_id = session.get("user_id")
    return db.session.get(User, user_id) if user_id else None


def login_required(func):
    """Reject the request with 401 unless a valid user is in the session."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user():
            return {"error": "Unauthorized. Please log in."}, 401
        return func(*args, **kwargs)
    return wrapper
