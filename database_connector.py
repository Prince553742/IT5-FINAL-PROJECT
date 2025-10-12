# database_connector.py
import mysql.connector
from tkinter import messagebox
from datetime import datetime, timedelta

class Database:
    def __init__(self, host="localhost", user="root", password="", database="Mizpakipot"):
        self.host = host
        self.user = user
        self.password = password
        self.database = database

    def connect(self):
        try:
            return mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
        except mysql.connector.Error as err:
            print(f"Database connection error: {err}")
            return None
        

    def update_password(self, emp_id, old_pw, new_pw):
        con = self.connect()
        if not con:
            return False
        cur = con.cursor()
        try:
            cur.execute("SELECT password FROM accounts WHERE employee_id=%s", (emp_id,))
            row = cur.fetchone()

            # If no employee found
            if not row:
                messagebox.showerror("Error", "Employee not found.")
                return False

            # Old password check
            if row[0] != old_pw:
                return "wrong_old"

            # Update new password
            cur.execute("UPDATE accounts SET password=%s WHERE employee_id=%s", (new_pw, emp_id))
            con.commit()
            return True
        except Exception as e:
            messagebox.showerror("Database Error", f"Error updating password: {e}")
            return False
        finally:
            cur.close()
            con.close()



    # ----------------- Accounts / Employees -----------------
    def get_account(self, email, password):
        con = self.connect()
        if not con:
            return None
        cur = con.cursor(dictionary=True)
        try:
            cur.execute("SELECT * FROM accounts WHERE email=%s AND password=%s", (email, password))
            acc = cur.fetchone()
            return acc
        finally:
            cur.close()
            con.close()

    def fetch_employees(self):
        """Return list of employee account dicts with keys: employee_id, first_name, last_name, email, role"""
        con = self.connect()
        if not con:
            return []
        cur = con.cursor(dictionary=True)
        try:
            cur.execute("SELECT employee_id, first_name, last_name, email, role FROM accounts WHERE role='Employee'")
            rows = cur.fetchall()
            return rows
        finally:
            cur.close()
            con.close()

    # ----------------- Attendance retrieval (HR) -----------------
    def get_all_attendance_records(self, emp_id=None):
        """
        Returns a list of dicts with keys:
          employee_id, first_name, last_name, date, check_in, check_out, total_hours (timedelta)
        """
        con = self.connect()
        if not con:
            return []
        cur = con.cursor(dictionary=True)
        try:
            base_query = """
                SELECT a.attendance_id, a.employee_id, acc.first_name, acc.last_name,
                       a.date, a.time_in AS check_in, a.time_out AS check_out
                FROM attendance a
                JOIN accounts acc ON a.employee_id = acc.employee_id
            """
            if emp_id:
                base_query += " WHERE a.employee_id = %s"
                base_query += " ORDER BY a.date DESC"
                cur.execute(base_query, (emp_id,))
            else:
                base_query += " ORDER BY a.date DESC"
                cur.execute(base_query)

            records = cur.fetchall()
            # compute total_hours (timedelta) for each row
            for r in records:
                ci = r.get('check_in')
                co = r.get('check_out')
                if ci and co and str(ci) != "00:00:00" and str(co) != "00:00:00":
                    try:
                        t1 = datetime.strptime(str(ci), "%H:%M:%S")
                        t2 = datetime.strptime(str(co), "%H:%M:%S")
                        if t2 < t1:
                            t2 = t2 + timedelta(days=1)
                        r['total_hours'] = t2 - t1
                    except Exception:
                        r['total_hours'] = timedelta(0)
                else:
                    r['total_hours'] = timedelta(0)
            return records
        finally:
            cur.close()
            con.close()

    def get_employee_attendance_by_month(self, employee_id, month, year):
        """
        Returns list of dicts for the selected employee/month/year with keys:
          date, check_in, check_out, total_hours (timedelta)
        """
        con = self.connect()
        if not con:
            return []
        cur = con.cursor(dictionary=True)
        try:
            query = """
                SELECT a.date, a.time_in AS check_in, a.time_out AS check_out
                FROM attendance a
                WHERE a.employee_id = %s
                  AND MONTH(a.date) = %s
                  AND YEAR(a.date) = %s
                ORDER BY a.date
            """
            cur.execute(query, (employee_id, month, year))
            records = cur.fetchall()

            for r in records:
                ci = r.get('check_in')
                co = r.get('check_out')
                if ci and co and str(ci) != "00:00:00" and str(co) != "00:00:00":
                    try:
                        t1 = datetime.strptime(str(ci), "%H:%M:%S")
                        t2 = datetime.strptime(str(co), "%H:%M:%S")
                        if t2 < t1:
                            t2 = t2 + timedelta(days=1)
                        r['total_hours'] = t2 - t1
                    except Exception:
                        r['total_hours'] = timedelta(0)
                else:
                    r['total_hours'] = timedelta(0)
            return records
        finally:
            cur.close()
            con.close()

    # ----------------- Attendance sign in / out (Employee actions) -----------------
    def sign_out_attendance(self, employee_id):
        """
        Update today's attendance record with current time_out.
        Only allows check-out if the user has checked in today.
        """
        con = self.connect()
        if not con:
            messagebox.showerror("Database Error", "Cannot connect to DB.")
            return False

        cur = con.cursor(dictionary=True)
        try:
            today = datetime.now().date()

            # ✅ Find today's record where the employee has already checked in
            cur.execute("""
                SELECT * FROM attendance
                WHERE employee_id=%s AND date=%s
                ORDER BY attendance_id DESC LIMIT 1
            """, (employee_id, today))
            record = cur.fetchone()

            # ✅ Handle if no record for today (not checked in yet)
            if not record:
                messagebox.showwarning("No Check-In Found", "You have not checked in today.")
                return False

            # ✅ Handle if already checked out
            if record["time_out"] and str(record["time_out"]) != "00:00:00":
                messagebox.showwarning("Already Checked Out", "You have already checked out today.")
                return False

            # ✅ Update today's record with time_out
            now_time = datetime.now().strftime("%H:%M:%S")
            cur.execute("""
                UPDATE attendance 
                SET time_out = %s
                WHERE attendance_id = %s
            """, (now_time, record["attendance_id"]))
            con.commit()

            messagebox.showinfo("Check Out", "Check-out recorded successfully!")
            return True

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Failed to sign out: {err}")
            return False
        finally:
            cur.close()
            con.close()


    def sign_in_attendance(self, employee_id):
        """
        Allow only one check-in per day.
        If a record already exists for today, block another check-in.
        """
        con = self.connect()
        if not con:
            messagebox.showerror("Database Error", "Cannot connect to DB.")
            return False

        cur = con.cursor(dictionary=True)
        try:
            today = datetime.now().date()

            # Check if the employee already has a record today (any time_in)
            cur.execute("""
                SELECT * FROM attendance 
                WHERE employee_id=%s AND date=%s
                ORDER BY attendance_id DESC LIMIT 1
            """, (employee_id, today))
            last = cur.fetchone()

            # ✅ Block any new check-in if a record for today already exists
            if last:
                messagebox.showwarning("Already Checked In", "You have already checked in today.")
                return False

            # ✅ Proceed with new check-in (first one for the day)
            now_time = datetime.now().strftime("%H:%M:%S")
            cur.execute("""
                INSERT INTO attendance (employee_id, date, time_in, time_out)
                VALUES (%s, %s, %s, %s)
            """, (employee_id, today, now_time, "00:00:00"))
            con.commit()
            messagebox.showinfo("Check In", "Check-in recorded successfully!")
            return True

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Failed to sign in: {err}")
            return False
        finally:
            cur.close()
            con.close()