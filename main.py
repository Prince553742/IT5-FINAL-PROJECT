import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from database_connector import Database 
from login_window import LoginWindow

class MizpakipotApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sit Down & Sign In")
        self.geometry("500x400")
        self.resizable(False, False)
        self.db = Database()

        try:
            bg_img = Image.open("pictures/66ic9c791ih61.png").resize((500, 400))
            self.bg_photo = ImageTk.PhotoImage(bg_img)
            bg_label = tk.Label(self, image=self.bg_photo)
            bg_label.place(relwidth=1, relheight=1)
        except FileNotFoundError:
            self.configure(bg="#2c3e50") 
            tk.Label(self, text="IMAGE NOT FOUND", fg="white", bg="#2c3e50").place(x=0, y=0, relwidth=1)
        except Exception: self.configure(bg="#2c3e50")

        tk.Label(self, text="Sit Down & Sign In", font=("Helvetica", 24, "bold"), fg="white", bg="black", bd=5, relief="raised").place(x=110, y=80, height=70, width=300)
        tk.Button(self, text="HR MANAGER", font=("Helvetica", 17, "bold"), fg="white", bg="#e74c3c", activebackground="#c0392b", command=lambda: self.open_login("HR MANAGER")).place(x=50, y=230, height=50, width=180)
        tk.Button(self, text="EMPLOYEE", font=("Helvetica", 17, "bold"), fg="white", bg="#3498db", activebackground="#2980b9", command=lambda: self.open_login("EMPLOYEE")).place(x=270, y=230, height=50, width=180)
        tk.Button(self, text="QUIT", font=("Helvetica", 12), fg="white", bg="#7f8c8d", activebackground="#95a5a6", command=self.destroy).place(x=400, y=350, height=30, width=80)

    def open_login(self, user_type):
        self.withdraw()
        LoginWindow(self, user_type, self.db)
    
    def show_main_window(self):
        self.deiconify()

if __name__ == "__main__":
    app = MizpakipotApp()
    app.mainloop()