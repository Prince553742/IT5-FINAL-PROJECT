import tkinter as tk
from tkinter import ttk
from datetime import time, timedelta

def clear_frame(frame):
    # Destroys all widgets inside a given frame
    for widget in frame.winfo_children():
        widget.destroy()

def create_tree(frame, cols, col_width=120):
    # Creates a standard ttk.Treeview widget for displaying data
    tree = ttk.Treeview(frame, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=col_width, anchor="center")
    return tree

def is_empty_time(val):
    # Helper to check if a time/timedelta value is effectively "empty" or "00:00:00"
    if val in (None, "00:00:00", "0:00:00"):
        return True
    if isinstance(val, time):
        return val.hour == 0 and val.minute == 0 and val.second == 0
    if isinstance(val, timedelta):
        return val.total_seconds() == 0
    return False
