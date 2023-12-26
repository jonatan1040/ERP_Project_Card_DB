# -*- coding: utf-8 -*-
"""
Created on Wed Apr 13 09:52:52 2022
author: Maor Bouhadana
version = 1.1
"""

import socket
import time
import os
import numpy as np
import struct
import logging
import math
from Tests.commFunctions import check_ping_exist, get_hw_version, get_product_type, get_static_or_dynamic
from Drivers.Terminal.terminalStrucks import *
import TesterGUI.init_gui as im
from Drivers.Terminal.iCDs import *


# def scan_devices(subnet = "192.168.0" , start  = 0  , stop = 254):
#     print("start scanning...")

#     for i in range(start , stop+1):
#         ip = subnet+"."+str(i)
#         soc = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#         soc.settimeout(10)
#         try:
#             print(ip)
#             soc.connect((ip, 8889))
#             soc.send("deadbeef63ff9a".encode())
#             response = soc.recv(1000)
#             print(response)
#             # l =  list(response.hex())

#             # while  not ( l[0] == 'c' and l[1] == '9'):
#             #     response = str(soc.recv(1000))
#             #     l =  list(response.hex())
#             # print(ip)
#             soc.close()
#         except:
#             time.sleep(0.01)

#     print("done..")

def convert_sample2power(buffer, bits, volt, impedance):
    res = 2 ** bits
    buffer = np.sqrt(buffer) / res
    buffer = buffer * volt
    buffer = buffer
    buffer = buffer / impedance
    power_vector = 10 * np.log10(buffer) + 30
    # power_vector = buffer
    return power_vector


def get_power(power_vector):
    hist = np.histogram(power_vector, int(len(power_vector) / 5))
    index = np.argmax(hist[0])
    return hist[1][index]


def toHex(val, nbits):
    return hex((val + (1 << nbits)) % (1 << nbits))


def double_to_hex(f):
    return hex(struct.unpack('<Q', struct.pack('>d', f))[0])


def float_to_hex(f):
    return hex(struct.unpack('<I', struct.pack('>f', f))[0])


def s16(value):
    return -(value & 0x8000) | (value & 0x7fff)


def little_endian_hex(hex_string):
    ba = bytearray.fromhex(hex_string)
    ba.reverse()
    print(ba.hex())
    return ba.hex()


class IcdGUIUda:
    RX_MSG_MODEM_REG_COMMAND = 0x27

    @staticmethod
    def basic_header_struct():
        # uint8_t op_code;
        return struct.Struct('<' + 'B')

    #
    #  Reply
    #
    @staticmethod
    def decode_header(data: bytes):
        if len(data) < 1:
            logging.error(f"data len too short {data.__len__}")
            raise Exception('Data too short')
        header = IcdGUIUda.basic_header_struct()
        return header.unpack(data)

    @staticmethod
    def decode_modem_reg_command_message(data: bytes):
        # hdr;
        # uint8_t        Command;
        # uint8_t        Address;
        # uint32_t        Data;
        s = struct.Struct('<' + 'B' + 'BBI')
        return s.unpack(data)

    @staticmethod
    def decode_modem_ver_reg_command_message(data: bytes):
        # hdr;
        # uint8_t        Command;
        # uint8_t        Address;
        # uint32_t        Data;
        s = struct.Struct('<' + 'BBI' + 'BBI')
        return s.unpack(data)


