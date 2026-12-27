from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

DATABASE = "gymfit.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    return conn


def create_table():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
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


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        dob = request.form.get("dob")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        membership = request.form.get("membership")
        off_days = request.form.getlist("off_days")

        print("Name:", name)
        print("Email:", email)
        print("Phone:", phone)
        print("Date of Birth:", dob)
        print("Password:", password)
        print("Confirm Password:", confirm_password)
        print("Membership:", membership)
        print("Off Days:", off_days)

    return render_template("register.html")


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
