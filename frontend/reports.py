
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from backend.report_service import (
    get_appointment_report,
    get_patient_report,
    get_queue_report
)


class Reports:

    def __init__(self, root):
        self.window = tk.Toplevel(root)
        self.window.title("MedCare | Reports")
        self.window.geometry("1250x750")
        self.window.configure(bg="#F1F5F9")

        self.report_type = tk.StringVar(value="Appointments")
        self.search_var = tk.StringVar()
        self.start_date = tk.StringVar()
        self.end_date = tk.StringVar()

        self.records = []

        self.create_ui()
        self.load_report()

    def create_ui(self):

        header = tk.Frame(self.window, bg="#FFFFFF", height=75)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Reports & Analytics",
            font=("Arial", 22, "bold"),
            bg="#FFFFFF",
            fg="#1E3A8A"
        ).pack(side="left", padx=25, pady=18)

        main = tk.Frame(self.window, bg="#F1F5F9")
        main.pack(fill="both", expand=True, padx=25, pady=20)

        # Report selection
        selection = tk.Frame(main, bg="#F1F5F9")
        selection.pack(fill="x", pady=10)

        tk.Label(
            selection,
            text="Report Type",
            font=("Arial", 11, "bold"),
            bg="#F1F5F9"
        ).pack(side="left", padx=5)

        report_menu = ttk.Combobox(
            selection,
            textvariable=self.report_type,
            values=["Appointments", "Patients", "Queue"],
            state="readonly",
            width=18
        )
        report_menu.pack(side="left", padx=10)
        report_menu.bind("<<ComboboxSelected>>", lambda e: self.load_report())

        # Date filters
        filters = tk.Frame(main, bg="#FFFFFF", padx=15, pady=15)
        filters.pack(fill="x", pady=10)

        tk.Label(
            filters,
            text="Start Date (YYYY-MM-DD)",
            bg="#FFFFFF"
        ).pack(side="left", padx=5)

        tk.Entry(
            filters,
            textvariable=self.start_date,
            width=15
        ).pack(side="left", padx=5)

        tk.Label(
            filters,
            text="End Date (YYYY-MM-DD)",
            bg="#FFFFFF"
        ).pack(side="left", padx=5)

        tk.Entry(
            filters,
            textvariable=self.end_date,
            width=15
        ).pack(side="left", padx=5)

        tk.Button(
            filters,
            text="Apply Filter",
            bg="#2563EB",
            fg="white",
            command=self.load_report
        ).pack(side="left", padx=10)

        tk.Button(
            filters,
            text="Reset",
            command=self.reset_filters
        ).pack(side="left", padx=5)

        # Search and export
        toolbar = tk.Frame(main, bg="#F1F5F9")
        toolbar.pack(fill="x", pady=10)

        tk.Label(
            toolbar,
            text="Search:",
            bg="#F1F5F9"
        ).pack(side="left")

        search_entry = tk.Entry(
            toolbar,
            textvariable=self.search_var,
            width=30
        )
        search_entry.pack(side="left", padx=10)
        search_entry.bind("<KeyRelease>", lambda e: self.display_records())

        tk.Button(
            toolbar,
            text="Refresh",
            bg="#475569",
            fg="white",
            command=self.load_report
        ).pack(side="left", padx=5)

        tk.Button(
            toolbar,
            text="Export PDF",
            bg="#DC2626",
            fg="white",
            command=self.export_pdf
        ).pack(side="right", padx=5)

        tk.Button(
            toolbar,
            text="Export Excel",
            bg="#15803D",
            fg="white",
            command=self.export_excel
        ).pack(side="right", padx=5)

        # Table
        table_frame = tk.Frame(main, bg="#FFFFFF")
        table_frame.pack(fill="both", expand=True, pady=10)

        self.table = ttk.Treeview(
            table_frame,
            show="headings"
        )

        self.table.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.table.configure(yscrollcommand=scrollbar.set)

        style = ttk.Style()
        style.configure(
            "Treeview",
            rowheight=32,
            font=("Arial", 10)
        )
        style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold")
        )

    def get_dates(self):

        start = self.start_date.get().strip()
        end = self.end_date.get().strip()

        try:
            if start:
                datetime.strptime(start, "%Y-%m-%d")

            if end:
                datetime.strptime(end, "%Y-%m-%d")

            if start and end and start > end:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Enter valid dates in YYYY-MM-DD format.\nStart date must not be after end date."
            )
            return None

        return start or None, end or None

    def load_report(self):

        dates = self.get_dates()

        if dates is None:
            return

        start, end = dates

        try:
            if self.report_type.get() == "Appointments":
                self.records = get_appointment_report(start, end)

            elif self.report_type.get() == "Patients":
                self.records = get_patient_report(start, end)

            else:
                self.records = get_queue_report(start, end)

            self.configure_columns()
            self.display_records()

        except Exception as e:
            messagebox.showerror("Report Error", str(e))

    def configure_columns(self):

        report = self.report_type.get()

        if report == "Appointments":
            columns = (
                "ID", "Patient", "Phone", "Doctor",
                "Department", "Date", "Time", "Status"
            )

        elif report == "Patients":
            columns = (
                "ID", "Name", "Age", "Gender",
                "Phone", "Address", "Registration Date"
            )

        else:
            columns = (
                "Queue ID", "Token", "Status", "Patient",
                "Doctor", "Department", "Date", "Time"
            )

        self.table["columns"] = columns

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=140, anchor="center")

    def display_records(self):

        self.table.delete(*self.table.get_children())

        search = self.search_var.get().lower()

        for record in self.records:

            values = tuple(record)

            if search and search not in str(values).lower():
                continue

            self.table.insert("", "end", values=values)

    def reset_filters(self):

        self.start_date.set("")
        self.end_date.set("")
        self.search_var.set("")
        self.load_report()

    def export_excel(self):

        try:
            from openpyxl import Workbook
        except ImportError:
            messagebox.showerror(
                "Missing Package",
                "Install openpyxl using:\npython -m pip install openpyxl"
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx")]
        )

        if not path:
            return

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = self.report_type.get()

        columns = self.table["columns"]
        sheet.append(list(columns))

        for record in self.records:
            sheet.append(list(record))

        workbook.save(path)

        messagebox.showinfo(
            "Success",
            "Excel report exported successfully!"
        )

    def export_pdf(self):

        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import landscape, A4
            from reportlab.platypus import (
                SimpleDocTemplate,
                Table,
                TableStyle,
                Paragraph,
                Spacer
            )
            from reportlab.lib.styles import getSampleStyleSheet
        except ImportError:
            messagebox.showerror(
                "Missing Package",
                "Install reportlab using:\npython -m pip install reportlab"
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if not path:
            return

        document = SimpleDocTemplate(
            path,
            pagesize=landscape(A4)
        )

        styles = getSampleStyleSheet()

        content = [
            Paragraph(
                "MedCare Hospital - " + self.report_type.get() + " Report",
                styles["Title"]
            ),
            Spacer(1, 15)
        ]

        data = [list(self.table["columns"])]

        for record in self.records:
            data.append([str(value) if value is not None else "" for value in record])

        report_table = Table(data, repeatRows=1)

        report_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7)
        ]))

        content.append(report_table)
        document.build(content)

        messagebox.showinfo(
            "Success",
            "PDF report exported successfully!"
        )