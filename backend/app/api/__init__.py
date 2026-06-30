from flask import Flask

from app.api.auth_routes import auth_bp
from app.api.platform_routes import platforms_bp
from app.api.sync_routes import sync_bp
from app.api.health_routes import health_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(platforms_bp)
    app.register_blueprint(sync_bp)
