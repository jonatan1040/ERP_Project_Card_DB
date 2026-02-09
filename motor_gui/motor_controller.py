import serial
import time
import tkinter as tk
from tkinter import messagebox

POLL_INTERVAL = 0.15


# ================= MOTOR CONTROLLER =================
class MotorController:
    def __init__(self, port, baud=115200):
        self.ser = serial.Serial(port, baud, timeout=0)
        time.sleep(1)

        self.current_angle = 0.0
        self.state = "IDLE"

        self.send("HOME")

    def send(self, cmd):
        self.ser.write((cmd + "\n").encode())

    def _read(self):
        while self.ser.in_waiting:
            line = self.ser.readline().decode(errors="ignore").strip()
            if line.startswith("STATUS"):
                try:
                    _, ang, state = line.split()
                    self.current_angle = float(ang)
                    self.state = state
                except:
                    pass

    def goto(self, deg):
        self.send(f"GOTO {float(deg) % 360}")

    def move(self, deg):
        self.send(f"MOVE {float(deg)}")

    def home(self):
        self.send("HOME")

    def stop(self):
        self.send("STOP")

    def poll(self):
        self.send("STATUS")
        self._read()

    def close(self):
        self.stop()
        time.sleep(0.2)
        self.ser.close()


# ================= GUI =================
class MotorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Motor Absolute Controller")
        self.root.geometry("320x330")

        self.motor = None

        # -------- CONNECTION --------
        tk.Label(root, text="COM Port (e.g. COM3)").pack(pady=4)
        self.port_entry = tk.Entry(root, justify="center")
        self.port_entry.insert(0, "COM3")
        self.port_entry.pack()

        self.connect_btn = tk.Button(root, text="Connect", command=self.connect)
        self.connect_btn.pack(pady=6)

        self.status_lbl = tk.Label(root, text="DISCONNECTED", fg="red")
        self.status_lbl.pack(pady=4)

        # -------- MOTOR UI --------
        self.angle_var = tk.StringVar(value="0")
        self.pos_var = tk.StringVar(value="0.00°")

        tk.Label(root, text="Current Position").pack()
        tk.Label(root, textvariable=self.pos_var,
                 font=("Arial", 14)).pack(pady=4)

        tk.Label(root, text="Target Angle (0–360)").pack()
        self.angle_entry = tk.Entry(root, textvariable=self.angle_var,
                                    justify="center", state="disabled")
        self.angle_entry.pack(pady=4)

        self.goto_btn = tk.Button(root, text="Go To Absolute",
                                  command=self.goto, state="disabled")
        self.goto_btn.pack(pady=4)

        self.home_btn = tk.Button(root, text="Home",
                                  command=self.home, state="disabled")
        self.home_btn.pack(pady=4)

        self.stop_btn = tk.Button(root, text="EMERGENCY STOP",
                                  bg="red", fg="white",
                                  command=self.stop, state="disabled")
        self.stop_btn.pack(pady=8)

        root.protocol("WM_DELETE_WINDOW", self.on_close)

    # -------- CONNECTION --------
    def connect(self):
        port = self.port_entry.get().strip()
        try:
            self.motor = MotorController(port)
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))
            return

        self.status_lbl.config(text="CONNECTED", fg="green")
        self.enable_controls(True)
        self.poll()

    def enable_controls(self, enable):
        state = "normal" if enable else "disabled"
        self.angle_entry.config(state=state)
        self.goto_btn.config(state=state)
        self.home_btn.config(state=state)
        self.stop_btn.config(state=state)

    # -------- MOTOR COMMANDS --------
    def goto(self):
        try:
            angle = float(self.angle_var.get())
            if 0 <= angle <= 360:
                self.motor.goto(angle)
        except:
            pass

    def home(self):
        self.motor.home()

    def stop(self):
        self.motor.stop()

    # -------- POLLING --------
    def poll(self):
        if not self.motor:
            return

        self.motor.poll()
        self.pos_var.set(f"{self.motor.current_angle:.2f}°")

        self.root.after(int(POLL_INTERVAL * 1000), self.poll)

    # -------- CLOSE --------
    def on_close(self):
        if self.motor:
            self.motor.home()
            time.sleep(0.6)
            self.motor.close()
        self.root.destroy()


# ================= RUN =================
if __name__ == "__main__":
    root = tk.Tk()
    MotorGUI(root)
    root.mainloop()
