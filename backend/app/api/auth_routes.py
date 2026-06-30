from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.schemas import RegisterSchema, LoginSchema
from app.services import AuthService, AuthError

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

register_schema = RegisterSchema()
login_schema = LoginSchema()


@auth_bp.route("/register", methods=["POST"])
def register():
    try:
        data = register_schema.load(request.get_json(force=True) or {})
    except ValidationError as err:
        return jsonify({"error": "Validation failed", "details": err.messages}), 422

    try:
        result = AuthService.register(**data)
    except AuthError as err:
        return jsonify({"error": str(err)}), err.status_code

    return jsonify(result), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    try:
        data = login_schema.load(request.get_json(force=True) or {})
    except ValidationError as err:
        return jsonify({"error": "Validation failed", "details": err.messages}), 422

    try:
        result = AuthService.login(**data)
    except AuthError as err:
        return jsonify({"error": str(err)}), err.status_code

    return jsonify(result), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    try:
        user = AuthService.get_current_user(user_id)
    except AuthError as err:
        return jsonify({"error": str(err)}), err.status_code

    return jsonify(user.to_dict()), 200
