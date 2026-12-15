
import tkinter as tk

from backend.database import initialize_database
from frontend.login import LoginPage
from frontend.dashboard import Dashboard


class HospitalManagementApp:

    def __init__(self):
        initialize_database()

        self.root = tk.Tk()
        self.root.title("MedCare | Hospital Management System")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)
        self.root.configure(bg="#F1F5F9")

        self.show_login()

        self.root.mainloop()

    def show_login(self):
        LoginPage(self.root, self.login_success)

    def login_success(self, user):
        for widget in self.root.winfo_children():
            widget.destroy()

        Dashboard(self.root, user)


if __name__ == "__main__":
    HospitalManagementApp()
