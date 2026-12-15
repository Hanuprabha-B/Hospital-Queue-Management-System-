
from .database import get_connection


# Dashboard statistics
def get_dashboard_statistics():
    conn = get_connection()

    try:
        return {
            "patients": conn.execute(
                "SELECT COUNT(*) FROM patients"
            ).fetchone()[0],

            "doctors": conn.execute(
                "SELECT COUNT(*) FROM doctors"
            ).fetchone()[0],

            "appointments": conn.execute(
                "SELECT COUNT(*) FROM appointments"
            ).fetchone()[0],

            "waiting": conn.execute(
                "SELECT COUNT(*) FROM queue WHERE status = 'Waiting'"
            ).fetchone()[0]
        }

    finally:
        conn.close()


# Appointment report with department
def get_appointment_report(start_date=None, end_date=None):
    conn = get_connection()

    try:
        query = """
            SELECT
                appointments.id,
                patients.name AS patient_name,
                patients.phone AS patient_phone,
                doctors.name AS doctor_name,
                departments.department_name AS department_name,
                appointments.appointment_date,
                appointments.appointment_time,
                appointments.status
            FROM appointments
            LEFT JOIN patients
                ON appointments.patient_id = patients.id
            LEFT JOIN doctors
                ON appointments.doctor_id = doctors.id
            LEFT JOIN departments
                ON doctors.department_id = departments.id
            WHERE 1=1
        """

        params = []

        if start_date:
            query += " AND appointments.appointment_date >= ?"
            params.append(start_date)

        if end_date:
            query += " AND appointments.appointment_date <= ?"
            params.append(end_date)

        query += " ORDER BY appointments.appointment_date DESC"

        return conn.execute(query, params).fetchall()

    finally:
        conn.close()


# Patient report
def get_patient_report(start_date=None, end_date=None):
    conn = get_connection()

    try:
        query = """
            SELECT
                id,
                name,
                age,
                gender,
                phone,
                address,
                created_date
            FROM patients
            WHERE 1=1
        """

        params = []

        if start_date:
            query += " AND created_date >= ?"
            params.append(start_date)

        if end_date:
            query += " AND created_date <= ?"
            params.append(end_date)

        query += " ORDER BY id DESC"

        return conn.execute(query, params).fetchall()

    finally:
        conn.close()


# Queue report
def get_queue_report(start_date=None, end_date=None):
    conn = get_connection()

    try:
        query = """
            SELECT
                queue.id,
                queue.token_number,
                queue.status,
                patients.name AS patient_name,
                doctors.name AS doctor_name,
                departments.department_name AS department_name,
                appointments.appointment_date,
                appointments.appointment_time
            FROM queue
            LEFT JOIN appointments
                ON queue.appointment_id = appointments.id
            LEFT JOIN patients
                ON appointments.patient_id = patients.id
            LEFT JOIN doctors
                ON appointments.doctor_id = doctors.id
            LEFT JOIN departments
                ON doctors.department_id = departments.id
            WHERE 1=1
        """

        params = []

        if start_date:
            query += " AND appointments.appointment_date >= ?"
            params.append(start_date)

        if end_date:
            query += " AND appointments.appointment_date <= ?"
            params.append(end_date)

        query += " ORDER BY appointments.appointment_date DESC"

        return conn.execute(query, params).fetchall()

    finally:
        conn.close()


# Monthly patient registrations
def get_monthly_patient_registrations():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT
                strftime('%Y-%m', created_date) AS month,
                COUNT(*) AS total
            FROM patients
            WHERE created_date IS NOT NULL
            GROUP BY month
            ORDER BY month
        """).fetchall()

    finally:
        conn.close()


# Appointment status statistics
def get_appointment_status_statistics():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT status, COUNT(*) AS total
            FROM appointments
            GROUP BY status
        """).fetchall()

    finally:
        conn.close()


# Recent patient visits
def get_weekly_patient_visits():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT
                appointment_date,
                COUNT(*) AS total
            FROM appointments
            GROUP BY appointment_date
            ORDER BY appointment_date DESC
            LIMIT 7
        """).fetchall()

    finally:
        conn.close()


# Department-wise patients
def get_department_wise_patients():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT
                departments.department_name,
                COUNT(DISTINCT appointments.patient_id) AS total
            FROM departments
            LEFT JOIN doctors
                ON departments.id = doctors.department_id
            LEFT JOIN appointments
                ON doctors.id = appointments.doctor_id
            GROUP BY departments.id, departments.department_name
            ORDER BY total DESC
        """).fetchall()

    finally:
        conn.close()


# Queue statistics
def get_queue_statistics():
    conn = get_connection()

    try:
        return conn.execute("""
            SELECT status, COUNT(*) AS total
            FROM queue
            GROUP BY status
        """).fetchall()

    finally:
        conn.close()


