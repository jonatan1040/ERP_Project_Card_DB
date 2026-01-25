import serial
import time

PORT = "COM3"
BAUD = 115200
POLL_INTERVAL = 0.1  # seconds


class MotorController:
    def __init__(self, port=PORT, baud=BAUD):
        self.ser = serial.Serial(port, baud, timeout=0)
        time.sleep(1)

        self.current_angle = 0.0
        self.state = "IDLE"

        # Home on startup (same as GUI)
        self.send("HOME")

    # ---------- low level ----------
    def send(self, cmd):
        self.ser.write((cmd + "\n").encode())

    def _read_once(self):
        while self.ser.in_waiting:
            line = self.ser.readline().decode(errors="ignore").strip()
            self._parse(line)

    def _parse(self, line):
        # Expected:
        # STATUS <angle> <STATE>
        if not line.startswith("STATUS"):
            return
        try:
            _, ang, state = line.split()
            self.current_angle = float(ang)
            self.state = state
        except ValueError:
            pass  # ignore partial / malformed lines

    # ---------- public API ----------
    def goto(self, deg):
        self.send(f"GOTO {float(deg) % 360}")

    def move(self, deg):
        self.send(f"MOVE {float(deg)}")

    def home(self):
        self.send("HOME")

    def stop(self):
        self.send("STOP")

    def get_position(self):
        self._read_once()
        return self.current_angle

    def get_state(self):
        self._read_once()
        return self.state

    def wait_until_idle(self, timeout=None):
        start = time.time()
        while True:
            self.send("STATUS")
            time.sleep(POLL_INTERVAL)
            self._read_once()

            if self.state in ("IDLE", "STOPPED"):
                return True

            if timeout and time.time() - start > timeout:
                return False

    def close(self):
        self.stop()
        time.sleep(0.2)
        self.ser.close()


# ---------------- USAGE (same script) ----------------
# 1.if motor when starting is not at 0 then move the motor manually to 0 and disconnect and reconnect the mini usb to teensy
# 2.when motor start it first goes to 0 automatacly if not see step 1
# 3.goto function is steps from 0 (0-360 degrees)
# 4.move function is steps from current position (+/- 180 degrees)
# 5.wait_until_idle function is to wait for motor rotation to end (instead of sending multipule goto/move it lets you know when rotation finish this is also needed for saving 0 position)
# 6.get_position function give you the position the motor is currently is from 0

if __name__ == "__main__":
    motor = MotorController()

    motor.goto(100)
    motor.wait_until_idle()
    print("Position:", motor.get_position())

    motor.move(-25)
    motor.wait_until_idle()
    print("Position:", motor.get_position())

    motor.home()
    motor.wait_until_idle()
    print("Position:", motor.get_position())

    motor.close()
