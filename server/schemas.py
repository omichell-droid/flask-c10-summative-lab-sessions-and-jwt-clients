from marshmallow import Schema, fields, validate

CATEGORIES = ["general", "work", "personal", "ideas", "todo"]


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str()


class NoteSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    content = fields.Str(required=True, validate=validate.Length(min=1))
    category = fields.Str(load_default="general", validate=validate.OneOf(CATEGORIES))
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    user_id = fields.Int(dump_only=True)


user_schema = UserSchema()
note_schema = NoteSchema()
notes_schema = NoteSchema(many=True)
