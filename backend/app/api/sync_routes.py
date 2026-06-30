from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services import SyncService, SyncError

sync_bp = Blueprint("sync", __name__, url_prefix="/api/sync")


@sync_bp.route("/<string:platform>", methods=["GET"])
@jwt_required()
def get_stats(platform: str):
    user_id = get_jwt_identity()
    force = request.args.get("force", "false").lower() == "true"

    try:
        stats = SyncService.get_stats(user_id, platform, force=force)
    except SyncError as err:
        return jsonify({"error": str(err)}), err.status_code

    return jsonify(stats), 200


@sync_bp.route("/<string:platform>", methods=["POST"])
@jwt_required()
def trigger_sync(platform: str):
    """Explicit manual sync, used by the 'Sync' button in the UI."""
    user_id = get_jwt_identity()

    try:
        stats = SyncService.force_sync(user_id, platform)
    except SyncError as err:
        return jsonify({"error": str(err)}), err.status_code

    return jsonify(stats), 200
