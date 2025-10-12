import mysql.connector
import bcrypt

conn = mysql.connector.connect(host="localhost", user="root", password="", database="sitdownsignin")
cur = conn.cursor(dictionary=True)

try:
    cur.execute("SELECT employee_id, password FROM emploaccounts")
    rows = cur.fetchall()
    for r in rows:
        pw = r['password'] or ""
        if pw.startswith("$2a$") or pw.startswith("$2b$") or pw.startswith("$2y$"): continue
        new_hash = bcrypt.hashpw(pw.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cur2 = conn.cursor()
        cur2.execute("UPDATE emploaccounts SET password=%s WHERE employee_id=%s", (new_hash, r['employee_id']))
        conn.commit()
        cur2.close()
finally:
    cur.close()
    conn.close()