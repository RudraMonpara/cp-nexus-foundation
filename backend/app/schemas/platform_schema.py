from marshmallow import Schema, fields, validate

from app.constants import Platform


class PlatformHandleSchema(Schema):
    platform = fields.String(
        required=True, validate=validate.OneOf(Platform.ALL)
    )
    handle = fields.String(required=True, validate=validate.Length(min=1, max=100))
