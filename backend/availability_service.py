
from .database import get_connection


def add_availability(doctor_id, available_date, start_time, end_time):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO doctor_availability
            (doctor_id, available_date, start_time, end_time)
            VALUES (?, ?, ?, ?)
        """, (doctor_id, available_date, start_time, end_time))

        conn.commit()
        return True

    except Exception as e:
        print("Error adding availability:", e)
        return False

    finally:
        conn.close()


def get_all_availability():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT
                doctor_availability.*,
                doctors.name AS doctor_name
            FROM doctor_availability
            JOIN doctors
                ON doctor_availability.doctor_id = doctors.id
            ORDER BY available_date
        """).fetchall()

    finally:
        conn.close()


def delete_availability(availability_id):
    conn = get_connection()

    try:
        conn.execute("""
            DELETE FROM doctor_availability
            WHERE id = ?
        """, (availability_id,))

        conn.commit()
        return True

    except Exception as e:
        print("Error deleting availability:", e)
        return False

    finally:
        conn.close()
