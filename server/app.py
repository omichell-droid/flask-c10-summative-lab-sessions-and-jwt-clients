#!/usr/bin/env python3
from config import api, app
from resources.auth import CheckSession, Login, Logout, Signup
from resources.notes import NoteDetail, NoteIndex

import models  # noqa: F401  (registers models so Flask-Migrate can see them)

api.add_resource(Signup, "/signup")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(CheckSession, "/check_session")
api.add_resource(NoteIndex, "/notes")
api.add_resource(NoteDetail, "/notes/<int:id>")

if __name__ == "__main__":
    app.run(port=5555, debug=True)
