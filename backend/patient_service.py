
from .database import get_connection


def add_patient(name, age, gender, phone, address):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO patients (name, age, gender, phone, address)
            VALUES (?, ?, ?, ?, ?)
        """, (name, age, gender, phone, address))

        conn.commit()
        return True

    except Exception as e:
        print("Error adding patient:", e)
        return False

    finally:
        conn.close()


def get_all_patients():
    conn = get_connection()

    try:
        patients = conn.execute(
            "SELECT * FROM patients ORDER BY id DESC"
        ).fetchall()

        return patients

    finally:
        conn.close()


def get_patient(patient_id):
    conn = get_connection()

    try:
        patient = conn.execute(
            "SELECT * FROM patients WHERE id = ?",
            (patient_id,)
        ).fetchone()

        return patient

    finally:
        conn.close()


def update_patient(patient_id, name, age, gender, phone, address):
    conn = get_connection()

    try:
        conn.execute("""
            UPDATE patients
            SET name = ?, age = ?, gender = ?, phone = ?, address = ?
            WHERE id = ?
        """, (name, age, gender, phone, address, patient_id))

        conn.commit()
        return True

    except Exception as e:
        print("Error updating patient:", e)
        return False

    finally:
        conn.close()


def delete_patient(patient_id):
    conn = get_connection()

    try:
        conn.execute(
            "DELETE FROM patients WHERE id = ?",
            (patient_id,)
        )

        conn.commit()
        return True

    except Exception as e:
        print("Error deleting patient:", e)
        return False

    finally:
        conn.close()
