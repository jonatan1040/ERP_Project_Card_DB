import logging
import pathlib
import socket
import select
import time
import struct
from struct import *
import threading
from datetime import datetime
from Sw_update_structs import SwUpdateStructs
from multiprocessing import Process

import sys

from TesterGUI.TesterHiSGui import BASE_DIR
from Tests.commFunctions import get_params_path


class ReceiveData:
    def __init__(self):
        self.data = ''
        # self.sockets = []
        self.host = ''
        self.packet_size = 1500
        self.uma_rx_port = 10101
        self.uma_stream = 11101

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # SO_BROADCAST  SO_REUSEADDR
        self.sock.settimeout(10)
        self.sock.bind((self.host, self.uma_rx_port))

        # for port in [11101, 10101]:
        #     self.sockets.append(self.create_socket(port))
        #
        # for i in self.sockets:
        #     print(i)
        self.sock_stream = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock_stream.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock_stream.settimeout(10)
        self.sock_stream.bind((self.host, self.uma_stream))

        self.sockets = [
            self.sock,
            self.sock_stream
        ]
        self.udp_host = "192.168.43.1"  # Host IP
        self.udp_port = 12226  # specified port to connect
        self.swus = SwUpdateStructs()

        self.stop_thread_port_rx = False
        self.stop_thread_port_streaming = False

    def goto_sw_update(self):
        packed = pack(self.swus.strFormats["gotoSwUpdate"], *self.swus.gotoSwUpdate.values())
        current_buf = [int(element) for element in packed]
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def connection_request_send(self):
        # opcode = 0x21
        # print(f"sending {opcode}")
        # con_req = [0x16, 0x00, opcode, 0x00, 0x33, 0x75, 0x27,
        #            0x5d, 0x2b, 0x7b, 0x00, 0x00, 0x00, 0x00, 0x00,  # 0x5d, 0x2b
        #            0x00, 0x00, 0x0a, 0x00]
        # current_buf = [int(element) for element in con_req]
        # print(current_buf)

        packed = pack(self.swus.strFormats["connectionRequst"], *self.swus.connectionRequst.values())
        current_buf2 = [int(element) for element in packed]
        print(current_buf2)

        self.sock.sendto(bytearray(current_buf2), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def status_request_send(self):
        # opcode = 0x22
        packed = pack(self.swus.strFormats["status_request"], *self.swus.status_request.values())
        current_buf = [int(element) for element in packed]
        print(current_buf)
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
        # opcode = 0x23
        # print(f"sending {opcode}")
        # con_req = [0x01, 0x00, opcode, 0x00, 0xe8, 0x56, 0x9c, 0x00, 0x00, 0x00, 0x00, 0x00, 0x0c,
        #            0x00, 0x4b, 0x41, 0x2d, 0x30, 0x2e, 0x37, 0x2e, 0x35, 0x2e, 0x7a, 0x69, 0x70]
        # current_buf = [int(element) for element in con_req]
        # print(current_buf)

        self.swus.fileStreamingRequest["file_name_length"] = 12
        self.swus.fileStreamingRequest["file_name"] = b'KU0.8.zip'
        self.swus.fileStreamingRequest["file_size"] = self.file_size('D:/terminal_versions/downloads/KU0.8.zip')
        packed = pack(self.swus.strFormats["fileStreamingRequest"], *self.swus.fileStreamingRequest.values())
        current_buf2 = [int(element) for element in packed]
        # print(current_buf2)
        self.sock_stream.sendto(bytearray(current_buf2), (self.udp_host, self.udp_port))
        time.sleep(0.5)
        threading.Thread(target=stay_connected, daemon=True).start()

    def file_packet_transfer(self, path_file='D:/terminal_versions/downloads/KU0.8.zip', payload_max_size=1400):
        segment_number = 0
        last_segment_size = 0
        file_size=self.file_size(path_file)
        segment_count_total = int(file_size / payload_max_size) + \
                              (file_size % payload_max_size > 0)
        if file_size % payload_max_size > 0:
            last_segment_size = file_size % payload_max_size

        print(f"\n\nsegment_count_total {segment_count_total}\n\n")
        print(f"\n\nlast segment size {last_segment_size}\n\n")

        payload = self.open_binary_file()
        self.swus.filePacketTransfer["segment_number"] = segment_number
        self.swus.filePacketTransfer["segment_count_total"] = segment_count_total
        # print(len(payload))
        self.swus.filePacketTransfer["payload"] = payload
        print(f"payload_strFormats is HBBQQ{payload_max_size}s")
        self.swus.strFormats["filePacketTransfer"] = f'<HBBQQ{payload_max_size}s'

        for i in range(segment_count_total):
            self.swus.filePacketTransfer["segment_number"] += 1
            if i < (segment_count_total - 1):
                self.swus.filePacketTransfer["payload"] = payload[i*payload_max_size:(i+1)*payload_max_size]
            else:
                self.swus.filePacketTransfer["payload"] = payload[i*payload_max_size:file_size]

            packed = pack(self.swus.strFormats["filePacketTransfer"], *self.swus.filePacketTransfer.values())
            current_buf = [int(element) for element in packed]
            # print(current_buf)

            self.sock_stream.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
            threading.Thread(target=stay_connected, daemon=True).start()
            time.sleep(0.01)

        print("\n\nSuccessfully finished loop, segment_number: ", self.swus.filePacketTransfer["segment_number"], "segment_count_total: ", segment_count_total, "\n\n")

    def unit_connect(self):
        packed = pack(self.swus.strFormats["unitConnect"], *self.swus.unitConnect.values())
        current_buf = [int(element) for element in packed]
        print(f"unitConnect is {current_buf}")
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def unit_reboot(self):
        packed = pack(self.swus.strFormats["unitReboot"], *self.swus.unitReboot.values())
        current_buf = [int(element) for element in packed]
        print(f"reboot is {current_buf}")
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def unit_reboot_from_swu(self):
        print('this is swu reboot')
        threading.Thread(target=stay_connected, daemon=True).start()
        packed = pack(self.swus.strFormats["unitRebootSWupdate"], *self.swus.unitRebootSWupdate.values())
        current_buf = [int(element) for element in packed]
        print(f"unitRebootSWupdate is {current_buf}")
        self.sock_stream.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def file_streaming_end(self):
        print('this is file streaming end')
        threading.Thread(target=stay_connected, daemon=True).start()
        packed = pack(self.swus.strFormats["fileStreamingEnd"], *self.swus.fileStreamingEnd.values())
        current_buf = [int(element) for element in packed]
        self.sock.sendto(bytearray(current_buf), (self.udp_host, self.udp_port))
        time.sleep(0.01)

    def receive_rx(self):
        (self.data, addr) = self.sock.recvfrom(self.packet_size)
        # print(f"(self.data, addr) is {self.data} , {addr}")
        self.updateFeildsFromInputMsg()

    def receive_stream(self):
        (self.data, addr) = self.sock_stream.recvfrom(self.packet_size)
        # print(f"(self.data, addr) is {self.data} , {addr}")
        self.updateFeildsFromInputMsg()

    def start_receiving(self):
        logging.info("Listening on udp %s:%s" % (self.host, self.uma_rx_port))
        print("Listening on udp %s:%s" % (self.host, self.uma_rx_port))
        try:
            while True:
                (self.data, addr) = self.sock.recvfrom(self.packet_size)
                # print(f"(self.data, addr) is {self.data} , {addr}")
                time.sleep(0.005)
                yield [self.data, addr]
        except socket.timeout:
            print(f"timed out, trying again ...")
            time.sleep(0.01)
            self.start_receiving()
        except Exception:
            print(f"Exception was {Exception} trying again ...")
            time.sleep(0.01)
            self.start_receiving()
        except:
            time.sleep(0.01)
            self.start_receiving()

    def start_receiving_stream(self):
        logging.info("Listening on udp %s:%s" % (self.host, self.uma_stream))
        print("Listening on udp %s:%s" % (self.host, self.uma_stream))
        try:
            while True:
                (self.data, addr) = self.sock_stream.recvfrom(self.packet_size)
                # print(f"(self.data, addr) is {self.data} , {addr}")
                time.sleep(0.005)
                yield [self.data, addr]
        except socket.timeout:
            print(f"timed out, trying again ...")
            time.sleep(0.01)
            self.start_receiving_stream()
        except Exception:
            print(f"Exception was {Exception} trying again ...")
            time.sleep(0.01)
            self.start_receiving_stream()
        except:
            time.sleep(0.01)
            self.start_receiving_stream()

    def closeSockRx(self):
        self.sock.close()

    def closeSockStream(self):
        self.sock_stream.close()

    def updateFeildsFromInputMsg(self):
        try:
            print(f"received {self.data[2]}")
            if self.data[2] == 112:  # 0x70
                print(f"opcode 112 length is {len(self.data)}")
            elif self.data[2] == 113:  # 0x71
                print(f"opcode 113 length is {len(self.data)}")
                params_var = unpack(self.swus.strFormats["connectionResponse"], self.data)
                print(params_var)
                self.swus.connectionResponse["seq_number"] = params_var[0]
                self.swus.connectionResponse["opcode"] = params_var[1]
                self.swus.connectionResponse["reserved"] = params_var[2]
                self.swus.connectionResponse["connection_status"] = params_var[3]
                self.swus.connectionResponse["power_source"] = params_var[4]
                self.swus.connectionResponse["battery_status"] = params_var[5]
                self.swus.connectionResponse["swu_mode"] = params_var[6]
                print(self.swus.connectionResponse)
            elif self.data[2] == 114:  # 0x72
                print(f"opcode 114 length is {len(self.data)}")
            elif self.data[2] == 115:  # 0x73
                print(f"opcode 115 length is {len(self.data)}")
                params_var = unpack(self.swus.strFormats["fileTransferResponse"], self.data)
                print(params_var)
                self.swus.fileTransferResponse["seq_number"] = params_var[0]
                self.swus.fileTransferResponse["opcode"] = params_var[1]
                self.swus.fileTransferResponse["reserved"] = params_var[2]
                self.swus.fileTransferResponse["payload_max_size"] = params_var[3]
                self.swus.fileTransferResponse["file_transfer_status"] = params_var[4]
                print(self.swus.fileTransferResponse)
            elif self.data[2] == 116:  # 0x74
                print(f"opcode 116 length is {len(self.data)}")
            elif self.data[2] == 117:  # 0x75
                print(f"opcode 117 length is {len(self.data)}")
            elif self.data[2] == 118:  # 0x76
                print(f"opcode 118 length is {len(self.data)}")

        except struct.error:
            print(self.data)
            print(f"wrong version in SD card ! stop and start again.\n\n {struct.error.args}")
        # except:
        #     tkinter.messagebox.showwarning(title="Automation warning", message="change version !")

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


class for_main:
    # ------------------------------------------------
    # -----From Here will be in main :
    # all wanted structs will be available by demand.
    # ------------------------------------------------
    from Tests.commFunctions import get_base_dir
    dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
    filename = pathlib.Path(get_base_dir(), get_params_path()['paths']['software_burn'])
    filename.parent.mkdir(exist_ok=True,parents=True)
    filename = str(filename).replace('{dt}', dt)
    logging.basicConfig(filename=filename, level=logging.DEBUG)

    def rcv_the_packets(self):
        print("receiving ...")
        for [data, addr] in rcvD.start_receiving():
            logging.debug(f"data {data} addr {addr}")
            print(f"data {data} addr {addr}")
            logging.info(f"{data[0]}")
            rcvD.updateFeildsFromInputMsg()

    def rcv_the_packets_stream(self):
        print("receiving stream...")
        for [data1, addr1] in rcvD.start_receiving_stream():
            logging.debug(f"data {data1} addr {addr1}")
            print(f"data {data1} addr {addr1}")
            print(f"opcode stream {data1[2]}")
            logging.info(f"{data1[0]}")
            rcvD.updateFeildsFromInputMsg()

    def send_packets(self):
        time_to_wait = 0.5
        print("sending ...")
        while True:
            rcvD.status_request_send()
            time.sleep(time_to_wait)


if __name__ == "__main__":
    print("Start")
    fm = for_main()
    rcvD = ReceiveData()

    def connecting():
        rcvD.connection()
        rcvD.reboot()
        time.sleep(2)
        rcvD.goto_sw_update()
        rcvD.connection_request_send()

    def stay_connected():
        # for i in range(3000):

        rcvD.status_request_send()
        print("Keepaliver sent")

        rcvD.swus.status_request["seq_number"] += 1
        # sys.exit()

    def stream():
        rcvD.file_streaming_request_send()
        rcvD.file_packet_transfer('D:/terminal_versions/downloads/KU0.8.zip')
        rcvD.file_streaming_end()



    # rcvD.start_receiving()
    # rcvD.start_receiving_stream()

    # connecting()
    # stream()
    # rcvD.unit_reboot_from_swu()


    # for i in range(100):
        # rcvD.swus.status_request["seq_number"] = i + 1
    # rcvD.status_request_send()

    # rcvD.connection_request_send()
    # time.sleep(0.5)
    # rcvD.receive_rx()
    # time.sleep(0.5)

    # for i in range(100):
        # print("this is i:" + str(1))
    # rcvD.goto_sw_update()
    # rcvD.connection_request_send()
    #     rcvD.swus.status_request["seq_number"] = i + 1
    # rcvD.status_request_send()
        # rcvD.receive_rx()
    # rcvD.unit_reboot()

    t1 = threading.Thread(target=fm(), daemon=True)
    t1.start()
    t1.join()
    # t2 = threading.Thread(target=fm.rcv_the_packets_stream, daemon=True)
    # t2.start()
    # t2.join()

    # rcvD.file_streaming_request_send()
    # rcvD.receive_stream()
    # payload_max_size = rcvD.swus.fileTransferResponse["payload_max_size"]
    # print(f"payload_max_size is {payload_max_size}")
    # rcvD.file_packet_transfer('D:/terminal_versions/downloads/KU0.8.zip')
    # rcvD.file_streaming_end()
    # rcvD.receive_stream()

    # for i in range(10):
    #     rcvD.swus.unitConnect["seq_number"] = i+1
    # rcvD.unit_connect()
    # rcvD.unit_reboot()
    # rcvD.unit_reboot_from_swu()
    # rcvD.receive_rx()

    # time.sleep(2)
    # rcvD.stop_thread_port_rx = True
    # t1.join()

    print("Done")



