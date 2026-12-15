
from .database import initialize_database
from .autentication import create_user


def start_application():
    initialize_database()

    # Create default admin account
    create_user("admin", "admin123", "Admin")

    print("Hospital Management Backend Started!")
    print("Database initialized successfully!")


if __name__ == "__main__":
    start_application()