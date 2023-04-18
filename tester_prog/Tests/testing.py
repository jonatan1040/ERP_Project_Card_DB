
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


class TerminalDevice:
    def __init__(self, all_strck,ip, port):
        self.all_strcks = all_strck
        self.__ip = ip
        self.__port = port

    def connect2device(self):
        try:
            check_ping_exist(self.__ip)
            self.__connection = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.__connection.settimeout(1)
            self.__connection.connect((self.__ip, self.__port))
            print("Connected to " + self.__ip)
            time.sleep(0.5)
        except socket.error as error:
            print(f'error.errno:{error.errno}')
            self.disconnect()
            self.connect2device()

    def disconnect(self):
        try:
            self.__connection.shutdown(socket.SHUT_RDWR)
            self.__connection.close()
            print('connection is off')
        except:
            return None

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