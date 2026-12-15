
from .database import get_connection


def calculate_waiting_time():
    conn = get_connection()

    try:
        queue = conn.execute("""
            SELECT
                queue.token_number,
                queue.status,
                appointments.appointment_time
            FROM queue
            JOIN appointments
                ON queue.appointment_id = appointments.id
            WHERE queue.status = 'Waiting'
            ORDER BY queue.token_number
        """).fetchall()

        waiting_times = []

        for index, item in enumerate(queue):
            waiting_minutes = index * 15

            waiting_times.append({
                "token_number": item["token_number"],
                "waiting_minutes": waiting_minutes,
                "status": item["status"]
            })

        return waiting_times

    finally:
        conn.close()


def get_average_waiting_time():
    waiting_times = calculate_waiting_time()

    if not waiting_times:
        return 0

    total = sum(item["waiting_minutes"] for item in waiting_times)

    return round(total / len(waiting_times), 2)
