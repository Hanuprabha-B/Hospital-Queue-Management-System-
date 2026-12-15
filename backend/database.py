
import sqlite3
import os

DB_NAME = os.path.join(os.path.dirname(__file__), "hospital.db")


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Users
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    # Departments
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT UNIQUE NOT NULL
        )
    """)

    # Doctors
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT,
            department_id INTEGER,
            availability TEXT DEFAULT 'Available',
            qualification TEXT,
            experience INTEGER,
            consultation_fee REAL,
            available_days TEXT,
            available_time TEXT,
            contact_number TEXT,
            FOREIGN KEY (department_id) REFERENCES departments(id)
        )
    """)

    existing_columns = [
        row["name"] for row in
        cursor.execute("PRAGMA table_info(doctors)").fetchall()
    ]

    new_columns = {
        "qualification": "TEXT",
        "experience": "INTEGER",
        "consultation_fee": "REAL",
        "available_days": "TEXT",
        "available_time": "TEXT",
        "contact_number": "TEXT"
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE doctors ADD COLUMN {column} {data_type}"
            )

    # Patients
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            address TEXT,
            created_date TEXT DEFAULT (date('now'))
        )
    """)

    # Safely add registration date to existing databases
    patient_columns = [
        row["name"] for row in
        cursor.execute("PRAGMA table_info(patients)").fetchall()
    ]

    if "created_date" not in patient_columns:
        cursor.execute("""
            ALTER TABLE patients
            ADD COLUMN created_date TEXT
        """)

        cursor.execute("""
            UPDATE patients
            SET created_date = date('now')
            WHERE created_date IS NULL
        """)

    # Appointments
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            status TEXT DEFAULT 'Scheduled',
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        )
    """)

    # Queue
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            appointment_id INTEGER NOT NULL,
            token_number INTEGER NOT NULL,
            status TEXT DEFAULT 'Waiting',
            FOREIGN KEY (appointment_id) REFERENCES appointments(id)
        )
    """)

    # Doctor Availability
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctor_availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_id INTEGER NOT NULL,
            available_date TEXT NOT NULL,
            start_time TEXT,
            end_time TEXT,
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        )
    """)

    # Default departments
    departments = [
        "Cardiology",
        "Neurology",
        "Orthopedics",
        "Pediatrics",
        "General Medicine",
        "Dermatology",
        "ENT",
        "Ophthalmology",
        "Gynecology",
        "Dental"
    ]

    for department in departments:
        cursor.execute("""
            INSERT OR IGNORE INTO departments (department_name)
            VALUES (?)
        """, (department,))

    conn.commit()
    conn.close()


if __name__ == "__main__":
    initialize_database()
    print("Hospital database created successfully!")
    print("Doctor specifications updated successfully!")
    print("Patient registration date updated successfully!")