class TerminalDevice:
    def __init__(self, all_strck):
        self.all_strcks = all_strck
        self.__ip = '192.168.1.5'
        self.__port = 8889
        self.__type = "KU"  # KU/KA
        self.__subtype = "D"
        self.__rx_version = 4
        self.__tx_version = 4
        self.__description = -1
        # self.__connection = -1
        self.__frequency = 29e9
        self.__H_point = 0
        self.__V_point = 0

    ##########################################################
    ## basic configuration func, relevant for every terminal##
    ##########################################################

    def set_ip(self, IP):
        try:
            self.__ip = IP
        except:
            return -1
        return 1

    def get_ip(self):
        try:
            return self.__ip
        except:
            return - 1

    def set_tcp_port(self, PORT):
        try:
            self.__port = PORT
        except:
            return -1

        return 1

    def get_tcp_port(self):
        try:
            return self.__port
        except:
            return -1

    def set_type(self, TYPE):
        try:
            if TYPE == "KU" or TYPE == "KA":
                self.__type = TYPE
                return self.__type
            else:
                print("illigal type")
                return -1
        except:
            return -1

    def get_type(self):
        try:
            return self.__type
        except:
            return -1

    def set_subtype(self, TYPE):
        try:
            if TYPE == "D" or TYPE == "S":
                self.__subtype = TYPE
                return self.__type
            else:
                print("illigal type")
                return -1
        except:
            return -1

    def set_version(self, ver):
        try:
            if type(ver) == int:
                self.__version = ver
        except:
            return -1

    def set_description(self, Description):
        try:
            self.__description = Description
        except:
            return -1

    def get_description(self, Description):
        try:
            return self.__description
        except:
            return - 1

    #######################################################
    ## connection functions, releveant for every terminal##
    #######################################################
    # def connect2device(self):
    #     from Tests.commFunctions import check_ping_exist
    #     # self.__connection = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #     # # self.__connection.settimeout(1)
    #     # self.__connection.connect((self.__ip, self.__port))
    #     # print("Connected to " + self.__ip)
    #     # try:
    #         # attempt to send and receive wave, otherwise reconnect
    #     # check_ping_exist(self.__ip)
    #     # import pdb
    #     # pdb.set_trace()
    #     self.__connection = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #     self.__connection.connect((self.__ip, self.__port))
    #     print("connection_successful")
    #     # pdb.set_trace()
    #     # except:
    #     #     self.connect2device()
    #
    # def device_reconnect(self):
    #     print("device_reconnect")
    #     from Tests.commFunctions import check_ping_exist
    #     try:
    #         check_ping_exist(self.__ip)
    #         self.__connection = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #         self.__connection.connect((self.__ip, self.__port))
    #     except:
    #         self.device_reconnect()

    def connect2device(self, IP, PORT):
        import pdb
        self.__ip = IP
        self.__port = PORT
        try:
            # check_ping_exist(self.__ip)
            # from Drivers.test import CheckSwHwPicRegs
            # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            self.__connection = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.__connection.settimeout(1)
            self.__connection.connect((self.__ip, self.__port))
            print("Connected to " + self.__ip)
            # pdb.set_trace()
            time.sleep(0.5)
        except socket.error as error:
            print(f'error.errno:{error.errno}')
            print(
                "No connection could be made because the target machine actively refused it , please check TCPIP Socket port and IP")
            self.disconnect()
            self.connect2device(IP, PORT)
            # return -1
        # try:
        #     self.send_receive_order()
        #     response = self.__connection.recv(1000)
        #     # print(response)
        # except:
        #
        #     print("The device didnt respond")
        #     return -1
        return 1

    def close_connection(self):
        try:
            self.__connection.shutdown(socket.SHUT_RDWR)
            self.__connection.close()
        except:
            return -1

        return 1

    def disconnect(self):
        try:
            self.__connection.shutdown(socket.SHUT_RDWR)
            self.__connection.close()
            print('connection is off')
        except:
            return -1

        return 1

    def disable_wifi(self):
        self.__connection.sendall(bytes.fromhex("deadbeefc5c3c0"))
        time.sleep(1)

    def get_socket_buffer_size(self):
        try:
            bufsize = self.__connection.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF)
            print("Buffer size :%d" % bufsize)
            return bufsize
        except:
            print("get_socket_buffer_size failed")
            return -1

    def set_socket_buffer_size(self, buffer_size):
        try:
            self.__connection.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, buffer_size)
            self.__connection.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, buffer_size)
            return self.get_socket_buffer_size()
            time.sleep(0.5)
        except:
            print("set_socket_buffer_size failed")
            return -1

    def SendCommand(self, message, opcode):
        # message = params['message']
        # message_format = params['message_format']
        # opcode = params['opcode']
        print(f'message:{message}')
        # print(f'message_format:{message_format}')
        print(f'opcode:{opcode}')
        # packed_data = message_format.pack(*message)
        # cmd = ''.join(format(x, '02x') for x in packed_data)
        cmd = message

        header = hex(int('deadbeef'.upper(), 16))
        header = header.replace('0x', '')

        op_code = hex(int(opcode.upper().zfill(2), 16))
        op_code = op_code.replace('0x', '').zfill(2)

        data_size = len(cmd)
        data = hex(int(cmd, 16))
        data = data.replace('0x', '')

        data = data.zfill(len(data) % 2 + len(data)).zfill(data_size)

        clc_checksum = 0
        message = header + op_code + data

        for ch in range(0, len(message), 2):
            clc_checksum += int(message[ch:ch + 2], 16)

        checksum = hex(clc_checksum & 0xff)
        checksum = str(checksum).replace('0x', '').zfill(2)
        # print(message+checksum)
        message = bytes.fromhex(message + checksum)
        # import pdb
        self.__connection.send(message)
        # pdb.set_trace()
        return 1

    def SendCommand2(self, message, message_format, opcode):
        # message = params['message']
        # message_format = params['message_format']
        # opcode = params['opcode']
        print(f'message:{message}')
        print(f'message_format:{message_format}')
        print(f'opcode:{opcode}')
        packed_data = message_format.pack(*message)
        cmd = ''.join(format(x, '02x') for x in packed_data)
        # cmd = message

        header = hex(int('deadbeef'.upper(), 16))
        header = header.replace('0x', '')

        op_code = hex(int(opcode.upper().zfill(2), 16))
        op_code = op_code.replace('0x', '').zfill(2)

        data_size = len(cmd)
        data = hex(int(cmd, 16))
        data = data.replace('0x', '')

        data = data.zfill(len(data) % 2 + len(data)).zfill(data_size)

        clc_checksum = 0
        message = header + op_code + data

        for ch in range(0, len(message), 2):
            clc_checksum += int(message[ch:ch + 2], 16)

        checksum = hex(clc_checksum & 0xff)
        checksum = str(checksum).replace('0x', '').zfill(2)
        # print(message+checksum)
        message = bytes.fromhex(message + checksum)
        # import pdb
        self.__connection.send(message)
        # pdb.set_trace()
        return 1

    def sendData(self, message):
        try:
            self.__connection.send(message)
            return 1
        except:
            return -1

    def SendCommand_anoki(self, cmd, opcode):
        header = hex(int('deadbeef'.upper(), 16))
        header = header.replace('0x', '')
        # print(header)
        # opcode = "1"+opcode
        op_code = hex(int(opcode, 16))
        op_code = op_code.replace('0x', '')

        # print(op_code)
        # print(cmd)
        cmd = cmd
        data = hex(int(cmd, 16))
        data = data.replace('0x', '')
        if (len(data) % 2 == 1):
            data = "0" + data
        data = data.zfill(76)

        clc_checksum = 0
        message = header + op_code + data
        for ch in range(0, len(message), 2):
            clc_checksum += int(message[ch:ch + 2], 16)

        clc_checksum = clc_checksum

        checksum = hex(clc_checksum & 0xff)
        checksum = str(checksum).replace('0x', '').zfill(2)
        # print(checksum)
        # print(len(header+op_code+data+checksum))
        message = bytes.fromhex(header + op_code + data + checksum)
        # print(str(message).replace('\\x' , '').replace(' B' , ''))

        response = self.__connection.send(message)

        return response

    #######################
    ## General functions ##
    #######################

    def send_receive_order(self):
        try:
            opcode = '63'
            message = 'ff'
            # self.SendCommand(cmd, '63')
            # time.sleep(0.1)
            # message = (cmd)
            # message_format = struct.Struct(self.all_strcks.strFormats['PICReadWriteMsg'])
            self.SendCommand(message, opcode)
        except:
            return -1
        return 1

    def turn_search_mode(self, off=1):
        print(f'enter_turn_search_mode')
        try:
            # cmd = f'1d0{off}00'
            # self.SendCommand(cmd, '8f')
            # time.sleep(0.1)
            opcode = '8f'
            message = f'1d0{off}00'
            self.SendCommand(message, opcode)
        except:
            return -1
        print(f'exit_turn_search_mode')
        return 1

    def poly_and_enable_status(self):
        print(f'enter_poly_and_enable_status')
        try:
            # pdb.set_trace()
            # self.SendCommand('01000000', '37')
            # # self.__connection.sendall(bytes.fromhex("deadbeef370100000070"))
            # time.sleep(0.1)
            opcode = '37'
            message = '01000000'
            self.SendCommand(message, opcode)
            print(f'polysent')
            self.reg_write_enb()
        except:
            return -1
        print(f'exit_poly_and_enable_status')
        return 1

    def reg_write_enb(self):
        print(f'enter_reg_write_enb')
        try:
            # self.SendCommand('00000000', '5b')
            # # self.__connection.sendall(bytes.fromhex("deadbeef5b0000000093"))
            # time.sleep(0.1)
            opcode = '5b'
            message = '00000000'
            self.SendCommand(message, opcode)
            self.disable_tpc()
        except:
            return -1
        print(f'exit_reg_write_enb')
        return 1

    def disable_tpc(self):
        print(f'enter_disable_tpc')
        try:
            # self.SendCommand('00000000', 'b2')
            # self.SendCommand('00000000', 'b6')
            # self.SendCommand('00000000', 'b7')
            opcode = 'b2'
            message = '00000000'
            self.SendCommand(message, opcode)
            opcode = 'b6'
            message = '00000000'
            self.SendCommand(message, opcode)
            opcode = 'b7'
            message = '00000000'
            self.SendCommand(message, opcode)
            # self.__connection.sendall(bytes.fromhex("deadbeefb200000000ea"))
            # time.sleep(0.1)
            #
            # self.__connection.sendall(bytes.fromhex("deadbeefb700000000ef"))
            # time.sleep(0.1)
            #
            # self.__connection.sendall(bytes.fromhex("deadbeefb600000000ee"))
            # time.sleep(0.1)
        except:
            return -1
        print(f'exit_disable_tpc')
        return 1

    def hub_set_att(self, att):

        message = float_to_hex(att)
        message = message.replace('0x', '').zfill(8)
        if (att % 0.5 == 0):
            message = message + "01"
        else:
            message = message + "02"

        message = "deadbeefe20004" + message
        clc_checksum = 0
        for ch in range(0, len(message), 2):
            clc_checksum += int(message[ch:ch + 2], 16)
        checksum = hex(clc_checksum & 0xff)
        checksum = str(checksum).replace('0x', '').zfill(2)
        message = message + checksum
        print(message)
        self.__connection.send(bytes.fromhex(message))

    # def get_opCode(self, opcode):
    #     try:
    #
    #         res = self.__connection.recv(1000)
    #         l = list(res.hex())
    #         # print( opcode[0])
    #         # print( opcode[1])
    #         while not (l[0] == opcode[0] and l[1] == opcode[1]):
    #             res = self.__connection.recv(1000)
    #             l = list(res.hex())
    #         # print(l)
    #         massge = []
    #         for i in range(int(len(l) / 2)):
    #             massge.append(l[i * 2] + l[i * 2 + 1])
    #         return massge
    #     except:
    #         print("get_opCode failed")
    #         return -1
    #     return 1

    def get_version(self):
        try:
            cmd = '01000000000'
            self.SendCommand(cmd, '99')
            res = str(self.__connection.recv(1000).hex())
            while not (res[0] == '9' and res[1] == '9'):
                cmd = '01000000000'
                self.SendCommand(cmd, '99')
                res = str(self.__connection.recv(1000).hex())
                l = list(res.hex())

            res = res[7:15]
            self.__version = res[::-1]
            return self.__version
        except:
            return -1

    def get_opcode1(self, opcode, opcode_counter=20):
        try:
            res = self.__connection.recv(1000).hex()
            res_str = str(res)
            counter = 0
            while not (res_str[0] == opcode[0] and res_str[1] == opcode[1]):
                res = self.__connection.recv(1000).hex()
                counter = counter + 1
                if counter > opcode_counter:
                    return -1
                # res_str = str(res)
            return res
        except:
            return -1

    def get_opcode(self, opcode):
        try:
<<<<<<< Updated upstream
            res = self.__connection.recv(1000)
=======
            res = self.connection.recv(1000)
            get_file_debugger().debug(f"res in get_opcode:{res}")
            print(f'res in get_opcode:{res}')
>>>>>>> Stashed changes
            res_str = str(res.hex())
            get_file_debugger().debug(f"res_str in get_opcode:{res_str}")
            print(f'res_str in get_opcode:{res_str}')
            counter = 0
<<<<<<< Updated upstream
            print(f'get_opcode2:{res}')
            print(f'res_str2:{res_str}')
            while not (res_str[0] == opcode[0] and res_str[1] == opcode[1]):
                res = self.__connection.recv(1000)
                res_str = str(res.hex())
                counter = counter + 1
                print(f'get_opcode3:{res}')
                print(f'res_str3:{res_str}')
                # if counter > opcode_counter:
                #     return -1
                # res_str = str(res)
                # print(f'res_str4:{res_str}')
            print(f'res_str5:{res_str}')
            print(f'res:{res}')
            return res
        except Exception as e:
            # from Tests.commFunctions import get_params_file
            print(f'get opcode error:{e, e.args}')
            # self.connect2device(str(get_params_file()["ips"]['unit_ip']),8889)
            # self.get_opcode(opcode)
            # print(f'get_opcode5:{res}')
