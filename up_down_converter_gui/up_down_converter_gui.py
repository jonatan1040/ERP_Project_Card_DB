import time
import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports

from testercardDriver import upconvert, downconvert
from logger import log, set_widget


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

    att1_lbl = ttk.Label(frm, text="Upconverter Att1 (dB):")
    att1_lbl.grid(row=2, column=0, sticky="e", pady=4)
    ent_att1 = ttk.Entry(frm, width=20)
    ent_att1.grid(row=2, column=1, pady=4)
    ent_att1.insert(0, str(default_att1))

    att2_lbl = ttk.Label(frm, text="Upconverter Att2 (dB):")
    att2_lbl.grid(row=3, column=0, sticky="e", pady=4)
    ent_att2 = ttk.Entry(frm, width=20)
    ent_att2.grid(row=3, column=1, pady=4)
    ent_att2.insert(0, str(default_att2))

    # KA / KU buttons for downconvert
    band_choice = tk.StringVar(value="KA")
    band_frame = ttk.Frame(frm)
    ka_btn = ttk.Button(band_frame, text="KA", command=lambda: select_band("KA"))
    ku_btn = ttk.Button(band_frame, text="KU", command=lambda: select_band("KU"))
    ka_btn.grid(row=0, column=0, padx=6)
    ku_btn.grid(row=0, column=1, padx=6)
    band_frame.grid_remove()

    def select_band(band):
        band_choice.set(band)
        ka_btn.state(["pressed"] if band=="KA" else ["!pressed"])
        ku_btn.state(["pressed"] if band=="KU" else ["!pressed"])

    select_band("KA")  # default

    # Toggle Upconvert / Downconvert
    convert_choice = tk.StringVar(value="upconvert")

    def enable_att_fields():
        att1_lbl.grid()
        ent_att1.grid()
        att2_lbl.grid()
        ent_att2.grid()

    def disable_att_fields():
        att1_lbl.grid_remove()
        ent_att1.grid_remove()
        att2_lbl.grid_remove()
        ent_att2.grid_remove()

    def set_up():
        convert_choice.set("upconvert")
        up_btn.state(["pressed"])
        down_btn.state(["!pressed"])
        band_frame.grid_remove()
        enable_att_fields()

    def set_down():
        convert_choice.set("downconvert")
        down_btn.state(["pressed"])
        up_btn.state(["!pressed"])
        disable_att_fields()
        band_frame.grid(row=2, column=0, columnspan=2, pady=4)

    toggle_frame = ttk.Frame(frm)
    toggle_frame.grid(row=4, column=0, columnspan=2, pady=5)
    up_btn = ttk.Button(toggle_frame, text="Upconvert", command=set_up)
    down_btn = ttk.Button(toggle_frame, text="Downconvert", command=set_down)
    up_btn.grid(row=0, column=0, padx=6)
    down_btn.grid(row=0, column=1, padx=6)
    set_up()  # default

    # ---------------- STATUS ----------------
    status_lbl = ttk.Label(frm, text="Testercard: Not connected")
    status_lbl.grid(row=5, column=0, columnspan=2, pady=(6, 0))
    def update_status(msg):
        status_lbl.config(text=f"Testercard: {msg}")
        root.update_idletasks()

    testercard_status = "Not connected"
    root.tester_ser = None

    def find_tester_com():
        for port in serial.tools.list_ports.comports():
            if "Arduino Mega 2560" in (port.description or ""):
                return port.device
        return None

    # ---------------- LOG WINDOW ----------------
    txt_log = tk.Text(frm, width=50, height=25)
    txt_log.grid(row=0, column=2, rowspan=6, padx=(10,0))
    set_widget(txt_log)

    # ---------------- SET BUTTON ----------------
    def on_set():
        nonlocal testercard_status
        rf_mhz = safe_float(ent_rf.get(), default_rf_mhz)
        if_mhz = safe_float(ent_if.get(), default_if_mhz)
        rf_hz = rf_mhz * 1e6
        if_hz = if_mhz * 1e6
        att1 = safe_float(ent_att1.get(), default_att1)
        att2 = safe_float(ent_att2.get(), default_att2)

        if testercard_status != "Connected":
            log("Skipping convert → Testercard not connected")
            return

        try:
            if convert_choice.get() == "upconvert":
                upconvert(root.tester_ser, att1=att1, att2=att2, rfFreq=rf_hz, ifFreq=if_hz)
            else:
                downconvert(root.tester_ser, band=band_choice.get(), rfFreq=rf_hz, ifFreq=if_hz)
        except Exception as e:
            messagebox.showerror("Convert error", str(e))

    # ---------------- CONNECT/DISCONNECT ----------------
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

    def connect_tester():
        nonlocal testercard_status
        if root.tester_ser and getattr(root.tester_ser, "is_open", False):
            update_status("Already connected")
            return

        update_status("Connecting...")
        com = find_tester_com()
        if com is None:
            testercard_status = "Failed to connect"
            update_status(testercard_status)
            messagebox.showwarning("Device not found", "Could not find 'Arduino Mega 2560'.")
            return
        try:
            root.tester_ser = serial.Serial(com, 9600, timeout=1)
            time.sleep(0.15)
            testercard_status = "Connected"
            update_status(testercard_status)
            log("Testercard connected")
        except Exception as e:
            testercard_status = "Failed to connect"
            update_status(testercard_status)
            messagebox.showerror("Serial Error", f"Could not open {com}:\n{e}")

    # ---------------- EXIT ----------------
    def exit_gui():
        disconnect_tester()
        root.after(300, root.destroy)

    root.protocol("WM_DELETE_WINDOW", exit_gui)

    # ---------------- BUTTONS ----------------
    bframe = ttk.Frame(frm)
    bframe.grid(row=6, column=0, columnspan=2, pady=10)
    ttk.Button(bframe, text="Set", command=on_set).pack(side="left", padx=5)
    ttk.Button(bframe, text="Connect", command=connect_tester).pack(side="left", padx=5)
    ttk.Button(bframe, text="Exit", command=exit_gui).pack(side="left", padx=5)

    root.mainloop()


if __name__ == "__main__":
    def tester_handler(rf_hz, if_hz, att1, att2):
        log(f"Testercard SET → RF:{rf_hz}, IF:{if_hz}, Att1:{att1}, Att2:{att2}")

    show_param_dialog(
        11000, 1370,
        20, 30,
        tester_handler
    )
