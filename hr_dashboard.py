import tkinter as tk
import os
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from datetime import datetime

class HRDashboard(tk.Toplevel):
    def __init__(self, parent, account, db):
        super().__init__(parent)
        self.db = db
        self.account = account
        self.parent = parent
        self.title("MIZPAKIPOT HR MANAGER DASHBOARD")
        self.geometry("1000x600")
        self.resizable(False, False)

        # Profile image map
        self.profile_images = {
            "rhea@gmail.com": "pictures/rhea.jpg",
            "raiven@gmail.com": "pictures/raiven.jpg",
            "gabriel@gmail.com": "pictures/nonato.PNG",
            "jessa@gmail.com": "pictures/jessa.jpg"
        }

        # Sidebar frame (copied style from EmployeeDashboard)
        self.sidebar = tk.Frame(self, bg="#2c3e50", width=350, height=600)
        self.sidebar.place(x=0, y=0)

        # Content frame
        self.content_frame = tk.Frame(self, bg="white", width=650, height=600)
        self.content_frame.place(x=350, y=0)

        # Setup sidebar layout (same as EmployeeDashboard)
        self.setup_sidebar()

        # Default view
        self.attendance_view()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    # ---------------- SIDEBAR ----------------
    def setup_sidebar(self):
        # --- Profile image ---
        img_path = self.profile_images.get(self.account['email'], "pictures/default.png")
        try:
            pimg = Image.open(img_path).resize((150, 150))
        except:
            pimg = Image.new("RGB", (150, 150), "#7f8c8d")

        self.pphoto = ImageTk.PhotoImage(pimg)
        img_label = tk.Label(self.sidebar, image=self.pphoto, bg="#2c3e50")
        img_label.place(x=100, y=30, width=150, height=150)

        # --- Employee name & role ---
        full_name = f"{self.account['first_name']} {self.account['last_name']}"
        tk.Label(
            self.sidebar,
            text=full_name,
            font=("Helvetica", 14, "bold"),
            bg="#2c3e50",
            fg="white"
        ).place(x=0, y=190, width=350)

        tk.Label(
            self.sidebar,
            text="HR MANAGER",
            font=("Helvetica", 12, "bold"),
            bg="#2c3e50",
            fg="white"
        ).place(x=0, y=215, width=350)

        # --- Sidebar buttons (same layout & color as EmployeeDashboard) ---
        buttons = [
            ("VIEW EMPLOYEE ATTENDANCE", self.attendance_view),
            ("VIEW EMPLOYEE RECORDS", self.employee_view),
            ("PAYROLL CHECK", self.paycheck_view),
            ("LOG OUT", self.logout)
        ]

        y = 270
        for text, cmd in buttons:
            tk.Button(
                self.sidebar,
                text=text,
                font=("Helvetica", 13, "bold"),
                bg="#34495e",
                fg="white",
                activebackground="#1abc9c",
                activeforeground="white",
                relief="flat",
                cursor="hand2",
                command=cmd
            ).place(x=20, y=y, width=310, height=55)
            y += 70

    # ---------------- COMMON HELPERS ----------------
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def on_closing(self):
        if hasattr(self.parent, 'show_main_window'):
            self.parent.show_main_window()
        elif hasattr(self.parent, 'deiconify'):
            self.parent.deiconify()
        self.destroy()

    # ---------------- ATTENDANCE VIEW ----------------
    def attendance_view(self):
        self.clear_content()
        tk.Label(self.content_frame, text="Employee Attendance Records",
                 font=("Helvetica", 18, "bold"), bg="white", fg="#34495e").place(x=130, y=30)

        employees = self.db.fetch_employees()
        emp_var = tk.StringVar()
        emp_cb = ttk.Combobox(self.content_frame, textvariable=emp_var,
                              font=("Helvetica", 12), state="readonly")
        emp_cb['values'] = ["View All"] + [f"{e['employee_id']} - {e['first_name']} {e['last_name']}" for e in employees]
        emp_cb.set("View All")
        emp_cb.place(x=180, y=90, width=250, height=30)

        tree = ttk.Treeview(self.content_frame,
                            columns=("ID", "Name", "Date", "In", "Out", "Hours"),
                            show="headings")
        for col, w in zip(("ID", "Name", "Date", "In", "Out", "Hours"), [80, 140, 100, 80, 80, 80]):
            tree.heading(col, text=col)
            tree.column(col, width=w)
        tree.place(x=50, y=150, width=550, height=380)

        tk.Button(self.content_frame, text="VIEW", font=("Helvetica", 12, "bold"),
                  bg="#1abc9c", fg="white", relief="flat",
                  command=lambda: self.load_attendance(tree, emp_var.get())).place(x=450, y=90, width=80, height=30)

        self.load_attendance(tree, "View All")

    def load_attendance(self, tree, selected):
        for i in tree.get_children():
            tree.delete(i)

        if selected == "View All":
            records = self.db.get_all_attendance_records()
        else:
            emp_id = selected.split(" - ")[0]
            records = self.db.get_all_attendance_records(emp_id)

        for r in records:
            total = float(r['total_hours'].total_seconds() / 3600) if r['total_hours'] else 0.0
            tree.insert("", "end", values=(
                r['employee_id'],
                f"{r['first_name']} {r['last_name']}",
                r['date'],
                r['check_in'],
                r['check_out'] or "Not Out",
                f"{total:.2f}"
            ))

    # ---------------- EMPLOYEE VIEW ----------------
    def employee_view(self):
        self.clear_content()
        tk.Label(self.content_frame, text="All Employees",
                 font=("Helvetica", 20, "bold"), bg="white", fg="#34495e").place(x=230, y=40)

        tree = ttk.Treeview(self.content_frame,
                            columns=("ID", "First", "Last", "Email", "Role"),
                            show="headings")
        for col, w in zip(("ID", "First", "Last", "Email", "Role"), [80, 100, 100, 180, 100]):
            tree.heading(col, text=col)
            tree.column(col, width=w)
        tree.place(x=50, y=100, width=550, height=420)

        for emp in self.db.fetch_employees():
            tree.insert("", "end", values=(emp['employee_id'], emp['first_name'],
                                           emp['last_name'], emp['email'], emp['role']))

    # ---------------- PAYROLL VIEW ----------------
    def paycheck_view(self):
        self.clear_content()
        tk.Label(self.content_frame, text="Generate Employee Report",
                 font=("Helvetica", 18, "bold"), bg="white", fg="#34495e").place(x=180, y=20)

        employees = self.db.fetch_employees()
        emp_var, month_var, year_var = tk.StringVar(), tk.StringVar(), tk.StringVar()

        # Employee dropdown
        tk.Label(self.content_frame, text="Select Employee:", font=("Helvetica", 12), bg="white").place(x=50, y=80)
        emp_cb = ttk.Combobox(self.content_frame, textvariable=emp_var,
                              values=[f"{e['employee_id']} - {e['first_name']} {e['last_name']}" for e in employees],
                              state="readonly", font=("Helvetica", 11))
        emp_cb.place(x=200, y=80, width=250)

        # Month dropdown
        tk.Label(self.content_frame, text="Month:", font=("Helvetica", 12), bg="white").place(x=50, y=120)
        months = ["January","February","March","April","May","June",
                  "July","August","September","October","November","December"]
        month_cb = ttk.Combobox(self.content_frame, textvariable=month_var,
                                values=months, state="readonly", font=("Helvetica", 11))
        month_cb.set(datetime.now().strftime("%B"))
        month_cb.place(x=200, y=120, width=250)

        # Year dropdown
        tk.Label(self.content_frame, text="Year:", font=("Helvetica", 12), bg="white").place(x=50, y=160)
        years = [str(y) for y in range(datetime.now().year-2, datetime.now().year+3)]
        year_cb = ttk.Combobox(self.content_frame, textvariable=year_var,
                               values=years, state="readonly", font=("Helvetica", 11))
        year_cb.set(str(datetime.now().year))
        year_cb.place(x=200, y=160, width=250)

        # Generate buttons
        tk.Button(self.content_frame, text="Generate Report", font=("Helvetica", 12, "bold"),
                  bg="#1abc9c", fg="white",
                  command=lambda: self.show_payroll(emp_var.get(), month_var.get(), year_var.get())
                  ).place(x=90, y=200, width=200)
        
        tk.Button(self.content_frame, text="Download Report Card", font=("Helvetica", 12, "bold"),
                  bg="#2e524b", fg="white",
                  command=lambda: self.download_report(emp_var.get(), month_var.get(), year_var.get())
                  ).place(x=350, y=200, width=200)
        
        self.report_frame = tk.Frame(self.content_frame, bg="white", relief="solid", bd=1)
        self.report_frame.place(x=50, y=260, width=550, height=300)

    def show_payroll(self, selected_employee, month, year):
        for w in self.report_frame.winfo_children():
            w.destroy()

        if not selected_employee or not month or not year:
            messagebox.showwarning("Warning", "Please select employee, month, and year.")
            return

        emp_id = int(selected_employee.split(" - ")[0])
        emp_name = selected_employee.split(" - ")[1]
        month_num = datetime.strptime(month, "%B").month
        year_num = int(year)
        hourly_rate = 60

        records = self.db.get_employee_attendance_by_month(emp_id, month_num, year_num)
        total_hours = 0

        tk.Label(self.report_frame, text=f"{emp_name}'s Monthly Report",
                 font=("Helvetica", 16, "bold"), bg="white", fg="#34495e").place(x=110, y=5)

        cols = ("Date", "Time In", "Time Out", "Hours Worked")
        tree = ttk.Treeview(self.report_frame, columns=cols, show="headings")
        for col, w in zip(cols, [100, 100, 100, 120]):
            tree.heading(col, text=col)
            tree.column(col, width=w)
        tree.place(x=10, y=40, width=530, height=200)

        for r in records:
            date = r['date']
            tin = str(r['check_in'])
            tout = str(r['check_out'] or "00:00:00")
            hours = round(r['total_hours'].total_seconds() / 3600, 2) if r['total_hours'] else 0.0
            total_hours += hours
            tree.insert("", "end", values=(date, tin, tout, hours))

        total_salary = total_hours * hourly_rate

        tk.Label(self.report_frame,
                 text=f"Total Hours: {total_hours:.2f} | Estimated Salary: ₱{total_salary:.2f}",
                 font=("Helvetica", 13, "bold"), bg="white", fg="#1abc9c").place(x=80, y=250)

    def download_report(self, selected_employee, month, year):
        """Generate and save the report card as a .txt file"""
        if not selected_employee or not month or not year:
            messagebox.showwarning("Warning", "Please select employee, month, and year.")
            return

        emp_id = int(selected_employee.split(" - ")[0])
        emp_name = selected_employee.split(" - ")[1]
        month_num = datetime.strptime(month, "%B").month
        year_num = int(year)
        hourly_rate = 60

        records = self.db.get_employee_attendance_by_month(emp_id, month_num, year_num)
        total_hours = sum(
            round(r['total_hours'].total_seconds() / 3600, 2) for r in records if r['total_hours']
        )
        total_salary = total_hours * hourly_rate

        # ✅ Ensure directory exists
        folder_path = r"C:\Users\kento\Desktop\IT5(OOP)\Employees Report Card"
        os.makedirs(folder_path, exist_ok=True)

        filename = f"{emp_name.replace(' ', '_')}_{month}_{year}_Report.txt"
        file_path = os.path.join(folder_path, filename)

        # ✅ Write the report file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"--- EMPLOYEE REPORT CARD ---\n")
            f.write(f"Employee ID: {emp_id}\n")
            f.write(f"Employee Name: {emp_name}\n")
            f.write(f"Month: {month} {year}\n")
            f.write(f"Hourly Rate: ₱{hourly_rate:.2f}\n")
            f.write("\nDate\t\tTime In\t\tTime Out\tHours Worked\n")
            f.write("-" * 55 + "\n")

            for r in records:
                date = r['date']
                tin = str(r['check_in'])
                tout = str(r['check_out'] or "00:00:00")
                hours = round(r['total_hours'].total_seconds() / 3600, 2) if r['total_hours'] else 0.0
                f.write(f"{date}\t{tin}\t{tout}\t{hours:.2f}\n")

            f.write("\n" + "-" * 55 + "\n")
            f.write(f"Total Hours Worked: {total_hours:.2f}\n")
            f.write(f"Estimated Salary: ₱{total_salary:.2f}\n")
            f.write("\nGenerated on: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")

        messagebox.showinfo("Report Saved", f"Report successfully saved to:\n{file_path}")
    
    def logout(self):
        """Log out the HR Manager and return to the login window"""
        confirm = messagebox.askyesno("Logout", "Are you sure you want to log out?")
        if confirm:
            self.destroy()
            if hasattr(self.parent, 'show_main_window'):
                self.parent.show_main_window()