=======
            get_file_debugger().debug(f"counter in get_opcode:{counter}")
            print(f'counter in get_opcode:{counter}')
            gps = True
            if 'a' == opcode[0] and 'd' == opcode[1]:
                get_file_debugger().debug(f"opcode in get_opcode:{opcode[0] + opcode[1]}")
                print(f'opcode in get_opcode:{opcode[0] + opcode[1]}')
                while time_diff <= 20 and gps:
                    res = self.connection.recv(1000)
                    get_file_debugger().debug(f"res2 in get_opcode:{res}")
                    print(f'res2 in get_opcode:{res}')
                    if ('a' == res_str[0] and 'd' == res_str[1]) and str(res).split("\\x")[2] == '01':
                        gps = False
                        get_file_debugger().debug(f"gps in get_opcode:{gps}")
                        print(f'gps in get_opcode:{gps}')
                    res_str = str(res.hex())
                    get_file_debugger().debug(f"res_str2 in get_opcode:{res_str}")
                    print(f'res_str2 in get_opcode:{res_str}')
                    counter = counter + 1
                    get_file_debugger().debug(f"counter2 in get_opcode:{counter}")
                    print(f'counter2 in get_opcode:{counter}')
                    time_diff = int((datetime.datetime.now() - start_time).total_seconds())
                    get_file_debugger().debug(f"time_diff in get_opcode:{time_diff}")
                    print(f'time_diff in get_opcode:{time_diff}')
                if not (res_str[0] == opcode[0] and res_str[1] == opcode[1]) or (
                        (res_str[0] == opcode[0] and res_str[1] == opcode[1]) and str(res).split("\\x")[2] == '02'):
                    res = -1
                    get_file_debugger().debug(f"res3 in get_opcode:{res}")
                    print(f'res3 in get_opcode:{res}')
                get_file_debugger().debug(f"res4 in get_opcode:{res}")
                print(f'res4 in get_opcode:{res}')
                get_file_debugger().debug(f"res_str3 in get_opcode:{res_str}")
                print(f'res_str3 in get_opcode:{res_str}')
                return res
            else:
                while not (res_str[0] == opcode[0] and res_str[1] == opcode[1]) and time_diff <= 20:
                    res = self.connection.recv(1000)
                    get_file_debugger().debug(f"res5 in get_opcode:{res}")
                    print(f'res5 in get_opcode:{res}')
                    res_str = str(res.hex())
                    get_file_debugger().debug(f"res_str4 in get_opcode:{res_str}")
                    print(f'res_str4 in get_opcode:{res_str}')
                    counter = counter + 1
                    get_file_debugger().debug(f"counter3 in get_opcode:{counter}")
                    print(f'counter3 in get_opcode:{counter}')
                    time_diff = int((datetime.datetime.now() - start_time).total_seconds())
                    get_file_debugger().debug(f"time_diff2 in get_opcode:{time_diff}")
                    print(f'time_diff2 in get_opcode:{time_diff}')
                if not (res_str[0] == opcode[0] and res_str[1] == opcode[1]):
                    res = -1
                    get_file_debugger().debug(f"res6 in get_opcode:{res}")
                    print(f'res6 in get_opcode:{res}')
                get_file_debugger().debug(f"res7 in get_opcode:{res}")
                print(f'res7 in get_opcode:{res}')
                get_file_debugger().debug(f"res_str5 in get_opcode:{res_str}")
                print(f'res_str5 in get_opcode:{res_str}')
                return res
        except Exception as e:
            get_file_debugger().debug(f"get_opcode except: {e}")
>>>>>>> Stashed changes
            return -1

    def get_ver(self, addr):
        # addr = '0' swu
        # addr = '1'  fpga
        import pdb
        from Tests.commFunctions import get_params_file
        # self.disconnect()
        # self.connect2device(str(get_params_file()["ips"]['unit_ip']), 8889)
        self.SendCommand(addr, '3d')
        # message = int(addr)
        # message_format = struct.Struct(self.all_strcks.strFormats['get_ver_status'])
        # pdb.set_trace()
        # self.SendCommand2(message, message_format,hex(self.all_strcks.get_ver_status["opcode"]).replace('0x', '').zfill(8))
        res = self.get_opcode('3d')
        # pdb.set_trace()
        while res == -1:
            # self.disconnect()
            # self.connect2device(str(get_params_file()["ips"]['unit_ip']), 8889)
            self.SendCommand(addr, '3d')
            res = self.get_opcode('3d')

        # res = self.__connection.recv(1000)
        # res_str = str(res.hex())
        # counter = 0
        print(f'get_ver:{res}')
        # while not (res_str[0] == '3' and res_str[1] == 'd'):
        #     res = self.__connection.recv(1000)
        #     res_str = str(res.hex())
        #     counter = counter + 1
        #     print(f'get_ver2:{res}')
        ver = ''.join(c for c in res.decode() if c in '.0123456789')
        print(f'get_ver3:{ver}')
        # pdb.set_trace()
        return ver

    def get_digital_temp(self):
        res = self.get_opcode("de")
        if res == -1:
            print("no return")
            return -273
        else:

            if len(res) == 70:
                res = res[66:70]
                res = res[2:4] + res[0:2]
                print(int(res, 16))
                return int(res, 16)
            else:
                print("return not valid")
                return -273

    def get_data_packets_status(self):
        res = self.get_opcode("5a")
        # pdb.set_trace()
        res = struct.unpack(self.all_strcks.strFormats_for_read['dataStatusRepMsg'], res)
        opcode = res[0],
        sentMsgCnt = res[1],
        rcvMsgCnt = res[2],
        crcErrCnt = res[3],
        properPackCnt = res[4],
        dropPackCnt = res[5],
        function = res[6],
        regDataRead = res[7],
        rcvBytesCnt = res[8]
        # pdb.set_trace()
        res = [
            opcode[0],
            sentMsgCnt[0],
            rcvMsgCnt[0],
            crcErrCnt[0],
            properPackCnt[0],
            dropPackCnt[0],
            function[0],
            regDataRead[0],
            rcvBytesCnt
        ]
        # pdb.set_trace()
        print(f'get_data_packets_status:{res}')
        return res

    def get_imu(self):
        import pdb
        res = self.get_opcode("c9")
        # pdb.set_trace()
        print(f'imu res:{res}')
        res = struct.unpack(self.all_strcks.strFormats_for_read['PointAntStruct_mvp'], res)
        opcode = res[0],
        imuRoll = res[1],
        imuPitch = res[2],
        imuYaw = res[3],
        Longitude = res[4],
        Latitude = res[5],
        Altitude = res[6],
        gpsStatus = res[7],
        mta_hor = res[8],
        mta_ver = res[9],
        memsCalib = res[10],
        # heading = res[11],
        # mag_X = res[12],
        # mag_Y = res[13],
        # mag_Z = res[14],
        # EbNo = (res[15]) / 16,
        # FreqEst = res[16]
        res = [
            opcode[0],
            imuRoll[0],
            imuPitch[0],
            imuYaw[0],
            Longitude[0],
            Latitude[0],
            Altitude[0],
            gpsStatus[0],
            mta_hor[0],
            mta_ver[0],
            memsCalib[0],
            # heading = res[11],
            # mag_X = res[12],
            # mag_Y = res[13],
            # mag_Z = res[14],
            # EbNo = (res[15]) / 16,
            # FreqEst = res[16]
        ]
        # import pdb
        # pdb.set_trace()
        print(f'get_imu:{res}')
        return res
        # if res == -1:
        #     print("no return")
        #     return -273
        # else:
        #
        #     if len(res) == 102:
        #         # print(len(res))
        #         # print(res)
        #         imu_roll = res[2:10]
        #         imu_littl = bytearray.fromhex(imu_roll)[::-1].hex()
        #         imu_final = struct.unpack('!f', bytes.fromhex(imu_littl))[0]
        #         imu_pitch = res[10:18]
        #         imu_littl_2 = bytearray.fromhex(imu_pitch)[::-1].hex()
        #         imu_final_2 = struct.unpack('!f', bytes.fromhex(imu_littl_2))[0]
        #         imu_yaw = res[18:26]
        #         imu_littl_3 = bytearray.fromhex(imu_yaw)[::-1].hex()
        #         imu_final_3 = struct.unpack('!f', bytes.fromhex(imu_littl_3))[0]
        #
        #         # print(imu)
        #         # print(imu_littl)
        #         print('imuRoll = ', imu_final)
        #         print('imuPitch = ', imu_final_2)
        #         print('imuPitch = ', imu_final_3)
        #
        #         # res = res[66:70]
        #         # res = res[2:4] + res[0:2]
        #         # print(int(res, 16))
        #         # return int(res, 16)
        #     else:
        #         print("return not valid")
        #         return -273

    def get_gps_173(self):
        import pdb
        res = self.get_opcode("ad")
<<<<<<< Updated upstream
        while str(res).split("\\x")[2] != '01':
            res = self.get_opcode("ad")
        # res = struct.unpack(self.all_strcks.strFormats_for_read['gpsMsgMsg'], res)
        res = struct.unpack(self.all_strcks.strFormats_for_read['gpsGgaMsg'], res)
        print(f'get_gps_173:{res}')
        # pdb.set_trace()
        opcode = res[0],
        gpsTypeMsg = res[1]
        status = res[2]  # // 0 - fix not available, 1 - GPS fix, 2 - Differential GPS fix
        latitude = res[3]
        nsIndicator = res[4]  # // North/South Indicator.
        longitude = res[5]
        ewIndicator = res[6]  # // East/West Indicator.
        altitude = res[7]
        res = [
            opcode[0],
            gpsTypeMsg,
            status,
            latitude,
            nsIndicator,
            longitude,
            ewIndicator,
            altitude
        ]
        print(f'get_gps_1731:{res}')
        # pdb.set_trace()
