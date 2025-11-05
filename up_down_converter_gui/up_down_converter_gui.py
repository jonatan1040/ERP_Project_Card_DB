import time
import tkinter as tk
from tkinter import ttk, messagebox
import serial

def show_param_dialog(default_rf_mhz, default_if_mhz, default_att, on_set_callback, on_connect_callback=None):
    def safe_float(s, fallback):
        try:
            return float(s)
        except Exception:
            return fallback

    root = tk.Tk()
    root.title("Set RF / IF / Att")
    root.resizable(False, False)

    frm = ttk.Frame(root, padding=12)
    frm.grid(row=0, column=0)

    ttk.Label(frm, text="rfFreq (MHz):").grid(row=0, column=0, sticky="e", padx=4, pady=4)
    ent_rf = ttk.Entry(frm, width=20)
    ent_rf.grid(row=0, column=1, pady=4)
    ent_rf.insert(0, str(default_rf_mhz))

    ttk.Label(frm, text="ifFreq (MHz):").grid(row=1, column=0, sticky="e", padx=4, pady=4)
    ent_if = ttk.Entry(frm, width=20)
    ent_if.grid(row=1, column=1, pady=4)
    ent_if.insert(0, str(default_if_mhz))

    ttk.Label(frm, text="att (dB):").grid(row=2, column=0, sticky="e", padx=4, pady=4)
    ent_att = ttk.Entry(frm, width=20)
    ent_att.grid(row=2, column=1, pady=4)
    ent_att.insert(0, str(default_att))

    # status label below buttons
    status_lbl = ttk.Label(frm, text="Status: idle")
    status_lbl.grid(row=4, column=0, columnspan=2, pady=(6, 0))

    def update_status(msg):
        """Update the status label and force refresh."""
        status_lbl.config(text=f"Status: {msg}")
        root.update_idletasks()

    def on_set():
        """Send the input values to the provided callback."""
        rf_mhz = safe_float(ent_rf.get().strip() or default_rf_mhz, default_rf_mhz)
        if_mhz = safe_float(ent_if.get().strip() or default_if_mhz, default_if_mhz)
        att = safe_float(ent_att.get().strip() or default_att, default_att)
        rf_hz = rf_mhz * 1e6
        if_hz = if_mhz * 1e6

        try:
            on_set_callback(rf_hz, if_hz, att)
            update_status("Values sent")
        except Exception as e:
            messagebox.showerror("Callback error", f"Error in callback: {e}")
            update_status("Error sending values")

    def close_connection_and_exit():
        """Disconnect safely, update status, and close GUI."""
        update_status("Disconnecting...")
        try:
            if hasattr(root, "ser") and root.ser.is_open:
                root.ser.close()
                print("Serial connection closed.")
        except Exception as e:
            print(f"Error closing connection: {e}")
        update_status("Disconnected")
        root.after(800, root.destroy)  # small delay so user can see status

    def try_connect():
        """Attempt to connect to device."""
        port = "socket://192.168.1.35:8889"  # adjust to your setup
        update_status("Connecting...")
        try:
            ser = serial.serial_for_url(port, baudrate=9600, timeout=1)
            time.sleep(0.1)
            root.ser = ser
            update_status(f"Connected ({port})")
            messagebox.showinfo("Connected", f"Connected to {port}")
            if on_connect_callback is not None:
                try:
                    on_connect_callback(ser)
                except Exception as cb_err:
                    messagebox.showerror("Connection callback error", f"Callback raised: {cb_err}")
        except Exception as e:
            update_status("Connection failed")
            messagebox.showerror("Connection failed", str(e))

    # Button frame
    btn_frame = ttk.Frame(frm)
    btn_frame.grid(row=3, column=0, columnspan=2, pady=(8, 0))
    ttk.Button(btn_frame, text="Set", command=on_set).pack(side="left", padx=6)
    ttk.Button(btn_frame, text="Exit", command=close_connection_and_exit).pack(side="left", padx=6)
    ttk.Button(btn_frame, text="Connect", command=lambda: try_connect()).pack(side="left", padx=6)

    root.mainloop()


# Example usage
if __name__ == "__main__":
    def example_handler(rf_hz, if_hz, att_db):
        print(f"Set values → RF: {rf_hz} Hz, IF: {if_hz} Hz, Att: {att_db} dB")

    show_param_dialog(1370.0, 89.0, 60.0, example_handler)
