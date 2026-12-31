from flask import Flask, render_template, request, flash, redirect, url_for, session
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = "gymfit_secret_key"

DATABASE = "gymfit.db"

PLANS = {
    "Basic": 1000,
    "Standard": 2500,
    "Premium": 5000
}

ADMIN_EMAIL = "muzammil@gmail.com"
ADMIN_PASSWORD = "muzammil123"


# Database connection
def get_db_connection():
    return sqlite3.connect(DATABASE)


# Create database table
def create_table():
    conn = get_db_connection()

    print("USERS TABLE:", conn.execute("PRAGMA table_info(users)").fetchall())

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            dob TEXT,
            password TEXT NOT NULL,
            membership TEXT NOT NULL,
            monthly_fee INTEGER NOT NULL,
            admission_date TEXT NOT NULL,
            weekly_off_days TEXT
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Member registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        dob = request.form.get("dob")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for("register"))

        membership = request.form.get("membership")
        off_days = request.form.getlist("off_days")

        monthly_fee = PLANS.get(membership)
        admission_date = date.today().isoformat()
        weekly_off_days = ", ".join(off_days)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users (
                    name, email, phone, dob, password,
                    membership, monthly_fee, admission_date, weekly_off_days
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name, email, phone, dob, password,
                membership, monthly_fee, admission_date, weekly_off_days
            ))

            conn.commit()
            flash("Registration successful!", "success")

        except sqlite3.IntegrityError:
            conn.rollback()
            flash("This email is already registered!", "error")

        finally:
            conn.close()

        return redirect(url_for("register"))

    return render_template("register.html")


# Admin and member login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            session.clear()
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email = ? AND password = ?",
            (email, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session.clear()
            session["user_id"] = user[0]
            return redirect(url_for("member_dashboard"))

        flash("Invalid email or password!", "error")
        return redirect(url_for("register") + "#login")

    return render_template("register.html")


# Member dashboard
@app.route("/member_dashboard")
def member_dashboard():
    if "user_id" not in session or session.get("admin"):
        return redirect(url_for("register") + "#login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE id = ?",
        (session["user_id"],)
    )

    user = cursor.fetchone()
    conn.close()

    if user is None:
        session.clear()
        return redirect(url_for("register") + "#login")

    return render_template("member_dashboard.html", user=user)

# Admin dashboard


@app.route("/admin_dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect(url_for("register") + "#login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_members = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(monthly_fee) FROM users")
    monthly_income = cursor.fetchone()[0] or 0

    cursor.execute(
        "SELECT COUNT(*) FROM users WHERE membership = 'Premium'"
    )
    premium_members = cursor.fetchone()[0]

    cursor.execute("""
        SELECT id, name, email, membership, admission_date
        FROM users
    """)
    members = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_dashboard.html",
        total_members=total_members,
        monthly_income=monthly_income,
        premium_members=premium_members,
        members=members
    )


# Delete member
@app.route("/delete_member/<int:member_id>")
def delete_member(member_id):
    if not session.get("admin"):
        return redirect(url_for("register") + "#login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM users WHERE id = ?",
        (member_id,)
    )

    conn.commit()
    conn.close()

    flash("Member deleted successfully!", "success")
    return redirect(url_for("admin_dashboard"))


# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    create_table()
    app.run(host="0.0.0.0", port=5000, debug=True)
