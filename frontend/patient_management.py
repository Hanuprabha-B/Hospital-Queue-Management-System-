
import tkinter as tk
from tkinter import ttk, messagebox

from backend.patient_service import (
    add_patient,
    get_all_patients,
    update_patient,
    delete_patient
)


class PatientManagement:

    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("MedCare | Patient Management")
        self.window.geometry("1200x750")
        self.window.minsize(1000, 650)
        self.window.configure(bg="#F1F5F9")

        self.selected_id = None
        self.search_var = tk.StringVar()
        self.all_patients = []

        self.setup_style()
        self.create_ui()
        self.load_patients()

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
            padding=12,
            relief="flat"
        )

        style.map(
            "Treeview",
            background=[("selected", "#BFDBFE")],
            foreground=[("selected", "#1E293B")]
        )

        style.configure(
            "Patient.TCombobox",
            padding=8,
            font=("Arial", 10)
        )

    def create_ui(self):

        # HEADER
        header = tk.Frame(self.window, bg="#F1F5F9")
        header.pack(fill="x", padx=30, pady=(22, 12))

        tk.Label(
            header,
            text="Patient Management",
            font=("Arial", 25, "bold"),
            bg="#F1F5F9",
            fg="#0F172A"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Register, update and manage patient information",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(anchor="w", pady=5)

        # PATIENT COUNT CARD
        count_card = tk.Frame(
            self.window,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        count_card.pack(fill="x", padx=30, pady=(5, 12))

        count_inner = tk.Frame(count_card, bg="white")
        count_inner.pack(fill="x", padx=20, pady=13)

        tk.Label(
            count_inner,
            text="TOTAL REGISTERED PATIENTS",
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w")

        self.patient_count_label = tk.Label(
            count_inner,
            text="0",
            font=("Arial", 23, "bold"),
            bg="white",
            fg="#2563EB"
        )
        self.patient_count_label.pack(anchor="w", pady=(3, 0))

        # REGISTRATION FORM
        form = tk.LabelFrame(
            self.window,
            text="  Patient Registration / Update  ",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#1E293B",
            padx=22,
            pady=15,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        form.pack(fill="x", padx=30, pady=8)

        self.entries = {}

        fields = ["Name", "Age", "Gender", "Phone", "Address"]

        for index, field in enumerate(fields):

            row = index // 2
            col = (index % 2) * 2

            tk.Label(
                form,
                text=field,
                font=("Arial", 10, "bold"),
                bg="white",
                fg="#334155"
            ).grid(
                row=row,
                column=col,
                padx=(10, 15),
                pady=12,
                sticky="w"
            )

            if field == "Gender":
                entry = ttk.Combobox(
                    form,
                    values=["Male", "Female", "Other"],
                    state="readonly",
                    width=30,
                    style="Patient.TCombobox"
                )
            else:
                entry = tk.Entry(
                    form,
                    font=("Arial", 11),
                    relief="solid",
                    bd=1,
                    bg="#F8FAFC",
                    fg="#1E293B"
                )

            entry.grid(
                row=row,
                column=col + 1,
                padx=10,
                pady=10,
                sticky="ew",
                ipady=5
            )

            self.entries[field] = entry

        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        # ACTION BUTTONS
        buttons = tk.Frame(self.window, bg="#F1F5F9")
        buttons.pack(fill="x", padx=30, pady=12)

        self.create_button(
            buttons, "＋ Add Patient",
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

        # RECORDS HEADER
        search_frame = tk.Frame(self.window, bg="#F1F5F9")
        search_frame.pack(fill="x", padx=30, pady=(12, 8))

        tk.Label(
            search_frame,
            text="Patient Records",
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
            font=("Arial", 11),
            width=27,
            relief="solid",
            bd=1,
            bg="white"
        )
        search_entry.pack(
            side="right",
            ipady=6
        )

        self.search_var.trace_add(
            "write",
            self.search_patients
        )

        # TABLE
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
            "ID", "Name", "Age",
            "Gender", "Phone", "Address"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        widths = {
            "ID": 65,
            "Name": 180,
            "Age": 70,
            "Gender": 100,
            "Phone": 145,
            "Address": 350
        }

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=widths[column],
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

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.table.pack(
            side="top",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        horizontal_scrollbar.pack(
            side="bottom",
            fill="x"
        )

        self.table.bind(
            "<<TreeviewSelect>>",
            self.select_patient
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
            bd=0,
            width=16,
            pady=10,
            cursor="hand2",
            command=command
        ).pack(side="left", padx=(0, 12))

    def get_values(self):

        return [
            self.entries[field].get().strip()
            for field in [
                "Name", "Age", "Gender",
                "Phone", "Address"
            ]
        ]

    def add(self):

        name, age, gender, phone, address = self.get_values()

        if not name or not age:
            messagebox.showwarning(
                "Missing Details",
                "Name and age are required.",
                parent=self.window
            )
            return

        try:
            age = int(age)

            if age <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Age",
                "Enter a valid age.",
                parent=self.window
            )
            return

        if add_patient(name, age, gender, phone, address):

            messagebox.showinfo(
                "Success",
                "Patient added successfully!",
                parent=self.window
            )

            self.clear()
            self.load_patients()

        else:
            messagebox.showerror(
                "Error",
                "Unable to add patient.",
                parent=self.window
            )

    def load_patients(self):

        self.all_patients = get_all_patients()

        self.display_patients(self.all_patients)

        self.patient_count_label.config(
            text=str(len(self.all_patients))
        )

    def display_patients(self, patients):

        for item in self.table.get_children():
            self.table.delete(item)

        for index, patient in enumerate(patients):

            self.table.insert(
                "",
                "end",
                values=(
                    patient["id"],
                    patient["name"],
                    patient["age"],
                    patient["gender"],
                    patient["phone"],
                    patient["address"]
                ),
                tags=("even" if index % 2 == 0 else "odd",)
            )

    def search_patients(self, *args):

        search_text = self.search_var.get().strip().lower()

        filtered = [
            patient for patient in self.all_patients
            if search_text in str(patient["id"]).lower()
            or search_text in str(patient["name"]).lower()
            or search_text in str(patient["phone"]).lower()
        ]

        self.display_patients(filtered)

    def select_patient(self, event):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(
            selected[0], "values"
        )

        self.selected_id = values[0]

        fields = [
            "Name", "Age", "Gender",
            "Phone", "Address"
        ]

        for field, value in zip(fields, values[1:]):

            self.entries[field].delete(0, tk.END)

            self.entries[field].insert(
                0, value or ""
            )

    def update(self):

        if not self.selected_id:
            messagebox.showwarning(
                "Select Patient",
                "Select a patient first.",
                parent=self.window
            )
            return

        name, age, gender, phone, address = self.get_values()

        try:
            age = int(age)

            if age <= 0 or not name:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Details",
                "Enter a valid name and age.",
                parent=self.window
            )
            return

        if update_patient(
            self.selected_id,
            name,
            age,
            gender,
            phone,
            address
        ):

            messagebox.showinfo(
                "Success",
                "Patient updated successfully!",
                parent=self.window
            )

            self.clear()
            self.load_patients()

        else:
            messagebox.showerror(
                "Error",
                "Unable to update patient.",
                parent=self.window
            )

    def delete(self):

        if not self.selected_id:
            messagebox.showwarning(
                "Select Patient",
                "Select a patient first.",
                parent=self.window
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this patient?",
            parent=self.window
        )

        if confirm:

            if delete_patient(self.selected_id):

                messagebox.showinfo(
                    "Success",
                    "Patient deleted!",
                    parent=self.window
                )

                self.clear()
                self.load_patients()

            else:
                messagebox.showerror(
                    "Error",
                    "Unable to delete patient. Check linked appointments.",
                    parent=self.window
                )

    def clear(self):

        for entry in self.entries.values():
            entry.delete(0, tk.END)

        self.selected_id = None

        if hasattr(self, "table"):
            self.table.selection_remove(
                self.table.selection()
            )
