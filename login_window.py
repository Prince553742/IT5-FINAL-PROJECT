import tkinter as tk
from tkinter import messagebox
from employee_dashboard import EmployeeDashboard
from hr_dashboard import HRDashboard
from PIL import Image, ImageTk

class LoginWindow(tk.Toplevel):
    def __init__(self, parent, user_type, db):
        super().__init__(parent)
        self.db = db
        self.user_type = user_type
        self.parent = parent  
        self.geometry("450x500")
        self.title(f"{user_type} LOGIN")
        self.resizable(False, False)
        self.configure(bg="#8fbbe6")

        tk.Label(self, text="Sit Down \n& \nSign In", font=("Arial", 30, "bold"), fg='black', bg="#8fbbe6").place(x=140, y=20)
        tk.Label(self, text="Email", font=("Helvetica", 14), fg='black', bg="#8fbbe6").place(x=50, y=170)
        self.email_entry = tk.Entry(self, font=("Helvetica", 13))
        self.email_entry.place(x=50, y=200, width=330, height=40)
        tk.Label(self, text="Password", font=("Helvetica", 14), fg='black', bg="#8fbbe6").place(x=50, y=280)
        self.pass_entry = tk.Entry(self, font=("Helvetica", 13), show="*")
        self.pass_entry.place(x=50, y=310, width=330, height=40)
        tk.Button(self, text="LOG IN", font=("Helvetica", 17), bg="crimson", fg="white", command=self.login).place(x=50, y=400, width=140, height=50)
        tk.Button(self, text="BACK", font=("Helvetica", 17), bg="gray", fg="white", command=self.close_login).place(x=240, y=400, width=140, height=50)

    def login(self):
        email = self.email_entry.get().strip()
        pwd = self.pass_entry.get().strip()
        acc = self.db.get_account(email, pwd)

        if not acc:
            messagebox.showerror("Login Failed", "Invalid Email or Password.")
            return
        if self.user_type == "EMPLOYEE" and acc["role"] != "Employee":
            messagebox.showerror("Access Denied", "You are not allowed to log in as Employee.")
            return
        if self.user_type == "HR MANAGER" and acc["role"] != "HR Manager":
            messagebox.showerror("Access Denied", "You are not allowed to log in as HR Manager.")
            return

        messagebox.showinfo("Login Success", f"Welcome {acc['first_name']} {acc['last_name']}!")
        self.withdraw()
        if acc["role"] == "Employee": dashboard = EmployeeDashboard(None, acc, self.db)
        else: dashboard = HRDashboard(None, acc, self.db)
        dashboard.main_app = self.parent
        dashboard.lift()
        dashboard.focus_force()
        self.after(500, self.destroy)

    def close_login(self):
        self.destroy()
        self.parent.deiconify() 