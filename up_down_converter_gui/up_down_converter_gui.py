import time
import tkinter as tk
from tkinter import ttk, messagebox
import serial

def show_param_dialog(default_rf_mhz, default_if_mhz,
                      default_catalina, default_att1, default_att2,
                      on_hub_set_callback, on_catalina_callback=None, on_connect_callback=None):

    def safe_float(s, fallback):
        try:
            return float(s)
        except Exception:
            return float(fallback)

    root = tk.Tk()
    root.title("Set RF / IF / Att")
    root.resizable(False, False)

    frm = ttk.Frame(root, padding=12)
    frm.grid(row=0, column=0)

    # ------------------ INPUT FIELDS ------------------
    ttk.Label(frm, text="rfFreq (MHz):").grid(row=0, column=0, sticky="e", padx=4, pady=4)
    ent_rf = ttk.Entry(frm, width=20)
    ent_rf.grid(row=0, column=1, pady=4)
    ent_rf.insert(0, str(default_rf_mhz))

    ttk.Label(frm, text="ifFreq (MHz):").grid(row=1, column=0, sticky="e", padx=4, pady=4)
    ent_if = ttk.Entry(frm, width=20)
    ent_if.grid(row=1, column=1, pady=4)
    ent_if.insert(0, str(default_if_mhz))

    ttk.Label(frm, text="Catalina att (dB):").grid(row=2, column=0, sticky="e", padx=4, pady=4)
    ent_catalina = ttk.Entry(frm, width=20)
    ent_catalina.grid(row=2, column=1, pady=4)
    ent_catalina.insert(0, str(default_catalina))

    ttk.Label(frm, text="Upconverter Att1 (dB):").grid(row=3, column=0, sticky="e", padx=4, pady=4)
    ent_att1 = ttk.Entry(frm, width=20)
    ent_att1.grid(row=3, column=1, pady=4)
    ent_att1.insert(0, str(default_att1))

    ttk.Label(frm, text="Upconverter Att2 (dB):").grid(row=4, column=0, sticky="e", padx=4, pady=4)
    ent_att2 = ttk.Entry(frm, width=20)
    ent_att2.grid(row=4, column=1, pady=4)
    ent_att2.insert(0, str(default_att2))

    # ------------------ Upconvert / Downconvert toggle ------------------
    convert_choice = tk.StringVar(value="upconvert")  # default: upconvert
    toggle_frame = ttk.Frame(frm)
    toggle_frame.grid(row=5, column=0, columnspan=2, pady=4)

    def select_upconvert():
        convert_choice.set("upconvert")
        up_btn.state(["pressed"])
        down_btn.state(["!pressed"])

    def select_downconvert():
        convert_choice.set("downconvert")
        down_btn.state(["pressed"])
        up_btn.state(["!pressed"])

    up_btn = ttk.Button(toggle_frame, text="Upconvert", command=select_upconvert)
    up_btn.grid(row=0, column=0, padx=6)
    down_btn = ttk.Button(toggle_frame, text="Downconvert", command=select_downconvert)
    down_btn.grid(row=0, column=1, padx=6)

    # force initial toggle
    select_upconvert()

    # ------------------ STATUS ------------------
    status_lbl = ttk.Label(frm, text="Catalina: Not connected | Hub: Not connected")
    status_lbl.grid(row=6, column=0, columnspan=2, pady=(6, 0))

    def update_status(catalina_msg, hub_msg):
        status_lbl.config(text=f"Catalina: {catalina_msg} | Hub: {hub_msg}")
        root.update_idletasks()

    # --- CONNECTION VARIABLES ---
    root.catalina_ser = None
    root.hub_ser = None
    catalina_port = "socket://192.168.1.5:8889"
    hub_port = "socket://192.168.1.5:8888"

    catalina_status = "Not connected"
    hub_status = "Not connected"

    # ------------------ SET BUTTON ------------------
    def on_set():
        nonlocal catalina_status, hub_status

        # Read input values
        rf_mhz = safe_float(ent_rf.get().strip() or default_rf_mhz, default_rf_mhz)
        if_mhz = safe_float(ent_if.get().strip() or default_if_mhz, default_if_mhz)
        catalina_att = safe_float(ent_catalina.get().strip() or default_catalina, default_catalina)
        att1 = safe_float(ent_att1.get().strip() or default_att1, default_att1)
        att2 = safe_float(ent_att2.get().strip() or default_att2, default_att2)

        rf_hz = float(rf_mhz) * 1e6
        if_hz = float(if_mhz) * 1e6

        try:
            # Send to Hub only if connected
            if hub_status == "Connected" and on_hub_set_callback:
                on_hub_set_callback(float(rf_hz), float(if_hz), float(att1), float(att2))

            # Send Catalina Att only if Catalina is connected
            if catalina_status == "Connected" and on_catalina_callback:
                on_catalina_callback(float(catalina_att))

            # Upconvert / Downconvert logic
            from testercardDriver import upconvert, downconvert
            if convert_choice.get() == "upconvert":
                upconvert(att1=float(att1), att2=float(att2), rfFreq=float(rf_hz), ifFreq=float(if_hz))
            elif convert_choice.get() == "downconvert":
                downconvert(rfFreq=float(rf_hz), ifFreq=float(if_hz))
        except Exception as e:
            messagebox.showerror("Callback error", str(e))

    # ------------------ CONNECT/DISCONNECT ------------------
    def disconnect_all():
        nonlocal catalina_status, hub_status
        update_status("Disconnecting...", "Disconnecting...")
        try:
            if root.catalina_ser and getattr(root.catalina_ser, "is_open", False):
                root.catalina_ser.close()
            if root.hub_ser and getattr(root.hub_ser, "is_open", False):
                root.hub_ser.close()
        except:
            pass
        root.catalina_ser = None
        root.hub_ser = None
        catalina_status = "Not connected"
        hub_status = "Not connected"
        update_status(catalina_status, hub_status)

    def connect_both():
        nonlocal catalina_status, hub_status

        if (root.catalina_ser and getattr(root.catalina_ser, "is_open", False)) or \
           (root.hub_ser and getattr(root.hub_ser, "is_open", False)):
            disconnect_all()

        catalina_status = "Connecting..."
        update_status(catalina_status, hub_status)
        try:
            root.catalina_ser = serial.serial_for_url(catalina_port, baudrate=9600, timeout=1)
            time.sleep(0.05)
            catalina_status = "Connected"
        except Exception:
            root.catalina_ser = None
            catalina_status = "Failed to connect"
        update_status(catalina_status, hub_status)

        hub_status = "Connecting..."
        update_status(catalina_status, hub_status)
        try:
            root.hub_ser = serial.serial_for_url(hub_port, baudrate=9600, timeout=1)
            time.sleep(0.05)
            hub_status = "Connected"
        except Exception:
            root.hub_ser = None
            hub_status = "Failed to connect"
        update_status(catalina_status, hub_status)

        if on_connect_callback:
            try:
                on_connect_callback(root.catalina_ser, root.hub_ser)
            except Exception as e:
                messagebox.showerror("Callback error", str(e))

    # ------------------ EXIT ------------------
    def close_connection_and_exit():
        disconnect_all()
        root.after(600, root.destroy)

    root.protocol("WM_DELETE_WINDOW", close_connection_and_exit)

    # ------------------ BUTTONS ------------------
    btn_frame = ttk.Frame(frm)
    btn_frame.grid(row=7, column=0, columnspan=2, pady=(8, 0))

    ttk.Button(btn_frame, text="Set", command=on_set).pack(side="left", padx=6)
    ttk.Button(btn_frame, text="Connect", command=connect_both).pack(side="left", padx=6)
    ttk.Button(btn_frame, text="Exit", command=close_connection_and_exit).pack(side="left", padx=6)

    root.mainloop()


# =======================
# Example usage
# =======================
if __name__ == "__main__":
    def hub_handler(rf_hz, if_hz, att1_db, att2_db):
        print("HUB SET →", rf_hz, if_hz, att1_db, att2_db)

    def catalina_handler(att_db):
        print("CATALINA SET →", att_db)

    def upconvert(att1, att2, rfFreq, ifFreq):
        print("UPCONVERT →", att1, att2, rfFreq, ifFreq)

    def downconvert(rfFreq, ifFreq):
        print("DOWNCONVERT →", rfFreq, ifFreq)

    show_param_dialog(
        1370.0, 89.0, 10, 20, 30,
        hub_handler, catalina_handler
    )
