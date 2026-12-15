
from .database import get_connection


def generate_token(appointment_id):
    conn = get_connection()

    try:
        appointment = conn.execute(
            "SELECT id FROM appointments WHERE id = ?",
            (appointment_id,)
        ).fetchone()

        if not appointment:
            return None

        existing = conn.execute(
            "SELECT id FROM queue WHERE appointment_id = ?",
            (appointment_id,)
        ).fetchone()

        if existing:
            return None

        result = conn.execute(
            "SELECT MAX(token_number) AS last_token FROM queue"
        ).fetchone()

        token_number = (result["last_token"] or 0) + 1

        conn.execute("""
            INSERT INTO queue (appointment_id, token_number)
            VALUES (?, ?)
        """, (appointment_id, token_number))

        conn.commit()
        return token_number

    except Exception as e:
        print("Error generating token:", e)
        return None

    finally:
        conn.close()


def get_queue():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT
                queue.id,
                queue.token_number,
                queue.status,
                patients.name AS patient_name,
                doctors.name AS doctor_name,
                doctors.specialization AS doctor_specialization,
                departments.department_name AS department_name
            FROM queue
            JOIN appointments
                ON queue.appointment_id = appointments.id
            JOIN patients
                ON appointments.patient_id = patients.id
            JOIN doctors
                ON appointments.doctor_id = doctors.id
            LEFT JOIN departments
                ON doctors.department_id = departments.id
            ORDER BY queue.token_number
        """).fetchall()

    finally:
        conn.close()


def update_queue_status(queue_id, status):
    conn = get_connection()

    try:
        conn.execute("""
            UPDATE queue
            SET status = ?
            WHERE id = ?
        """, (status, queue_id))

        conn.commit()
        return True

    except Exception as e:
        print("Error updating queue:", e)
        return False

    finally:
        conn.close()

