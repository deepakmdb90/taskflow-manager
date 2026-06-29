"""
Tasks Blueprint
===============
Handles task CRUD (HTML routes + REST API endpoints).
All routes require authentication via @login_required.
"""

from datetime import datetime, timezone
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    jsonify,
    abort,
)
from flask_login import login_required, current_user
from models import db, Task

tasks_bp = Blueprint("tasks", __name__)


# ══════════════════════════════════════════════
# ── HTML / Template Routes ───────────────────
# ══════════════════════════════════════════════

@tasks_bp.route("/")
@login_required
def index():
    """Redirect root to dashboard."""
    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/dashboard")
@login_required
def dashboard():
    """Main dashboard: display all tasks with filtering."""
    status_filter = request.args.get("status", "All")
    priority_filter = request.args.get("priority", "All")

    query = Task.query.filter_by(user_id=current_user.id)

    if status_filter != "All" and status_filter in Task.STATUS_CHOICES:
        query = query.filter_by(status=status_filter)

    if priority_filter != "All" and priority_filter in Task.PRIORITY_CHOICES:
        query = query.filter_by(priority=priority_filter)

    tasks = query.order_by(Task.created_at.desc()).all()

    # Stats (always for ALL tasks, not filtered)
    all_tasks = Task.query.filter_by(user_id=current_user.id).all()
    stats = {
        "total": len(all_tasks),
        "pending": sum(1 for t in all_tasks if t.status == Task.STATUS_PENDING),
        "in_progress": sum(1 for t in all_tasks if t.status == Task.STATUS_IN_PROGRESS),
        "completed": sum(1 for t in all_tasks if t.status == Task.STATUS_COMPLETED),
    }

    return render_template(
        "dashboard.html",
        tasks=tasks,
        stats=stats,
        status_filter=status_filter,
        priority_filter=priority_filter,
        status_choices=Task.STATUS_CHOICES,
        priority_choices=Task.PRIORITY_CHOICES,
        today=datetime.now(timezone.utc).date(),
    )


@tasks_bp.route("/tasks/create", methods=["GET", "POST"])
@login_required
def create_task():
    """Create a new task via HTML form."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", Task.PRIORITY_MEDIUM)
        due_date_str = request.form.get("due_date", "")

        errors = []
        if not title:
            errors.append("Task title is required.")
        if len(title) > 100:
            errors.append("Task title must be 100 characters or fewer.")
        if priority not in Task.PRIORITY_CHOICES:
            errors.append("Invalid priority value.")

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            except ValueError:
                errors.append("Invalid due date format.")

        if errors:
            for err in errors:
                flash(err, "error")
            return redirect(url_for("tasks.dashboard"))

        task = Task(
            user_id=current_user.id,
            title=title,
            description=description or None,
            priority=priority,
            due_date=due_date,
        )
        db.session.add(task)
        db.session.commit()

        flash(f'Task "{title}" created successfully! ✅', "success")
        return redirect(url_for("tasks.dashboard"))

    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    """Edit an existing task."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", Task.PRIORITY_MEDIUM)
        status = request.form.get("status", Task.STATUS_PENDING)
        due_date_str = request.form.get("due_date", "")

        errors = []
        if not title:
            errors.append("Task title is required.")
        if len(title) > 100:
            errors.append("Task title must be 100 characters or fewer.")
        if priority not in Task.PRIORITY_CHOICES:
            errors.append("Invalid priority value.")
        if status not in Task.STATUS_CHOICES:
            errors.append("Invalid status value.")

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            except ValueError:
                errors.append("Invalid due date format.")

        if errors:
            for err in errors:
                flash(err, "error")
            return render_template(
                "edit_task.html",
                task=task,
                status_choices=Task.STATUS_CHOICES,
                priority_choices=Task.PRIORITY_CHOICES,
            )

        task.title = title
        task.description = description or None
        task.priority = priority
        task.status = status
        task.due_date = due_date
        task.updated_at = datetime.now(timezone.utc)
        db.session.commit()

        flash(f'Task "{title}" updated successfully! ✏️', "success")
        return redirect(url_for("tasks.dashboard"))

    return render_template(
        "edit_task.html",
        task=task,
        status_choices=Task.STATUS_CHOICES,
        priority_choices=Task.PRIORITY_CHOICES,
    )


