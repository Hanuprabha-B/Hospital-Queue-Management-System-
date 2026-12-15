
import os
import shutil
from datetime import datetime

from .database import DB_NAME


BACKUP_FOLDER = os.path.join(
    os.path.dirname(__file__), "backups"
)


def create_backup():
    try:
        os.makedirs(BACKUP_FOLDER, exist_ok=True)

        if not os.path.exists(DB_NAME):
            return False

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        backup_file = os.path.join(
            BACKUP_FOLDER,
            f"hospital_backup_{timestamp}.db"
        )

        shutil.copy2(DB_NAME, backup_file)

        return True

    except Exception as e:
        print("Backup error:", e)
        return False


def get_backups():
    os.makedirs(BACKUP_FOLDER, exist_ok=True)

    return sorted(
        [
            file for file in os.listdir(BACKUP_FOLDER)
            if file.endswith(".db")
        ],
        reverse=True
    )
