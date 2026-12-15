
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from backend.database import get_connection
from backend.appointment_service import (
    add_appointment,
    get_all_appointments,
    update_appointment,
    delete_appointment
)


class AppointmentManagement:

    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("MedCare | Appointment Management")
        self.window.geometry("1350x850")
        self.window.minsize(1100, 700)
        self.window.configure(bg="#F1F5F9")

        self.selected_id = None
        self.search_var = tk.StringVar()
        self.all_appointments = []
        self.patients = {}
        self.doctors = {}

        self.setup_style()
        self.create_ui()
        self.load_patients()
        self.load_doctors()
        self.load_appointments()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground="#1E293B",
            rowheight=38,
            fieldbackground="white",
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground="#1E293B",
            font=("Arial", 10, "bold"),
            padding=10
        )

        style.map(
            "Treeview",
            background=[("selected", "#BFDBFE")],
            foreground=[("selected", "#1E293B")]
        )

        style.configure(
            "TCombobox",
            padding=7,
            font=("Arial", 10)
        )

    def create_ui(self):

        # Header
        header = tk.Frame(self.window, bg="#F1F5F9")
        header.pack(fill="x", padx=30, pady=(22, 12))

        tk.Label(
            header,
            text="Appointment Management",
            font=("Arial", 25, "bold"),
            bg="#F1F5F9",
            fg="#0F172A"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Book, update and track patient appointments",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(anchor="w", pady=(5, 0))

        # Appointment count card
        count_card = tk.Frame(
            self.window,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        count_card.pack(
            fill="x", padx=30, pady=(5, 12)
        )

        count_content = tk.Frame(count_card, bg="white")
        count_content.pack(
            fill="x", padx=20, pady=13
        )

        tk.Label(
            count_content,
            text="TOTAL APPOINTMENTS",
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w")

        self.count_label = tk.Label(
            count_content,
            text="0",
            font=("Arial", 23, "bold"),
            bg="white",
            fg="#2563EB"
        )
        self.count_label.pack(anchor="w", pady=(3, 0))

        # Form
        form = tk.LabelFrame(
            self.window,
            text="  Appointment Information  ",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#1E293B",
            padx=20,
            pady=15,
            relief="solid",
            bd=1
        )
        form.pack(
            fill="x", padx=30, pady=10
        )

        labels = [
            ("Patient", 0, 0),
            ("Doctor", 0, 2),
            ("Appointment Date", 1, 0),
            ("Appointment Time", 1, 2),
            ("Status", 2, 0)
        ]

        for label, row, col in labels:
            tk.Label(
                form,
                text=label,
                font=("Arial", 10, "bold"),
                bg="white",
                fg="#334155"
            ).grid(
                row=row,
                column=col,
                padx=10,
                pady=11,
                sticky="w"
            )

        self.patient_combo = ttk.Combobox(
            form,
            width=34,
            state="readonly"
        )
        self.patient_combo.grid(
            row=0, column=1, padx=10, pady=11, sticky="ew"
        )

        self.doctor_combo = ttk.Combobox(
            form,
            width=43,
            state="readonly"
        )
        self.doctor_combo.grid(
            row=0, column=3, padx=10, pady=11, sticky="ew"
        )

        self.date_entry = tk.Entry(
            form,
            width=36,
            font=("Arial", 11),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#CBD5E1",
            highlightcolor="#2563EB"
        )
        self.date_entry.grid(
            row=1, column=1, padx=10, pady=11, sticky="ew"
        )
        self.date_entry.insert(
            0, datetime.today().strftime("%Y-%m-%d")
        )

        self.time_entry = tk.Entry(
            form,
            width=36,
            font=("Arial", 11),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#CBD5E1",
            highlightcolor="#2563EB"
        )
        self.time_entry.grid(
            row=1, column=3, padx=10, pady=11, sticky="ew"
        )

        self.status_combo = ttk.Combobox(
            form,
            values=["Scheduled", "Completed", "Cancelled"],
            state="readonly",
            width=34
        )
        self.status_combo.grid(
            row=2, column=1, padx=10, pady=11, sticky="ew"
        )
        self.status_combo.set("Scheduled")

        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        tk.Label(
            form,
            text="Date: YYYY-MM-DD  |  Time: HH:MM (24-hour format)",
            font=("Arial", 9),
            bg="white",
            fg="#64748B"
        ).grid(
            row=2, column=2, columnspan=2,
            sticky="w", padx=10
        )

        # Buttons
        buttons = tk.Frame(self.window, bg="#F1F5F9")
        buttons.pack(fill="x", padx=30, pady=12)

        self.create_button(
            buttons, "Book Appointment",
            "#2563EB", self.add
        )
        self.create_button(
            buttons, "Update",
            "#0891B2", self.update
        )
        self.create_button(
            buttons, "Delete",
            "#DC2626", self.delete
        )
        self.create_button(
            buttons, "Clear",
            "#64748B", self.clear
        )

        # Search and records heading
        search_frame = tk.Frame(
            self.window, bg="#F1F5F9"
        )
        search_frame.pack(
            fill="x", padx=30, pady=(12, 10)
        )

        tk.Label(
            search_frame,
            text="Appointment Records",
            font=("Arial", 16, "bold"),
            bg="#F1F5F9",
            fg="#0F172A"
        ).pack(side="left")

        tk.Label(
            search_frame,
            text="Search:",
            font=("Arial", 10, "bold"),
            bg="#F1F5F9",
            fg="#334155"
        ).pack(side="right", padx=(10, 5))

        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=30,
            font=("Arial", 11),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#CBD5E1",
            highlightcolor="#2563EB"
        )
        search_entry.pack(
            side="right", ipady=6
        )

        self.search_var.trace_add(
            "write", self.search_appointments
        )

        # Table
        table_frame = tk.Frame(
            self.window,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(5, 22)
        )

        columns = (
            "ID", "Patient", "Doctor",
            "Specialization", "Department",
            "Date", "Time", "Status"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        widths = {
            "ID": 55,
            "Patient": 155,
            "Doctor": 150,
            "Specialization": 150,
            "Department": 145,
            "Date": 115,
            "Time": 90,
            "Status": 110
        }

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=widths[column],
                minwidth=60,
                anchor="center"
            )

        self.table.tag_configure(
            "even",
            background="#FFFFFF"
        )
        self.table.tag_configure(
            "odd",
            background="#F8FAFC"
        )
        self.table.tag_configure(
            "Scheduled",
            foreground="#2563EB"
        )
        self.table.tag_configure(
            "Completed",
            foreground="#15803D"
        )
        self.table.tag_configure(
            "Cancelled",
            foreground="#DC2626"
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
            side="left", fill="both", expand=True
        )
        vertical_scroll.pack(side="right", fill="y")
        horizontal_scroll.pack(side="bottom", fill="x")

        self.table.bind(
            "<<TreeviewSelect>>",
            self.select_appointment
        )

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
            width=18,
            pady=10,
            cursor="hand2",
            command=command
        ).pack(side="left", padx=(0, 12))

    def load_patients(self):

        conn = get_connection()

        try:
            rows = conn.execute("""
                SELECT id, name
                FROM patients
                ORDER BY name
            """).fetchall()

            self.patients = {
                f"{row['id']} - {row['name']}": row["id"]
                for row in rows
            }

            self.patient_combo["values"] = list(
                self.patients.keys()
            )

        finally:
            conn.close()

    def load_doctors(self):

        conn = get_connection()

        try:
            rows = conn.execute("""
                SELECT
                    doctors.id,
                    doctors.name,
                    doctors.specialization,
                    departments.department_name
                FROM doctors
                LEFT JOIN departments
                    ON doctors.department_id = departments.id
                WHERE doctors.availability = 'Available'
                ORDER BY doctors.name
            """).fetchall()

            self.doctors = {}

            for row in rows:
                department = (
                    row["department_name"] or "Not Assigned"
                )
                specialization = (
                    row["specialization"] or "Not Specified"
                )

                display = (
                    f"{row['id']} - {row['name']} | "
                    f"{specialization} | {department}"
                )

                self.doctors[display] = row["id"]

            self.doctor_combo["values"] = list(
                self.doctors.keys()
            )

        finally:
            conn.close()

    def get_form_values(self):

        patient = self.patient_combo.get()
        doctor = self.doctor_combo.get()
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()
        status = self.status_combo.get()

        if not patient or not doctor or not date or not time or not status:
            messagebox.showwarning(
                "Missing Details",
                "Please fill in all appointment details."
            )
            return None

        try:
            datetime.strptime(date, "%Y-%m-%d")
            datetime.strptime(time, "%H:%M")

        except ValueError:
            messagebox.showerror(
                "Invalid Date or Time",
                "Enter date as YYYY-MM-DD and time as HH:MM."
            )
            return None

        return (
            self.patients[patient],
            self.doctors[doctor],
            date,
            time,
            status
        )

    def add(self):

        values = self.get_form_values()

        if not values:
            return

        patient_id, doctor_id, date, time, status = values

        if add_appointment(
            patient_id, doctor_id, date, time
        ):
            appointment_id = self.get_latest_appointment_id()

            if status != "Scheduled":
                update_appointment(
                    appointment_id,
                    patient_id,
                    doctor_id,
                    date,
                    time,
                    status
                )

            messagebox.showinfo(
                "Success",
                "Appointment booked successfully!"
            )

            self.clear()
            self.load_appointments()

        else:
            messagebox.showerror(
                "Error",
                "Unable to book appointment."
            )

    def get_latest_appointment_id(self):

        conn = get_connection()

        try:
            row = conn.execute("""
                SELECT MAX(id) AS id
                FROM appointments
            """).fetchone()

            return row["id"]

        finally:
            conn.close()

    def load_appointments(self):

        self.all_appointments = get_all_appointments()

        self.count_label.config(
            text=str(len(self.all_appointments))
        )

        self.display_appointments(
            self.all_appointments
        )

    def display_appointments(self, appointments):

        for item in self.table.get_children():
            self.table.delete(item)

        for index, appointment in enumerate(appointments):

            status = appointment["status"] or "Scheduled"
            row_tag = "even" if index % 2 == 0 else "odd"

            self.table.insert(
                "",
                "end",
                values=(
                    appointment["id"],
                    appointment["patient_name"],
                    appointment["doctor_name"],
                    appointment["doctor_specialization"] or "",
                    appointment["department_name"] or "",
                    appointment["appointment_date"],
                    appointment["appointment_time"],
                    status
                ),
                tags=(row_tag, status)
            )

    def search_appointments(self, *args):

        search_text = self.search_var.get().strip().lower()

        filtered = [
            appointment
            for appointment in self.all_appointments
            if any(
                search_text in str(appointment[key] or "").lower()
                for key in (
                    "id",
                    "patient_name",
                    "doctor_name",
                    "doctor_specialization",
                    "department_name",
                    "appointment_date",
                    "appointment_time",
                    "status"
                )
            )
        ]

        self.display_appointments(filtered)

    def select_appointment(self, event):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(
            selected[0], "values"
        )

        self.selected_id = int(values[0])

        appointment = next(
            (
                item for item in self.all_appointments
                if item["id"] == self.selected_id
            ),
            None
        )

        if not appointment:
            return

        patient_id = appointment["patient_id"]
        doctor_id = appointment["doctor_id"]

        patient_key = next(
            (
                key for key, value in self.patients.items()
                if value == patient_id
            ),
            ""
        )

        doctor_key = next(
            (
                key for key, value in self.doctors.items()
                if value == doctor_id
            ),
            ""
        )

        self.patient_combo.set(patient_key)
        self.doctor_combo.set(doctor_key)

        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(
            0, appointment["appointment_date"]
        )

        self.time_entry.delete(0, tk.END)
        self.time_entry.insert(
            0, appointment["appointment_time"]
        )

        self.status_combo.set(appointment["status"])

    def update(self):

        if not self.selected_id:
            messagebox.showwarning(
                "Select Appointment",
                "Select an appointment first."
            )
            return

        values = self.get_form_values()

        if not values:
            return

        if update_appointment(self.selected_id, *values):
            messagebox.showinfo(
                "Success",
                "Appointment updated successfully!"
            )

            self.clear()
            self.load_appointments()

        else:
            messagebox.showerror(
                "Error",
                "Unable to update appointment."
            )

    def delete(self):

        if not self.selected_id:
            messagebox.showwarning(
                "Select Appointment",
                "Select an appointment first."
            )
            return

        if messagebox.askyesno(
            "Confirm Delete",
            "Delete this appointment?"
        ):

            if delete_appointment(self.selected_id):
                messagebox.showinfo(
                    "Success",
                    "Appointment deleted successfully!"
                )

                self.clear()
                self.load_appointments()

            else:
                messagebox.showerror(
                    "Error",
                    "Unable to delete appointment. "
                    "Remove its queue entry first."
                )

    def clear(self):

        self.patient_combo.set("")
        self.doctor_combo.set("")

        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(
            0, datetime.today().strftime("%Y-%m-%d")
        )

        self.time_entry.delete(0, tk.END)
        self.status_combo.set("Scheduled")

        self.selected_id = None

        self.table.selection_remove(
            self.table.selection()
        )
