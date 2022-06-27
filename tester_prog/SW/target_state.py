import logging
import os
import platform
import socket
import select
import time
import threading
from enum import Enum


class Conectivity_status(Enum):
    not_connected = 0
    ip_connectd = 1
    udp_connectd = 2


class Target_state(Enum):
    OFF = 0  # NO CONNECTIVITY
    NORMAL_CONNECT = 1
    REBOOT_TO_SWU = 2
    SWU_INIT = 3
    SOFTWARE_DOWNLOADING = 4
    SOFTWARE_DOWNLOADING_END = 5
    REBOOT_AFTER_DOWNLOAD = 6


class Target:
    SWU_TX_RX_PORT = 12226 # the UDP port that the target is listen for commands
    SWU_RX_STATUS_PORT = 20000
    SWU_RX_STREAM_PORT = 20001

    def __init__(self, ip_addr="199.168.0.1", rx_port=SWU_RX_STATUS_PORT, tx_port=SWU_TX_RX_PORT,
                 stream_port=SWU_RX_STREAM_PORT, monitoring_interval=1):
        self.ip_addr = ip_addr
        self.rx_port = rx_port
        self.tx_port = tx_port
        self.stream_port = stream_port
        self.monitoring_intrval = monitoring_interval
        self.target_state = Target_state.OFF
        self.conectivity_stat = Conectivity_status.not_connected
        self.response_to_ping = False
        self.response_swu_status = False
        self.response_running_status = False
        self.message_counter = 0
        self.udp_init = False
        self.tx_lock = threading.Lock()
        self.rx_lock = threading.Lock()
        self.rx_stream_lock = threading.Lock()
        self.rx_status_lock = threading.Lock()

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

        self.tx_socket.close()
        self.rx_socket.close()
        self.stream_socket.close()
        self.udp_init = False

    def __init_udp_comm(self):
        try:
            self.tx_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.rx_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.stream_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

            self.rx_socket.bind(('0.0.0.0', self.rx_port))
            self.stream_socket.bind(('0.0.0.0', self.stream_port))
            self.udp_init = True
            return True

        except OSError as err:
            logging.error(f"comm init err {err}")

        return False

    def __send_udp(self, data):
        try:
            self.tx_socket.sendto(data, (self.ip_addr, self.tx_port))
            self.message_counter += 1
            return True
        except OSError as err:
            logging.error(f"comm send err {err}")
        return False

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

    def flash_tx_socket(self):
        empty = False
        while not empty:
            try:
                data = self.__recv_timeout(self.tx_socket, 1500, 0)
                time.sleep(0.1)
            except Exception as e:
                empty = True

    def recive_udp(self):
        try:
            data = self.__recv_timeout(self.tx_socket, 1500, 0.5)
            return True, data
        except Exception as e:
            logging.error(f"comm recive err {e}")

        return False, None

    def recive_udp_rx(self):
        import TesterGUI.init_gui as im
        print(f"recive_udp_rx  self.ip_addr: {self.ip_addr} self.rx_port: {self.rx_port} self.tx_port: {self.tx_port} self.stream_port: {self.stream_port} self.target_state: {self.Target_state.OFF} self.conectivity_stat: {self.conectivity_stat}")
        im.logger.log(logging.INFO, f"recive_udp_rx  self.ip_addr: {self.ip_addr} self.rx_port: {self.rx_port} self.tx_port: {self.tx_port} self.stream_port: {self.stream_port} self.target_state: {self.Target_state.OFF} self.conectivity_stat: {self.conectivity_stat}")
        ret = False
        data = None
        try:
            self.rx_lock.acquire()
            data = self.__recv_timeout(self.rx_socket, 1500, 0.5)
            ret = True
        except Exception as e:
            logging.error(f"comm receive err {e}")
        finally:
            self.rx_lock.release()
            return ret, data

    def recive_udp_stream(self):
        ret = False
        data = None
        try:
            self.rx_stream_lock.acquire()
            data = self.__recv_timeout(self.stream_socket, 1500, 2)
            ret = True
        except Exception as e:
            logging.error(f"comm recive err {e}")
        finally:
            self.rx_stream_lock.release()
            return ret, data

    def test_ip_connectivity(self):
        if (0 == self.__ping_target()):
            self.response_to_ping = True
        else:
            self.response_to_ping = False

        return self.response_to_ping

    def get_conectivity_status(self):
        if self.response_swu_status or self.response_running_status:
            return Conectivity_status.udp_connectd

        if self.response_to_ping:
            return Conectivity_status.ip_connectd

        return Conectivity_status.not_connected

    def get_state(self):
        return self.conectivity_stat
