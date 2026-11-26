"""Application factory: configuration, database setup, blueprints, and JSON error handling."""
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from .auth import current_user_id
from .config import load_config
from .db import close_db, init_db
from .validation import ApiError, error_response


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(load_config())
    if test_config:
        app.config.update(test_config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Set the SECRET_KEY environment variable before starting the app.")

    init_db(app)
    app.teardown_appcontext(close_db)

    from .routes_api import api_bp
    from .routes_pages import pages_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    app.register_error_handler(ApiError, error_response)

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": err.description, "field": None}), err.code
        return err

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        app.logger.exception("Unhandled error")
        message = "Something went wrong. Please try again."
        if request.path.startswith("/api/"):
            return jsonify({"error": message, "field": None}), 500
        return message, 500

    @app.before_request
    def require_json_for_api_writes():
        """Cross-site HTML forms cannot send application/json, so this blocks CSRF on the API."""
        if request.path.startswith("/api/") and request.method in ("POST", "PUT", "DELETE"):
            if not request.is_json:
                return jsonify({"error": "Changes must be sent as JSON.", "field": None}), 415

    @app.context_processor
    def inject_session_state():
        return {"signed_in": current_user_id() is not None}

    return app
