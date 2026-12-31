"""Flask application factory."""
import logging
import os
from urllib.parse import urlparse, unquote

import cloudinary
from flask import Flask, Response, jsonify, request
from werkzeug.exceptions import HTTPException
from flask_cors import CORS

from app.config import config, _build_cors_origins, origin_allowed
from app.extensions import init_mongo, jwt


def _init_cloudinary(app):
    """Initialize Cloudinary from CLOUDINARY_URL or individual keys.

    Passing cloudinary_url= as a kwarg only stores the string — it does NOT
    parse api_key/api_secret. Parse the URL (or use discrete keys) instead.
    """
    cloudinary_url = (app.config.get("CLOUDINARY_URL") or os.getenv("CLOUDINARY_URL") or "").strip()
    if cloudinary_url:
        os.environ["CLOUDINARY_URL"] = cloudinary_url
        parsed = urlparse(cloudinary_url)
        cloud_name = parsed.hostname
        api_key = unquote(parsed.username) if parsed.username else None
        api_secret = unquote(parsed.password) if parsed.password else None
        if cloud_name and api_key and api_secret:
            cloudinary.config(
                cloud_name=cloud_name,
                api_key=api_key,
                api_secret=api_secret,
                secure=True,
            )
        else:
            logging.warning("CLOUDINARY_URL is set but could not be parsed into credentials")
    elif app.config.get("CLOUDINARY_CLOUD_NAME"):
        cloudinary.config(
            cloud_name=app.config["CLOUDINARY_CLOUD_NAME"],
            api_key=app.config["CLOUDINARY_API_KEY"],
            api_secret=app.config["CLOUDINARY_API_SECRET"],
            secure=True,
        )


def create_app(config_name=None):
    app = Flask(__name__)
    env = config_name or os.getenv("FLASK_ENV", "development")
    app.config.from_object(config.get(env, config["default"]))

    logging.basicConfig(level=logging.INFO)
    logging.info("MongoDB database: %s", app.config["MONGODB_DB"])

    cors_origins = _build_cors_origins(app.config.get("FRONTEND_URL"))
    app.config["CORS_ORIGINS"] = cors_origins
    logging.info("CORS origins: %s", cors_origins)

    cors_allow_headers = "Content-Type, Authorization, Accept, Origin, X-Requested-With"
    cors_allow_methods = "GET, POST, PUT, PATCH, DELETE, OPTIONS"

    CORS(
        app,
        resources={r"/api/*": {"origins": cors_origins}},
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization", "Accept", "Origin", "X-Requested-With"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        expose_headers=["Content-Type", "Authorization"],
        max_age=86400,
    )

    @app.before_request
    def handle_cors_preflight():
        if request.method != "OPTIONS":
            return None
        origin = request.headers.get("Origin")
        if not origin or not origin_allowed(origin, cors_origins):
            return None
        response = app.make_response("")
        response.status_code = 204
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = cors_allow_methods
        requested_headers = request.headers.get("Access-Control-Request-Headers")
        response.headers["Access-Control-Allow-Headers"] = requested_headers or cors_allow_headers
        response.headers["Access-Control-Max-Age"] = "86400"
        response.headers.add("Vary", "Origin")
        return response

    @app.after_request
    def ensure_cors_headers(response):
        """Always attach CORS on API responses (incl. errors)."""
        origin = request.headers.get("Origin")
        if origin and origin_allowed(origin, cors_origins):
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
            response.headers["Access-Control-Allow-Methods"] = cors_allow_methods
            response.headers["Access-Control-Allow-Headers"] = cors_allow_headers
            response.headers.add("Vary", "Origin")
        return response

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        if err.code == 404:
            return jsonify({
                "error": "Not found",
                "message": "API không có đường dẫn này. Dùng GET /api/health hoặc /api/...",
            }), 404
        return jsonify({"error": err.description or err.name, "code": err.code}), err.code

    @app.errorhandler(Exception)
    def handle_unhandled_exception(err):
        logging.exception("Unhandled error: %s", err)
        return jsonify({"error": "Internal server error"}), 500

    jwt.init_app(app)
    init_mongo(app)
    _init_cloudinary(app)

    from app.controllers import register_blueprints
    register_blueprints(app)

    @app.route("/")
    def index():
        return jsonify({
            "service": "Bright Future English API",
            "status": "running",
            "health": "/api/health",
            "frontend": app.config.get("FRONTEND_URL"),
        }), 200

    @app.route("/on-tap-105")
    def review_on_tap_105():
        page = os.path.join(os.path.dirname(__file__), "review_on_tap_105.html")
        with open(page, encoding="utf-8") as handle:
            return Response(handle.read(), mimetype="text/html; charset=utf-8")

    @app.route("/on-tap-11")
    def review_on_tap_11():
        page = os.path.join(os.path.dirname(__file__), "review_on_tap_11.html")
        with open(page, encoding="utf-8") as handle:
            return Response(handle.read(), mimetype="text/html; charset=utf-8")

    @app.route("/rut-kinh-nghiem-10")
    def review_rut_kinh_nghiem_10():
        page = os.path.join(os.path.dirname(__file__), "review_rut_kinh_nghiem_10.html")
        with open(page, encoding="utf-8") as handle:
            return Response(handle.read(), mimetype="text/html; charset=utf-8")

    @app.route("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "service": "Bright Future English API",
            "db": app.config["MONGODB_DB"],
            "cloudinary_folder": app.config["CLOUDINARY_FOLDER_PREFIX"],
        }), 200

    @app.route("/favicon.ico")
    def favicon():
        return "", 204

    return app


# Gunicorn on Render often uses: gunicorn app:app
app = create_app()
