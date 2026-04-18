import os
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
import mysql.connector
from mysql.connector import Error
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-me-in-production")
app.config["DB_HOST"] = os.getenv("DB_HOST", "localhost")
app.config["DB_PORT"] = int(os.getenv("DB_PORT", "3306"))
app.config["DB_USER"] = os.getenv("DB_USER", "root")
app.config["DB_PASSWORD"] = os.getenv("DB_PASSWORD", "")
app.config["DB_NAME"] = os.getenv("DB_NAME", "online_quiz")
app.config["SCHEMA_PATH"] = Path(app.root_path) / "schema.sql"


def get_server_db():
    return mysql.connector.connect(
        host=app.config["DB_HOST"],
        port=app.config["DB_PORT"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
    )


def init_db():
    schema_path = app.config["SCHEMA_PATH"]
    with open(schema_path, "r", encoding="utf-8") as schema_file:
        schema_sql = schema_file.read()

    connection = get_server_db()
    cursor = connection.cursor()

    try:
        for _result in cursor.execute(schema_sql, multi=True):
            pass
        connection.commit()
    finally:
        cursor.close()
        connection.close()


def get_db():
    if "db" not in g:
        try:
            g.db = mysql.connector.connect(
                host=app.config["DB_HOST"],
                port=app.config["DB_PORT"],
                user=app.config["DB_USER"],
                password=app.config["DB_PASSWORD"],
                database=app.config["DB_NAME"],
            )
        except Error as exc:
            error_code = getattr(exc, "errno", None)
            if error_code == 1049:
                init_db()
                g.db = mysql.connector.connect(
                    host=app.config["DB_HOST"],
                    port=app.config["DB_PORT"],
                    user=app.config["DB_USER"],
                    password=app.config["DB_PASSWORD"],
                    database=app.config["DB_NAME"],
                )
            else:
                raise
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None and db.is_connected():
        db.close()


def query_db(query, params=None, one=False, commit=False):
    connection = get_db()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(query, params or ())
    result = None

    if commit:
        connection.commit()
    else:
        result = cursor.fetchone() if one else cursor.fetchall()

    cursor.close()
    return result


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if session.get("user_id") is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


@app.before_request
def load_logged_in_user():
    if request.endpoint == "static":
        return

    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        try:
            g.user = query_db(
                "SELECT id, full_name, email FROM users WHERE id = %s",
                (user_id,),
                one=True,
            )
        except Error:
            g.user = None


@app.errorhandler(Error)
def handle_database_error(exc):
    return (
        render_template(
            "db_error.html",
            error_message=str(exc),
            db_config={
                "host": app.config["DB_HOST"],
                "port": app.config["DB_PORT"],
                "user": app.config["DB_USER"],
                "database": app.config["DB_NAME"],
            },
        ),
        503,
    )


@app.route("/")
def home():
    quizzes = query_db(
        """
        SELECT q.id, q.title, q.description, q.time_limit_minutes,
               COUNT(qq.id) AS question_count
        FROM quizzes q
        LEFT JOIN quiz_questions qq ON qq.quiz_id = q.id
        GROUP BY q.id
        ORDER BY q.id
        """
    )
    top_scores = query_db(
        """
        SELECT qa.score, qa.completed_at, u.full_name, q.title
        FROM quiz_attempts qa
        JOIN users u ON u.id = qa.user_id
        JOIN quizzes q ON q.id = qa.quiz_id
        ORDER BY qa.score DESC, qa.completed_at DESC
        LIMIT 5
        """
    )
    return render_template("index.html", quizzes=quizzes, top_scores=top_scores)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        if not full_name or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        existing_user = query_db(
            "SELECT id FROM users WHERE email = %s",
            (email,),
            one=True,
        )
        if existing_user:
            flash("An account with that email already exists.", "danger")
            return render_template("register.html")

        query_db(
            """
            INSERT INTO users (full_name, email, password)
            VALUES (%s, %s, %s)
            """,
            (full_name, email, generate_password_hash(password)),
            commit=True,
        )
        flash("Registration complete. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        user = query_db(
            "SELECT id, full_name, email, password FROM users WHERE email = %s",
            (email,),
            one=True,
        )

        if user is None or not check_password_hash(user["password"], password):
            flash("Invalid email or password.", "danger")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        flash(f"Welcome back, {user['full_name']}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    quizzes = query_db(
        """
        SELECT q.id, q.title, q.description, q.time_limit_minutes,
               COUNT(qq.id) AS question_count
        FROM quizzes q
        LEFT JOIN quiz_questions qq ON qq.quiz_id = q.id
        GROUP BY q.id
        ORDER BY q.id
        """
    )
    attempts = query_db(
        """
        SELECT qa.score, qa.completed_at, q.title
        FROM quiz_attempts qa
        JOIN quizzes q ON q.id = qa.quiz_id
        WHERE qa.user_id = %s
        ORDER BY qa.completed_at DESC
        """,
        (session["user_id"],),
    )
    return render_template("dashboard.html", quizzes=quizzes, attempts=attempts)


@app.route("/quiz/<int:quiz_id>", methods=["GET", "POST"])
@login_required
def quiz(quiz_id):
    quiz_data = query_db(
        "SELECT id, title, description, time_limit_minutes FROM quizzes WHERE id = %s",
        (quiz_id,),
        one=True,
    )
    if quiz_data is None:
        flash("Quiz not found.", "danger")
        return redirect(url_for("dashboard"))

    questions = query_db(
        """
        SELECT id, question_text, option_a, option_b, option_c, option_d
        FROM quiz_questions
        WHERE quiz_id = %s
        ORDER BY id
        """,
        (quiz_id,),
    )

    if request.method == "POST":
        score = 0
        total_questions = len(questions)

        for question in questions:
            selected = request.form.get(f"question_{question['id']}")
            correct = query_db(
                "SELECT correct_option FROM quiz_questions WHERE id = %s",
                (question["id"],),
                one=True,
            )
            if selected and correct and selected == correct["correct_option"]:
                score += 1

        query_db(
            """
            INSERT INTO quiz_attempts (user_id, quiz_id, score, total_questions, completed_at)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (session["user_id"], quiz_id, score, total_questions, datetime.utcnow()),
            commit=True,
        )

        flash(f"You scored {score} out of {total_questions}.", "success")
        return redirect(url_for("results", quiz_id=quiz_id))

    return render_template("quiz.html", quiz=quiz_data, questions=questions)


@app.route("/results/<int:quiz_id>")
@login_required
def results(quiz_id):
    quiz_data = query_db(
        "SELECT id, title FROM quizzes WHERE id = %s",
        (quiz_id,),
        one=True,
    )
    attempts = query_db(
        """
        SELECT qa.score, qa.total_questions, qa.completed_at, u.full_name
        FROM quiz_attempts qa
        JOIN users u ON u.id = qa.user_id
        WHERE qa.quiz_id = %s
        ORDER BY qa.score DESC, qa.completed_at DESC
        """,
        (quiz_id,),
    )
    return render_template("results.html", quiz=quiz_data, attempts=attempts)


@app.route("/health")
def health():
    try:
        query_db("SELECT 1", one=True)
        return {"status": "ok", "database": "connected"}
    except Error as exc:
        return {"status": "error", "message": str(exc)}, 500


if __name__ == "__main__":
    app.run(debug=True)
