

import tkinter as tk
from tkinter import ttk, messagebox

from backend.queue_service import (
    generate_token,
    get_queue,
    update_queue_status
)

from backend.database import get_connection


class QueueManagement:

    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("MedCare | Queue Management")
        self.window.geometry("1250x750")
        self.window.minsize(1050, 650)
        self.window.configure(bg="#F1F5F9")

        self.search_var = tk.StringVar()
        self.all_queue = []
        self.appointments = {}

        self.setup_style()
        self.create_ui()
        self.load_appointments()
        self.load_queue()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground="#1E293B",
            rowheight=36,
            fieldbackground="white",
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground="#1E293B",
            font=("Arial", 10, "bold"),
            padding=9
        )

        style.map(
            "Treeview",
            background=[("selected", "#BFDBFE")],
            foreground=[("selected", "#1E293B")]
        )

    def create_ui(self):

        header = tk.Frame(self.window, bg="#F1F5F9")
        header.pack(fill="x", padx=25, pady=(20, 10))

        tk.Label(
            header,
            text="Queue Management",
            font=("Arial", 24, "bold"),
            bg="#F1F5F9",
            fg="#0F172A"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Generate tokens and monitor patient queue status",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(anchor="w", pady=4)

        # Statistics

        stats = tk.Frame(self.window, bg="#F1F5F9")
        stats.pack(fill="x", padx=25, pady=10)

        self.total_label = self.create_stat_card(
            stats, "Total Patients", "#2563EB"
        )

        self.waiting_label = self.create_stat_card(
            stats, "Waiting", "#D97706"
        )

        self.progress_label = self.create_stat_card(
            stats, "In Progress", "#0891B2"
        )

        self.completed_label = self.create_stat_card(
            stats, "Completed", "#16A34A"
        )

        # Token generation

        form = tk.LabelFrame(
            self.window,
            text=" Generate Patient Token ",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#1E293B",
            padx=18,
            pady=16
        )
        form.pack(fill="x", padx=25, pady=10)

        tk.Label(
            form,
            text="Select Appointment",
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#334155"
        ).pack(side="left", padx=10)

        self.appointment_combo = ttk.Combobox(
            form,
            width=65,
            state="readonly",
            font=("Arial", 10)
        )
        self.appointment_combo.pack(
            side="left", padx=10, ipady=4
        )

        tk.Button(
            form,
            text="Generate Token",
            bg="#2563EB",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.generate
        ).pack(side="left", padx=10, ipadx=12, ipady=8)

        # Queue heading and search

        search_frame = tk.Frame(
            self.window, bg="#F1F5F9"
        )
        search_frame.pack(
            fill="x", padx=25, pady=(12, 8)
        )

        tk.Label(
            search_frame,
            text="Patient Queue",
            font=("Arial", 15, "bold"),
            bg="#F1F5F9",
            fg="#0F172A"
        ).pack(side="left")

        tk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=28,
            font=("Arial", 11),
            relief="solid",
            bd=1
        ).pack(side="right", padx=5, ipady=5)

        tk.Label(
            search_frame,
            text="Search:",
            font=("Arial", 10, "bold"),
            bg="#F1F5F9",
            fg="#334155"
        ).pack(side="right")

        self.search_var.trace_add(
            "write", self.search_queue
        )

        # Queue table

        table_frame = tk.Frame(
            self.window, bg="white"
        )
        table_frame.pack(
            fill="both", expand=True,
            padx=25, pady=8
        )

        columns = (
            "ID",
            "Token",
            "Patient",
            "Doctor",
            "Specialization",
            "Department",
            "Status"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        widths = {
            "ID": 55,
            "Token": 75,
            "Patient": 145,
            "Doctor": 140,
            "Specialization": 145,
            "Department": 145,
            "Status": 115
        }

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.table.pack(
            side="top", fill="both", expand=True
        )

        horizontal_scroll.pack(
            side="bottom", fill="x"
        )

        vertical_scroll.pack(
            side="right", fill="y"
        )

        # Status buttons

        buttons = tk.Frame(
            self.window, bg="#F1F5F9"
        )
        buttons.pack(fill="x", padx=25, pady=12)

        self.create_button(
            buttons,
            "Mark In Progress",
            "#0891B2",
            lambda: self.update_status("In Progress")
        )

        self.create_button(
            buttons,
            "Mark Completed",
            "#16A34A",
            lambda: self.update_status("Completed")
        )

        self.create_button(
            buttons,
            "Refresh Queue",
            "#64748B",
            self.refresh
        )

    def create_stat_card(self, parent, title, color):

        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=6
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(pady=(10, 4))

        value = tk.Label(
            card,
            text="0",
            font=("Arial", 23, "bold"),
            bg="white",
            fg=color
        )

        value.pack(pady=(0, 10))

        return value

    def create_button(self, parent, text, color, command):

        tk.Button(
            parent,
            text=text,
            font=("Arial", 10, "bold"),
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            relief="flat",
            width=19,
            pady=9,
            cursor="hand2",
            command=command
        ).pack(side="left", padx=(0, 10))

    def load_appointments(self):

        conn = get_connection()

        try:
            rows = conn.execute("""
                SELECT
                    appointments.id,
                    patients.name AS patient_name,
                    doctors.name AS doctor_name,
                    doctors.specialization AS specialization,
                    departments.department_name AS department_name,
                    appointments.appointment_date,
                    appointments.appointment_time
                FROM appointments
                JOIN patients
                    ON appointments.patient_id = patients.id
                JOIN doctors
                    ON appointments.doctor_id = doctors.id
                LEFT JOIN departments
                    ON doctors.department_id = departments.id
                WHERE appointments.status = 'Scheduled'
                ORDER BY appointments.appointment_date,
                         appointments.appointment_time
            """).fetchall()

            self.appointments = {}

            for row in rows:
                display = (
                    f"{row['id']} - {row['patient_name']} - "
                    f"{row['doctor_name']} - "
                    f"{row['department_name'] or 'Not Assigned'} - "
                    f"{row['appointment_date']} "
                    f"{row['appointment_time']}"
                )

                self.appointments[display] = row["id"]

            self.appointment_combo["values"] = list(
                self.appointments.keys()
            )

        finally:
            conn.close()

    def generate(self):

        appointment = self.appointment_combo.get()

        if not appointment:
            messagebox.showwarning(
                "Select Appointment",
                "Please select an appointment."
            )
            return

        appointment_id = self.appointments[appointment]

        token = generate_token(appointment_id)

        if token is None:
            messagebox.showwarning(
                "Token Not Generated",
                "Appointment not found or token already exists."
            )
            return

        messagebox.showinfo(
            "Token Generated",
            f"Patient token number: {token}"
        )

        self.load_appointments()
        self.load_queue()

    def load_queue(self):

        self.all_queue = get_queue()

        self.display_queue(self.all_queue)
        self.update_statistics()

    def display_queue(self, queue_items):

        for item in self.table.get_children():
            self.table.delete(item)

        for item in queue_items:
            self.table.insert(
                "",
                "end",
                values=(
                    item["id"],
                    item["token_number"],
                    item["patient_name"],
                    item["doctor_name"],
                    item["doctor_specialization"] or "",
                    item["department_name"] or "",
                    item["status"]
                )
            )

    def update_statistics(self):

        total = len(self.all_queue)

        waiting = sum(
            1 for item in self.all_queue
            if item["status"] == "Waiting"
        )

        progress = sum(
            1 for item in self.all_queue
            if item["status"] == "In Progress"
        )

        completed = sum(
            1 for item in self.all_queue
            if item["status"] == "Completed"
        )

        self.total_label.config(text=str(total))
        self.waiting_label.config(text=str(waiting))
        self.progress_label.config(text=str(progress))
        self.completed_label.config(text=str(completed))

    def search_queue(self, *args):

        search_text = self.search_var.get().strip().lower()

        filtered = [
            item for item in self.all_queue
            if any(
                search_text in str(item[key] or "").lower()
                for key in (
                    "token_number",
                    "patient_name",
                    "doctor_name",
                    "doctor_specialization",
                    "department_name",
                    "status"
                )
            )
        ]

        self.display_queue(filtered)

    def update_status(self, status):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Patient",
                "Please select a queue patient first."
            )
            return

        values = self.table.item(
            selected[0], "values"
        )

        queue_id = values[0]

        if update_queue_status(queue_id, status):

            messagebox.showinfo(
                "Success",
                f"Queue status changed to {status}."
            )

            self.load_queue()

        else:
            messagebox.showerror(
                "Error",
                "Unable to update queue status."
            )

    def refresh(self):

        self.load_appointments()
        self.load_queue()

        messagebox.showinfo(
            "Refresh",
            "Queue refreshed successfully!"
        )
