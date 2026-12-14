from flask import request
from flask_restful import Resource
from marshmallow import ValidationError

from config import db
from models import Note
from resources.utils import current_user, login_required
from schemas import note_schema, notes_schema

MAX_PER_PAGE = 50


def get_owned_note(note_id):
    """Return (note, None) if the current user owns it, else (None, error response)."""
    note = db.session.get(Note, note_id)
    if not note:
        return None, ({"error": "Note not found."}, 404)
    if note.user_id != current_user().id:
        return None, ({"error": "Forbidden. This note belongs to another user."}, 403)
    return note, None


class NoteIndex(Resource):
    method_decorators = [login_required]

    def get(self):
        page = request.args.get("page", 1, type=int)
        per_page = min(request.args.get("per_page", 10, type=int), MAX_PER_PAGE)

        pagination = (
            Note.query.filter_by(user_id=current_user().id)
            .order_by(Note.created_at.desc(), Note.id.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )
        return {
            "notes": notes_schema.dump(pagination.items),
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        }, 200

    def post(self):
        try:
            data = note_schema.load(request.get_json(silent=True) or {})
        except ValidationError as e:
            return {"errors": e.messages}, 422

        note = Note(**data, user_id=current_user().id)
        db.session.add(note)
        db.session.commit()
        return note_schema.dump(note), 201


class NoteDetail(Resource):
    method_decorators = [login_required]

    def get(self, id):
        note, error = get_owned_note(id)
        return error if error else (note_schema.dump(note), 200)

    def patch(self, id):
        note, error = get_owned_note(id)
        if error:
            return error
        try:
            data = note_schema.load(request.get_json(silent=True) or {}, partial=True)
        except ValidationError as e:
            return {"errors": e.messages}, 422

        # partial loads still apply load_default, so only keep keys the client sent
        sent = (request.get_json(silent=True) or {}).keys()
        for key, value in data.items():
            if key in sent:
                setattr(note, key, value)
        db.session.commit()
        return note_schema.dump(note), 200

    def delete(self, id):
        note, error = get_owned_note(id)
        if error:
            return error
        db.session.delete(note)
        db.session.commit()
        return {}, 204
