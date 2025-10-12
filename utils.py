import tkinter as tk
from tkinter import ttk
from datetime import time, timedelta

def clear_frame(frame):
    for widget in frame.winfo_children(): widget.destroy()

def create_tree(frame, cols, col_width=120):
    tree = ttk.Treeview(frame, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=col_width, anchor="center")
    return tree

def is_empty_time(val):
    if val in (None, "00:00:00", "0:00:00"): return True
    if isinstance(val, time): return val.hour == 0 and val.minute == 0 and val.second == 0
    if isinstance(val, timedelta): return val.total_seconds() == 0
    return False
