
import tkinter as tk
from tkinter import ttk, messagebox

from backend.waiting_time_service import (
    calculate_waiting_time,
    get_average_waiting_time
)


class WaitingTime:

    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("MedCare | Waiting Time")
        self.window.geometry("1100x700")
        self.window.minsize(950, 600)
        self.window.configure(bg="#F1F5F9")

        self.create_ui()
        self.load_data()

    def create_ui(self):
        # Header
        header = tk.Frame(self.window, bg="#FFFFFF", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Patient Waiting Time",
            font=("Segoe UI", 23, "bold"),
            bg="white",
            fg="#0F172A"
        ).pack(side="left", padx=30, pady=20)

        tk.Label(
            header,
            text="Monitor queue waiting duration",
            font=("Segoe UI", 10),
            bg="white",
            fg="#64748B"
        ).pack(side="right", padx=30)

        # Main content
        content = tk.Frame(self.window, bg="#F1F5F9")
        content.pack(fill="both", expand=True, padx=30, pady=25)

        # Average waiting time card
        card = tk.Frame(
            content,
            bg="#2563EB",
            padx=25,
            pady=20
        )
        card.pack(fill="x", pady=(0, 20))

        tk.Label(
            card,
            text="AVERAGE WAITING TIME",
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="#DBEAFE"
        ).pack(anchor="w")

        self.average_label = tk.Label(
            card,
            text="-- minutes",
            font=("Segoe UI", 27, "bold"),
            bg="#2563EB",
            fg="white"
        )
        self.average_label.pack(anchor="w", pady=(5, 0))

        # Search and refresh
        toolbar = tk.Frame(content, bg="#F1F5F9")
        toolbar.pack(fill="x", pady=(0, 15))

        tk.Label(
            toolbar,
            text="Waiting Queue Details",
            font=("Segoe UI", 15, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        ).pack(side="left")

        self.search_var = tk.StringVar()

        search = tk.Entry(
            toolbar,
            textvariable=self.search_var,
            font=("Segoe UI", 10),
            width=25,
            relief="solid",
            bd=1
        )
        search.pack(side="right", ipady=7, padx=(10, 0))
        search.insert(0, "")

        self.search_var.trace_add(
            "write",
            lambda *args: self.load_table()
        )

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
            command=self.load_data,
            padx=15,
            pady=7
        ).pack(side="right")

        # Table
        table_frame = tk.Frame(content, bg="white")
        table_frame.pack(fill="both", expand=True)

        columns = (
            "Position",
            "Token",
            "Patient",
            "Waiting Time"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=15
        )

        headings = {
            "Position": 120,
            "Token": 150,
            "Patient": 350,
            "Waiting Time": 220
        }

        for column, width in headings.items():
            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=width,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )
        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(10, 0),
            pady=10
        )
        scrollbar.pack(side="right", fill="y", padx=10, pady=10)

        # Footer
        self.status_label = tk.Label(
            content,
            text="Ready",
            font=("Segoe UI", 9),
            bg="#F1F5F9",
            fg="#64748B"
        )
        self.status_label.pack(anchor="w", pady=(12, 0))

    def load_data(self):
        try:
            self.waiting_list = calculate_waiting_time()
            average = get_average_waiting_time()

            self.average_label.config(
                text=f"{average} minutes"
            )

            self.load_table()

            self.status_label.config(
                text=f"Successfully loaded {len(self.waiting_list)} queue records."
            )

        except Exception as error:
            messagebox.showerror(
                "Waiting Time Error",
                str(error),
                parent=self.window
            )

    def load_table(self):
        for item in self.table.get_children():
            self.table.delete(item)

        search_text = self.search_var.get().strip().lower()

        for item in getattr(self, "waiting_list", []):
            patient_name = str(item["patient_name"])
            token = str(item["token_number"])
            position = str(item["position"])
            waiting = str(item["waiting_minutes"])

            searchable = (
                patient_name + " " + token + " " + position
            ).lower()

            if search_text and search_text not in searchable:
                continue

            self.table.insert(
                "",
                "end",
                values=(
                    position,
                    token,
                    patient_name,
                    f"{waiting} minutes"
                )
            )
