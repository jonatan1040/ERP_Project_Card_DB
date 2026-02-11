import serial, time, tkinter as tk
from tkinter import messagebox
from serial.tools import list_ports

BAUD = 115200
POLL_MS = 100
PORT_REFRESH_MS = 1000


class MotorGUI:
    def __init__(self, root):
        self.root = root
        root.title("Motor Control")

        self.ser = None
        self.connected_port = None

        # ---------- COM PORT SELECTION ----------
        tk.Label(root, text="Select COM Port").pack()

        self.port_var = tk.StringVar()
        self.port_var.trace_add("write", self.on_port_selected)

        self.port_menu = tk.OptionMenu(root, self.port_var, "")
        self.port_menu.pack()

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

        # start auto refresh
        self.ports = []
        self.refresh_ports()

    # ---------- PORT HANDLING ----------
    def get_ports(self):
        ports = [p.device for p in list_ports.comports()]
        return ports if ports else ["NO PORTS"]

    def refresh_ports(self):
        new_ports = self.get_ports()

        if new_ports != self.ports:
            self.ports = new_ports
            menu = self.port_menu["menu"]
            menu.delete(0, "end")

            for p in self.ports:
                menu.add_command(label=p, command=lambda v=p: self.port_var.set(v))

            if self.port_var.get() not in self.ports:
                self.port_var.set(self.ports[0])

        self.root.after(PORT_REFRESH_MS, self.refresh_ports)

    def on_port_selected(self, *_):
        port = self.port_var.get()

        if port == "NO PORTS":
            self.disconnect()
            return

        if port == self.connected_port:
            return

        self.disconnect()
        self.connect(port)

    # ---------- CONNECT / DISCONNECT ----------
    def connect(self, port):
        self.conn_status.set("CONNECTING…")
        self.root.update_idletasks()

        try:
            self.ser = serial.Serial(port, BAUD, timeout=0)
            time.sleep(1)
            self.connected_port = port
            self.send("HOME")
            self.conn_status.set(f"CONNECTED ({port})")
            self.poll()
        except Exception as e:
            self.ser = None
            self.connected_port = None
            self.conn_status.set("DISCONNECTED")
            messagebox.showerror("Serial Error", str(e))

    def disconnect(self):
        if self.ser:
            try:
                self.send("STOP")
                self.ser.close()
            except:
                pass

        self.ser = None
        self.connected_port = None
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
        if line.startswith("POS"):
            self.current.set(line.split()[1])
        elif line.startswith("STATUS"):
            _, ang, state = line.split()
            self.current.set(ang)
            self.status.set(state)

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
