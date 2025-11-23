import tkinter as tk

log_widget = None

def set_widget(widget: tk.Text):
    """Assign the Text widget to send logs to."""
    global log_widget
    log_widget = widget

def log(msg: str):
    """Log a message to the GUI or console if no widget."""
    if log_widget:
        log_widget.insert(tk.END, f"{msg}\n")
        log_widget.see(tk.END)
    else:
        print(msg)
