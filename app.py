from flask import Flask, render_template, request, redirect, session
import sqlite3
from functools import wraps

app = Flask(__name__)
app.secret_key = "change-this-demo-secret-key"

# Demo login credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"


# Database connection
def get_db():
    conn = sqlite3.connect("notices.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# Admin protection
def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect("/login")
        return function(*args, **kwargs)
    return wrapper


# Home page
@app.route("/")
def index():
    conn = get_db()

    notices = conn.execute(
        "SELECT * FROM notices ORDER BY id DESC"
    ).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM notices"
    ).fetchone()[0]

    examinations = conn.execute(
        "SELECT COUNT(*) FROM notices WHERE category = ?",
        ("Examination",)
    ).fetchone()[0]

    events = conn.execute(
        "SELECT COUNT(*) FROM notices WHERE category = ?",
        ("Event",)
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        notices=notices,
        total=total,
        examinations=examinations,
        events=events
    )


# Login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "1234":
            session["admin"] = True
            return redirect("/")

        return "Invalid username or password"

    return render_template("login.html")


# Logout
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/login")


# Add notice
@app.route("/add", methods=["POST"])
@admin_required
def add_notice():
    title = request.form.get("title")
    content = request.form.get("content")
    category = request.form.get("category")

    if title and content and category:
        conn = get_db()
        conn.execute(
            "INSERT INTO notices (title, content, category) VALUES (?, ?, ?)",
            (title, content, category)
        )
        conn.commit()
        conn.close()

    return redirect("/")


# Delete notice
@app.route("/delete/<int:id>", methods=["POST"])
@admin_required
def delete_notice(id):
    conn = get_db()
    conn.execute("DELETE FROM notices WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect("/")


# Start application
if __name__ == "__main__":
    create_table()
    app.run(debug=True)