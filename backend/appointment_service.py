
from .database import get_connection


def add_appointment(patient_id, doctor_id, appointment_date, appointment_time):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO appointments
            (patient_id, doctor_id, appointment_date, appointment_time)
            VALUES (?, ?, ?, ?)
        """, (
            patient_id, doctor_id,
            appointment_date, appointment_time
        ))

        conn.commit()
        return True

    except Exception as e:
        print("Error adding appointment:", e)
        return False

    finally:
        conn.close()


def get_all_appointments():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT
                appointments.*,
                patients.name AS patient_name,
                doctors.name AS doctor_name,
                doctors.specialization AS doctor_specialization,
                departments.department_name AS department_name
            FROM appointments
            JOIN patients
                ON appointments.patient_id = patients.id
            JOIN doctors
                ON appointments.doctor_id = doctors.id
            LEFT JOIN departments
                ON doctors.department_id = departments.id
            ORDER BY appointments.appointment_date,
                     appointments.appointment_time
        """).fetchall()

    finally:
        conn.close()


def update_appointment(
    appointment_id, patient_id, doctor_id,
    appointment_date, appointment_time, status
):
    conn = get_connection()

    try:
        conn.execute("""
            UPDATE appointments
            SET patient_id = ?,
                doctor_id = ?,
                appointment_date = ?,
                appointment_time = ?,
                status = ?
            WHERE id = ?
        """, (
            patient_id, doctor_id,
            appointment_date, appointment_time,
            status, appointment_id
        ))

        conn.commit()
        return True

    except Exception as e:
        print("Error updating appointment:", e)
        return False

    finally:
        conn.close()


def delete_appointment(appointment_id):
    conn = get_connection()

    try:
        conn.execute(
            "DELETE FROM appointments WHERE id = ?",
            (appointment_id,)
        )

        conn.commit()
        return True

    except Exception as e:
        print("Error deleting appointment:", e)
        return False

    finally:
        conn.close()
