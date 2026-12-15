
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

from backend.autentication import login_user


class LoginPage:

    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.logo_image = None

        self.remember_file = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "remembered_username.txt"
        )

        self.remember_var = tk.BooleanVar(value=False)
        self.show_password_var = tk.BooleanVar(value=False)

        self.root.title("MedCare | Hospital Management")
        self.root.geometry("1100x700")
        self.root.configure(bg="#EFF6FF")
        self.root.resizable(False, False)

        self.create_ui()

    def load_username(self):
        try:
            if os.path.exists(self.remember_file):
                with open(self.remember_file, "r", encoding="utf-8") as file:
                    username = file.read().strip()

                if username:
                    self.username_entry.insert(0, username)
                    self.remember_var.set(True)
        except Exception as error:
            print("Remember username error:", error)

    def save_username(self, username):
        try:
            if self.remember_var.get():
                with open(self.remember_file, "w", encoding="utf-8") as file:
                    file.write(username)
            else:
                if os.path.exists(self.remember_file):
                    os.remove(self.remember_file)
        except Exception as error:
            print("Unable to save username:", error)

    def toggle_password(self):
        self.password_entry.config(
            show="" if self.show_password_var.get() else "*"
        )

    def forgot_password(self):
        messagebox.showinfo(
            "Forgot Password",
            "Please contact your hospital administrator "
            "to verify your account and reset your password."
        )

    def create_ui(self):

        # MAIN BACKGROUND
        main_frame = tk.Frame(self.root, bg="#EFF6FF")
        main_frame.pack(fill="both", expand=True)

        # DECORATIVE LEFT PANEL
        left_panel = tk.Frame(
            main_frame,
            bg="#1E3A8A",
            width=480
        )
        left_panel.pack(side="left", fill="both")
        left_panel.pack_propagate(False)

        tk.Label(
            left_panel,
            text="MEDCARE",
            font=("Arial", 34, "bold"),
            fg="white",
            bg="#1E3A8A"
        ).pack(pady=(145, 15))

        tk.Label(
            left_panel,
            text="Hospital Queue\nManagement System",
            font=("Arial", 22, "bold"),
            fg="white",
            bg="#1E3A8A",
            justify="center"
        ).pack(pady=10)

        tk.Label(
            left_panel,
            text="Smart • Simple • Efficient",
            font=("Arial", 12),
            fg="#BFDBFE",
            bg="#1E3A8A"
        ).pack(pady=15)

        tk.Label(
            left_panel,
            text="Manage patients, appointments\nand queues in one place.",
            font=("Arial", 11),
            fg="#DBEAFE",
            bg="#1E3A8A",
            justify="center"
        ).pack(pady=25)

        tk.Label(
            left_panel,
            text="MEDCARE MANAGEMENT PORTAL",
            font=("Arial", 9, "bold"),
            fg="#93C5FD",
            bg="#1E3A8A"
        ).pack(side="bottom", pady=35)

        # RIGHT LOGIN AREA
        right_panel = tk.Frame(
            main_frame,
            bg="#EFF6FF"
        )
        right_panel.pack(
            side="right",
            fill="both",
            expand=True
        )

        # LOGIN CARD
        card = tk.Frame(
            right_panel,
            bg="white",
            width=470,
            height=590,
            highlightbackground="#DBEAFE",
            highlightthickness=1
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        # LOGO
        logo_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "assets",
            "medcare_logo.png"
        )

        try:
            logo = Image.open(logo_path).convert("RGBA")
            logo.thumbnail((210, 125), Image.Resampling.LANCZOS)

            self.logo_image = ImageTk.PhotoImage(logo)

            tk.Label(
                card,
                image=self.logo_image,
                bg="white"
            ).pack(pady=(25, 5))

        except Exception as error:
            print("Logo loading error:", error)

            tk.Label(
                card,
                text="MEDCARE",
                font=("Arial", 25, "bold"),
                fg="#2563EB",
                bg="white"
            ).pack(pady=(35, 15))

        # WELCOME TEXT
        tk.Label(
            card,
            text="Welcome Back!",
            font=("Arial", 24, "bold"),
            fg="#1E293B",
            bg="white"
        ).pack(pady=(5, 5))

        tk.Label(
            card,
            text="Sign in to access your dashboard",
            font=("Arial", 10),
            fg="#64748B",
            bg="white"
        ).pack(pady=(0, 28))

        # USERNAME
        tk.Label(
            card,
            text="USERNAME",
            font=("Arial", 9, "bold"),
            fg="#334155",
            bg="white"
        ).pack(anchor="w", padx=48)

        self.username_entry = tk.Entry(
            card,
            font=("Arial", 12),
            bd=0,
            relief="flat",
            bg="#F1F5F9",
            fg="#1E293B",
            insertbackground="#2563EB"
        )
        self.username_entry.pack(
            fill="x",
            padx=45,
            pady=(8, 20),
            ipady=12
        )

        # PASSWORD
        tk.Label(
            card,
            text="PASSWORD",
            font=("Arial", 9, "bold"),
            fg="#334155",
            bg="white"
        ).pack(anchor="w", padx=48)

        self.password_entry = tk.Entry(
            card,
            font=("Arial", 12),
            show="*",
            bd=0,
            relief="flat",
            bg="#F1F5F9",
            fg="#1E293B",
            insertbackground="#2563EB"
        )
        self.password_entry.pack(
            fill="x",
            padx=45,
            pady=(8, 12),
            ipady=12
        )

        # OPTIONS
        options_frame = tk.Frame(card, bg="white")
        options_frame.pack(fill="x", padx=42, pady=(0, 22))

        tk.Checkbutton(
            options_frame,
            text="Remember username",
            variable=self.remember_var,
            font=("Arial", 9),
            fg="#475569",
            bg="white",
            activebackground="white",
            selectcolor="white",
            cursor="hand2"
        ).pack(side="left")

        tk.Checkbutton(
            options_frame,
            text="Show password",
            variable=self.show_password_var,
            command=self.toggle_password,
            font=("Arial", 9),
            fg="#475569",
            bg="white",
            activebackground="white",
            selectcolor="white",
            cursor="hand2"
        ).pack(side="right")

        # LOGIN BUTTON
        tk.Button(
            card,
            text="SIGN IN",
            font=("Arial", 12, "bold"),
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.login
        ).pack(
            fill="x",
            padx=45,
            ipady=13
        )

        # FORGOT PASSWORD
        tk.Button(
            card,
            text="Forgot Password?",
            font=("Arial", 9, "bold"),
            fg="#2563EB",
            bg="white",
            activebackground="white",
            activeforeground="#1D4ED8",
            relief="flat",
            cursor="hand2",
            command=self.forgot_password
        ).pack(pady=(13, 0))

        # FOOTER
        tk.Label(
            card,
            text="Secure Hospital Management System",
            font=("Arial", 9),
            fg="#94A3B8",
            bg="white"
        ).pack(side="bottom", pady=20)

        # LOAD REMEMBERED USERNAME
        self.load_username()

        if self.remember_var.get():
            self.password_entry.focus_set()
        else:
            self.username_entry.focus_set()

        # ENTER KEY LOGIN
        self.root.bind(
            "<Return>",
            lambda event: self.login()
        )

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Details",
                "Please enter username and password."
            )
            return

        user = login_user(username, password)

        if user:
            self.save_username(username)

            messagebox.showinfo(
                "Success",
                "Login successful!"
            )

            self.on_login_success(user)

        else:
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password."
            )


