import logging
import os
import platform
import socket
import select
import time
import threading
from enum import Enum


class Target_state(Enum):
    OFF = 0  # NO CONNECTIVITY
    CONNECT = 1
    FILE_DOWNLOADING = 2
    FILE_DOWNLOADING_END = 3

class Target:

    from Tests.commFunctions import get_params_file
    GUI_TX_RX_PORT_DEFAULT = 8889 # the UDP port that the target is communicates with
    TARGET_IP_DEFAULT      = '192.168.1.5' # get_params_file()["ips"]["unit_ip"]

    response_to_ping: bool = False

    def __init__(self, ip_addr=TARGET_IP_DEFAULT, port=GUI_TX_RX_PORT_DEFAULT):
        self.ip_addr = ip_addr
        self.port = port
        self.target_state = Target_state.OFF
        self.message_counter = 0
        self.udp_init = False
        self.tx_lock = threading.Lock()
        self.rx_lock = threading.Lock()

    def __ping_target(self):
        current_os = platform.system().lower()
        if current_os == "windows":
            parameter = "-n"
            redirect = "nul"
        else:
            parameter = "-c"
            redirect = "/dev/null 2>&1"

        exit_code = os.system(f"ping {parameter} 1 -w 1 {self.ip_addr} > {redirect}")

        return exit_code

    def close_udp_comm(self):
        if not self.udp_init:
            return

        self.io_socket.close()
        self.udp_init = False

    def __init_udp_comm(self):
        try:
            self.io_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

            self.io_socket.bind(('0.0.0.0', self.port))# ToDo: Bind to self.ip_addr, self.port
            self.udp_init = True
            return True

        except OSError as err:
            logging.error(f"Socket init err {err}")

        return False

    def __send_udp(self, data):
        try:
            self.io_socket.sendto(data, (self.ip_addr, self.port))
            self.message_counter += 1
            return True
        except OSError as err:
            logging.error(f"Send err {err}")
        return False


    def test_ip_connectivity(self):
        if (0 == self.__ping_target()):
            self.response_to_ping = True
        else:
            self.response_to_ping = False

        return self.response_to_ping

    def send_udp(self, data):
        try:
            self.tx_lock.acquire()
            if not self.udp_init:
                self.__init_udp_comm()

            self.__send_udp(data)
        finally:
            self.tx_lock.release()

    def __recv_timeout(self, sock, bytes_to_read, timeout_seconds):
        sock.setblocking(False)
        ready = select.select([sock], [], [], timeout_seconds)
        if ready[0]:
            return sock.recv(bytes_to_read)

        raise socket.timeout()

    def flush_tx_socket(self):
        empty = False
        while not empty:
            try:
                data = self.__recv_timeout(self.io_socket, 1500, 0)
                time.sleep(0.1)
            except Exception as e:
                empty = True

    def recive_udp(self):
        from Tests.commFunctions import turn_ps_on
        try:
            data = self.__recv_timeout(self.io_socket, 1500, 1.5)
            return True, data
        except Exception as e:
            logging.error(f"Recive err {e}")
            turn_ps_on(0)
            time.sleep(0.1)
            turn_ps_on()
            # time.sleep(30)
            time.sleep(18)
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs()
            CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            # from Drivers.test import create_check_sw_hw_pic_regs_class
            # create_check_sw_hw_pic_regs_class()

        return False, None
