
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from backend.report_service import (
    get_dashboard_statistics,
    get_monthly_patient_registrations,
    get_appointment_status_statistics,
    get_weekly_patient_visits,
    get_department_wise_patients,
    get_queue_statistics
)

from frontend.patient_management import PatientManagement
from frontend.doctor_management import DoctorManagement
from frontend.appointment_management import AppointmentManagement
from frontend.queue_management import QueueManagement
from frontend.waiting_time import WaitingTime
from frontend.doctor_availability import DoctorAvailability
from frontend.reports import Reports


class Dashboard:

    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.active_nav = "Dashboard"

        self.root.title("MedCare | Hospital Management")
        self.root.geometry("1250x780")
        self.root.minsize(1050, 650)
        self.root.configure(bg="#F1F5F9")

        self.create_ui()
        self.show_dashboard()

    def create_ui(self):

        # SIDEBAR
        self.sidebar = tk.Frame(
            self.root,
            bg="#142B4A",
            width=245
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # LOGO / BRAND
        tk.Label(
            self.sidebar,
            text="✚ MedCare",
            font=("Arial", 25, "bold"),
            bg="#142B4A",
            fg="white"
        ).pack(pady=(30, 5))

        tk.Label(
            self.sidebar,
            text="HOSPITAL MANAGEMENT",
            font=("Arial", 9, "bold"),
            bg="#142B4A",
            fg="#9DB4D0"
        ).pack(pady=(0, 35))

        tk.Frame(
            self.sidebar,
            bg="#294362",
            height=1
        ).pack(fill="x", padx=18, pady=(0, 15))

        # NAVIGATION
        self.nav_buttons = {}

        menu = [
            ("Dashboard", "⌂", self.show_dashboard),
            ("Patients", "♙", self.open_patients),
            ("Doctors", "✚", self.open_doctors),
            ("Appointments", "▣", self.open_appointments),
            ("Queue Management", "☷", self.open_queue),
            ("Waiting Time", "◷", self.open_waiting_time),
            ("Doctor Availability", "▦", self.open_availability),
            ("Reports", "▤", self.open_reports)
        ]

        for name, icon, command in menu:

            button = tk.Button(
                self.sidebar,
                text=f"  {icon}    {name}",
                font=("Arial", 11, "bold"),
                bg="#142B4A",
                fg="#D5E2F1",
                activebackground="#2563EB",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=18,
                cursor="hand2",
                command=lambda n=name, c=command: self.navigate(n, c)
            )

            button.pack(
                fill="x",
                padx=12,
                pady=3,
                ipady=12
            )

            self.nav_buttons[name] = button

        # SIDEBAR FOOTER
        tk.Frame(
            self.sidebar,
            bg="#294362",
            height=1
        ).pack(side="bottom", fill="x", padx=18, pady=12)

        tk.Label(
            self.sidebar,
            text="MedCare System v1.0",
            font=("Arial", 9),
            bg="#142B4A",
            fg="#9DB4D0"
        ).pack(side="bottom", pady=(0, 18))

        # MAIN AREA
        self.main_area = tk.Frame(
            self.root,
            bg="#F1F5F9"
        )
        self.main_area.pack(
            side="left",
            fill="both",
            expand=True
        )

        # HEADER
        self.header = tk.Frame(
            self.main_area,
            bg="white",
            height=75
        )
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        tk.Label(
            self.header,
            text="Hospital Administration",
            font=("Arial", 18, "bold"),
            bg="white",
            fg="#142B4A"
        ).pack(side="left", padx=30)

        user_frame = tk.Frame(
            self.header,
            bg="white"
        )
        user_frame.pack(side="right", padx=25)

        tk.Label(
            user_frame,
            text="●",
            font=("Arial", 15),
            fg="#16A34A",
            bg="white"
        ).pack(side="left", padx=(0, 8))

        tk.Label(
            user_frame,
            text=f"Welcome, {self.user['username']}",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#334155"
        ).pack(side="left")

        # CONTENT
        self.content = tk.Frame(
            self.main_area,
            bg="#F1F5F9"
        )
        self.content.pack(
            fill="both",
            expand=True
        )

        self.update_navigation("Dashboard")

    def navigate(self, name, command):
        self.update_navigation(name)
        command()

    def update_navigation(self, active_name):

        self.active_nav = active_name

        for name, button in self.nav_buttons.items():

            if name == active_name:
                button.configure(
                    bg="#2563EB",
                    fg="white",
                    activebackground="#1D4ED8"
                )
            else:
                button.configure(
                    bg="#142B4A",
                    fg="#D5E2F1",
                    activebackground="#294362"
                )

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # SCROLLABLE DASHBOARD
    def create_scrollable_area(self):

        container = tk.Frame(
            self.content,
            bg="#F1F5F9"
        )
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            container,
            bg="#F1F5F9",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        dashboard_frame = tk.Frame(
            canvas,
            bg="#F1F5F9"
        )

        window_id = canvas.create_window(
            (0, 0),
            window=dashboard_frame,
            anchor="nw"
        )

        dashboard_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                window_id,
                width=event.width
            )
        )

        return dashboard_frame

    # DASHBOARD
    def show_dashboard(self):

        self.update_navigation("Dashboard")
        self.clear_content()

        dashboard = self.create_scrollable_area()

        # TITLE
        tk.Label(
            dashboard,
            text="Dashboard Overview",
            font=("Arial", 25, "bold"),
            bg="#F1F5F9",
            fg="#142B4A"
        ).pack(anchor="w", padx=30, pady=(25, 0))

        tk.Label(
            dashboard,
            text="Monitor your hospital activities at a glance.",
            font=("Arial", 11),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(anchor="w", padx=30, pady=(5, 25))

        # STATISTICS
        try:
            stats = get_dashboard_statistics()

        except Exception as e:
            messagebox.showerror(
                "Dashboard Error",
                f"Unable to load dashboard statistics:\n{e}"
            )
            return

        cards = [
            ("TOTAL PATIENTS", stats["patients"], "♙", "#2563EB"),
            ("TOTAL DOCTORS", stats["doctors"], "✚", "#0891B2"),
            ("APPOINTMENTS", stats["appointments"], "▣", "#7C3AED"),
            ("WAITING PATIENTS", stats["waiting"], "◷", "#D97706")
        ]

        card_frame = tk.Frame(
            dashboard,
            bg="#F1F5F9"
        )
        card_frame.pack(fill="x", padx=23)

        for title, value, icon, color in cards:

            card = tk.Frame(
                card_frame,
                bg="white",
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=7,
                pady=5
            )

            tk.Frame(
                card,
                bg=color,
                height=5
            ).pack(fill="x")

            details = tk.Frame(
                card,
                bg="white"
            )
            details.pack(
                fill="x",
                padx=15,
                pady=15
            )

            tk.Label(
                details,
                text=icon,
                font=("Arial", 23, "bold"),
                bg="white",
                fg=color
            ).pack(anchor="w")

            tk.Label(
                details,
                text=title,
                font=("Arial", 9, "bold"),
                bg="white",
                fg="#64748B"
            ).pack(anchor="w", pady=(10, 5))

            tk.Label(
                details,
                text=str(value),
                font=("Arial", 27, "bold"),
                bg="white",
                fg="#142B4A"
            ).pack(anchor="w")

        # QUICK ACCESS
        tk.Label(
            dashboard,
            text="Quick Access",
            font=("Arial", 19, "bold"),
            bg="#F1F5F9",
            fg="#142B4A"
        ).pack(anchor="w", padx=30, pady=(30, 15))

        quick_frame = tk.Frame(
            dashboard,
            bg="#F1F5F9"
        )
        quick_frame.pack(fill="x", padx=23)

        quick_items = [
            ("＋  Add Patient", self.open_patients),
            ("✚  Manage Doctors", self.open_doctors),
            ("▣  Appointments", self.open_appointments),
            ("☷  View Queue", self.open_queue)
        ]

        for title, command in quick_items:

            button = tk.Button(
                quick_frame,
                text=title,
                font=("Arial", 10, "bold"),
                bg="white",
                fg="#2563EB",
                activebackground="#DBEAFE",
                activeforeground="#1D4ED8",
                relief="flat",
                highlightbackground="#DBEAFE",
                highlightthickness=1,
                cursor="hand2",
                command=command
            )

            button.pack(
                side="left",
                fill="x",
                expand=True,
                padx=7,
                ipady=16
            )

        # ANALYTICS TITLE
        tk.Label(
            dashboard,
            text="Hospital Analytics",
            font=("Arial", 21, "bold"),
            bg="#F1F5F9",
            fg="#142B4A"
        ).pack(anchor="w", padx=30, pady=(35, 5))

        tk.Label(
            dashboard,
            text="Charts and insights generated from your hospital database.",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(anchor="w", padx=30, pady=(0, 15))

        graph_frame = tk.Frame(
            dashboard,
            bg="#F1F5F9"
        )
        graph_frame.pack(
            fill="both",
            expand=True,
            padx=23
        )

        graph_frame.grid_columnconfigure(0, weight=1)
        graph_frame.grid_columnconfigure(1, weight=1)

        # FIVE GRAPHS
        self.create_monthly_graph(graph_frame, 0, 0)
        self.create_appointment_graph(graph_frame, 0, 1)
        self.create_weekly_graph(graph_frame, 1, 0)
        self.create_department_graph(graph_frame, 1, 1)
        self.create_queue_graph(graph_frame, 2, 0)

        tk.Label(
            dashboard,
            text="MedCare Hospital Management System",
            font=("Arial", 10),
            bg="#F1F5F9",
            fg="#94A3B8"
        ).pack(pady=20)

    # GRAPH CARD
    def create_graph_card(self, parent, title, row, column):

        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        card.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=7,
            pady=7
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#142B4A"
        ).pack(
            anchor="w",
            padx=15,
            pady=(15, 0)
        )

        return card

    def display_chart(self, card, figure):

        figure.tight_layout(pad=2)

        chart = FigureCanvasTkAgg(
            figure,
            master=card
        )

        chart.draw()

        chart.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8
        )

    # GRAPH 1: MONTHLY REGISTRATIONS
    def create_monthly_graph(self, parent, row, column):

        card = self.create_graph_card(
            parent,
            "Monthly Patient Registrations",
            row,
            column
        )

        figure = Figure(figsize=(5, 3), dpi=90)
        axis = figure.add_subplot(111)

        try:
            data = get_monthly_patient_registrations()

            months = [str(item["month"]) for item in data]
            totals = [item["total"] for item in data]

            if months:
                axis.bar(months, totals)
                axis.set_ylabel("Patients")
                axis.tick_params(axis="x", rotation=35)
            else:
                axis.text(
                    0.5, 0.5,
                    "No registration data available",
                    ha="center",
                    va="center"
                )

        except Exception as e:
            axis.text(
                0.5, 0.5,
                "Unable to load graph",
                ha="center",
                va="center"
            )
            print("Monthly graph error:", e)

        self.display_chart(card, figure)

    # GRAPH 2: APPOINTMENT STATUS
    def create_appointment_graph(self, parent, row, column):

        card = self.create_graph_card(
            parent,
            "Appointment Status",
            row,
            column
        )

        figure = Figure(figsize=(5, 3), dpi=90)
        axis = figure.add_subplot(111)

        try:
            data = get_appointment_status_statistics()

            labels = [str(item["status"]) for item in data]
            values = [item["total"] for item in data]

            if values and sum(values) > 0:
                axis.pie(
                    values,
                    labels=labels,
                    autopct="%1.1f%%",
                    startangle=90
                )
                axis.axis("equal")
            else:
                axis.text(
                    0.5, 0.5,
                    "No appointment data available",
                    ha="center",
                    va="center"
                )

        except Exception as e:
            axis.text(
                0.5, 0.5,
                "Unable to load graph",
                ha="center",
                va="center"
            )
            print("Appointment graph error:", e)

        self.display_chart(card, figure)

    # GRAPH 3: WEEKLY VISITS
    def create_weekly_graph(self, parent, row, column):

        card = self.create_graph_card(
            parent,
            "Recent Patient Visits",
            row,
            column
        )

        figure = Figure(figsize=(5, 3), dpi=90)
        axis = figure.add_subplot(111)

        try:
            data = get_weekly_patient_visits()

            dates = [
                str(item["appointment_date"]) for item in data
            ]
            totals = [item["total"] for item in data]

            dates.reverse()
            totals.reverse()

            if dates:
                axis.plot(
                    dates,
                    totals,
                    marker="o",
                    linewidth=2
                )
                axis.set_ylabel("Visits")
                axis.tick_params(axis="x", rotation=35)
            else:
                axis.text(
                    0.5, 0.5,
                    "No visit data available",
                    ha="center",
                    va="center"
                )

        except Exception as e:
            axis.text(
                0.5, 0.5,
                "Unable to load graph",
                ha="center",
                va="center"
            )
            print("Weekly graph error:", e)

        self.display_chart(card, figure)

    # GRAPH 4: DEPARTMENT-WISE PATIENTS
    def create_department_graph(self, parent, row, column):

        card = self.create_graph_card(
            parent,
            "Department-wise Patients",
            row,
            column
        )

        figure = Figure(figsize=(5, 3), dpi=90)
        axis = figure.add_subplot(111)

        try:
            data = get_department_wise_patients()

            departments = [
                str(item["department_name"]) for item in data
            ]
            totals = [item["total"] for item in data]

            if departments:
                axis.barh(departments, totals)
                axis.set_xlabel("Patients")
                axis.invert_yaxis()
            else:
                axis.text(
                    0.5, 0.5,
                    "No department data available",
                    ha="center",
                    va="center"
                )

        except Exception as e:
            axis.text(
                0.5, 0.5,
                "Unable to load graph",
                ha="center",
                va="center"
            )
            print("Department graph error:", e)

        self.display_chart(card, figure)

    # GRAPH 5: QUEUE STATISTICS
    def create_queue_graph(self, parent, row, column):

        card = self.create_graph_card(
            parent,
            "Queue Statistics",
            row,
            column
        )

        figure = Figure(figsize=(5, 3), dpi=90)
        axis = figure.add_subplot(111)

        try:
            data = get_queue_statistics()

            status_totals = {
                "Waiting": 0,
                "In Progress": 0,
                "Completed": 0
            }

            for item in data:
                status_totals[str(item["status"])] = item["total"]

            labels = list(status_totals.keys())
            values = list(status_totals.values())

            axis.bar(labels, values)
            axis.set_ylabel("Patients")

        except Exception as e:
            axis.text(
                0.5, 0.5,
                "Unable to load graph",
                ha="center",
                va="center"
            )
            print("Queue graph error:", e)

        self.display_chart(card, figure)

    # MODULE NAVIGATION
    def open_patients(self):
        self.update_navigation("Patients")
        PatientManagement(self.root)

    def open_doctors(self):
        self.update_navigation("Doctors")
        DoctorManagement(self.root)

    def open_appointments(self):
        self.update_navigation("Appointments")
        AppointmentManagement(self.root)

    def open_queue(self):
        self.update_navigation("Queue Management")
        QueueManagement(self.root)

    def open_waiting_time(self):
        self.update_navigation("Waiting Time")
        WaitingTime(self.root)

    def open_availability(self):
        self.update_navigation("Doctor Availability")
        DoctorAvailability(self.root)

    def open_reports(self):
        self.update_navigation("Reports")
        Reports(self.root)



