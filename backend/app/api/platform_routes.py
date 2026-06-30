from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.schemas import PlatformHandleSchema
from app.services import PlatformHandleService, PlatformHandleError

platforms_bp = Blueprint("platforms", __name__, url_prefix="/api/platforms")

platform_handle_schema = PlatformHandleSchema()


@platforms_bp.route("", methods=["GET"])
@jwt_required()
def list_platforms():
    user_id = get_jwt_identity()
    handles = PlatformHandleService.list_handles(user_id)
    return jsonify(handles), 200


@platforms_bp.route("", methods=["POST"])
@jwt_required()
def link_platform():
    user_id = get_jwt_identity()
    try:
        data = platform_handle_schema.load(request.get_json(force=True) or {})
    except ValidationError as err:
        return jsonify({"error": "Validation failed", "details": err.messages}), 422

    try:
        result = PlatformHandleService.link_handle(
            user_id=user_id, platform=data["platform"], handle=data["handle"]
        )
    except PlatformHandleError as err:
        return jsonify({"error": str(err)}), err.status_code

    return jsonify(result), 201


@platforms_bp.route("/<string:platform>", methods=["DELETE"])
@jwt_required()
def unlink_platform(platform: str):
    user_id = get_jwt_identity()
    try:
        PlatformHandleService.unlink_handle(user_id, platform)
    except PlatformHandleError as err:
        return jsonify({"error": str(err)}), err.status_code

    return jsonify({"message": f"{platform} handle removed."}), 200
