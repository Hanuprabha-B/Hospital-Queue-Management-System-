
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from backend.availability_service import (
    add_availability,
    get_all_availability,
    delete_availability
)


class DoctorAvailability:

    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("MedCare | Doctor Availability")
        self.window.geometry("1250x780")
        self.window.minsize(1050, 680)
        self.window.configure(bg="#F1F5F9")

        self.doctors = {}

        self.setup_style()
        self.create_ui()
        self.load_doctors()
        self.load_availability()

    def setup_style(self):
        style = ttk.Style()

        style.configure(
            "Availability.Treeview",
            background="white",
            foreground="#334155",
            rowheight=38,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )

        style.configure(
            "Availability.Treeview.Heading",
            background="#E2E8F0",
            foreground="#1E293B",
            font=("Segoe UI", 10, "bold"),
            padding=10
        )

        style.map(
            "Availability.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#1D4ED8")]
        )

    def create_ui(self):

        # Header
        header = tk.Frame(
            self.window,
            bg="#FFFFFF",
            height=90
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        title_frame = tk.Frame(header, bg="white")
        title_frame.pack(side="left", padx=30, pady=17)

        tk.Label(
            title_frame,
            text="Doctor Availability",
            font=("Segoe UI", 23, "bold"),
            bg="white",
            fg="#0F172A"
        ).pack(anchor="w")

        tk.Label(
            title_frame,
            text="Manage doctor working schedules",
            font=("Segoe UI", 10),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="MedCare  |  ADMIN",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#2563EB"
        ).pack(side="right", padx=30)

        content = tk.Frame(
            self.window,
            bg="#F1F5F9"
        )
        content.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=22
        )

        # Schedule count card
        stats_frame = tk.Frame(
            content,
            bg="#F1F5F9"
        )
        stats_frame.pack(fill="x", pady=(0, 20))

        stats_card = tk.Frame(
            stats_frame,
            bg="white",
            padx=22,
            pady=15,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        stats_card.pack(fill="x")

        tk.Label(
            stats_card,
            text="TOTAL AVAILABILITY SCHEDULES",
            font=("Segoe UI", 9, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(anchor="w")

        self.count_label = tk.Label(
            stats_card,
            text="0",
            font=("Segoe UI", 25, "bold"),
            bg="white",
            fg="#2563EB"
        )
        self.count_label.pack(anchor="w", pady=(5, 0))

        # Form section
        tk.Label(
            content,
            text="Add Availability Schedule",
            font=("Segoe UI", 15, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        ).pack(anchor="w", pady=(0, 12))

        form = tk.Frame(
            content,
            bg="white",
            padx=22,
            pady=20,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        form.pack(fill="x", pady=(0, 22))

        labels = [
            "Doctor",
            "Available Date",
            "Start Time",
            "End Time"
        ]

        for i, label in enumerate(labels):
            tk.Label(
                form,
                text=label,
                font=("Segoe UI", 10, "bold"),
                bg="white",
                fg="#334155"
            ).grid(
                row=0,
                column=i,
                sticky="w",
                padx=10,
                pady=(5, 8)
            )

        self.doctor_combo = ttk.Combobox(
            form,
            width=25,
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.doctor_combo.grid(
            row=1,
            column=0,
            padx=10,
            pady=5,
            ipady=6,
            sticky="ew"
        )

        self.date_entry = tk.Entry(
            form,
            width=20,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#CBD5E1"
        )
        self.date_entry.grid(
            row=1,
            column=1,
            padx=10,
            pady=5,
            ipady=8,
            sticky="ew"
        )

        self.start_entry = tk.Entry(
            form,
            width=18,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#CBD5E1"
        )
        self.start_entry.grid(
            row=1,
            column=2,
            padx=10,
            pady=5,
            ipady=8,
            sticky="ew"
        )

        self.end_entry = tk.Entry(
            form,
            width=18,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#CBD5E1"
        )
        self.end_entry.grid(
            row=1,
            column=3,
            padx=10,
            pady=5,
            ipady=8,
            sticky="ew"
        )

        self.date_entry.insert(0, "YYYY-MM-DD")
        self.start_entry.insert(0, "HH:MM")
        self.end_entry.insert(0, "HH:MM")

        tk.Button(
            form,
            text="+ Add Schedule",
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.add,
            padx=20,
            pady=10
        ).grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="w",
            padx=10,
            pady=(18, 5)
        )

        # Table toolbar
        toolbar = tk.Frame(
            content,
            bg="#F1F5F9"
        )
        toolbar.pack(fill="x", pady=(0, 12))

        tk.Label(
            toolbar,
            text="Availability Records",
            font=("Segoe UI", 15, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        ).pack(side="left")

        tk.Button(
            toolbar,
            text="↻ Refresh",
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.load_availability,
            padx=16,
            pady=8
        ).pack(side="right")

        # Table
        table_frame = tk.Frame(
            content,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        table_frame.pack(
            fill="both",
            expand=True
        )

        columns = (
            "ID",
            "Doctor",
            "Available Date",
            "Start Time",
            "End Time"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10,
            style="Availability.Treeview"
        )

        widths = {
            "ID": 80,
            "Doctor": 280,
            "Available Date": 220,
            "Start Time": 180,
            "End Time": 180
        }

        for column, width in widths.items():
            self.table.heading(
                column,
                text=column
            )
            self.table.column(
                column,
                width=width,
                minwidth=80,
                anchor="center"
            )

        self.table.tag_configure(
            "evenrow",
            background="#FFFFFF"
        )

        self.table.tag_configure(
            "oddrow",
            background="#F8FAFC"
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

        self.table.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(10, 0),
            pady=(10, 0)
        )

        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 10),
            pady=(10, 0)
        )

        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(10, 0),
            pady=(0, 10)
        )

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Footer
        footer = tk.Frame(
            content,
            bg="#F1F5F9"
        )
        footer.pack(fill="x", pady=(15, 0))

        tk.Button(
            footer,
            text="Delete Selected Schedule",
            font=("Segoe UI", 10, "bold"),
            bg="#DC2626",
            fg="white",
            activebackground="#B91C1C",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.delete,
            padx=20,
            pady=10
        ).pack(side="right")

    def load_doctors(self):

        from backend.database import get_connection

        conn = get_connection()

        try:
            doctors = conn.execute(
                "SELECT id, name FROM doctors ORDER BY name"
            ).fetchall()

            self.doctors = {
                f"{doctor['id']} - {doctor['name']}": doctor["id"]
                for doctor in doctors
            }

            self.doctor_combo["values"] = list(
                self.doctors.keys()
            )

        finally:
            conn.close()

    def add(self):

        doctor = self.doctor_combo.get()
        date = self.date_entry.get().strip()
        start = self.start_entry.get().strip()
        end = self.end_entry.get().strip()

        if (
            not doctor or
            not date or
            not start or
            not end or
            date == "YYYY-MM-DD" or
            start == "HH:MM" or
            end == "HH:MM"
        ):
            messagebox.showwarning(
                "Missing Details",
                "Please fill all fields.",
                parent=self.window
            )
            return

        try:
            datetime.strptime(date, "%Y-%m-%d")

            start_time = datetime.strptime(
                start, "%H:%M"
            )

            end_time = datetime.strptime(
                end, "%H:%M"
            )

            if end_time <= start_time:
                messagebox.showwarning(
                    "Invalid Time",
                    "End time must be later than start time.",
                    parent=self.window
                )
                return

            result = add_availability(
                self.doctors[doctor],
                date,
                start,
                end
            )

            if result:
                messagebox.showinfo(
                    "Success",
                    "Doctor availability added successfully.",
                    parent=self.window
                )

                self.load_availability()

            else:
                messagebox.showerror(
                    "Error",
                    "Could not add availability.",
                    parent=self.window
                )

        except ValueError:
            messagebox.showerror(
                "Invalid Format",
                "Use YYYY-MM-DD for date and HH:MM for time.",
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                str(error),
                parent=self.window
            )

    def load_availability(self):

        for item in self.table.get_children():
            self.table.delete(item)

        try:
            records = get_all_availability()

            for index, row in enumerate(records):

                tag = (
                    "evenrow"
                    if index % 2 == 0
                    else "oddrow"
                )

                self.table.insert(
                    "",
                    "end",
                    values=(
                        row["id"],
                        row["doctor_name"],
                        row["available_date"],
                        row["start_time"],
                        row["end_time"]
                    ),
                    tags=(tag,)
                )

            self.count_label.config(
                text=str(len(records))
            )

        except Exception as error:
            messagebox.showerror(
                "Loading Error",
                str(error),
                parent=self.window
            )

    def delete(self):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Record",
                "Please select a schedule to delete.",
                parent=self.window
            )
            return

        availability_id = self.table.item(
            selected[0],
            "values"
        )[0]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this schedule?",
            parent=self.window
        )

        if confirm:
            try:
                result = delete_availability(
                    availability_id
                )

                if result is False:
                    messagebox.showerror(
                        "Error",
                        "Could not delete the schedule.",
                        parent=self.window
                    )
                    return

                self.load_availability()

            except Exception as error:
                messagebox.showerror(
                    "Delete Error",
                    str(error),
                    parent=self.window
                )
