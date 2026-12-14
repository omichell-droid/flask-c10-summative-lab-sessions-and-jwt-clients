from flask import request, session
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError

from config import db
from models import User
from resources.utils import current_user
from schemas import user_schema


class Signup(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}
        username = data.get("username")
        password = data.get("password")
        confirmation = data.get("password_confirmation")

        if confirmation is not None and password != confirmation:
            return {"errors": ["Password confirmation does not match."]}, 422

        try:
            user = User(username=username)
            user.password_hash = password
            db.session.add(user)
            db.session.commit()
        except ValueError as e:
            db.session.rollback()
            return {"errors": [str(e)]}, 422
        except IntegrityError:
            db.session.rollback()
            return {"errors": ["Username is already taken."]}, 422

        session["user_id"] = user.id
        return user_schema.dump(user), 201


class Login(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}
        user = User.query.filter_by(username=data.get("username")).first()

        if user and user.authenticate(data.get("password") or ""):
            session["user_id"] = user.id
            return user_schema.dump(user), 200
        return {"error": "Invalid username or password."}, 401


class Logout(Resource):
    def delete(self):
        if not session.get("user_id"):
            return {"error": "Not logged in."}, 401
        session.pop("user_id", None)
        return {}, 204


class CheckSession(Resource):
    def get(self):
        user = current_user()
        if user:
            return user_schema.dump(user), 200
        return {"error": "Unauthorized."}, 401
