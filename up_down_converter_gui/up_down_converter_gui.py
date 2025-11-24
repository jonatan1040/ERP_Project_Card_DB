# up_down_converter_gui.py
import tkinter as tk
from tkinter import ttk
from logger import add_text_widget_handler, log
import testercardDriver as driver


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Up/Down Converter")
        self.testercard_ser = None

        self.mode = tk.StringVar(value="upconvert")
        self.band = tk.StringVar(value="KA")

        root.columnconfigure(1, weight=1)

        left = ttk.Frame(root, padding=10)
        left.grid(row=0, column=0, sticky="nw")

        # -----------------------------------
        # RF FREQ
        # -----------------------------------
        ttk.Label(left, text="RF Freq (MHz):").grid(row=0, column=0, sticky="w")
        self.rf_entry = ttk.Entry(left, width=15)
        self.rf_entry.insert(0, "11000")
        self.rf_entry.grid(row=0, column=1, pady=3, sticky="w")

        # -----------------------------------
        # IF FREQ
        # -----------------------------------
        ttk.Label(left, text="IF Freq (MHz):").grid(row=1, column=0, sticky="w")
        self.if_entry = ttk.Entry(left, width=15)
        self.if_entry.insert(0, "1370")
        self.if_entry.grid(row=1, column=1, pady=3, sticky="w")

        # -----------------------------------
        # ATT1
        # -----------------------------------
        self.att1_lbl = ttk.Label(left, text="Att1 (dB):")
        self.att1_lbl.grid(row=2, column=0, sticky="w")
        self.att1_entry = ttk.Entry(left, width=10)
        self.att1_entry.insert(0, "10")
        self.att1_entry.grid(row=2, column=1, sticky="w")

        # -----------------------------------
        # ATT2
        # -----------------------------------
        self.att2_lbl = ttk.Label(left, text="Att2 (dB):")
        self.att2_lbl.grid(row=3, column=0, sticky="w")
        self.att2_entry = ttk.Entry(left, width=10)
        self.att2_entry.insert(0, "20")
        self.att2_entry.grid(row=3, column=1, sticky="w")

        # -----------------------------------
        # MODE BUTTONS
        # -----------------------------------
        mode_frame = ttk.Frame(left)
        mode_frame.grid(row=4, column=0, columnspan=2, pady=8, sticky="w")

        self.btn_up = ttk.Button(mode_frame, text="Upconvert",
                                 command=lambda: self.set_mode("upconvert"))
        self.btn_up.grid(row=0, column=0, padx=5)

        self.btn_down = ttk.Button(mode_frame, text="Downconvert",
                                   command=lambda: self.set_mode("downconvert"))
        self.btn_down.grid(row=0, column=1, padx=5)

        # -----------------------------------
        # BAND BUTTONS (DOWNCONVERT ONLY)
        # -----------------------------------
        self.band_frame = ttk.Frame(left)

        ttk.Label(self.band_frame).grid(row=0, column=0, padx=(0, 5))

        self.btn_ka = ttk.Button(self.band_frame, text="KA",
                                 command=lambda: self.set_band("KA"))
        self.btn_ka.grid(row=0, column=1, padx=5)

        self.btn_ku = ttk.Button(self.band_frame, text="KU",
                                 command=lambda: self.set_band("KU"))
        self.btn_ku.grid(row=0, column=2, padx=5)

        # KA is selected by default visually
        self.btn_ka.state(["pressed"])

        # -----------------------------------
        # CONNECT + SET
        # -----------------------------------
        action_row = ttk.Frame(left)
        action_row.grid(row=5, column=0, columnspan=2, pady=10)

        self.btn_connect = ttk.Button(action_row, text="Connect", command=self.connect_btn)
        self.btn_connect.grid(row=0, column=0, padx=5)

        self.btn_set = ttk.Button(action_row, text="Set", command=self.on_set)
        self.btn_set.grid(row=0, column=1, padx=5)

        # STATUS LABEL
        self.status_lbl = ttk.Label(left, text="Testercard: Not Connected")
        self.status_lbl.grid(row=6, column=0, columnspan=2, pady=(5, 0), sticky="w")

        # -----------------------------------
        # LOG WINDOW
        # -----------------------------------
        log_frame = ttk.LabelFrame(root, text="Log")
        log_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        root.rowconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_text = tk.Text(log_frame, width=60, height=22, state="disabled")
        self.log_text.grid(row=0, column=0, sticky="nsew")

        add_text_widget_handler(self.log_text)

        # Default mode setup
        self.set_mode("upconvert")

    # ============================================================
    # MODE HANDLER
    # ============================================================
    def set_mode(self, mode):
        self.mode.set(mode)

        if mode == "upconvert":
            self.btn_up.state(["pressed"])
            self.btn_down.state(["!pressed"])
        else:
            self.btn_down.state(["pressed"])
            self.btn_up.state(["!pressed"])

        ROW_ATT1 = 2
        ROW_ATT2 = 3
        ROW_BAND = 2

        if mode == "upconvert":
            self.att1_lbl.grid(row=ROW_ATT1, column=0, sticky="w")
            self.att1_entry.grid(row=ROW_ATT1, column=1, sticky="w")

            self.att2_lbl.grid(row=ROW_ATT2, column=0, sticky="w")
            self.att2_entry.grid(row=ROW_ATT2, column=1, sticky="w")

            self.band_frame.grid_remove()

        else:
            self.att1_lbl.grid_remove()
            self.att1_entry.grid_remove()
            self.att2_lbl.grid_remove()
            self.att2_entry.grid_remove()

            self.band_frame.grid(row=ROW_BAND, column=0, columnspan=2, sticky="w")

    # ============================================================
    # BAND HANDLER (NEW + FIXED)
    # ============================================================
    def set_band(self, band):
        self.band.set(band)

        if band == "KA":
            self.btn_ka.state(["pressed"])
            self.btn_ku.state(["!pressed"])
        else:
            self.btn_ku.state(["pressed"])
            self.btn_ka.state(["!pressed"])

        log(f"Band selected: {band}")

    # ============================================================
    # CONNECTION
    # ============================================================
    def connect_btn(self):
        if self.testercard_ser:
            log("Already connected – skipping reconnect")
            return

        log("Searching for Testercard...")
        port = driver.find_testercard_port()
        if not port:
            self.status_lbl.config(text="Testercard: Not Connected")
            return

        log(f"Connecting to {port}...")
        self.testercard_ser = driver.connect_testercard(port)

        if self.testercard_ser:
            self.status_lbl.config(text="Testercard: Connected")
            log("Connected successfully")
        else:
            self.status_lbl.config(text="Testercard: Not Connected")

    # ============================================================
    # SEND COMMAND
    # ============================================================
    def on_set(self):
        if not self.testercard_ser:
            log("ERROR: Testercard not connected")
            return

        try:
            rf = float(self.rf_entry.get()) * 1e6
            ifreq = float(self.if_entry.get()) * 1e6
        except:
            log("ERROR: Invalid RF/IF values")
            return

        if self.mode.get() == "upconvert":
            try:
                att1 = float(self.att1_entry.get())
                att2 = float(self.att2_entry.get())
            except:
                log("ERROR: Invalid ATT values")
                return

            driver.upconvert(self.testercard_ser, att1, att2, rf, ifreq)

        else:
            driver.downconvert(self.testercard_ser, self.band.get(), rf, ifreq)


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
