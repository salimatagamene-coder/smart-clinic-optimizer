from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DATABASE = "database.db"


def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            provider_name TEXT NOT NULL,
            appointment_type TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            estimated_duration INTEGER NOT NULL,
            estimated_wait_time INTEGER NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def get_estimated_duration(appointment_type):
    durations = {
        "Follow-up": 15,
        "Check-up": 20,
        "New Patient": 30,
        "Sick Visit": 25,
        "Urgent Visit": 40
    }
    return durations.get(appointment_type, 20)


def calculate_wait_time(provider_name, appointment_date):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM appointments
        WHERE provider_name = ? AND appointment_date = ?
    """, (provider_name, appointment_date))

    existing_count = cursor.fetchone()[0]
    conn.close()

    return existing_count * 5


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/add", methods=["GET", "POST"])
def add_appointment():
    if request.method == "POST":
        patient_name = request.form["patient_name"].strip()
        provider_name = request.form["provider_name"].strip()
        appointment_type = request.form["appointment_type"]
        appointment_date = request.form["appointment_date"]
        appointment_time = request.form["appointment_time"]

        estimated_duration = get_estimated_duration(appointment_type)
        estimated_wait_time = calculate_wait_time(provider_name, appointment_date)

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO appointments (
                patient_name,
                provider_name,
                appointment_type,
                appointment_date,
                appointment_time,
                estimated_duration,
                estimated_wait_time
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            patient_name,
            provider_name,
            appointment_type,
            appointment_date,
            appointment_time,
            estimated_duration,
            estimated_wait_time
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("dashboard"))

    return render_template("add_appointment.html")


@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, patient_name, provider_name, appointment_type,
               appointment_date, appointment_time,
               estimated_duration, estimated_wait_time
        FROM appointments
        ORDER BY appointment_date, appointment_time
    """)

    appointments = cursor.fetchall()
    conn.close()

    return render_template("dashboard.html", appointments=appointments)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