@tasks_bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    """Delete a task (HTML form submission)."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    title = task.title
    db.session.delete(task)
    db.session.commit()
    flash(f'Task "{title}" deleted. 🗑️', "info")
    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/tasks/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle_status(task_id):
    """Cycle task status: Pending → In Progress → Completed → Pending."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    task.status = task.next_status()
    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    flash(f'Status updated to "{task.status}" ✔️', "success")
    return redirect(request.referrer or url_for("tasks.dashboard"))


# ══════════════════════════════════════════════
# ── REST API Endpoints ───────────────────────
# All return JSON with proper HTTP status codes
# ══════════════════════════════════════════════

@tasks_bp.route("/api/tasks", methods=["GET"])
@login_required
def api_get_tasks():
    """GET /api/tasks — Return all tasks for current user as JSON."""
    status_filter = request.args.get("status")
    priority_filter = request.args.get("priority")

    query = Task.query.filter_by(user_id=current_user.id)
    if status_filter and status_filter in Task.STATUS_CHOICES:
        query = query.filter_by(status=status_filter)
    if priority_filter and priority_filter in Task.PRIORITY_CHOICES:
        query = query.filter_by(priority=priority_filter)

    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify({
        "success": True,
        "count": len(tasks),
        "tasks": [t.to_dict() for t in tasks],
    }), 200


@tasks_bp.route("/api/tasks/<int:task_id>", methods=["GET"])
@login_required
def api_get_task(task_id):
    """GET /api/tasks/<id> — Return a single task as JSON."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({"success": False, "error": "Task not found."}), 404
    return jsonify({"success": True, "task": task.to_dict()}), 200


@tasks_bp.route("/api/tasks", methods=["POST"])
@login_required
def api_create_task():
    """POST /api/tasks — Create a new task from JSON body."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "error": "Request body must be JSON."}), 400

    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    priority = data.get("priority", Task.PRIORITY_MEDIUM)
    due_date_str = data.get("due_date")

    errors = []
    if not title:
        errors.append("title is required.")
    if len(title) > 100:
        errors.append("title must be 100 characters or fewer.")
    if priority not in Task.PRIORITY_CHOICES:
        errors.append(f"priority must be one of: {Task.PRIORITY_CHOICES}.")

    due_date = None
    if due_date_str:
        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        except ValueError:
            errors.append("due_date must be in YYYY-MM-DD format.")

    if errors:
        return jsonify({"success": False, "errors": errors}), 422

    task = Task(
        user_id=current_user.id,
        title=title,
        description=description or None,
        priority=priority,
        due_date=due_date,
    )
    db.session.add(task)
    db.session.commit()

    return jsonify({"success": True, "task": task.to_dict()}), 201


@tasks_bp.route("/api/tasks/<int:task_id>", methods=["PUT"])
@login_required
def api_update_task(task_id):
    """PUT /api/tasks/<id> — Update task fields from JSON body."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({"success": False, "error": "Task not found."}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "error": "Request body must be JSON."}), 400

    errors = []

    if "title" in data:
        title = str(data["title"]).strip()
        if not title:
            errors.append("title cannot be empty.")
        elif len(title) > 100:
            errors.append("title must be 100 characters or fewer.")
        else:
            task.title = title

    if "description" in data:
        task.description = str(data["description"]).strip() or None

    if "priority" in data:
        if data["priority"] not in Task.PRIORITY_CHOICES:
            errors.append(f"priority must be one of: {Task.PRIORITY_CHOICES}.")
        else:
            task.priority = data["priority"]

    if "status" in data:
        if data["status"] not in Task.STATUS_CHOICES:
            errors.append(f"status must be one of: {Task.STATUS_CHOICES}.")
        else:
            task.status = data["status"]

    if "due_date" in data:
        if data["due_date"] is None:
            task.due_date = None
        else:
            try:
                task.due_date = datetime.strptime(data["due_date"], "%Y-%m-%d").date()
            except ValueError:
                errors.append("due_date must be in YYYY-MM-DD format.")

    if errors:
        return jsonify({"success": False, "errors": errors}), 422

    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()

    return jsonify({"success": True, "task": task.to_dict()}), 200


@tasks_bp.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@login_required
def api_delete_task(task_id):
    """DELETE /api/tasks/<id> — Delete a task and return success message."""
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()
    if not task:
        return jsonify({"success": False, "error": "Task not found."}), 404

    title = task.title
    db.session.delete(task)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f'Task "{title}" deleted successfully.',
    }), 200
