"""
Task Manager - Flask Application Entry Point
=============================================

Local Development:
    export FLASK_APP=app.py
    export FLASK_ENV=development
    flask run
    -- OR --
    python app.py

Render (Free Tier) Deployment:
    1. Push code to GitHub repository
    2. Create new Web Service on render.com
    3. Build Command:  pip install -r requirements.txt
    4. Start Command:  gunicorn app:app
    5. Add to requirements.txt: gunicorn==21.2.0

Required Environment Variables:
    SECRET_KEY   - A long random string for session security
                   (Generate with: python -c "import secrets; print(secrets.token_hex(32))")
    DATABASE_URL - (Optional) For PostgreSQL on production
                   Leave unset to use default SQLite
"""

import os
from flask import Flask
from flask_login import LoginManager
from models import db, User
from routes.auth import auth_bp
from routes.tasks import tasks_bp

# ──────────────────────────────────────────────
# Application Factory
# ──────────────────────────────────────────────
def create_app():
    app = Flask(__name__)

    # ── Configuration ──────────────────────────
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-secret-key-change-in-production-xyz789"
    )
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///taskmanager.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ── Initialize Extensions ──────────────────
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ── Register Blueprints ────────────────────
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(tasks_bp, url_prefix="/")

    # ── Create Database Tables ─────────────────
    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
