

from .database import get_connection


def add_doctor(
    name, specialization, department_id,
    qualification, experience, consultation_fee,
    available_days, available_time, contact_number,
    availability="Available"
):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO doctors (
                name, specialization, department_id,
                qualification, experience, consultation_fee,
                available_days, available_time, contact_number,
                availability
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, specialization, department_id,
            qualification, experience, consultation_fee,
            available_days, available_time, contact_number,
            availability
        ))

        conn.commit()
        return True

    except Exception as e:
        print("Error adding doctor:", e)
        return False

    finally:
        conn.close()


def get_all_doctors():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT doctors.*, departments.department_name
            FROM doctors
            LEFT JOIN departments
            ON doctors.department_id = departments.id
            ORDER BY doctors.id DESC
        """).fetchall()

    finally:
        conn.close()


def update_doctor(
    doctor_id, name, specialization, department_id,
    availability, qualification, experience,
    consultation_fee, available_days, available_time,
    contact_number
):
    conn = get_connection()

    try:
        conn.execute("""
            UPDATE doctors
            SET
                name = ?,
                specialization = ?,
                department_id = ?,
                availability = ?,
                qualification = ?,
                experience = ?,
                consultation_fee = ?,
                available_days = ?,
                available_time = ?,
                contact_number = ?
            WHERE id = ?
        """, (
            name, specialization, department_id,
            availability, qualification, experience,
            consultation_fee, available_days, available_time,
            contact_number, doctor_id
        ))

        conn.commit()
        return True

    except Exception as e:
        print("Error updating doctor:", e)
        return False

    finally:
        conn.close()


def delete_doctor(doctor_id):
    conn = get_connection()

    try:
        conn.execute(
            "DELETE FROM doctors WHERE id = ?",
            (doctor_id,)
        )

        conn.commit()
        return True

    except Exception as e:
        print("Error deleting doctor:", e)
        return False

    finally:
        conn.close()
