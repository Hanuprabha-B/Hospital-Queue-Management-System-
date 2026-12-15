
import tkinter as tk
from tkinter import ttk, messagebox

from backend.doctor_service import (
    add_doctor,
    get_all_doctors,
    update_doctor,
    delete_doctor
)
from backend.database import get_connection


class DoctorManagement:

    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("MedCare | Doctor Management")
        self.window.geometry("1350x850")
        self.window.minsize(1100, 750)
        self.window.configure(bg="#F1F5F9")

        self.selected_id = None
        self.search_var = tk.StringVar()
        self.all_doctors = []
        self.departments = {}

        self.setup_style()
        self.create_ui()
        self.load_departments()
        self.load_doctors()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground="#1E293B",
            rowheight=38,
            fieldbackground="white",
            font=("Arial", 10),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground="#1E293B",
            font=("Arial", 10, "bold"),
            padding=11,
            relief="flat"
        )

        style.map(
            "Treeview",
            background=[("selected", "#BFDBFE")],
            foreground=[("selected", "#1E293B")]
        )

        style.configure(
            "Doctor.TCombobox",
            padding=7,
            font=("Arial", 10)
        )

    def create_ui(self):

        # HEADER
        header = tk.Frame(self.window, bg="#F1F5F9")
        header.pack(fill="x", padx=30, pady=(22, 12))

        tk.Label(
            header,
            text="Doctor Management",
            font=("Arial", 25, "bold"),
            bg="#F1F5F9",
            fg="#0F172A"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Register, update and manage doctor information",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(anchor="w", pady=5)

        # DOCTOR COUNT
        count_card = tk.Frame(
            self.window,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        count_card.pack(fill="x", padx=30, pady=(3, 12))

        count_inner = tk.Frame(count_card, bg="white")
        count_inner.pack(fill="x", padx=20, pady=12)

        tk.Label(
            count_inner,
            text="TOTAL REGISTERED DOCTORS",
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w")

        self.doctor_count_label = tk.Label(
            count_inner,
            text="0",
            font=("Arial", 23, "bold"),
            bg="white",
            fg="#2563EB"
        )
        self.doctor_count_label.pack(anchor="w", pady=(3, 0))

        # REGISTRATION FORM
        form = tk.LabelFrame(
            self.window,
            text="  Doctor Registration / Update  ",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#1E293B",
            padx=20,
            pady=13,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        form.pack(fill="x", padx=30, pady=8)

        self.name_entry = self.add_entry(
            form, "Doctor Name", 0, 0
        )

        self.qualification_entry = self.add_entry(
            form, "Qualification", 0, 2
        )

        self.specialization_entry = self.add_entry(
            form, "Specialization", 0, 4
        )

        self.department_combo = self.add_combo(
            form, "Department", 1, 0
        )

        self.experience_entry = self.add_entry(
            form, "Experience (Years)", 1, 2
        )

        self.fee_entry = self.add_entry(
            form, "Consultation Fee (₹)", 1, 4
        )

        self.days_entry = self.add_entry(
            form, "Available Days", 2, 0
        )

        self.time_entry = self.add_entry(
            form, "Available Time", 2, 2
        )

        self.contact_entry = self.add_entry(
            form, "Contact Number", 2, 4
        )

        self.availability_combo = self.add_combo(
            form,
            "Availability Status",
            3,
            0,
            ["Available", "Unavailable"]
        )
        self.availability_combo.set("Available")

        for col in (1, 3, 5):
            form.grid_columnconfigure(col, weight=1)

        # ACTION BUTTONS
        buttons = tk.Frame(self.window, bg="#F1F5F9")
        buttons.pack(fill="x", padx=30, pady=10)

        self.create_button(
            buttons, "＋ Add Doctor",
            "#2563EB", self.add
        )

        self.create_button(
            buttons, "✎ Update",
            "#0891B2", self.update
        )

        self.create_button(
            buttons, "✖ Delete",
            "#DC2626", self.delete
        )

        self.create_button(
            buttons, "↻ Clear",
            "#64748B", self.clear
        )

        # RECORDS HEADER AND SEARCH
        search_frame = tk.Frame(
            self.window,
            bg="#F1F5F9"
        )
        search_frame.pack(
            fill="x",
            padx=30,
            pady=(12, 8)
        )

        tk.Label(
            search_frame,
            text="Doctor Records",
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
            bg="white"
        )
        search_entry.pack(side="right", ipady=6)

        self.search_var.trace_add(
            "write", self.search_doctors
        )

        # DOCTOR TABLE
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
            "ID",
            "Name",
            "Qualification",
            "Specialization",
            "Department",
            "Experience",
            "Fee",
            "Availability"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        widths = {
            "ID": 55,
            "Name": 160,
            "Qualification": 140,
            "Specialization": 155,
            "Department": 145,
            "Experience": 100,
            "Fee": 100,
            "Availability": 120
        }

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=widths[column],
                minwidth=65,
                anchor="center"
            )

        self.table.tag_configure(
            "even",
            background="#FFFFFF"
        )

        self.table.tag_configure(
            "odd",
            background="#F1F5F9"
        )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.table.pack(
            side="top",
            fill="both",
            expand=True
        )

        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")

        self.table.bind(
            "<<TreeviewSelect>>",
            self.select_doctor
        )

    def add_entry(self, parent, label, row, col):

        tk.Label(
            parent,
            text=label,
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#334155"
        ).grid(
            row=row,
            column=col,
            padx=9,
            pady=10,
            sticky="w"
        )

        entry = tk.Entry(
            parent,
            font=("Arial", 10),
            bd=1,
            relief="solid",
            bg="#F8FAFC",
            fg="#1E293B"
        )

        entry.grid(
            row=row,
            column=col + 1,
            padx=9,
            pady=10,
            sticky="ew",
            ipady=6
        )

        return entry

    def add_combo(
        self, parent, label, row, col, values=None
    ):

        tk.Label(
            parent,
            text=label,
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#334155"
        ).grid(
            row=row,
            column=col,
            padx=9,
            pady=10,
            sticky="w"
        )

        combo = ttk.Combobox(
            parent,
            width=23,
            state="readonly",
            font=("Arial", 10),
            style="Doctor.TCombobox",
            values=values or []
        )

        combo.grid(
            row=row,
            column=col + 1,
            padx=9,
            pady=10,
            sticky="ew"
        )

        return combo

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
            bd=0,
            width=16,
            pady=10,
            cursor="hand2",
            command=command
        ).pack(side="left", padx=(0, 12))

    def load_departments(self):

        conn = get_connection()

        try:
            departments = conn.execute(
                "SELECT * FROM departments ORDER BY department_name"
            ).fetchall()

            self.departments = {
                row["department_name"]: row["id"]
                for row in departments
            }

            self.department_combo["values"] = list(
                self.departments.keys()
            )

        finally:
            conn.close()

    def get_form_data(self):

        name = self.name_entry.get().strip()
        qualification = self.qualification_entry.get().strip()
        specialization = self.specialization_entry.get().strip()
        department = self.department_combo.get()
        experience = self.experience_entry.get().strip()
        fee = self.fee_entry.get().strip()
        days = self.days_entry.get().strip()
        time = self.time_entry.get().strip()
        contact = self.contact_entry.get().strip()
        availability = self.availability_combo.get()

        if not name or not department:
            messagebox.showwarning(
                "Missing Details",
                "Doctor Name and Department are required.",
                parent=self.window
            )
            return None

        if experience:
            try:
                experience = int(experience)

                if experience < 0:
                    raise ValueError

            except ValueError:
                messagebox.showwarning(
                    "Invalid Experience",
                    "Enter a valid non-negative number of years.",
                    parent=self.window
                )
                return None
        else:
            experience = None

        if fee:
            try:
                fee = float(fee)

                if fee < 0:
                    raise ValueError

            except ValueError:
                messagebox.showwarning(
                    "Invalid Fee",
                    "Enter a valid non-negative consultation fee.",
                    parent=self.window
                )
                return None
        else:
            fee = None

        return (
            name,
            specialization,
            self.departments[department],
            qualification,
            experience,
            fee,
            days,
            time,
            contact,
            availability
        )

    def add(self):

        data = self.get_form_data()

        if data is None:
            return

        if add_doctor(*data[:9], availability=data[9]):

            messagebox.showinfo(
                "Success",
                "Doctor added successfully!",
                parent=self.window
            )

            self.clear()
            self.load_doctors()

        else:
            messagebox.showerror(
                "Error",
                "Unable to add doctor.",
                parent=self.window
            )

    def load_doctors(self):

        self.all_doctors = get_all_doctors()

        self.display_doctors(self.all_doctors)

        self.doctor_count_label.config(
            text=str(len(self.all_doctors))
        )

    def display_doctors(self, doctors):

        for item in self.table.get_children():
            self.table.delete(item)

        for index, doctor in enumerate(doctors):

            self.table.insert(
                "",
                "end",
                iid=str(doctor["id"]),
                values=(
                    doctor["id"],
                    doctor["name"],
                    doctor["qualification"] or "",
                    doctor["specialization"] or "",
                    doctor["department_name"] or "",
                    doctor["experience"] or "",
                    doctor["consultation_fee"] or "",
                    doctor["availability"] or ""
                ),
                tags=("even" if index % 2 == 0 else "odd",)
            )

    def search_doctors(self, *args):

        search_text = self.search_var.get().strip().lower()

        filtered = [
            doctor for doctor in self.all_doctors
            if any(
                search_text in str(doctor[key] or "").lower()
                for key in (
                    "id",
                    "name",
                    "qualification",
                    "specialization",
                    "department_name",
                    "experience",
                    "consultation_fee",
                    "available_days",
                    "contact_number"
                )
            )
        ]

        self.display_doctors(filtered)

    def select_doctor(self, event):

        selected = self.table.selection()

        if not selected:
            return

        self.selected_id = int(selected[0])

        doctor = next(
            (
                d for d in self.all_doctors
                if d["id"] == self.selected_id
            ),
            None
        )

        if doctor is None:
            return

        self.set_entry(self.name_entry, doctor["name"])

        self.set_entry(
            self.qualification_entry,
            doctor["qualification"]
        )

        self.set_entry(
            self.specialization_entry,
            doctor["specialization"]
        )

        self.department_combo.set(
            doctor["department_name"] or ""
        )

        self.set_entry(
            self.experience_entry,
            doctor["experience"]
        )

        self.set_entry(
            self.fee_entry,
            doctor["consultation_fee"]
        )

        self.set_entry(
            self.days_entry,
            doctor["available_days"]
        )

        self.set_entry(
            self.time_entry,
            doctor["available_time"]
        )

        self.set_entry(
            self.contact_entry,
            doctor["contact_number"]
        )

        self.availability_combo.set(
            doctor["availability"] or "Available"
        )

    def set_entry(self, entry, value):

        entry.delete(0, tk.END)

        if value is not None:
            entry.insert(0, str(value))

    def update(self):

        if not self.selected_id:
            messagebox.showwarning(
                "Select Doctor",
                "Select a doctor first.",
                parent=self.window
            )
            return

        data = self.get_form_data()

        if data is None:
            return

        if update_doctor(
            self.selected_id,
            data[0],
            data[1],
            data[2],
            data[9],
            data[3],
            data[4],
            data[5],
            data[6],
            data[7],
            data[8]
        ):

            messagebox.showinfo(
                "Success",
                "Doctor updated successfully!",
                parent=self.window
            )

            self.clear()
            self.load_doctors()

        else:
            messagebox.showerror(
                "Error",
                "Unable to update doctor.",
                parent=self.window
            )

    def delete(self):

        if not self.selected_id:
            messagebox.showwarning(
                "Select Doctor",
                "Select a doctor first.",
                parent=self.window
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this doctor?",
            parent=self.window
        )

        if confirm:

            if delete_doctor(self.selected_id):

                messagebox.showinfo(
                    "Success",
                    "Doctor deleted successfully!",
                    parent=self.window
                )

                self.clear()
                self.load_doctors()

            else:
                messagebox.showerror(
                    "Error",
                    "Unable to delete doctor. Check linked appointments.",
                    parent=self.window
                )

    def clear(self):

        for entry in (
            self.name_entry,
            self.qualification_entry,
            self.specialization_entry,
            self.experience_entry,
            self.fee_entry,
            self.days_entry,
            self.time_entry,
            self.contact_entry
        ):
            entry.delete(0, tk.END)

        self.department_combo.set("")
        self.availability_combo.set("Available")

        self.selected_id = None

        self.table.selection_remove(
            self.table.selection()
        )
