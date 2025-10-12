import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from datetime import datetime
from utils import create_tree  # keep using your helper

class EmployeeDashboard(tk.Toplevel):
    def __init__(self, parent, account, db):
        super().__init__(parent)
        self.parent = parent
        self.db = db
        self.account = account
        self.title(f"Employee Dashboard - {self.account['first_name']} {self.account['last_name']}")
        self.geometry("1000x600")
        self.resizable(False, False)

        # keep track of view frames + updater id
        self.views = {}
        self.time_updater = None
        self.current_view = None

        # Profile image map
        self.profile_images = {
            "rhea@gmail.com": "pictures/rhea.jpg",
            "raiven@gmail.com": "pictures/raiven.jpg",
            "gabriel@gmail.com": "pictures/nonato.PNG",
            "jessa@gmail.com": "pictures/jessa.jpg"
        }

        # Layout frames
        self.left_frame = tk.Frame(self, bg="#34495e", width=350, height=600)
        self.left_frame.place(x=0, y=0)
        self.content_frame = tk.Frame(self, bg="#ecf0f1", width=650, height=600)
        self.content_frame.place(x=350, y=0)

        self.setup_sidebar()

        # Build/show default view (profile)
        self.build_info_view()   # build proactively so show_view can raise
        self.show_view("info")

        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)


    def on_closing(self):
        # cancel updater if running
        if getattr(self, "time_updater", None):
            try:
                self.after_cancel(self.time_updater)
            except Exception:
                pass
            self.time_updater = None
        # return to parent and destroy
        if hasattr(self.parent, "show_main_window"):
            self.parent.show_main_window()
        elif hasattr(self.parent, "deiconify"):
            self.parent.deiconify()
        self.destroy()


    def setup_sidebar(self):
        ppath = self.profile_images.get(self.account['email'], "pictures/default.png")
        try:
            pimg = Image.open(ppath).resize((150, 150))
        except Exception:
            pimg = Image.new("RGB", (150, 150), "#7f8c8d")
        self.pphoto = ImageTk.PhotoImage(pimg)
        pl = tk.Label(self.left_frame, image=self.pphoto, bg="#34495e")
        pl.image = self.pphoto
        pl.place(x=20, y=0, height=250, width=300)
        tk.Frame(self.left_frame, height=2, bg="#2c3e50", width=310).place(x=20, y=225)

        tk.Button(self.left_frame, text="ATTENDANCE \nCHECK IN / CHECK OUT",
                  command=lambda: self.show_view("attendance"),
                  font=("Helvetica", 14, "bold"), bg="#2c3e50", fg="white",
                  activebackground="#1abc9c", relief="flat").place(x=20, y=265, height=75, width=310)

        tk.Button(self.left_frame, text="INFORMATION",
                  command=lambda: self.show_view("info"),
                  font=("Helvetica", 14, "bold"), bg="#2c3e50", fg="white",
                  activebackground="#1abc9c", relief="flat").place(x=20, y=340, height=75, width=310)

        tk.Button(self.left_frame, text="TRACK ATTENDANCE",
                  command=lambda: self.show_view("track"),
                  font=("Helvetica", 14, "bold"), bg="#2c3e50", fg="white",
                  activebackground="#1abc9c", relief="flat").place(x=20, y=415, height=75, width=310)

        tk.Button(self.left_frame, text="LOG OUT",
                  command=self.logout,
                  font=("Helvetica", 14, "bold"), bg="#2c3e50", fg="white",
                  activebackground="#1abc9c", relief="flat").place(x=20, y=490, height=75, width=310)


    # ---------------- View manager ----------------
    def show_view(self, name):
        """Raise the named view; build it if needed."""
        # If switching away from attendance, stop clock
        if self.current_view == "attendance" and self.time_updater:
            try:
                self.after_cancel(self.time_updater)
            except Exception:
                pass
            self.time_updater = None

        # Build view if not exists
        if name not in self.views:
            if name == "attendance":
                self.build_attendance_view()
            elif name == "track":
                self.build_track_view()
            elif name == "info":
                self.build_info_view()
            else:
                return

        # Raise the frame
        frame = self.views[name]
        frame.tkraise()
        self.current_view = name


        # start attendance clock if showing attendance
        if name == "attendance":
            # ensure the label exists then start updater
            if hasattr(self, "att_time_label") and self.att_time_label.winfo_exists():
                # start update loop (immediately updates)
                if getattr(self, "time_updater", None):
                    try: self.after_cancel(self.time_updater)
                    except Exception: pass
                self._update_time()
        # refresh track when shown
        if name == "track":
            self.refresh_track_view()

        


    # ---------------- Attendance view ----------------
    def build_attendance_view(self):
        f = tk.Frame(self.content_frame, bg="#ecf0f1")
        f.place(x=0, y=0, relwidth=1, relheight=1)

        tk.Label(f, text="Sign In & Sit Down", font=("Helvetica", 30, "bold"),
                 fg="white", bg="black", bd=5, relief="raised").place(x=170, y=80, height=90, width=370)
        tk.Label(f, text="Employee Time Clock", font=("Helvetica", 30, "bold"),
                 bg="#ecf0f1", fg="#34495e").place(x=150, y=220)

        # time label inside attendance frame
        self.att_time_label = tk.Label(f, text=datetime.now().strftime("%H:%M:%S"),
                                       font=("Courier", 48, "bold"), bg="#ecf0f1", fg="#2c3e50")
        self.att_time_label.place(x=200, y=300)

        # Buttons
        self.check_in_btn = tk.Button(f, text="CHECK IN",
                                      font=("Helvetica", 16, "bold"), bg="#2ecc71", fg="white",
                                      relief="raised", width=15, height=5,
                                      command=self._do_check_in)
        self.check_in_btn.place(x=100, y=420)

        self.check_out_btn = tk.Button(f, text="CHECK OUT",
                                       font=("Helvetica", 16, "bold"), bg="#f39c12", fg="white",
                                       relief="raised", width=15, height=5,
                                       command=self._do_check_out)
        self.check_out_btn.place(x=380, y=420)

        self.views["attendance"] = f


    def _update_time(self):
        """Internal updater for attendance clock."""
        if self.current_view != "attendance":
            # ensure no leftover after job
            if getattr(self, "time_updater", None):
                try: self.after_cancel(self.time_updater)
                except Exception: pass
                self.time_updater = None
            return

        try:
            now = datetime.now().strftime("%H:%M:%S")
            if hasattr(self, "att_time_label") and self.att_time_label.winfo_exists():
                self.att_time_label.config(text=now)
            else:
                return
            # schedule next
            self.time_updater = self.after(1000, self._update_time)
        except tk.TclError:
            self.time_updater = None
            return


    def _do_check_in(self):
        """Call DB helper and refresh track view if needed."""
        emp_id = self.account['employee_id']
        ok = self.db.sign_in_attendance(emp_id)
        if ok:
            if "track" in self.views:
                self.refresh_track_view()

    def _do_check_out(self):
        emp_id = self.account['employee_id']
        ok = self.db.sign_out_attendance(emp_id)
        if ok:
            if "track" in self.views:
                self.refresh_track_view()


    # ---------------- Track view ----------------
    def build_track_view(self):
        f = tk.Frame(self.content_frame, bg="#ecf0f1")
        f.place(x=0, y=0, relwidth=1, relheight=1)

        tk.Label(f, text="Your Attendance Record", font=("Helvetica", 24, "bold"),
                 bg="#ecf0f1", fg="#34495e").pack(pady=10)

        cols = ("Attendance ID", "Date", "Time In", "Time Out")
        self.track_tree = create_tree(f, cols, col_width=140)
        # put tree into a scrollable frame
        vsb = ttk.Scrollbar(f, orient="vertical", command=self.track_tree.yview)
        self.track_tree.configure(yscrollcommand=vsb.set)
        self.track_tree.place(x=20, y=70, width=550, height=460)
        vsb.place(x=570, y=70, height=460)

        self.views["track"] = f
        # initial populate
        self.refresh_track_view()

    def refresh_track_view(self):
        """Reload data into track_tree from DB."""
        if not hasattr(self, "track_tree"):
            return
        # clear existing rows
        for iid in self.track_tree.get_children():
            self.track_tree.delete(iid)
        con = self.db.connect()
        if not con:
            messagebox.showerror("Error", "Failed to connect to database.")
            return
        cur = con.cursor()
        try:
            cur.execute("SELECT attendance_id, date, time_in, time_out FROM attendance WHERE employee_id=%s ORDER BY date DESC",
                        (self.account['employee_id'],))
            rows = cur.fetchall()
            for r in rows:
                self.track_tree.insert("", "end", values=r)
        finally:
            cur.close()
            con.close()


    def change_password(self):
        old_pw = self.old_pass_entry.get().strip()
        new_pw = self.new_pass_entry.get().strip()

        if not old_pw or not new_pw:
            messagebox.showwarning("Warning", "Please fill in both password fields.")
            return

        result = self.db.update_password(self.account['employee_id'], old_pw, new_pw)

        if result == "wrong_old":
            messagebox.showerror("Error", "Old password is incorrect.")
            self.old_pass_entry.delete(0, tk.END)
            self.new_pass_entry.delete(0, tk.END)
        elif result is True:
            messagebox.showinfo("Success", "Password changed successfully!")
            self.old_pass_entry.delete(0, tk.END)
            self.new_pass_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Error", "Password change failed. Please try again.")



    # ---------------- Info view ----------------
    def build_info_view(self):
        f = tk.Frame(self.content_frame, bg="#ecf0f1")
        f.place(x=0, y=0, relwidth=1, relheight=1)

        tk.Label(f, text="Employee Profile", font=("Helvetica", 35, "bold"),
                bg="#ecf0f1", fg="#34495e").place(x=150, y=30)
        
        details = [
            ("Full Name", f"{self.account['first_name']} {self.account['last_name']}"),
            ("Employee ID", str(self.account['employee_id'])),
            ("Email Address", self.account['email']),
            ("Role", self.account['role'])
        ]
        for i, (label, value) in enumerate(details):
            y_pos = 130 + (i * 60)
            tk.Label(f, text=f"{label}:", font=("Helvetica", 18, "bold"), bg="#ecf0f1", fg="#34495e").place(x=80, y=y_pos)
            tk.Label(f, text=value, font=("Helvetica", 18), bg="#ecf0f1", fg="#2c3e50").place(x=320, y=y_pos)

        # Password change section
        tk.Label(f, text="Enter Old Password:", font=("Helvetica", 15, "bold"),
                bg="#ecf0f1", fg="#34495e").place(x=80, y=390)
        self.old_pass_entry = tk.Entry(f, font=("Helvetica", 14), show="*")
        self.old_pass_entry.place(x=300, y=390, width=230, height=30)

        tk.Label(f, text="Enter New Password:", font=("Helvetica", 15, "bold"),
                bg="#ecf0f1", fg="#34495e").place(x=80, y=440)
        self.new_pass_entry = tk.Entry(f, font=("Helvetica", 14), show="*")
        self.new_pass_entry.place(x=300, y=440, width=230, height=30)

        tk.Button(f, text="Change Password", font=("Helvetica", 16, "bold"),
                bg="#2c3e50", fg="white", activebackground="#1abc9c", cursor="hand2",
                relief="flat", command=self.change_password).place(x=220, y=500, width=220, height=45)

        self.views["info"] = f


    # ---------------- Logout ----------------
    def logout(self):
        if messagebox.askyesno("Logout Confirmation", "Are you sure you want to log out?"):
            # cancel updater if running
            if getattr(self, "time_updater", None):
                try: 
                    self.after_cancel(self.time_updater)
                except Exception: 
                    pass
                self.time_updater = None
            
            if hasattr(self.parent, "show_main_window"):
                self.parent.show_main_window()
            elif hasattr(self.parent, "deiconify"):
                self.parent.deiconify()
            self.destroy()
