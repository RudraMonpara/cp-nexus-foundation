from flask import Flask

from app.config import get_config
from app.extensions import db, migrate, jwt, cors
from app.api import register_blueprints
from app.middlewares import register_error_handlers

# Import models so Flask-Migrate's autogenerate can see all tables.
from app import models  # noqa: F401


def create_app(config_object=None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object or get_config())

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    register_blueprints(app)
    register_error_handlers(app)

    return app
