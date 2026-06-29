# ⚡ TaskFlow — Full Stack Task Manager

> A production-ready, feature-rich Task Manager web application built with Python Flask, SQLAlchemy, and Vanilla JavaScript. Dark glassmorphism UI with full CRUD, authentication, REST API, live search, and priority/status filtering.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.0-000000?style=flat-square&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=flat-square&logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen?style=flat-square)

---

## ✨ Features

### 🔐 Authentication
- User registration with email + username + password confirmation
- Secure login with "Remember Me" support (30-day session)
- Password hashing via Werkzeug (bcrypt-style, never stored plain text)
- Flask-Login session management with redirect-after-login
- Flash messages for all actions (auto-dismiss after 3 seconds)

### ✅ Task Management (Full CRUD)
- Create tasks with title, description, priority, and due date
- View all tasks in a responsive card grid
- Edit any task field on a dedicated edit page with **live preview**
- Delete tasks with confirmation dialog
- Cycle task status: **Pending → In Progress → Completed → Pending**
- Each task displays: title, priority badge, status badge, due date, created date

### 🔍 Filtering & Search
- **Live search** by task title (JavaScript, no page reload)
- Filter by Status: All / Pending / In Progress / Completed
- Filter by Priority: All / High / Medium / Low
- Clear filters with one click
- Real-time task count indicator

### 📊 Dashboard Stats
- Animated count-up stat cards: Total / Pending / In Progress / Completed

### 🌐 REST API
- Full JSON API at `/api/tasks` with GET, POST, PUT, DELETE
- Proper HTTP status codes (200, 201, 404, 422)

### 🎨 UI/UX
- Dark glassmorphism design (`#0f0f1a` background)
- Gradient typography and animated logo
- Priority badges: 🔴 High / 🟡 Medium / 🟢 Low
- Status badges with semantic colors
- Overdue tasks highlighted with red border glow
- Card entrance animations (IntersectionObserver)
- Password strength meter + match indicator on registration
- Mobile-responsive (Flexbox + Grid, breakpoints at 1024px / 768px / 480px)

---

## 🛠️ Tech Stack

| Layer      | Technology                        |
|------------|-----------------------------------|
| Backend    | Python 3.11 + Flask 3.0.0         |
| ORM        | Flask-SQLAlchemy 3.1.1            |
| Database   | SQLite (via `taskmanager.db`)     |
| Auth       | Flask-Login 0.6.3                 |
| Security   | Werkzeug 3.0.1 (password hashing) |
| Frontend   | HTML5 + CSS3 + Vanilla JavaScript |
| Styling    | Custom CSS (glassmorphism)        |
| Fonts      | Google Fonts — Inter              |

---

## 🚀 Setup & Run Instructions

### Prerequisites
- Python 3.11+
- pip

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/taskflow.git
cd taskflow
```

### 2. Create a Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables (Optional)
```bash
# Windows PowerShell
$env:SECRET_KEY = "your-super-secret-key-here"

# macOS / Linux
export SECRET_KEY="your-super-secret-key-here"
```
> If not set, a default development key is used. **Always set this in production.**

### 5. Run the Application
```bash
python app.py
```
Or using Flask CLI:
```bash
flask run
```

### 6. Open in Browser
Navigate to: **http://localhost:5000**

The SQLite database (`taskmanager.db`) is created automatically on first run.

---

## 🌍 Deployment on Render (Free Tier)

1. Push your code to a **GitHub repository**
2. Go to [render.com](https://render.com) → **New Web Service**
3. Connect your GitHub repo
4. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Add **Environment Variables** in Render dashboard:
   - `SECRET_KEY` → generate with `python -c "import secrets; print(secrets.token_hex(32))"`
6. Add `gunicorn==21.2.0` to your `requirements.txt`
7. Click **Deploy**

---

## 🌐 API Endpoints

| Method   | Endpoint             | Description                    | Auth Required |
|----------|----------------------|--------------------------------|---------------|
| `GET`    | `/api/tasks`         | List all tasks (current user)  | ✅ Yes         |
| `POST`   | `/api/tasks`         | Create a new task              | ✅ Yes         |
| `GET`    | `/api/tasks/<id>`    | Get a single task by ID        | ✅ Yes         |
| `PUT`    | `/api/tasks/<id>`    | Update task fields             | ✅ Yes         |
| `DELETE` | `/api/tasks/<id>`    | Delete a task                  | ✅ Yes         |

### Example: Create Task via API
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "priority": "High",
    "due_date": "2024-12-31"
  }'
```

### Example Response
```json
{
  "success": true,
  "task": {
    "id": 1,
    "user_id": 1,
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "priority": "High",
    "status": "Pending",
    "due_date": "2024-12-31",
    "is_overdue": false,
    "created_at": "2024-06-29T15:30:00.000000",
    "updated_at": "2024-06-29T15:30:00.000000"
  }
}
```

---

## 📁 Project Structure

```
task-manager/
├── app.py                  # Flask app factory, configuration, blueprints
├── models.py               # SQLAlchemy User & Task models
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Registration, Login, Logout routes
│   └── tasks.py            # Task CRUD routes + REST API
├── templates/
│   ├── base.html           # Base layout (navbar, flash messages, footer)
│   ├── login.html          # Login page
│   ├── register.html       # Registration page with strength meter
│   ├── dashboard.html      # Main dashboard (stats, filters, task grid, modal)
│   └── edit_task.html      # Edit task page with live preview
├── static/
│   ├── style.css           # Complete design system (900+ lines)
│   └── script.js           # Vanilla JS features (400+ lines)
├── requirements.txt        # Pinned Python dependencies
└── README.md               # This file
```

---

## 📸 Screenshots

> *Register your account, log in, and start managing tasks immediately.*

| Page       | Description                            |
|------------|----------------------------------------|
| Login      | Clean glassmorphism login card         |
| Register   | Registration with password strength    |
| Dashboard  | Stats, filters, task grid              |
| Edit Task  | Full edit form with live card preview  |

---

## 🔒 Security Notes

- Passwords are **never** stored as plain text — hashed with Werkzeug's `generate_password_hash`
- Sessions are managed by Flask-Login with configurable `SECRET_KEY`
- All task routes verify `user_id == current_user.id` — users can only see/modify their own tasks
- SQL injection is prevented by SQLAlchemy ORM parameterized queries
- `@login_required` decorator protects all task and API routes

---

## 👤 Author

**TaskFlow** — Built with ♥ using Python + Flask

- GitHub: [@yourusername](https://github.com/yourusername)
- Email: you@example.com

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
