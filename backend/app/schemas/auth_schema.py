from marshmallow import Schema, fields, validate


class RegisterSchema(Schema):
    email = fields.Email(required=True)
    username = fields.String(
        required=True,
        validate=validate.Regexp(
            r"^[a-zA-Z0-9_]{3,30}$",
            error="Username must be 3-30 characters: letters, numbers, underscores only.",
        ),
    )
    password = fields.String(required=True, validate=validate.Length(min=8))
    full_name = fields.String(required=False, allow_none=True)


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True)


class UserResponseSchema(Schema):
    id = fields.String()
    email = fields.Email()
    username = fields.String()
    full_name = fields.String(allow_none=True)
    avatar_url = fields.String(allow_none=True)
    created_at = fields.String(allow_none=True)