=======
        print(f'res in get_gps_173:{res}')
        get_file_debugger().debug(f"res in get_gps_173:{res}")
        print(f'get_gps_state() in get_gps_173:{get_gps_state()}')
        get_file_debugger().debug(f"get_gps_state() in get_gps_173:{get_gps_state()}")
        count = 0
        get_file_debugger().debug(f"count in get_gps_173:{count}")
        print(f'count in get_gps_173:{count}')
        while res == -1 and not get_gps_state() and count <= 15:
            # y = str(res).split('\\x')[2]
            # get_file_debugger().debug(f"str(res).split(x)[2] in get_gps_173:{y}")
            get_file_debugger().debug(f"res2 in get_gps_173:{res}")
            get_file_debugger().debug(f"get_gps_state()2 in get_gps_173:{get_gps_state()}")
            get_file_debugger().debug(f"count2 in get_gps_173:{count}")
            # pdb.set_trace()
            res = self.get_opcode("ad")
            print(f'get_gps_state()3 in get_gps_173_2:{get_gps_state()}')
            get_file_debugger().debug(f"res3 in get_gps_173:{res}")
            get_file_debugger().debug(f"get_gps_state()3 in get_gps_173:{get_gps_state()}")
            get_file_debugger().debug(f"count3 in get_gps_173:{count}")
            count = count + 1
            print(f'count4 in get_gps_173:{count}')
            get_file_debugger().debug(f"count4 in get_gps_173:{count}")
        if res != -1:
            change_gps_state()
            print(f'get_gps_state()4 in get_gps_173:{get_gps_state()}')
            get_file_debugger().debug(f"get_gps_state()4 in get_gps_173:{get_gps_state()}")
            res = struct.unpack(self.all_strcks.strFormats_for_read['gpsGgaMsg'], res)
            print(f'get_gps_173:{res}')
            get_file_debugger().debug(f"get_gps_173:{res}")
            opcode = res[0],
            gpsTypeMsg = res[1]
            status = res[2]  # // 0 - fix not available, 1 - GPS fix, 2 - Differential GPS fix
            latitude = res[3]
            nsIndicator = res[4]  # // North/South Indicator.
            longitude = res[5]
            ewIndicator = res[6]  # // East/West Indicator.
            altitude = res[7]
            res = [
                opcode[0],
                gpsTypeMsg,
                status,
                latitude,
                nsIndicator,
                longitude,
                ewIndicator,
                altitude
            ]
            print(f'get_gps_1731:{res}')
            get_file_debugger().debug(f"get_gps_1731:{res}")
        else:
            res = -1
