# import serial, time, tkinter as tk
# from tkinter import messagebox
#
# PORT = "COM3"
# BAUD = 115200
# POLL_MS = 100
#
# class MotorGUI:
#     def __init__(self, root):
#         self.root = root
#         root.title("Motor Control")
#
#         try:
#             self.ser = serial.Serial(PORT, BAUD, timeout=0)
#             time.sleep(1)
#         except Exception as e:
#             messagebox.showerror("Serial Error", str(e))
#             root.destroy()
#             return
#
#         self.current = tk.StringVar(value="0.00")
#         self.target  = tk.StringVar(value="0")
#         self.status  = tk.StringVar(value="IDLE")
#
#         tk.Label(root, text="Current Angle").pack()
#         tk.Label(root, textvariable=self.current, font=("Arial", 16)).pack()
#
#         tk.Label(root, text="Target Angle").pack()
#         tk.Entry(root, textvariable=self.target).pack()
#
#         tk.Button(root, text="GOTO", command=self.goto).pack()
#         tk.Button(root, text="MOVE", command=self.move).pack()
#         tk.Button(root, text="HOME", command=lambda: self.send("HOME")).pack()
#         # tk.Button(root, text="STOP", bg="red", fg="white",command=lambda: self.send("STOP")).pack()
#
#         tk.Label(root, textvariable=self.status).pack()
#
#         root.protocol("WM_DELETE_WINDOW", self.close)
#
#         self.send("HOME")
#         self.poll()
#
#     def send(self, cmd):
#         try:
#             self.ser.write((cmd + "\n").encode())
#         except:
#             pass
#
#     def poll(self):
#         try:
#             while self.ser.in_waiting:
#                 line = self.ser.readline().decode().strip()
#                 self.parse(line)
#         except:
#             pass
#
#         self.send("STATUS")
#         self.root.after(POLL_MS, self.poll)
#
#     def parse(self, line):
#         if line.startswith("POS"):
#             self.current.set(line.split()[1])
#         elif line.startswith("STATUS"):
#             _, ang, state = line.split()
#             self.current.set(ang)
#             self.status.set(state)
#
#     def goto(self):
#         try:
#             self.send(f"GOTO {float(self.target.get()) % 360}")
#         except:
#             pass
#
#     def move(self):
#         try:
#             self.send(f"MOVE {float(self.target.get())}")
#         except:
#             pass
#
#     def close(self):
#         self.send("STOP")
#         self.ser.close()
#         self.root.destroy()
#
# root = tk.Tk()
# MotorGUI(root)
# root.mainloop()



# import serial, time, tkinter as tk
# from tkinter import messagebox
# from serial.tools import list_ports
#
# BAUD = 115200
# POLL_MS = 100
#
#
# class MotorGUI:
#     def __init__(self, root):
#         self.root = root
#         root.title("Motor Control")
#
#         self.ser = None
#
#         # ---------- COM PORT SELECTION ----------
#         tk.Label(root, text="Select COM Port").pack()
#
#         self.port_var = tk.StringVar()
#         self.ports = self.get_ports()
#
#         self.port_menu = tk.OptionMenu(root, self.port_var, *self.ports)
#         self.port_menu.pack()
#
#         tk.Button(root, text="Connect", command=self.connect).pack(pady=2)
#         tk.Button(root, text="Disconnect", command=self.disconnect).pack(pady=2)
#
#         # ---------- CONNECTION STATUS ----------
#         self.conn_status = tk.StringVar(value="DISCONNECTED")
#         tk.Label(root, textvariable=self.conn_status, fg="blue").pack(pady=4)
#
#         # ---------- EXISTING UI ----------
#         self.current = tk.StringVar(value="0.00")
#         self.target = tk.StringVar(value="0")
#         self.status = tk.StringVar(value="IDLE")
#
#         tk.Label(root, text="Current Angle").pack()
#         tk.Label(root, textvariable=self.current, font=("Arial", 16)).pack()
#
#         tk.Label(root, text="Target Angle").pack()
#         tk.Entry(root, textvariable=self.target).pack()
#
#         tk.Button(root, text="GOTO", command=self.goto).pack()
#         tk.Button(root, text="MOVE", command=self.move).pack()
#         tk.Button(root, text="HOME", command=lambda: self.send("HOME")).pack()
#
#         tk.Label(root, textvariable=self.status).pack()
#
#         root.protocol("WM_DELETE_WINDOW", self.close)
#
#     # ---------- PORT UTILS ----------
#     def get_ports(self):
#         ports = [p.device for p in list_ports.comports()]
#         return ports if ports else ["NO PORTS"]
#
#     # ---------- CONNECT / DISCONNECT ----------
#     def connect(self):
#         if self.ser:
#             return
#
#         port = self.port_var.get()
#         if not port or port == "NO PORTS":
#             messagebox.showerror("Error", "No COM port selected")
#             return
#
#         self.conn_status.set("CONNECTING…")
#         self.root.update_idletasks()
#
#         try:
#             self.ser = serial.Serial(port, BAUD, timeout=0)
#             time.sleep(1)
#             self.send("HOME")
#             self.conn_status.set("CONNECTED")
#             self.poll()
#         except Exception as e:
#             self.conn_status.set("DISCONNECTED")
#             messagebox.showerror("Serial Error", str(e))
#             self.ser = None
#
#     def disconnect(self):
#         if self.ser:
#             self.send("STOP")
#             self.ser.close()
#             self.ser = None
#
#         self.conn_status.set("DISCONNECTED")
#         self.status.set("IDLE")
#
#     # ---------- SERIAL ----------
#     def send(self, cmd):
#         if self.ser:
#             try:
#                 self.ser.write((cmd + "\n").encode())
#             except:
#                 pass
#
#     def poll(self):
#         if not self.ser:
#             return
#
#         try:
#             while self.ser.in_waiting:
#                 line = self.ser.readline().decode().strip()
#                 self.parse(line)
#         except:
#             pass
#
#         self.send("STATUS")
#         self.root.after(POLL_MS, self.poll)
#
#     def parse(self, line):
#         if line.startswith("POS"):
#             self.current.set(line.split()[1])
#         elif line.startswith("STATUS"):
#             _, ang, state = line.split()
#             self.current.set(ang)
#             self.status.set(state)
#
#     # ---------- COMMANDS ----------
#     def goto(self):
#         try:
#             self.send(f"GOTO {float(self.target.get()) % 360}")
#         except:
#             pass
#
#     def move(self):
#         try:
#             self.send(f"MOVE {float(self.target.get())}")
#         except:
#             pass
#
#     # ---------- CLOSE ----------
#     def close(self):
#         self.disconnect()
#         self.root.destroy()
#
#
# root = tk.Tk()
# MotorGUI(root)
# root.mainloop()








