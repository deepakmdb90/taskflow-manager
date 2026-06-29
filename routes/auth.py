"""
Authentication Blueprint
=========================
Handles user registration, login, and logout.
"""

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    session,
)
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User

auth_bp = Blueprint("auth", __name__)


# ──────────────────────────────────────────────
# Register
# ──────────────────────────────────────────────
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Handle new user registration."""
    if current_user.is_authenticated:
        return redirect(url_for("tasks.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # ── Validation ──────────────────────────
        errors = []

        if not username or len(username) < 3:
            errors.append("Username must be at least 3 characters long.")
        if len(username) > 80:
            errors.append("Username must be 80 characters or fewer.")
        if not email or "@" not in email:
            errors.append("Please enter a valid email address.")
        if not password or len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")

        # Check uniqueness
        if not errors:
            if User.query.filter_by(username=username).first():
                errors.append("Username is already taken. Please choose another.")
            if User.query.filter_by(email=email).first():
                errors.append("An account with this email already exists.")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template(
                "register.html",
                username=username,
                email=email,
            )

        # ── Create User ─────────────────────────
        new_user = User(username=username, email=email)
        new_user.set_password(password)  # Hashes password — never stored plain text
        db.session.add(new_user)
        db.session.commit()

        flash(
            f"Account created successfully! Welcome, {username}. Please log in.",
            "success",
        )
        return redirect(url_for("auth.login"))

    return render_template("register.html", username="", email="")


# ──────────────────────────────────────────────
# Login
# ──────────────────────────────────────────────
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Handle user authentication."""
    if current_user.is_authenticated:
        return redirect(url_for("tasks.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        remember_me = request.form.get("remember_me") == "on"

        if not username or not password:
            flash("Please fill in all fields.", "error")
            return render_template("login.html", username=username)

        user = User.query.filter_by(username=username).first()

        if user is None or not user.check_password(password):
            flash("Invalid username or password. Please try again.", "error")
            return render_template("login.html", username=username)

        login_user(user, remember=remember_me)
        flash(f"Welcome back, {user.username}! 🎉", "success")

        # Redirect to the page the user originally tried to access
        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)
        return redirect(url_for("tasks.dashboard"))

    return render_template("login.html", username="")


# ──────────────────────────────────────────────
# Logout
# ──────────────────────────────────────────────
@auth_bp.route("/logout")
@login_required
def logout():
    """Log out the current user and clear the session."""
    username = current_user.username
    logout_user()
    flash(f"You have been logged out. See you soon, {username}! 👋", "info")
    return redirect(url_for("auth.login"))
