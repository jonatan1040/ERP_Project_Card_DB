import pdb
import time
import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports

from testercardDriver import downconvert,upconvert


def show_param_dialog(default_rf_mhz, default_if_mhz,
                      default_att1, default_att2,
                      on_testercard_set_callback, on_connect_callback=None):
    def safe_float(value, fallback):
        try:
            return float(value)
        except Exception:
            return float(fallback)

    root = tk.Tk()
    root.title("Up/Down Converter Control")
    root.resizable(False, False)

    frm = ttk.Frame(root, padding=12)
    frm.grid(row=0, column=0)

    # ----------------- INPUT FIELDS ------------------
    ttk.Label(frm, text="rfFreq (MHz):").grid(row=0, column=0, sticky="e", pady=4)
    ent_rf = ttk.Entry(frm, width=20)
    ent_rf.grid(row=0, column=1, pady=4)
    ent_rf.insert(0, str(default_rf_mhz))

    ttk.Label(frm, text="ifFreq (MHz):").grid(row=1, column=0, sticky="e", pady=4)
    ent_if = ttk.Entry(frm, width=20)
    ent_if.grid(row=1, column=1, pady=4)
    ent_if.insert(0, str(default_if_mhz))

    ttk.Label(frm, text="Upconverter Att1 (dB):").grid(row=2, column=0, sticky="e", pady=4)
    ent_att1 = ttk.Entry(frm, width=20)
    ent_att1.grid(row=2, column=1, pady=4)
    ent_att1.insert(0, str(default_att1))

    ttk.Label(frm, text="Upconverter Att2 (dB):").grid(row=3, column=0, sticky="e", pady=4)
    ent_att2 = ttk.Entry(frm, width=20)
    ent_att2.grid(row=3, column=1, pady=4)
    ent_att2.insert(0, str(default_att2))

    # ---------------- TOGGLE ----------------
    convert_choice = tk.StringVar(value="upconvert")

    def set_up():
        convert_choice.set("upconvert")
        up_btn.state(["pressed"])
        down_btn.state(["!pressed"])

    def set_down():
        convert_choice.set("downconvert")
        down_btn.state(["pressed"])
        up_btn.state(["!pressed"])

    toggle_frame = ttk.Frame(frm)
    toggle_frame.grid(row=4, column=0, columnspan=2, pady=5)

    up_btn = ttk.Button(toggle_frame, text="Upconvert", command=set_up)
    up_btn.grid(row=0, column=0, padx=6)

    down_btn = ttk.Button(toggle_frame, text="Downconvert", command=set_down)
    down_btn.grid(row=0, column=1, padx=6)

    set_up()  # default

    # ---------------- STATUS ----------------
    status_lbl = ttk.Label(frm, text="Testercard: Not connected")
    status_lbl.grid(row=5, column=0, columnspan=2, pady=(6, 0))

    def update_status(msg):
        status_lbl.config(text=f"Testercard: {msg}")
        root.update_idletasks()

    # ---------------- CONNECTION STATE ----------------
    testercard_status = "Not connected"
    root.tester_ser = None

    # -------- FIND ARDUINO MEGA --------
    def find_tester_com():
        for port in serial.tools.list_ports.comports():
            if "Arduino Mega 2560" in (port.description or ""):
                return port.device
        return None

    # ---------------- SET BUTTON -------------------
    def on_set():
        nonlocal testercard_status

        rf_mhz = safe_float(ent_rf.get(), default_rf_mhz)
        if_mhz = safe_float(ent_if.get(), default_if_mhz)
        att1 = safe_float(ent_att1.get(), default_att1)
        att2 = safe_float(ent_att2.get(), default_att2)

        rf_hz = rf_mhz * 1e6
        if_hz = if_mhz * 1e6
        # Testercard callback (if user provided)
        if testercard_status == "Connected" and on_testercard_set_callback:
            try:
                on_testercard_set_callback(rf_hz, if_hz, att1, att2)
            except Exception as e:
                messagebox.showerror("Callback error", str(e))

        # Only allow conversion when connected
        if testercard_status != "Connected":
            print("Skipping convert → Testercard not connected")
            return

        try:
            if convert_choice.get() == "upconvert":
                upconvert(root.tester_ser, att1=att1, att2=att2,
                          rfFreq=rf_hz, ifFreq=if_hz)
            else:
                downconvert(root.tester_ser, rfFreq=rf_hz, ifFreq=if_hz)
        except Exception as e:
            messagebox.showerror("Convert error", str(e))

    # ---------------- DISCONNECT --------------------
    def disconnect_tester():
        nonlocal testercard_status
        update_status("Disconnecting...")

        try:
            if root.tester_ser and getattr(root.tester_ser, "is_open", False):
                root.tester_ser.close()
        except:
            pass

        root.tester_ser = None
        testercard_status = "Not connected"
        update_status(testercard_status)

    # ---------------- CONNECT --------------------
    def connect_tester():
        nonlocal testercard_status

        # ❗ Already connected → do nothing
        if root.tester_ser and getattr(root.tester_ser, "is_open", False):
            update_status("Already connected")
            return

        update_status("Connecting...")

        com = find_tester_com()
        if com is None:
            testercard_status = "Failed to connect"
            update_status(testercard_status)
            messagebox.showwarning(
                "Device not found",
                "Could not find 'Arduino Mega 2560'.\nCheck USB cable."
            )
            return

        try:
            root.tester_ser = serial.Serial(com, 9600, timeout=1)
            time.sleep(0.15)
            testercard_status = "Connected"
            update_status(testercard_status)
        except Exception as e:
            testercard_status = "Failed to connect"
            update_status(testercard_status)
            messagebox.showerror("Serial Error", f"Could not open {com}:\n{e}")
            return

        if on_connect_callback:
            try:
                on_connect_callback(root.tester_ser)
            except:
                pass

    # ---------------- EXIT --------------------
    def exit_gui():
        disconnect_tester()
        root.after(300, root.destroy)

    root.protocol("WM_DELETE_WINDOW", exit_gui)

    # ---------------- BUTTONS --------------------
    bframe = ttk.Frame(frm)
    bframe.grid(row=6, column=0, columnspan=2, pady=10)

    ttk.Button(bframe, text="Set", command=on_set).pack(side="left", padx=5)
    ttk.Button(bframe, text="Connect", command=connect_tester).pack(side="left", padx=5)
    ttk.Button(bframe, text="Exit", command=exit_gui).pack(side="left", padx=5)

    root.mainloop()


# ================= TEST EXAMPLE ==================
if __name__ == "__main__":
    def tester_handler(rf_hz, if_hz, att1, att2):
        print("Testercard SET →", rf_hz, if_hz, att1, att2)


    show_param_dialog(
        11000, 1370,  # RF, IF defaults
        20, 30,  # Att1, Att2 defaults
        tester_handler
    )