>>>>>>> Stashed changes
        return res
        # if res == -1:
        #     print("no return")
        #     return -273
        # else:
        #
        #     if len(res) == 26:
        #         GpsTypeMsg = res[2:4]
        #         GpsTypeMsg_littl = bytearray.fromhex(GpsTypeMsg)[::-1].hex()
        #         GpsTypeMsg_f = struct.unpack('!B', bytes.fromhex(GpsTypeMsg_littl))[0]
        #
        #         totalMsg = res[4:6]
        #         totalMsg_littl = bytearray.fromhex(totalMsg)[::-1].hex()
        #         totalMsg_f = struct.unpack('!B', bytes.fromhex(totalMsg_littl))[0]
        #
        #         currentMsg = res[6:8]
        #         currentMsg_littl = bytearray.fromhex(currentMsg)[::-1].hex()
        #         currentMsg_f = struct.unpack('!B', bytes.fromhex(currentMsg_littl))[0]
        #
        #         satInView = res[8:10]
        #         satInView_littl = bytearray.fromhex(satInView)[::-1].hex()
        #         satInView_f = struct.unpack('!B', bytes.fromhex(satInView_littl))[0]
        #
        #         satPos1 = res[10:18]
        #         satPos1_littl = bytearray.fromhex(satPos1)[::-1].hex()
        #         satPos1_f = struct.unpack('!BBBB', bytes.fromhex(satPos1_littl))[0]
        #
        #         satSnr1 = res[18:26]
        #         satSnr1_littl = bytearray.fromhex(satSnr1)[::-1].hex()
        #         satSnr1_f = struct.unpack('!BBBB', bytes.fromhex(satSnr1_littl))[0]
        #
        #         print('GpsTypeMsg = ', GpsTypeMsg_f)
        #         print('totalMsg = ', totalMsg_f)
        #         print('currentMsg = ', currentMsg_f)
        #         print('satInView = ', satInView_f)
        #         print('satPos1 = ', satPos1_f)
        #         print('satSnr1 = ', satSnr1_f)
        #
        #         # return GpsTypeMsg_f
        #     else:
        #         print("return not valid")
        #         return -273

    ##################
    ## Rx functions ##
    ##################

    def RX_on(self):
        try:
            cmd = '0001'
            self.SendCommand(cmd, 'a7')
            time.sleep(0.1)

        except:
            return -1
        return 1

    def RX_off(self):
        try:
            cmd = '0000'
            self.SendCommand(cmd, 'a7')
            time.sleep(0.1)

        except:
            return -1
        return 1

    def request_IQ(self):
        try:
            self.__connection.sendall(bytes.fromhex("deadbeef27010e000000006e"))
            time.sleep(0.1)

            # self.__connection.sendall(bytes.fromhex("deadbeefaa0004ff0ff4") )
            # time.sleep(0.1)

        except:
            return -1
        return 1

    def get_terminal_ebno(self):
        import pdb
        try:
            res = self.get_opcode("26")
            print(f'res:{res}')
            # pdb.set_trace()
            res = struct.unpack(self.all_strcks.strFormats_for_read['modemParamMsg'], res)
            opcode = res[0]
            modemSnr = res[1]
            modemEstFreq = res[2]
            modemSync = res[3]
            modemEnN0Rem = res[4]
            # pdb.set_trace()
            res = [
                opcode,
                modemSnr/16,
                modemEstFreq,
                modemSync,
                modemEnN0Rem,
            ]
            # import pdb
            # pdb.set_trace()
            print(f'get_terminal_ebno:{res}')
            return res
        except:
            print("get_EBNO failed")
            return -200

    def set_scale(self, SCALE):
        try:
            SCALE = str(hex(SCALE)).replace("0x", "").zfill(2)
            message = "deadbeef270012" + SCALE + "00000000"
            clc_checksum = 0
            for ch in range(0, len(message), 2):
                clc_checksum += int(message[ch:ch + 2], 16)
            checksum = hex(clc_checksum & 0xff)
            checksum = str(checksum).replace('0x', '').zfill(2)
            # print(message + checksum )
            self.__connection.sendall(bytes.fromhex(message + checksum))
            time.sleep(0.1)

        except:
            return -1
        return 1

    def get_scale(self):
        try:
            cmd = '01120000000000'
            self.SendCommand(cmd, '27')
            res = self.__connection.recv(1000)
            l = list(res.hex())
            while not (l[0] == '2' and l[1] == '7'):
                res = self.__connection.recv(1000)
                l = list(res.hex())
            # print(l)

            return int(l[6] + l[7], 16)
        except:
            print("get_scale failed")
            return -1
        return 1

    def set_IQ_resolution(self, bits):
        try:
            scale = 32 - bits
            # print(scale)
            self.set_scale(scale)
        except:
            print("set_IQ_resolution failed")
            return -1
        return 1

    def get_IQ_resolution(self):
        try:
            # print(self.get_scale())
            return 32 - int(self.get_scale())
        except:
            print("get_IQ_resolution failed")
            return -1

    def get_IQ(self):
        try:
            # self.request_IQ()
            self.__connection.sendall(bytes.fromhex("deadbeef27010e000000006e"))
            res = self.__connection.recv(1000)
            l = list(res.hex())
            while not (l[0] == '2' and l[1] == '7'):
                self.__connection.sendall(bytes.fromhex("deadbeef27010e000000006e"))
                res = self.__connection.recv(1000)
                l = list(res.hex())

            data = IcdGUIUda.decode_modem_reg_command_message(res)
            print(data[3])

            return data[3]

        except:
            return -1

    def get_IQ_buffer(self, number_of_sampels):

        buffer = np.zeros(number_of_sampels)
        for i in range(number_of_sampels):
            buffer[i] = self.get_IQ()
            # print(buffer[i])
            while (np.isnan(buffer[i]) or buffer[i] == 31):
                buffer[i] = self.get_IQ()
                # print(buffer[i])
        return buffer

    def get_Rx_Pic_Reg(self, reg):
        try:
            cmd = '03'
            cmd = cmd + hex(reg).replace('0x', '').zfill(2) + "0000"
            self.SendCommand(cmd, "aa")
            return (self.get_opcode("aa"))
        except:
            return -1
        return 1

    def set_Rx_Pic_Reg(self, reg, data):
        # try:
        data = hex(data).replace('0x', '').zfill(4)
        data = data[2::] + data[0:2]
        cmd = '02'
        cmd = cmd + hex(reg).replace('0x', '').zfill(2) + data
        # print(cmd)
        self.SendCommand(cmd, "aa")
        # except:
        #     return -1
        return 1

    #################
    ## Tx functions##
    #################
    def TX_on(self):
        try:
            cmd = '0402'
            self.SendCommand(cmd, 'a7')
            time.sleep(1)
            cmd = '0402'
            self.SendCommand(cmd, 'a7')
        except:
            return -1
        return 1

    def TX_off(self):
        try:
            cmd = '0400'
            self.SendCommand(cmd, 'a7')
            time.sleep(0.1)

        except:
            return -1
        return 1

    def tx_lo(self):

        try:
            self.__connection.sendall(bytes.fromhex("deadbeef9f00710000000000000048"))
            time.sleep(0.1)

            self.__connection.sendall(bytes.fromhex("deadbeefb700000000ef"))
            time.sleep(0.1)

        except:
            return -1
        return 1

    def set_modem_power(self, power):
        try:
            power = int(power)
            power = str(hex(power)).replace("0x", "").zfill(4)
            power = power[2::] + power[0:2]
            # print(power)
            if len(power) > 4:
                return -1
            else:
                cmd = '0071000000' + power + '0000'
                self.SendCommand(cmd, '9f')
                time.sleep(0.1)
        except:
            return -1
        return 1

    def set_modem_power_dbm(self, power_dBm):
        try:
            if power_dBm > 5:
                return -1
            if self.__type == "KA" and self.__version == 4:
                configuration = math.e ** ((power_dBm + 71.867) / 7.435)
                self.set_modem_power(configuration)
            else:
                print("type or version is not avialable ")
                return -1;
        except:
            return -1
        return 1

    def set_if_gain(self, power):
        try:
            power = int(power)
            power = str(hex(power)).replace("0x", "").zfill(4)
            power = power[2::] + power[0:2]
            # print(power)
            if len(power) > 4:
                return -1
            else:
                cmd = '0004' + power
                self.SendCommand(cmd, 'aa')
                time.sleep(0.1)
        except:
            return -1
        return 1

    # Only valid for 117 rev 4
    def ka_set_admv_gain(self, gain_dB):
        try:
            if self.__type == "KA" and self.__subtype == "D" and self.__version == 4:
                if gain_dB > 21 or gain_dB < -5:
                    return -1
                Vctrl = (gain_dB + 25.676) / 31.814
                self.set_if_gain(Vctrl * 1000)
        except:
            return -1
        return 1

    def Ku_pic_get_adrf_power(self):
        temp = self.pic_get_temprature()
        # temp = int(0x30)
        high_temp = 85
        higer_temp_slop = 0.026
        higer_temp_beta = 1.05
        low_temp = 25
        lower_temp_slop = 0.024
        lower_temp_beta = 1

        cmd = '010b0000'
        self.SendCommand(cmd, 'aa')
        res = self.get_opcode('aa')
        while res == -1 or res[5] != 'b':
            self.SendCommand(cmd, 'aa')
            res = self.get_opcode('aa')
            # print(res)
        res = res[8::] + res[6:8]
        res = int(res, 16) / 1000

        res_high_temp = (res - higer_temp_beta) / higer_temp_slop
        res_low_temp = (res - lower_temp_beta) / lower_temp_slop
        # print(res_high_temp)
        # print(res_low_temp)

        res = res_low_temp + (res_high_temp - res_low_temp) * (temp - low_temp) / (high_temp - low_temp)
        # print(res)
        return res

    def ku_pic_get_PA_power(self):

        # if self.__type == "KU" and self.__subtype == "S":
        cmd = '010c0000'
        self.SendCommand(cmd, 'aa')
        res = self.get_opcode('aa')
        while res == -1:
            self.SendCommand(cmd, 'aa')
            res = self.get_opcode('aa')

        res = res[8::] + res[6:8]
        res = int(res, 16) / 1000
        print(res)
        if res < 0.3:
            res = 0.3
        # res = (1/78)*(np.sqrt(1560000*(res) - 443459) + 1787)
        res = (1 / 70) * (np.sqrt(5) * np.sqrt(280000 * res - 77939) + 1495)

        return res
        # print("not a static KU terminal")
        # return -100

    def Ku_eneble_PD(self):

        self.__connection.sendall(bytes.fromhex("deadbeefa30003d701b6"))
        self.__connection.sendall(bytes.fromhex("deadbeefa300060800e9"))

    def Ku_get_hmc_power(self):
        if self.__type == "KU" and self.__subtype == "S":
            cmd = '01070000'
            self.SendCommand(cmd, 'aa')
            res = self.get_opcode('aa')
            while res == -1:
                self.SendCommand(cmd, 'aa')
                res = self.get_opcode('aa')
            res = res[8::] + res[6:8]
            res = int(res, 16) / 1000
            res = 0.008 * 10 ** (0.08239 * res)
            return res
        print("not a static KU terminal")
        return -100

    def Ku_get_anoki_power(self):
        self.SendCommand("040000000000000000000000", 'B8')
        res = self.get_opcode('b8')
        # print(len(res))
        opcode = res[0:2]
        ant_type = res[2:6]
        pwr = []
        for i in range(16):
            pwr.append(res[6 + (i * 4):6 + (i * 4) + 8])
            # pwr[i] = int(pwr[i][::-1] , 16)

        avg = res[-8::]
        # avg = int(avg[::-1] , 16)
        return str(avg)

    def Ku_get_anoki_temp(self):
        self.SendCommand("0400000000000000", 'B9')
        res = self.get_opcode('b9')
        opcode = res[0:2]
        opcode = opcode[::-1]
        ant_type = res[2:10]
        ant_type = ant_type[::-1]

        temp = res[10::]
        temp = int(temp[::-1], 16)

        return [opcode, ant_type, temp]
        return res

    def pic_get_temprature(self):
        self.__connection.sendall(bytes.fromhex("deadbeefaa01080000eb"))
        res = self.get_opcode('aa')
        if res == -1:
            self.__connection.sendall(bytes.fromhex("deadbeefaa01080000eb"))
            res = self.get_opcode('aa')
        try:
            res = int(res[6:8], 16)
        except:
            return -50
        res = -(res & 0x80) | (res & 0x7f)
        return res

    def set_scale(self, SCALE):
        try:
            SCALE = str(hex(SCALE)).replace("0x", "").zfill(2)
            message = "deadbeef270012" + SCALE + "00000000"
            clc_checksum = 0
            for ch in range(0, len(message), 2):
                clc_checksum += int(message[ch:ch + 2], 16)
            checksum = hex(clc_checksum & 0xff)
            checksum = str(checksum).replace('0x', '').zfill(2)
            # print(message + checksum )
            self.__connection.sendall(bytes.fromhex(message + checksum))
            time.sleep(0.1)

        except:
            return -1
        return 1

    def get_angels(self):
        self.SendCommand("00008040", "ca")
        massege = self.get_opCode("ca")
        result = []
        for i in range(int((len(massege) - 1) / 4)):
            result.append("")

        for i in range(int(len(result))):
            for x in range(4):
                result[i] = massege[1 + 4 * i + x] + result[i]
            result[i] = struct.unpack('!f', bytes.fromhex(result[i]))[0]

        V_result = result[0:int(len(result) / 2)]
        H_result = result[int(len(result) / 2)::]

        # for i in range(int(len(result))):
        #     result.remove()
        V_result = list(filter((180.0).__ne__, V_result))
        H_result = list(filter((180.0).__ne__, H_result))

        return [V_result, H_result]

    def get_points(self):
        massege = self.get_opCode("ce")
        H = massege[55] + massege[54] + massege[53] + massege[52]
        V = massege[59] + massege[58] + massege[57] + massege[56]

        H = struct.unpack('!f', bytes.fromhex(H))[0]
        V = struct.unpack('!f', bytes.fromhex(V))[0]

        return [V, H]

    def set_dynamic_phase(self, rx_tx, freq, ver, hor, left_right):
        try:

            card_freq = (double_to_hex(freq).lstrip('0x').rstrip('L')).zfill(16)
            card_ver = (double_to_hex(ver).lstrip('0x').rstrip('L')).zfill(16)

            card_hor = (double_to_hex(hor).lstrip('0x').rstrip('L')).zfill(16)
            cmd = rx_tx + card_freq + card_ver + card_hor + left_right

            a = self.SendCommand(cmd, 'a6')
            time.sleep(0.1)

        except:
            return -1
        return a

    def set_tx_freq(self, freq):  # ka = 22000 ku = 12000
        command = '00'
        try:
            card_freq = (double_to_hex(freq).lstrip('0x').rstrip('L')).zfill(16)
            cmd = command + card_freq
            print(cmd)
            self.SendCommand(cmd, 'a0')
            time.sleep(0.1)
            return 1
        except:
            return -1
        return 1

    def set_rx_freq(self, freq):  # ka = 22000 ku = 12000
        command = '00'
        try:
            card_freq = (double_to_hex(freq).lstrip('0x').rstrip('L')).zfill(16)
            card_freq = card_freq + "00200b45"
            cmd = command + card_freq
            # print(cmd)
            self.SendCommand(cmd, '9d')
            time.sleep(0.2)
            return 1
        except:
            return -1
        return 1

    def set_modem_param1(self):
        self.__connection.sendall(bytes.fromhex("deadbeef8a000000000000204210000000320000000066"))
        self.__connection.sendall(bytes.fromhex("deadbeef77000000000000204210000000320000000053"))

    def set_modem_param2(self):
        self.__connection.sendall(bytes.fromhex("deadbeef8a000000000000b04120000000320000000005"))

    def set_amplifier_level(self, level):
        gain_index = [100, 200, 300, 400, 500, 600, 700, 800]
        try:
            level = int(level)
            if level > 7 or level < 0:
                level = 7
            level = str(gain_index[level - 1]).lstrip('0x').rstrip('L').zfill(3) + "0"
            cmd = "0004" + level[::-1]
            self.SendCommand(cmd, 'aa')
            time.sleep(0.1)
            return 1
        except:
            return -1
        return 1

    def get_PICReadWriteMsg(self):
        import pdb
        print(f'self.all_strcks.PICReadWriteMsg["cmd"]:{self.all_strcks.PICReadWriteMsg["cmd"]}')
        print(f'self.all_strcks.PICReadWriteMsg["addr"]:{self.all_strcks.PICReadWriteMsg["addr"]}')
        # self.all_strcks.PICReadWriteMsg["cmd"] = 1
        # self.all_strcks.PICReadWriteMsg["addr"] = 1
        # self.all_strcks.PICReadWriteMsg["data"] = 0
        message = (self.all_strcks.PICReadWriteMsg["cmd"], self.all_strcks.PICReadWriteMsg["addr"],
                   self.all_strcks.PICReadWriteMsg["data"])
        message_format = struct.Struct(self.all_strcks.strFormats['PICReadWriteMsg'])
        # pdb.set_trace()
        self.SendCommand2(message, message_format,
                            hex(self.all_strcks.PICReadWriteMsg["opcode"]).replace('0x', '').zfill(8))
        # self.SendCommand(f"010{register}0000", 'aa')
        res = self.get_opcode('aa')
        print(f'get_PICReadWriteMsg:{res}')
        res = struct.unpack(self.all_strcks.strFormats_for_read['PICReadWriteMsg'], res)
        # res = res[8::] + res[6:8]
        # res = int(res, 16)
        opcode = res[0],
        cmd = res[1],
        addr = res[2],
        data = res[3]
        # res = [opcode, cmd, addr, data]
        print(f'get_PICReadWriteMsg2:{res}')
        return res

    def get_register_222(self):
        # self.SendCommand(f"010{register}0000", 'de')
        res = self.get_opcode('de')
        print(f'get_register_222:{res}')
        import pdb
        # pdb.set_trace()
        res = struct.unpack(self.all_strcks.strFormats_for_read['batParamRep'], res)
        # res = res[8::] + res[6:8]
        # res = int(res, 16)
        print(f'get_register_2222:{res}')
        opcode = res[0],
        tempK = res[1],
        voltage = res[2],
        current = res[3],
        avgCurrent = res[4],
        remainingCapacity = res[5],
        fullChargeCapacity = res[6],
        runTimeToEmpty = res[7],
        avgTimeToEmpty = res[8],
        avgTimeToFull = res[9],
        chargingCurrent = res[10],
        chargingVoltage = res[11],
        batteryStatus = res[12],
        designCapacity = res[13],
        cellVoltage3 = res[14],
        cellVoltage2 = res[15],
        cellVoltage1 = res[16],
        digTemp = res[17]
        res = [
            opcode[0],
            tempK[0],
            voltage[0],
            current[0],
            avgCurrent[0],
            remainingCapacity[0],
            fullChargeCapacity[0],
            runTimeToEmpty[0],
            avgTimeToEmpty[0],
            avgTimeToFull[0],
            chargingCurrent[0],
            chargingVoltage[0],
            batteryStatus[0],
            designCapacity[0],
            cellVoltage3[0],
            cellVoltage2[0],
            cellVoltage1[0],
            digTemp]
        print(f'res3:{res}')
        # pdb.set_trace()
        return res

    def get_cpld(self):
        import pdb
        self.SendCommand("010000", 'a2')
        res = self.get_opcode('a2')
        print(f'get_cpld:{res}')
        res = struct.unpack(self.all_strcks.strFormats_for_read["MAX2112RegMsg"], res)
        # pdb.set_trace()
        # res = res[8::] + res[6:8]
        # res = int(res, 16)
        opcode = res[0],
        cmd = res[1],
        addr = res[2],
        data = res[3]
        res = [opcode[0],
               cmd[0],
               addr[0],
               data]
        print(f'get_cpld1:{res}')
        return res

    def set_trans_on(self):
        self.SendCommand("0000", 'e8')
        time.sleep(1)
        self.SendCommand('0001', 'e8')
        time.sleep(1)

        self.SendCommand('0100', 'e8')
        res = self.get_opcode('e8')
        print(res)
        return res

    def config_modem_tx(self):
        hwVersion = get_hw_version() or "V2"
        struc = None
        message = ''
        if hwVersion == "V2":
            # self.all_strcks.modemConfigMsg_v2["modType"] = self.all_strcks.iCD.MOD_BPSK
            self.all_strcks.modemConfigMsg_v2["opcode"] = self.all_strcks.iCD.IOT_MODEM_CONFIG_TX
            # self.all_strcks.modemConfigMsg_v2["symRate"] = 22
            # self.all_strcks.modemConfigMsg_v2["spreadFact"] = 32
            # self.all_strcks.modemConfigMsg_v2["preIntrvl"] = 50
            struc = self.all_strcks.strFormats['modemConfigMsg_v2']
            message = (self.all_strcks.modemConfigMsg_v2["modType"], self.all_strcks.modemConfigMsg_v2["symRate"],
                       self.all_strcks.modemConfigMsg_v2["spreadFact"], self.all_strcks.modemConfigMsg_v2["preIntrvl"])
            # sdm.send_the_message("modemConfigMsg_v2", all_strcks.modemConfigMsg_v2)
            # pdb.set_trace()
            # message = str(self.all_strcks.modemConfigMsg_v2["modType"]).zfill(8) + \
            #           float_to_hex(self.all_strcks.modemConfigMsg_v2["symRate"]).replace('0x', '').zfill(8) + \
            #           little_endian_hex(hex(self.all_strcks.modemConfigMsg_v2["spreadFact"]).replace('0x', '').zfill(8)) + \
            #           little_endian_hex(hex(self.all_strcks.modemConfigMsg_v2["preIntrvl"]).replace('0x', '').zfill(8))
            # pdb.set_trace()
            # self.SendCommand(message, hex(self.all_strcks.modemConfigMsg_v2["opcode"]).replace('0x', '').zfill(8))
        elif hwVersion == "V1":
            self.all_strcks.modemConfigMsg["opcode"] = self.all_strcks.iCD.IOT_MODEM_CONFIG_TX
            struc = self.all_strcks.strFormats['modemConfigMsg']
            # sdm.send_the_message("modemConfigMsg", self.all_strcks.modemConfigMsg)
            # message = str(self.all_strcks.modemConfigMsg_v2["modType"]).zfill(8) + \
            #           float_to_hex(self.all_strcks.modemConfigMsg_v2["symRate"]).replace('0x', '').zfill(8) + \
            #           little_endian_hex(hex(self.all_strcks.modemConfigMsg_v2["spreadFact"]).replace('0x', '').zfill(8)) + \
            #           little_endian_hex(hex(self.all_strcks.modemConfigMsg_v2["preIntrvl"]).replace('0x', '').zfill(8))
            # pdb.set_trace()
            message = (self.all_strcks.modemConfigMsg["modType"], self.all_strcks.modemConfigMsg["symRate"],
                       self.all_strcks.modemConfigMsg["spreadFact"], self.all_strcks.modemConfigMsg["preIntrvl"])
        message_format = struct.Struct(struc)
        # packed_data = packer.pack(*values)
        # hexx= ''.join(format(x, '02x') for x in packed_data)
        # self.SendCommand(message, hex(self.all_strcks.modemConfigMsg_v2["opcode"]).replace('0x', '').zfill(8))
        # pdb.set_trace()
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.modemConfigMsg_v2["opcode"]).replace('0x', '').zfill(8))

    def config_modem_rx(self):
        import pdb
        hwVersion = get_hw_version() or "V2"
        struc = None
        message = ''
        # pdb.set_trace()
        if hwVersion == "V2":
            # self.all_strcks.modemConfigMsg_v2["modType"] = self.all_strcks.iCD.MOD_BPSK
            self.all_strcks.modemConfigMsg_v2["opcode"] = self.all_strcks.iCD.IOT_MODEM_CONFIG
            # self.all_strcks.modemConfigMsg_v2["symRate"] = 22
            # self.all_strcks.modemConfigMsg_v2["spreadFact"] = 32
            # self.all_strcks.modemConfigMsg_v2["preIntrvl"] = 50
            struc = self.all_strcks.strFormats['modemConfigMsg_v2']
            # sdm.send_the_message("modemConfigMsg_v2", all_strcks.modemConfigMsg_v2)
            message = (self.all_strcks.modemConfigMsg_v2["modType"], self.all_strcks.modemConfigMsg_v2["symRate"],
                       self.all_strcks.modemConfigMsg_v2["spreadFact"], self.all_strcks.modemConfigMsg_v2["preIntrvl"])
            # pdb.set_trace()
        elif hwVersion == "V1":
            self.all_strcks.modemConfigMsg["opcode"] = self.all_strcks.iCD.IOT_MODEM_CONFIG
            struc = self.all_strcks.strFormats['modemConfigMsg']
            # sdm.send_the_message("modemConfigMsg", all_strcks.modemConfigMsg)
            message = (self.all_strcks.modemConfigMsg["modType"], self.all_strcks.modemConfigMsg["symRate"],
                       self.all_strcks.modemConfigMsg["spreadFact"], self.all_strcks.modemConfigMsg["preIntrvl"])
        message_format = struct.Struct(struc)
        # pdb.set_trace()
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.modemConfigMsg_v2["opcode"]).replace('0x', '').zfill(8))

    def change_tx_state(self, stat=0):
        # turn Tx off
        if stat == 0:
            print("turning tx off...")
            im.logger.log(logging.INFO, "turning tx off...")
            self.antPwrCtrl(antTyp=4, pwrMod=0)
        # turn Tx save
        elif stat == 1:
            print("turning tx save...")
            im.logger.log(logging.INFO, "turning tx save...")
            self.antPwrCtrl(antTyp=4, pwrMod=1)
        # turn Tx on
        elif stat == 2:
            print("turning tx on...")
            im.logger.log(logging.INFO, "turning tx on...")
            self.antPwrCtrl(antTyp=4, pwrMod=2)
        time.sleep(0.1)

    def antPwrCtrl(self, antTyp=4, pwrMod=1):
        import pdb
        self.all_strcks.antPwrCtrlMsg["antType"] = antTyp
        self.all_strcks.antPwrCtrlMsg["pwrMode"] = pwrMod
        message = (self.all_strcks.antPwrCtrlMsg["antType"], self.all_strcks.antPwrCtrlMsg["pwrMode"])
        message_format = struct.Struct(self.all_strcks.strFormats['antPwrCtrlMsg'])
        # self.SendCommand(message,message_format, hex(self.all_strcks.modemConfigMsg_v2["opcode"]).replace('0x', '').zfill(8))
        # pdb.set_trace()
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.antPwrCtrlMsg["opcode"]).replace('0x', '').zfill(8))
        # time.sleep(0.5)

    def turn_rx_off(self):
        # turn Rx off
        print("turning rx off...")
        im.logger.log(logging.INFO, "turning rx off...")
        # all_strcks.MxFEAxiRegMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
        # all_strcks.MxFEAxiRegMsg["addr"] = 0x17
        # all_strcks.MxFEAxiRegMsg["data"] = 0x7
        # sdm.send_the_message("MxFEAxiRegMsg", all_strcks.MxFEAxiRegMsg)
        # time.sleep(0.5)
        # antPwrCtrl(antTyp=0, pwrMod=2)
        self.antPwrCtrl(antTyp=0, pwrMod=0)

    def turn_tpc_calib(self, stat=0):
        self.all_strcks.setTpcCalibStat["data"] = stat
        message = str(self.all_strcks.setTpcCalibStat["data"])
        # message_format = struct.Struct(self.all_strcks.strFormats['setTpcCalibStat'])
        self.SendCommand(message, hex(self.all_strcks.setTpcCalibStat["opcode"]).replace('0x', '').zfill(8))
        # pdb.set_trace()
        # time.sleep(0.8)

    def turn_lo_calib(self, stat=0):
        self.all_strcks.setLoCalibStat["data"] = stat
        message = str(self.all_strcks.setLoCalibStat["data"])
        # message_format = struct.Struct(self.all_strcks.strFormats['setLoCalibStat'])
        # sdm.send_the_message("setLoCalibStat", self.all_strcks.setLoCalibStat)
        self.SendCommand(message, hex(self.all_strcks.setLoCalibStat["opcode"]).replace('0x', '').zfill(8))
        # pdb.set_trace()

    def set_TPC(self, tpc_indx, test_name=''):
        import pdb
        productType = 'Ku'
        stOrDy = 'dynamic'
        tpc71val = 0
        tpcPIC4val = 0
        if productType == "Ka":
            tpc71val = TPC_VEC[tpc_indx][0]
            tpcPIC4val = TPC_VEC[tpc_indx][1]
        elif test_name == 'tcxo':
            if productType == "Ku" and stOrDy == 'dynamic':
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_KU[tpc_indx][1]
            elif productType == "Ku" and stOrDy == 'static':
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_KU_STATIC[tpc_indx][1]
        elif test_name != 'tcxo':
            if productType == "Ku" and stOrDy == 'dynamic':
                tpc71val = TPC_VEC_KU[tpc_indx][0]
                tpcPIC4val = TPC_VEC_KU[tpc_indx][1]
            elif productType == "Ku" and stOrDy == 'static':
                tpc71val = TPC_VEC_KU_STATIC[tpc_indx][0]
                tpcPIC4val = TPC_VEC_KU_STATIC[tpc_indx][1]
        else:
            tpc71val = TPC_VEC[tpc_indx][0]
            tpcPIC4val = TPC_VEC[tpc_indx][1]
            print("no hw version was chosen...")
            print(f'tpc71val:{tpc71val}')
            print(f'tpcPIC4val:{tpcPIC4val}')
            # tpc71val = hex(tpc71val)
            # tpcPIC4val = hex(tpcPIC4val)
            print(f'hex tpc71val1:{tpc71val}')
            print(f'hex tpcPIC4val1:{tpcPIC4val}')
        print(f"tpc71val is {tpc71val} tpcPIC4val is {tpcPIC4val}")
        # send the tpc message:
        self.all_strcks.PICReadWriteMsg["cmd"] = self.all_strcks.iCD.TX_SPI_WRITE
        self.all_strcks.PICReadWriteMsg["addr"] = 4
        self.all_strcks.PICReadWriteMsg["data"] = tpcPIC4val
        message = (self.all_strcks.PICReadWriteMsg["cmd"], self.all_strcks.PICReadWriteMsg["addr"],
                   self.all_strcks.PICReadWriteMsg["data"])
        message_format = struct.Struct(self.all_strcks.strFormats['PICReadWriteMsg'])
        # pdb.set_trace()
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.PICReadWriteMsg["opcode"]).replace('0x', '').zfill(8))
        # sdm.send_the_message("PICReadWriteMsg", self.all_strcks.PICReadWriteMsg)
        # message = (self.all_strcks.PICReadWriteMsg["cmd"],self.all_strcks.PICReadWriteMsg["addr"],self.all_strcks.PICReadWriteMsg["data"])
        # message_format = struct.Struct(self.all_strcks.strFormats['PICReadWriteMsg'])
        # self.SendCommand(message,message_format,hex(self.all_strcks.PICReadWriteMsg["opcode"]).replace('0x', '').zfill(8))
        time.sleep(0.2)
        self.all_strcks.MxFEAxiRegMsg["cmd"] = self.all_strcks.iCD.TX_SPI_WRITE
        self.all_strcks.MxFEAxiRegMsg["addr"] = 0x71
        self.all_strcks.MxFEAxiRegMsg["data"] = tpc71val
        # sdm.send_the_message("MxFEAxiRegMsg", self.all_strcks.MxFEAxiRegMsg)
        message = (self.all_strcks.MxFEAxiRegMsg["cmd"], self.all_strcks.MxFEAxiRegMsg["addr"],
                   self.all_strcks.MxFEAxiRegMsg["data"])
        message_format = struct.Struct(self.all_strcks.strFormats['MxFEAxiRegMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.MxFEAxiRegMsg["opcode"]).replace('0x', '').zfill(8))
        time.sleep(0.2)

    def dynamic_antenna(self, rxtx=4, leftright=1, freq=29000, verShift=0, horShift=0):
        import pdb
        self.all_strcks.phaseSetDynamicMsg["rtx"] = rxtx  # Tx
        self.all_strcks.phaseSetDynamicMsg["freqRf"] = freq
        self.all_strcks.phaseSetDynamicMsg["verShift"] = verShift
        self.all_strcks.phaseSetDynamicMsg["horShift"] = horShift
        self.all_strcks.phaseSetDynamicMsg["leftRight"] = leftright
        print(f'self.all_strcks.phaseSetDynamicMsg["rtx"]:{self.all_strcks.phaseSetDynamicMsg["rtx"]}')
        print(f'self.all_strcks.phaseSetDynamicMsg["freqRf"]:{self.all_strcks.phaseSetDynamicMsg["freqRf"]}')
        print(f'self.all_strcks.phaseSetDynamicMsg["verShift"]:{self.all_strcks.phaseSetDynamicMsg["verShift"]}')
        print(f'self.all_strcks.phaseSetDynamicMsg["horShift"]:{self.all_strcks.phaseSetDynamicMsg["horShift"]}')
        print(f'self.all_strcks.phaseSetDynamicMsg["leftRight"]:{self.all_strcks.phaseSetDynamicMsg["leftRight"]}')
        # sdm.send_the_message("phaseSetDynamicMsg", self.all_strcks.phaseSetDynamicMsg)
        message = (self.all_strcks.phaseSetDynamicMsg["rtx"], self.all_strcks.phaseSetDynamicMsg["freqRf"],
                   self.all_strcks.phaseSetDynamicMsg["verShift"], self.all_strcks.phaseSetDynamicMsg["horShift"],
                   self.all_strcks.phaseSetDynamicMsg["leftRight"])
        message_format = struct.Struct(self.all_strcks.strFormats['phaseSetDynamicMsg'])
        # pdb.set_trace()
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.phaseSetDynamicMsg["opcode"]).replace('0x', '').zfill(8))
        time.sleep(0.5)

    def send_lmx2592(self):
        import pdb
        # self.all_strcks.Lmx2592FreqMsg["val"] = unit_Freq
        # self.rcvD.send_the_message("Lmx2592FreqMsg", self.all_strcks.Lmx2592FreqMsg)
        # pdb.set_trace()
        message = (self.all_strcks.Lmx2592FreqMsg["cmnd"], self.all_strcks.Lmx2592FreqMsg["val"])
        message_format = struct.Struct(self.all_strcks.strFormats['Lmx2592FreqMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.Lmx2592FreqMsg["opcode"]).replace('0x', '').zfill(8))

    def send_Admv4420FreqMsg(self):
        import pdb
        # self.all_strcks.Admv4420FreqMsg["val"] = unit_Freq
        # self.rcvD.send_the_message("Admv4420FreqMsg", self.all_strcks.Admv4420FreqMsg)
        # pdb.set_trace()
        message = (self.all_strcks.Admv4420FreqMsg["cmnd"], self.all_strcks.Admv4420FreqMsg["rfFreq"],
                   self.all_strcks.Admv4420FreqMsg["ifFreq"])
        message_format = struct.Struct(self.all_strcks.strFormats['Admv4420FreqMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.Admv4420FreqMsg["opcode"]).replace('0x', '').zfill(8))

    def send_MxFEAxiRegMsg(self):
        import pdb
        # self.all_strck.MxFEAxiRegMsg["addr"] = 0x71
        # self.all_strck.MxFEAxiRegMsg["data"] = 0x0
        # self.rcvD.send_the_message("MxFEAxiRegMsg", self.all_strck.MxFEAxiRegMsg)
        message = (self.all_strcks.MxFEAxiRegMsg["cmd"], self.all_strcks.MxFEAxiRegMsg["addr"],
                   self.all_strcks.MxFEAxiRegMsg["data"])
        message_format = struct.Struct(self.all_strcks.strFormats['MxFEAxiRegMsg'])
        # pdb.set_trace()
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.MxFEAxiRegMsg["opcode"]).replace('0x', '').zfill(8))

    def turn_fn_calib(self):
        import pdb
        # message = (self.all_strcks.setFnPllCalib["data"])
        # message_format = struct.Struct(self.all_strcks.strFormats['setFnPllCalib'])
        # pdb.set_trace()
        # self.SendCommand2(message, message_format,hex(self.all_strcks.setFnPllCalib["opcode"]).replace('0x', '').zfill(8))
        # sdm.send_the_message("setFnPllCalib", all_strcks.setFnPllCalib)
        opcode = 'b6'
        message = f'0000000{self.all_strcks.setFnPllCalib["data"]}'
        self.SendCommand(message, opcode)

    # def send_PICReadWriteMsg(self):
    #     # self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #     message = (self.all_strcks.PICReadWriteMsg["cmd"], self.all_strcks.PICReadWriteMsg["addr"],
    #                self.all_strcks.PICReadWriteMsg["data"])
    #     message_format = struct.Struct(self.all_strcks.strFormats['PICReadWriteMsg'])
    #     self.SendCommand(message, message_format,
    #                      hex(self.all_strcks.PICReadWriteMsg["opcode"]).replace('0x', '').zfill(8))

    def poly_searchmode_calib(self):
        try:
            print(f'poly_searchmode_calib')
            self.poly_and_enable_status()
            self.turn_search_mode()
            self.disable_tpc()
            # self.__connection.sendall(bytes.fromhex("deadbeef370100000070"))
            # time.sleep(0.1)
            #
            # self.__connection.sendall(bytes.fromhex("deadbeef5b0000000093"))
            # time.sleep(0.1)
            #
            # cmd = '1d0100'
            # self.SendCommand(cmd, '8f')
            # time.sleep(0.1)
            #
            # self.__connection.sendall(bytes.fromhex("deadbeefb200000000ea"))
            # time.sleep(0.1)
            # self.__connection.sendall(bytes.fromhex("deadbeefb700000000ef"))
            # time.sleep(0.1)
            #
            # self.__connection.sendall(bytes.fromhex("deadbeefb600000000ee"))
            # time.sleep(0.1)
        except:
            return -1
        return 1

    def check_tx_state(self):
        tx = True
        while tx:
            data_packets_status = self.get_data_packets_status()[1]
            print(f'data_packets_status:{data_packets_status}')
            if data_packets_status != 0:
                tx=False

    def update_link_params_T(self):
        self.totPacksT = 0
        self.crcT = 0
        self.dropedT = 0
        while self.totPacksT < 2000:
            print(f"update_link_params_T")
            data_packets_status = self.get_data_packets_status()
            print(f'data_packets_status:{data_packets_status}')
            self.totPacksT += data_packets_status[2]
            if self.totPacksT > 65535:
                self.totPacksT = 0
            self.crcT += data_packets_status[3]
            if self.crcT > 65535:
                self.crcT = 0
            self.dropedT += data_packets_status[5]
            if self.dropedT > 65535:
                self.dropedT = 0
            print(f"self.totPacksT, self.crcT, self.dropedT : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")
        # if self.stop_thread:
        #     break
        print(f"self.totPacksT1, self.crcT1, self.dropedT1 : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")


if __name__ == '__main__':
    import pdb
    from Drivers.Terminal.terminalStrucks import icd_strucks
    from Tests.commFunctions import ConfigHubTxAtt,check_ping_exist
    check_ping_exist('192.168.1.35')
    # all_strck = icd_strucks()
    # ter = TerminalDevice(all_strck)
    # ter.connect2device("192.168.1.5", 8889)
    # ter.poly_and_enable_status()
    # ter.poly_searchmode_calib()
    # ter.update_link_params_T()
    # all_strck.modemConfigMsg_v2["modType"] = all_strck.iCD.MOD_BPSK
    # all_strck.modemConfigMsg_v2["symRate"] = 22
    # all_strck.modemConfigMsg_v2["spreadFact"] = 32
    # all_strck.modemConfigMsg_v2["preIntrvl"] = 50
    # ter.config_modem_tx()
    # all_strck.modemConfigMsg_v2["modType"] = all_strck.iCD.MOD_BPSK
    # all_strck.modemConfigMsg_v2["symRate"] = 22
    # all_strck.modemConfigMsg_v2["spreadFact"] = 32
    # all_strck.modemConfigMsg_v2["preIntrvl"] = 50
    # ter.config_modem_rx()
    # ter.send_Admv4420FreqMsg()
    # ter.dynamic_antenna(rxtx=4, leftright=0)
    # ter.config_modem_tx()
    # ter.turn_tpc_calib()
    # ter.turn_lo_calib()
    # ter.set_TPC(0)
    # ter.dynamic_antenna()
    # ter.send_lmx2592()
    # ter.send_MxFEAxiRegMsg()
    # pdb.set_trace()
    # ter.set_tx_freq(22000)
    # ter.set_rx_freq(22000)
    # ter.set_modem_power(0x10)
    # time.sleep(1)
    # ter.set_modem_power(0x1000)
    # time.sleep(1)
    # ter.TX_on()
    # time.sleep(0.5)
    # ter.get_terminal_ebno()
    # ter.get_digital_temp()
    # ter.connect2device()
    # ter.get_imu()
    # ter.get_ver("0")  # sw
    # ter.get_ver("1")  # fpga
    # ter.get_IQ()
    # ter.get_terminal_ebno()
    # ter.get_data_packets_status()
    # ter.check_tx_state()
    # ConfigHubTxAtt(40.50)
    # pdb.set_trace()
    # ter.turn_search_mode(0)
    # pdb.set_trace()
    # ter.get_gps_173()
    # while True:
    # all_strck.PICReadWriteMsg["addr"] = 0
    # all_strck.PICReadWriteMsg["cmd"] = 3
    # all_strck.PICReadWriteMsg["addr"] = 0
    # all_strck.PICReadWriteMsg["data"] = 0
    # ter.get_PICReadWriteMsg()  # reg 0 = 2, reg 1 = 0, reg 4, reg 8
    # # all_strcks.PICReadWriteMsg["addr"] = 1
    # all_strck.PICReadWriteMsg["cmd"] = 3
    # all_strck.PICReadWriteMsg["addr"] = 1
    # all_strck.PICReadWriteMsg["data"] = 0
    # ter.get_PICReadWriteMsg()  # reg 0 = 2, reg 1 = 0, reg 4, reg 8
    # ter.get_register_222()
    # import pdb
    # pdb.set_trace()
    # ter.get_cpld()  # answer 128
