import mysql.connector
from tkinter import messagebox
from datetime import datetime, timedelta
import bcrypt 

class Database:
    def __init__(self, host="localhost", user="root", password="", database="sitdownsignin"):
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

    def get_account(self, email, password):
        con = self.connect()
        if not con: return None
        cur = con.cursor(dictionary=True)
        try:
            cur.execute("SELECT * FROM emploaccounts WHERE email=%s", (email,))
            acc = cur.fetchone()
            if not acc: return None
            stored_hash = acc['password'].encode('utf-8')
            if bcrypt.checkpw(password.encode('utf-8'), stored_hash): return acc
            return None
        finally:
            cur.close()
            con.close()

    def fetch_employees(self):
        con = self.connect()
        if not con: return []
        cur = con.cursor(dictionary=True)
        try:
            cur.execute("SELECT employee_id, first_name, last_name, email, role FROM emploaccounts WHERE role='Employee'")
            return cur.fetchall()
        finally:
            cur.close()
            con.close()

    def update_password(self, emp_id, old_pw, new_pw):
        con = self.connect()
        if not con: return False
        cur = con.cursor(dictionary=True)
        try:
            cur.execute("SELECT password FROM emploaccounts WHERE employee_id=%s", (emp_id,))
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Error", "Employee not found.")
                return False

            stored_hash = row['password']
            if not bcrypt.checkpw(old_pw.encode('utf-8'), stored_hash.encode('utf-8')): return "wrong_old"
            new_hash = bcrypt.hashpw(new_pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            cur.execute("UPDATE emploaccounts SET password=%s WHERE employee_id=%s", (new_hash, emp_id))
            con.commit()
            return True

        except Exception as e:
            messagebox.showerror("Database Error", f"Error updating password: {e}")
            return False
        finally:
            cur.close()
            con.close()

    def get_all_attendance_records(self, emp_id=None):
        con = self.connect()
        if not con: return []
        cur = con.cursor(dictionary=True)
        try:
            base_query = """
                SELECT a.attendance_id, a.employee_id, acc.first_name, acc.last_name,
                       a.date, a.time_in AS check_in, a.time_out AS check_out
                FROM emploattendance a
                JOIN emploaccounts acc ON a.employee_id = acc.employee_id
            """
            if emp_id:
                base_query += " WHERE a.employee_id = %s ORDER BY a.date DESC"
                cur.execute(base_query, (emp_id,))
            else:
                base_query += " ORDER BY a.date DESC"
                cur.execute(base_query)
            records = cur.fetchall()
            for r in records:
                ci, co = r.get('check_in'), r.get('check_out')
                if ci and co and str(ci) != "00:00:00" and str(co) != "00:00:00":
                    try:
                        t1 = datetime.strptime(str(ci), "%H:%M:%S")
                        t2 = datetime.strptime(str(co), "%H:%M:%S")
                        if t2 < t1: t2 += timedelta(days=1)
                        r['total_hours'] = t2 - t1
                    except Exception: r['total_hours'] = timedelta(0)
                else: r['total_hours'] = timedelta(0)
            return records
        finally:
            cur.close()
            con.close()

    def get_employee_attendance_by_month(self, employee_id, month, year):
        con = self.connect()
        if not con: return []
        cur = con.cursor(dictionary=True)
        try:
            query = """
                SELECT a.date, a.time_in AS check_in, a.time_out AS check_out
                FROM emploattendance a
                WHERE a.employee_id = %s
                  AND MONTH(a.date) = %s
                  AND YEAR(a.date) = %s
                ORDER BY a.date
            """
            cur.execute(query, (employee_id, month, year))
            records = cur.fetchall()
            for r in records:
                ci, co = r.get('check_in'), r.get('check_out')
                if ci and co and str(ci) != "00:00:00" and str(co) != "00:00:00":
                    try:
                        t1 = datetime.strptime(str(ci), "%H:%M:%S")
                        t2 = datetime.strptime(str(co), "%H:%M:%S")
                        if t2 < t1: t2 += timedelta(days=1)
                        r['total_hours'] = t2 - t1
                    except Exception: r['total_hours'] = timedelta(0)
                else: r['total_hours'] = timedelta(0)
            return records
        finally:
            cur.close()
            con.close()

    def sign_in_attendance(self, employee_id):
        con = self.connect()
        if not con:
            messagebox.showerror("Database Error", "Cannot connect to DB.")
            return False
        cur = con.cursor(dictionary=True)
        try:
            today = datetime.now().date()
            cur.execute("""
                SELECT * FROM emploattendance 
                WHERE employee_id=%s AND date=%s
                ORDER BY attendance_id DESC LIMIT 1
            """, (employee_id, today))
            last = cur.fetchone()
            if last:
                messagebox.showwarning("Already Checked In", "You have already checked in today.")
                return False
            now_time = datetime.now().strftime("%H:%M:%S")
            cur.execute("""
                INSERT INTO emploattendance (employee_id, date, time_in, time_out)
                VALUES (%s, %s, %s, %s)
            """, (employee_id, today, now_time, "00:00:00"))
            con.commit()
            messagebox.showinfo("Check In", "Check-in recorded successfully!")
            return True
        finally:
            cur.close()
            con.close()

    def sign_out_attendance(self, employee_id):
        con = self.connect()
        if not con:
            messagebox.showerror("Database Error", "Cannot connect to DB.")
            return False
        cur = con.cursor(dictionary=True)
        try:
            today = datetime.now().date()
            cur.execute("""
                SELECT * FROM emploattendance
                WHERE employee_id=%s AND date=%s
                ORDER BY attendance_id DESC LIMIT 1
            """, (employee_id, today))
            record = cur.fetchone()
            if not record:
                messagebox.showwarning("No Check-In Found", "You have not checked in today.")
                return False
            if record["time_out"] and str(record["time_out"]) != "00:00:00":
                messagebox.showwarning("Already Checked Out", "You have already checked out today.")
                return False
            now_time = datetime.now().strftime("%H:%M:%S")
            cur.execute("""
                UPDATE emploattendance
                SET time_out = %s
                WHERE attendance_id = %s
            """, (now_time, record["attendance_id"]))
            con.commit()
            messagebox.showinfo("Check Out", "Check-out recorded successfully!")
            return True
        finally:
            cur.close()
            con.close()