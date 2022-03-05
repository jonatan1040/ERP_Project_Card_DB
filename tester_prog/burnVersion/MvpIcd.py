import socket
import time
import threading


class MvpIcd:
    def __init__(self, host_ip="192.168.43.1"):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # for UDP
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)
        self.sock.settimeout(10)
        self.udp_host = host_ip
        self.udp_port = 12226  # specified port to connect
        self.host = ''
        self.bind_all()
        self.packet_size = 1500

    def bind_all(self):
        try:
            self.sock.bind((self.host, self.udp_port))
        except OSError:
            # tkinter.messagebox.showwarning(title="Automation", message="turn off Gui and press OK...")
            print("turn off Gui and press OK...")
            self.bind_all()

    def connection_request_send(self):
        opcode = 0x21
        con_req = [0x16, 0x00, opcode, 0x00, 0x33, 0x75, 0x27,
                   0x5d, 0x2b, 0x7b, 0x00, 0x00, 0x00, 0x00, 0x00,
                   0x00, 0x00, 0x0a, 0x00]
        current_buf = [int(element) for element in con_req]
        # print(current_buf)
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def status_request_send(self):
        opcode = 0x22
        con_req = [0x16, 0x00, opcode, 0x00]
        current_buf = [int(element) for element in con_req]
        # print(current_buf)
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def file_size(self, path):  # in bytes
        import os
        b = os.path.getsize(path)
        return b

    def open_binary_file(self, path='D:/terminal_versions/downloads/KU0.8.zip'):
        f = open(path, 'rb')  # opening a binary file
        content = f.read()  # reading all lines
        f.close()  # closing file object
        return content

    def file_streaming_request_send(self):
        opcode = 0x23
        con_req = [0x16, 0x00, opcode, 0x00, 0xe8, 0x56, 0x9c, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0c,
                   0x00, 0x4b, 0x41, 0x2d, 0x30, 0x2e, 0x37, 0x2e, 0x35, 0x2e, 0x7a, 0x69, 0x70]
        current_buf = [int(element) for element in con_req]
        # print(current_buf)
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def file_streaming_end(self):
        opcode = 0x25
        con_req = [0x16, 0x00, opcode, 0x00]
        current_buf = [int(element) for element in con_req]
        # print(current_buf)
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def receiving_data(self):
        while True:
            (data, addr) = self.sock.recvfrom(self.packet_size)
            time.sleep(0.005)
            # print([data, addr])

    def printing_received_data(self):
        print("receiving ...")
        for [data, addr] in self.receiving_data():
            print(f"data {data} addr {addr}")

    def closeSock(self):
        self.sock.close()

    def connection(self):
        con_req = [0x01, 0x00, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                   0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]
        current_buf = [int(element) for element in con_req]
        # print(current_buf)
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def reboot(self):
        con_req = [0x01, 0x00, 0x0a, 0x00]
        current_buf = [int(element) for element in con_req]
        # print(current_buf)
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)


if __name__ == "__main__":
    print("Start")
    m = MvpIcd()
    m.connection()
    m.reboot()
    # m.receiving_data()
    # t1 = threading.Thread(target=m.receiving_data, daemon=True)
    # t1.start()
    # t2 = threading.Thread(target=m.connection_request_send, daemon=True)
    # t2.start()
    # m.connection_request_send()
    # m.status_request_send()
    # m.file_streaming_request_send()
    # m.receiving_data()
    # print(m.file_size("D:/SW_Update_rev/KA-0.7.5.zip"))
    # m.file_streaming_end()
    # m.file_streaming_end()
    # print(m.open_binary_file())
    # time.sleep(30)
    # print("Done")
