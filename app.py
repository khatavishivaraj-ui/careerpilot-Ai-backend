import config                      # must be first: loads the .env file
from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from extensions import ensure_indexes
from utils import ApiError
from routes import auth, career, practice, jobs, dashboard, admin


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_MB * 1024 * 1024
    # Only your own frontend may call this API
    CORS(app, origins=config.FRONTEND_URL, allow_headers=["Content-Type", "Authorization"])

    for module in (auth, career, practice, jobs, dashboard, admin):
        app.register_blueprint(module.bp)

    @app.errorhandler(ApiError)
    def api_error(e):
        return jsonify(error=e.message), e.status

    @app.errorhandler(413)
    def too_large(e):
        return jsonify(error=f"File too large (max {config.MAX_UPLOAD_MB} MB)"), 413

    @app.errorhandler(Exception)
    def unexpected(e):
        if isinstance(e, HTTPException):
            return jsonify(error=e.description), e.code
        print("SERVER ERROR:", repr(e))                      # details go to the log, not to the user
        return jsonify(error="Server error. Please try again."), 500

    @app.after_request
    def security_headers(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Cache-Control"] = "no-store"
        return resp

    ensure_indexes()
    return app


app = create_app()

import os
from flask import send_from_directory

FRONTEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend")

@app.route("/")
def home():
    return send_from_directory(FRONTEND, "index.html")

@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(FRONTEND, filename)


if __name__ == "__main__":
    app.run(debug=True)