import serial, time, tkinter as tk
from tkinter import messagebox
from serial.tools import list_ports

BAUD = 115200
POLL_MS = 100


class MotorGUI:
    def __init__(self, root):
        self.root = root
        root.title("Motor Control")

        self.ser = None
        self.current_port = None

        # ---------- COM PORT SELECTION ----------
        tk.Label(root, text="Select COM Port").pack()

        self.port_var = tk.StringVar()
        self.ports = self.get_ports()
        self.port_menu = tk.OptionMenu(root, self.port_var, *self.ports)
        self.port_menu.pack()

        # auto-connect when selection changes
        self.port_var.trace_add("write", self.on_port_selected)

        # ---------- CONNECTION STATUS ----------
        self.conn_status = tk.StringVar(value="DISCONNECTED")
        tk.Label(root, textvariable=self.conn_status, fg="blue").pack(pady=4)

        # ---------- EXISTING UI ----------
        self.current = tk.StringVar(value="0.00")
        self.target = tk.StringVar(value="0")
        self.status = tk.StringVar(value="IDLE")

        tk.Label(root, text="Current Angle").pack()
        tk.Label(root, textvariable=self.current, font=("Arial", 16)).pack()

        tk.Label(root, text="Target Angle").pack()
        tk.Entry(root, textvariable=self.target).pack()

        tk.Button(root, text="GOTO", command=self.goto).pack()
        tk.Button(root, text="MOVE", command=self.move).pack()
        tk.Button(root, text="HOME", command=lambda: self.send("HOME")).pack()

        tk.Label(root, textvariable=self.status).pack()

        root.protocol("WM_DELETE_WINDOW", self.close)

    # ---------- PORT UTILS ----------
    def get_ports(self):
        ports = [p.device for p in list_ports.comports()]
        return ports if ports else ["NO PORTS"]

    # ---------- AUTO CONNECT ----------
    def on_port_selected(self, *_):
        port = self.port_var.get()
        if not port or port == "NO PORTS":
            return

        if port == self.current_port:
            return  # already connected

        self.disconnect()
        self.connect(port)

    def connect(self, port):
        self.conn_status.set("CONNECTING…")
        self.root.update_idletasks()

        try:
            self.ser = serial.Serial(port, BAUD, timeout=0)
            time.sleep(1)
            self.current_port = port
            self.conn_status.set(f"CONNECTED ({port})")
            self.send("HOME")
            self.poll()
        except Exception as e:
            self.conn_status.set("DISCONNECTED")
            self.ser = None
            self.current_port = None
            messagebox.showerror("Serial Error", str(e))

    def disconnect(self):
        if self.ser:
            try:
                self.send("STOP")
                self.ser.close()
            except:
                pass

        self.ser = None
        self.current_port = None
        self.conn_status.set("DISCONNECTED")
        self.status.set("IDLE")

    # ---------- SERIAL ----------
    def send(self, cmd):
        if self.ser:
            try:
                self.ser.write((cmd + "\n").encode())
            except:
                pass

    def poll(self):
        if not self.ser:
            return

        try:
            while self.ser.in_waiting:
                line = self.ser.readline().decode().strip()
                self.parse(line)
        except:
            pass

        self.send("STATUS")
        self.root.after(POLL_MS, self.poll)

    def parse(self, line):
        if line.startswith("STATUS"):
            try:
                _, ang, state = line.split()
                self.current.set(ang)
                self.status.set(state)
            except:
                pass

    # ---------- COMMANDS ----------
    def goto(self):
        try:
            self.send(f"GOTO {float(self.target.get()) % 360}")
        except:
            pass

    def move(self):
        try:
            self.send(f"MOVE {float(self.target.get())}")
        except:
            pass

    # ---------- CLOSE ----------
    def close(self):
        self.disconnect()
        self.root.destroy()


root = tk.Tk()
MotorGUI(root)
root.mainloop()
