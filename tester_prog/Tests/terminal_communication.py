import socket
import time
import numpy as np
import struct
import logging
import math


from Tests.commFunctions import get_hw_version, get_file_debugger, get_gps_state, change_gps_state, get_params_file, \
    get_sw_version, get_is_sau, set_is_sau, get_is_16x16
import TesterGUI.init_gui as im
from Drivers.Terminal.iCDs import *
import pdb
import datetime


def convert_sample2power(buffer, bits, volt, impedance):
    res = 2 ** bits
    buffer = np.sqrt(buffer) / res
    buffer = buffer * volt
    buffer = buffer
    buffer = buffer / impedance
    power_vector = 10 * np.log10(buffer) + 30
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

    @staticmethod
    def decode_header(data: bytes):
        if len(data) < 1:
            logging.error(f"data len too short {data.__len__}")
            raise Exception('Data too short')
        header = IcdGUIUda.basic_header_struct()
        return header.unpack(data)

    @staticmethod
    def decode_modem_reg_command_message(data: bytes):
        s = struct.Struct('<' + 'B' + 'BBI')
        return s.unpack(data)

    @staticmethod
    def decode_modem_ver_reg_command_message(data: bytes):
        s = struct.Struct('<' + 'BBI' + 'BBI')
        return s.unpack(data)


class TerminalDevice:
    def __init__(self, all_strck, ip, port):
        self.connection = None
        self.all_strcks = all_strck
        self.__ip = ip or '192.168.1.5'
        self.__port = port or 8889
        self.__type = "KU"  # KU/KA
        self.__subtype = "D"
        self.__rx_version = 4
        self.__tx_version = 4
        self.__description = -1
        # self.connection = -1
        self.__frequency = 29e9
        self.__H_point = 0
        self.__V_point = 0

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

    def connect2device(self):
        try:
            self.connection = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.connection.settimeout(1)
            self.connection.connect((self.__ip, self.__port))
            print("Connected to " + self.__ip)
            time.sleep(0.5)
        except socket.error as error:
            print(f'error.errno:{error.errno}')
            print(
                "No connection could be made because the target machine actively refused it , please check TCPIP Socket port and IP")
            self.disconnect()
            self.connect2device()
        return 1

    def disconnect_reconnect(self):
        self.disconnect()
        self.connect2device()
        self.send_receive_order()
        self.poly_searchmode_calib()

    def close_connection(self):
        try:
            self.connection.shutdown(socket.SHUT_RDWR)
            self.connection.close()
        except:
            return -1
        return 1

    def disconnect(self):
        try:
            self.connection.shutdown(socket.SHUT_RDWR)
            self.connection.close()
            print('connection is off')
        except:
            return -1
        return 1

    def disable_wifi(self):
        self.connection.sendall(bytes.fromhex("deadbeefc5c3c0"))
        time.sleep(1)

    def get_socket_buffer_size(self):
        try:
            bufsize = self.connection.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF)
            print("Buffer size :%d" % bufsize)
            return bufsize
        except:
            print("get_socket_buffer_size failed")
            return -1

    def set_socket_buffer_size(self, buffer_size):
        try:
            self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, buffer_size)
            self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, buffer_size)
            return self.get_socket_buffer_size()
        except:
            print("set_socket_buffer_size failed")
            return -1

    def SendCommand(self, message, opcode):
        print(f'message:{message}')
        print(f'opcode:{opcode}')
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
        message = bytes.fromhex(message + checksum)
        self.connection.send(message)
        return 1

    def SendCommand2(self, message, message_format, opcode):
        print(f'message:{message}')
        print(f'message_format:{message_format}')
        print(f'opcode:{opcode}')
        packed_data = message_format.pack(*message)
        cmd = ''.join(format(x, '02x') for x in packed_data)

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
        message = bytes.fromhex(message + checksum)
        self.connection.send(message)
        return 1

    def SendCommand3(self, message, opcode):
        print(f'message:{message}')
        print(f'opcode:{opcode}')
        cmd = message

        # header = hex(int('deadbeef'.upper(), 16))
        # header = header.replace('0x', '')

        op_code = hex(int(opcode.upper().zfill(2), 16))
        op_code = op_code.replace('0x', '').zfill(2)

        data_size = len(cmd)
        data = hex(int(cmd, 16))
        data = data.replace('0x', '')

        data = data.zfill(len(data) % 2 + len(data)).zfill(data_size)

        clc_checksum = 0
        message = op_code + data

        for ch in range(0, len(message), 2):
            clc_checksum += int(message[ch:ch + 2], 16)

        checksum = hex(clc_checksum & 0xff)
        checksum = str(checksum).replace('0x', '').zfill(2)
        message = bytes.fromhex(message + checksum)
        self.connection.send(message)
        return 1

    def sendData(self, message):
        try:
            self.connection.send(message)
            return 1
        except:
            return -1

    def SendCommand_anoki(self, cmd, opcode):
        header = hex(int('deadbeef'.upper(), 16))
        header = header.replace('0x', '')
        op_code = hex(int(opcode, 16))
        op_code = op_code.replace('0x', '')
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
        message = bytes.fromhex(header + op_code + data + checksum)
        response = self.connection.send(message)
        return response

    def send_receive_order(self):
        try:
            opcode = '63'
            message = 'ff'
            self.SendCommand(message, opcode)
        except:
            return -1
        return 1

    def turn_search_mode(self, off=1):
        print(f'enter_turn_search_mode')
        try:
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
            opcode = 'b2'
            message = '00000000'
            self.SendCommand(message, opcode)
            opcode = 'b6'
            message = '00000000'
            self.SendCommand(message, opcode)
            opcode = 'b7'
            message = '00000000'
            self.SendCommand(message, opcode)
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
        self.connection.send(bytes.fromhex(message))

    def get_version(self):
        try:
            cmd = '01000000000'
            self.SendCommand(cmd, '99')
            res = str(self.connection.recv(1000).hex())
            while not (res[0] == '9' and res[1] == '9'):
                cmd = '01000000000'
                self.SendCommand(cmd, '99')
                res = str(self.connection.recv(1000).hex())
                l = list(res.hex())
            res = res[7:15]
            self.__version = res[::-1]
            return self.__version
        except:
            return -1

    def get_opcode1(self, opcode, opcode_counter=20):
        try:
            res = self.connection.recv(1000).hex()
            res_str = str(res)
            counter = 0
            while not (res_str[0] == opcode[0] and res_str[1] == opcode[1]):
                res = self.connection.recv(1000).hex()
                counter = counter + 1
                if counter > opcode_counter:
                    return -1
            return res
        except:
            return -1

    def get_opcode(self, opcode):
        start_time = datetime.datetime.now()
        time_diff = 0
        try:
            res = self.connection.recv(1000)
            # get_file_debugger().debug(f"res in get_opcode:{res}")
            print(f'res in get_opcode:{res}')
            res_str = str(res.hex())
            # get_file_debugger().debug(f"res_str in get_opcode:{res_str}")
            print(f'res_str in get_opcode:{res_str}')
            counter = 0
            # get_file_debugger().debug(f"counter in get_opcode:{counter}")
            print(f'counter in get_opcode:{counter}')
            gps = True
            if 'a' == opcode[0] and 'd' == opcode[1]:
                # get_file_debugger().debug(f"opcode in get_opcode:{opcode[0] + opcode[1]}")
                print(f'opcode in get_opcode:{opcode[0] + opcode[1]}')
                while time_diff <= 20 and gps:
                    res = self.connection.recv(1000)
                    # get_file_debugger().debug(f"res2 in get_opcode:{res}")
                    print(f'res2 in get_opcode:{res}')
                    if ('a' == res_str[0] and 'd' == res_str[1]) and str(res).split("\\x")[2] == '01':
                        gps = False
                        # get_file_debugger().debug(f"gps in get_opcode:{gps}")
                        print(f'gps in get_opcode:{gps}')
                    res_str = str(res.hex())
                    # get_file_debugger().debug(f"res_str2 in get_opcode:{res_str}")
                    print(f'res_str2 in get_opcode:{res_str}')
                    counter = counter + 1
                    # get_file_debugger().debug(f"counter2 in get_opcode:{counter}")
                    print(f'counter2 in get_opcode:{counter}')
                    time_diff = int((datetime.datetime.now() - start_time).total_seconds())
                    # get_file_debugger().debug(f"time_diff in get_opcode:{time_diff}")
                    print(f'time_diff in get_opcode:{time_diff}')
                if not (res_str[0] == opcode[0] and res_str[1] == opcode[1]) or (
                        (res_str[0] == opcode[0] and res_str[1] == opcode[1]) and str(res).split("\\x")[2] == '02'):
                    res = -1
                    # get_file_debugger().debug(f"res3 in get_opcode:{res}")
                    print(f'res3 in get_opcode:{res}')
                # get_file_debugger().debug(f"res4 in get_opcode:{res}")
                print(f'res4 in get_opcode:{res}')
                # get_file_debugger().debug(f"res_str3 in get_opcode:{res_str}")
                print(f'res_str3 in get_opcode:{res_str}')
                return res
            else:
                while not (res_str[0] == opcode[0] and res_str[1] == opcode[1]) and time_diff <= 20:
                    res = self.connection.recv(1000)
                    # get_file_debugger().debug(f"res5 in get_opcode:{res}")
                    print(f'res5 in get_opcode:{res}')
                    res_str = str(res.hex())
                    # get_file_debugger().debug(f"res_str4 in get_opcode:{res_str}")
                    print(f'res_str4 in get_opcode:{res_str}')
                    counter = counter + 1
                    # get_file_debugger().debug(f"counter3 in get_opcode:{counter}")
                    print(f'counter3 in get_opcode:{counter}')
                    time_diff = int((datetime.datetime.now() - start_time).total_seconds())
                    # get_file_debugger().debug(f"time_diff2 in get_opcode:{time_diff}")
                    print(f'time_diff2 in get_opcode:{time_diff}')
                if not (res_str[0] == opcode[0] and res_str[1] == opcode[1]):
                    res = -1
                    # get_file_debugger().debug(f"res6 in get_opcode:{res}")
                    print(f'res6 in get_opcode:{res}')
                # get_file_debugger().debug(f"res7 in get_opcode:{res}")
                print(f'res7 in get_opcode:{res}')
                # get_file_debugger().debug(f"res_str5 in get_opcode:{res_str}")
                print(f'res_str5 in get_opcode:{res_str}')
                return res
        except Exception as e:
            # get_file_debugger().debug(f"get_opcode except: {e}")
            return -1

    def get_ver(self, addr):
        self.SendCommand(addr, '3d')
        res = self.get_opcode('3d')
        # get_file_debugger().debug(f"res: {res}")
        count = 0
        while res == -1 and count <= 5:
            self.SendCommand(addr, '3d')
            res = self.get_opcode('3d')
            # get_file_debugger().debug(f"res3: {res}")
            count += 1
        if res != -1:
            print(f'get_ver:{res}')
            ver = ''.join(c for c in res.decode() if c in '.0123456789')
            print(f'get_ver3:{ver}')
            # get_file_debugger().debug(f"res5: {res}")
            return ver
        else:
            return None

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
        if res != -1:
            res = struct.unpack(self.all_strcks.strFormats_for_read['dataStatusRepMsg'], res)
            print(f'get_data_packets_status:{res}')
            opcode = res[0],
            sentMsgCnt = res[1],
            rcvMsgCnt = res[2],
            crcErrCnt = res[3],
            properPackCnt = res[4],
            dropPackCnt = res[5],
            function = res[6],
            regDataRead = res[7],
            rcvBytesCnt = res[8]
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
        print(f'get_data_packets_status:{res}')
        return res

    def get_imu(self):
        res = self.get_opcode("c9")
        print(f'imu res:{res}')
        if res != -1:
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
            ]
        print(f'get_imu:{res}')
        return res

    def get_gps_173(self):
        res = self.get_opcode("ad")
        print(f'res in get_gps_173:{res}')
        # get_file_debugger().debug(f"res in get_gps_173:{res}")
        print(f'get_gps_state() in get_gps_173:{get_gps_state()}')
        # get_file_debugger().debug(f"get_gps_state() in get_gps_173:{get_gps_state()}")
        count = 0
        # get_file_debugger().debug(f"count in get_gps_173:{count}")
        print(f'count in get_gps_173:{count}')
        while res == -1 and not get_gps_state() and count <= 30:
            # y = str(res).split('\\x')[2]
            # # get_file_debugger().debug(f"str(res).split(x)[2] in get_gps_173:{y}")
            # get_file_debugger().debug(f"res2 in get_gps_173:{res}")
            # get_file_debugger().debug(f"get_gps_state()2 in get_gps_173:{get_gps_state()}")
            # get_file_debugger().debug(f"count2 in get_gps_173:{count}")
            res = self.get_opcode("ad")
            print(f'get_gps_state()3 in get_gps_173_2:{get_gps_state()}')
            # get_file_debugger().debug(f"res3 in get_gps_173:{res}")
            # get_file_debugger().debug(f"get_gps_state()3 in get_gps_173:{get_gps_state()}")
            # get_file_debugger().debug(f"count3 in get_gps_173:{count}")
            count = count + 1
            print(f'count4 in get_gps_173:{count}')
            # get_file_debugger().debug(f"count4 in get_gps_173:{count}")
        if res != -1:
            change_gps_state()
            print(f'get_gps_state()4 in get_gps_173:{get_gps_state()}')
            # get_file_debugger().debug(f"get_gps_state()4 in get_gps_173:{get_gps_state()}")
            message = self.all_strcks.strFormats_for_read['gpsGgaMsg']
            size = struct.calcsize(message)
            res = struct.unpack(self.all_strcks.strFormats_for_read['gpsGgaMsg'], res[0:size])
            print(f'get_gps_173:{res}')
            # get_file_debugger().debug(f"get_gps_173:{res}")
            opcode = res[0],
            gpsTypeMsg = res[1]
            status = res[2]  # // 0 - fix not available, 1 - GPS fix, 2 - Differential GPS fix
            latitude = res[3]
            nsIndicator = res[4]  # // North/South Indicator.
            longitude = res[5]
            ewIndicator = res[6]  # // East/West Indicator.
            # altitude = res[7]
            utc = res[7]
            Satellite_in_use = res[8]
            hdop = res[9]
            res = [
                opcode[0],
                gpsTypeMsg,
                status,
                latitude,
                nsIndicator,
                longitude,
                ewIndicator,
                # altitude,
                utc,
                Satellite_in_use,
                hdop
            ]
        else:
            res = -1
        return res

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
            self.connection.sendall(bytes.fromhex("deadbeef27010e000000006e"))
            time.sleep(0.1)
        except:
            return -1
        return 1

    def get_terminal_ebno(self):
        try:
            res = self.get_opcode("26")
            print(f'res:{res}')
            res = struct.unpack(self.all_strcks.strFormats_for_read['modemParamMsg'], res)
            if res != -1:
                opcode = res[0]
                modemSnr = res[1]
                modemEstFreq = res[2]
                modemSync = res[3]
                modemEnN0Rem = res[4]
                res = [
                    opcode,
                    modemSnr / 16,
                    modemEstFreq,
                    modemSync,
                    modemEnN0Rem,
                ]
                print(f'get_terminal_ebno:{res}')
                return res
            else:
                print(f'get_terminal_ebno2:{res}')
                return -1
        except:
            print("get_EBNO failed")
            return -1

    def set_scale(self, SCALE):
        try:
            SCALE = str(hex(SCALE)).replace("0x", "").zfill(2)
            message = "deadbeef270012" + SCALE + "00000000"
            clc_checksum = 0
            for ch in range(0, len(message), 2):
                clc_checksum += int(message[ch:ch + 2], 16)
            checksum = hex(clc_checksum & 0xff)
            checksum = str(checksum).replace('0x', '').zfill(2)
            self.connection.sendall(bytes.fromhex(message + checksum))
            time.sleep(0.1)
        except:
            return -1
        return 1

    def get_scale(self):
        try:
            cmd = '01120000000000'
            self.SendCommand(cmd, '27')
            res = self.connection.recv(1000)
            l = list(res.hex())
            while not (l[0] == '2' and l[1] == '7'):
                res = self.connection.recv(1000)
                l = list(res.hex())
            return int(l[6] + l[7], 16)
        except:
            print("get_scale failed")
            return -1
        return 1

    def set_IQ_resolution(self, bits):
        try:
            scale = 32 - bits
            self.set_scale(scale)
        except:
            print("set_IQ_resolution failed")
            return -1
        return 1

    def get_IQ_resolution(self):
        try:
            return 32 - int(self.get_scale())
        except:
            print("get_IQ_resolution failed")
            return -1

    def get_IQ(self):
        try:
            self.connection.sendall(bytes.fromhex("deadbeef27010e000000006e"))
            res = self.connection.recv(1000)
            l = list(res.hex())
            while not (l[0] == '2' and l[1] == '7'):
                self.connection.sendall(bytes.fromhex("deadbeef27010e000000006e"))
                res = self.connection.recv(1000)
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
            while (np.isnan(buffer[i]) or buffer[i] == 31):
                buffer[i] = self.get_IQ()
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
        self.SendCommand(cmd, "aa")
        return 1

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
            self.connection.sendall(bytes.fromhex("deadbeef9f00710000000000000048"))
            time.sleep(0.1)

            self.connection.sendall(bytes.fromhex("deadbeefb700000000ef"))
            time.sleep(0.1)

        except:
            return -1
        return 1

    def set_modem_power(self, power):
        try:
            power = int(power)
            power = str(hex(power)).replace("0x", "").zfill(4)
            power = power[2::] + power[0:2]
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
                return -1
        except:
            return -1
        return 1

    def set_if_gain(self, power):
        try:
            power = int(power)
            power = str(hex(power)).replace("0x", "").zfill(4)
            power = power[2::] + power[0:2]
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
        res = res[8::] + res[6:8]
        res = int(res, 16) / 1000
        res_high_temp = (res - higer_temp_beta) / higer_temp_slop
        res_low_temp = (res - lower_temp_beta) / lower_temp_slop
        res = res_low_temp + (res_high_temp - res_low_temp) * (temp - low_temp) / (high_temp - low_temp)
        return res

    def ku_pic_get_PA_power(self):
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
        res = (1 / 70) * (np.sqrt(5) * np.sqrt(280000 * res - 77939) + 1495)
        return res

    def Ku_eneble_PD(self):
        self.connection.sendall(bytes.fromhex("deadbeefa30003d701b6"))
        self.connection.sendall(bytes.fromhex("deadbeefa300060800e9"))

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
        opcode = res[0:2]
        ant_type = res[2:6]
        pwr = []
        for i in range(16):
            pwr.append(res[6 + (i * 4):6 + (i * 4) + 8])
        avg = res[-8::]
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
        self.connection.sendall(bytes.fromhex("deadbeefaa01080000eb"))
        res = self.get_opcode('aa')
        if res == -1:
            self.connection.sendall(bytes.fromhex("deadbeefaa01080000eb"))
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
            self.connection.sendall(bytes.fromhex(message + checksum))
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
            self.SendCommand(cmd, '9d')
            time.sleep(0.2)
            return 1
        except:
            return -1
        return 1

    def set_modem_param1(self):
        self.connection.sendall(bytes.fromhex("deadbeef8a000000000000204210000000320000000066"))
        self.connection.sendall(bytes.fromhex("deadbeef77000000000000204210000000320000000053"))

    def set_modem_param2(self):
        self.connection.sendall(bytes.fromhex("deadbeef8a000000000000b04120000000320000000005"))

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
        message = (self.all_strcks.PICReadWriteMsg["cmd"], self.all_strcks.PICReadWriteMsg["addr"],
                   self.all_strcks.PICReadWriteMsg["data"])
        message_format = struct.Struct(self.all_strcks.strFormats['PICReadWriteMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.PICReadWriteMsg["opcode"]).replace('0x', '').zfill(8))
        res = self.get_opcode('aa')
        print(f'get_PICReadWriteMsg:{res}')
        if res != -1:
            res = struct.unpack(self.all_strcks.strFormats_for_read['PICReadWriteMsg'], res)
            opcode = res[0],
            cmd = res[1],
            addr = res[2],
            data = res[3]
        print(f'get_PICReadWriteMsg2:{res}')
        return res

    def get_register_222(self):
        res = self.get_opcode('de')
        print(f'get_register_222:{res}')
        if res != -1:
            res = struct.unpack(self.all_strcks.strFormats_for_read['batParamRep'], res)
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
        return res

    def get_cpld(self):
        import pdb
        self.SendCommand("010000", 'a2')
        res = self.get_opcode('a2')
        print(f'get_cpld:{res}')
        if res != -1:
            res = struct.unpack(self.all_strcks.strFormats_for_read["MAX2112RegMsg"], res)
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
        struc2 = None
        message = ''
        # if hwVersion == "V2":
        self.all_strcks.modemConfigMsg_v2["opcode"] = self.all_strcks.iCD.IOT_MODEM_CONFIG_TX
        struc = self.all_strcks.strFormats['modemConfigMsg_v2']
        struc2 = self.all_strcks.modemConfigMsg_v2["opcode"]
        message = (self.all_strcks.modemConfigMsg_v2["modType"], self.all_strcks.modemConfigMsg_v2["symRate"],
                   self.all_strcks.modemConfigMsg_v2["spreadFact"], self.all_strcks.modemConfigMsg_v2["preIntrvl"],
                   self.all_strcks.modemConfigMsg_v2["codeRate"])
        # elif hwVersion == "V1":
        #     self.all_strcks.modemConfigMsg["opcode"] = self.all_strcks.iCD.IOT_MODEM_CONFIG_TX
        #     struc = self.all_strcks.strFormats['modemConfigMsg']
        #     struc2 = self.all_strcks.modemConfigMsg["opcode"]
        #     message = (self.all_strcks.modemConfigMsg["modType"], self.all_strcks.modemConfigMsg["symRate"],
        #                self.all_strcks.modemConfigMsg["spreadFact"], self.all_strcks.modemConfigMsg["preIntrvl"])
        message_format = struct.Struct(struc)
        self.SendCommand2(message, message_format,
                          hex(struc2).replace('0x', '').zfill(8))

    def config_modem_rx(self):
        hwVersion = get_hw_version() or "V2"
        struc = None
        struc2 = None
        message = ''
        # if hwVersion == "V2":
        self.all_strcks.modemConfigMsg_v2["opcode"] = self.all_strcks.iCD.IOT_MODEM_CONFIG
        struc = self.all_strcks.strFormats['modemConfigMsg_v2']
        struc2 = self.all_strcks.modemConfigMsg_v2["opcode"]
        message = (self.all_strcks.modemConfigMsg_v2["modType"], self.all_strcks.modemConfigMsg_v2["symRate"],
                   self.all_strcks.modemConfigMsg_v2["spreadFact"], self.all_strcks.modemConfigMsg_v2["preIntrvl"],
                   self.all_strcks.modemConfigMsg_v2["codeRate"])
        # elif hwVersion == "V1":
        #     self.all_strcks.modemConfigMsg["opcode"] = self.all_strcks.iCD.IOT_MODEM_CONFIG
        #     struc = self.all_strcks.strFormats['modemConfigMsg']
        #     struc2 = self.all_strcks.modemConfigMsg["opcode"]
        #     message = (self.all_strcks.modemConfigMsg["modType"], self.all_strcks.modemConfigMsg["symRate"],
        #                self.all_strcks.modemConfigMsg["spreadFact"], self.all_strcks.modemConfigMsg["preIntrvl"])
        message_format = struct.Struct(struc)
        self.SendCommand2(message, message_format,
                          hex(struc2).replace('0x', '').zfill(8))

    def change_tx_state(self, stat=0):
        if get_is_sau():
            self.sau_change_tx_state(stat)
        elif get_is_sau() is False:
            self.iot_change_tx_state(stat)

    def iot_change_tx_state(self, stat=0):
        # turn Tx off
        from Tests.commFunctions import get_file_debugger
        if stat == 0:
            print("turning tx off...")
            # get_file_debugger().debug(f"turning tx off...")
            self.antPwrCtrl(antTyp=4, pwrMod=0)
        # turn Tx save
        elif stat == 1:
            print("turning tx save...")
            # get_file_debugger().debug(f"turning tx save...")
            self.antPwrCtrl(antTyp=4, pwrMod=1)
        # turn Tx on
        elif stat == 2:
            print("turning tx on...")
            # get_file_debugger().debug(f"turning tx on...")
            self.antPwrCtrl(antTyp=4, pwrMod=2)
        time.sleep(1)

    def antPwrCtrl(self, antTyp=4, pwrMod=1):
        self.all_strcks.antPwrCtrlMsg["antType"] = antTyp
        self.all_strcks.antPwrCtrlMsg["pwrMode"] = pwrMod
        message = (self.all_strcks.antPwrCtrlMsg["antType"], self.all_strcks.antPwrCtrlMsg["pwrMode"])
        message_format = struct.Struct(self.all_strcks.strFormats['antPwrCtrlMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.antPwrCtrlMsg["opcode"]).replace('0x', '').zfill(8))

    def sau_change_tx_state(self, stat=0):
        # turn Tx off
        from Tests.commFunctions import get_file_debugger
        if stat == 0:
            print("turning sau tx off...")
            # get_file_debugger().debug(f"turning sau tx off...")
            self.sauantPwrCtrlMsg(antTyp=0, pwrMod=0)
        # turn Tx on
        elif stat == 2:
            print("turning sautx on...")
            # get_file_debugger().debug(f"turning sau tx on...")
            self.sauantPwrCtrlMsg(antTyp=0, pwrMod=1)
        time.sleep(1)

    def sauantPwrCtrlMsg(self, antTyp=1, pwrMod=1):
        self.all_strcks.sauantPwrCtrlMsg["antType"] = antTyp
        self.all_strcks.sauantPwrCtrlMsg["pwrMode"] = pwrMod
        message = (self.all_strcks.antPwrCtrlMsg["antType"], self.all_strcks.sauantPwrCtrlMsg["pwrMode"])
        message_format = struct.Struct(self.all_strcks.strFormats['sauantPwrCtrlMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.sauantPwrCtrlMsg["opcode"]).replace('0x', '').zfill(8))

    def sauSelectRadioDeviceMsg(self, command=1, device=1):
        self.all_strcks.sauSelectRadioDeviceMsg["cmd"] = command
        self.all_strcks.sauSelectRadioDeviceMsg["device"] = device
        message = (self.all_strcks.sauSelectRadioDeviceMsg["cmd"], self.all_strcks.sauSelectRadioDeviceMsg["device"])
        message_format = struct.Struct(self.all_strcks.strFormats['sauSelectRadioDeviceMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.sauSelectRadioDeviceMsg["opcode"]).replace('0x', '').zfill(8))

    def turn_rx_off(self):
        print("turning rx off...")
        im.logger.log(logging.INFO, "turning rx off...")
        self.antPwrCtrl(antTyp=0, pwrMod=0)

    def turn_tpc_calib(self, stat=0):
        self.all_strcks.setTpcCalibStat["data"] = stat
        message = str(self.all_strcks.setTpcCalibStat["data"])
        self.SendCommand(message, hex(self.all_strcks.setTpcCalibStat["opcode"]).replace('0x', '').zfill(8))

    def turn_lo_calib(self, stat=0):
        self.all_strcks.setLoCalibStat["data"] = stat
        message = str(self.all_strcks.setLoCalibStat["data"])
        self.SendCommand(message, hex(self.all_strcks.setLoCalibStat["opcode"]).replace('0x', '').zfill(8))

    def set_TPC(self, tpc_indx, test_name=''):
        from Tests.commFunctions import get_product_type,get_static_or_dynamic
        productType = get_product_type()
        stOrDy = get_static_or_dynamic()
        tpc71val = 0
        tpcPIC4val = 0
        # pdb.set_trace()
        if test_name == 'tcxo':
            if productType == "Ku".lower() and stOrDy == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_KU_DYNAMIC[tpc_indx][1]
            elif productType == "Ku".lower() and stOrDy == 'static' and get_is_sau() == False and get_is_16x16() == False:
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_KU_STATIC[tpc_indx][1]
            elif productType == "Ka".lower() and stOrDy == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_KA_DYNAMIC[tpc_indx][1]
            elif productType == "Ka".lower() and stOrDy == 'static' and get_is_sau() == False and get_is_16x16() == False:
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_KA_STATIC[tpc_indx][1]
            elif productType == "Ka".lower() and stOrDy == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_SAU_KA_DYNAMIC[tpc_indx][1]
            elif productType == "Ku".lower() and stOrDy == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_SAU_KU_DYNAMIC[tpc_indx][1]
            elif productType == "Ku".lower() and stOrDy == 'dynamic' and get_is_sau() == False and get_is_16x16() == True:
                tpc71val = 0x00
                tpcPIC4val = TPC_VEC_16x16_KU_DYNAMIC[tpc_indx][1]
        elif test_name != 'tcxo':
            if productType == "Ku".lower() and stOrDy == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
                tpc71val = TPC_VEC_KU_DYNAMIC[tpc_indx][0]
                tpcPIC4val = TPC_VEC_KU_DYNAMIC[tpc_indx][1]
            elif productType == "Ku".lower() and stOrDy == 'static' and get_is_sau() == False and get_is_16x16() == False:
                tpc71val = TPC_VEC_KU_STATIC[tpc_indx][0]
                tpcPIC4val = TPC_VEC_KU_STATIC[tpc_indx][1]
            elif productType == "Ka".lower() and stOrDy == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
                tpc71val = TPC_VEC_KA_DYNAMIC[tpc_indx][0]
                tpcPIC4val = TPC_VEC_KA_DYNAMIC[tpc_indx][1]
            elif productType == "Ka".lower() and stOrDy == 'static' and get_is_sau() == False and get_is_16x16() == False:
                tpc71val = TPC_VEC_KA_STATIC[tpc_indx][0]
                tpcPIC4val = TPC_VEC_KA_STATIC[tpc_indx][1]
            elif productType == "Ka".lower() and stOrDy == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
                tpc71val = TPC_VEC_SAU_KA_DYNAMIC[tpc_indx][0]
                tpcPIC4val = TPC_VEC_SAU_KA_DYNAMIC[tpc_indx][1]
            elif productType == "Ku".lower() and stOrDy == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
                tpc71val = TPC_VEC_SAU_KU_DYNAMIC[tpc_indx][0]
                tpcPIC4val = TPC_VEC_SAU_KU_DYNAMIC[tpc_indx][1]
            elif productType == "Ku".lower() and stOrDy == 'dynamic' and get_is_sau() == False and get_is_16x16() == True:
                tpc71val = TPC_VEC_16x16_KU_DYNAMIC[tpc_indx][0]
                tpcPIC4val = TPC_VEC_16x16_KU_DYNAMIC[tpc_indx][1]
        from Tests.commFunctions import get_file_debugger
        print(f"tpc71val is {tpc71val} tpcPIC4val is {tpcPIC4val}")
        # get_file_debugger().debug(f"tpc71val is {tpc71val} tpcPIC4val is {tpcPIC4val} ")
        # pdb.set_trace()
        self.all_strcks.PICReadWriteMsg["cmd"] = self.all_strcks.iCD.TX_SPI_WRITE
        self.all_strcks.PICReadWriteMsg["addr"] = 4
        self.all_strcks.PICReadWriteMsg["data"] = tpcPIC4val
        message = (self.all_strcks.PICReadWriteMsg["cmd"], self.all_strcks.PICReadWriteMsg["addr"],
                   self.all_strcks.PICReadWriteMsg["data"])
        message_format = struct.Struct(self.all_strcks.strFormats['PICReadWriteMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.PICReadWriteMsg["opcode"]).replace('0x', '').zfill(8))
        time.sleep(0.2)
        self.all_strcks.MxFEAxiRegMsg["cmd"] = self.all_strcks.iCD.TX_SPI_WRITE
        self.all_strcks.MxFEAxiRegMsg["addr"] = 0x71
        self.all_strcks.MxFEAxiRegMsg["data"] = tpc71val
        message = (self.all_strcks.MxFEAxiRegMsg["cmd"], self.all_strcks.MxFEAxiRegMsg["addr"],
                   self.all_strcks.MxFEAxiRegMsg["data"])
        message_format = struct.Struct(self.all_strcks.strFormats['MxFEAxiRegMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.MxFEAxiRegMsg["opcode"]).replace('0x', '').zfill(8))
        time.sleep(0.2)

    def dynamic_antenna(self, rxtx=4, leftright=1, freq=29000, verShift=0, horShift=0):
        import pdb
        # get_file_debugger().debug(f"dynamic_antenna")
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
#         # get_file_debugger().debug(
        #     f"self.all_strcks.phaseSetDynamicMsg['rtx']:{self.all_strcks.phaseSetDynamicMsg['rtx']},"
        #     f"self.all_strcks.phaseSetDynamicMsg['freqRf']:{self.all_strcks.phaseSetDynamicMsg['freqRf']},"
        #     f"self.all_strcks.phaseSetDynamicMsg['verShift']:{self.all_strcks.phaseSetDynamicMsg['verShift']},"
        #     f"self.all_strcks.phaseSetDynamicMsg['horShift']:{self.all_strcks.phaseSetDynamicMsg['horShift']},"
        #     f"self.all_strcks.phaseSetDynamicMsg['leftRight']:{self.all_strcks.phaseSetDynamicMsg['leftRight']},")
        message = (self.all_strcks.phaseSetDynamicMsg["rtx"], self.all_strcks.phaseSetDynamicMsg["freqRf"],
                   self.all_strcks.phaseSetDynamicMsg["verShift"], self.all_strcks.phaseSetDynamicMsg["horShift"],
                   self.all_strcks.phaseSetDynamicMsg["leftRight"])
        message_format = struct.Struct(self.all_strcks.strFormats['phaseSetDynamicMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.phaseSetDynamicMsg["opcode"]).replace('0x', '').zfill(8))
        time.sleep(0.5)

    def send_lmx2592(self):
        message = (self.all_strcks.Lmx2592FreqMsg["cmnd"], self.all_strcks.Lmx2592FreqMsg["val"])
        message_format = struct.Struct(self.all_strcks.strFormats['Lmx2592FreqMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.Lmx2592FreqMsg["opcode"]).replace('0x', '').zfill(8))

    def send_Admv4420FreqMsg(self):
        message = (self.all_strcks.Admv4420FreqMsg["cmnd"], self.all_strcks.Admv4420FreqMsg["rfFreq"],
                   self.all_strcks.Admv4420FreqMsg["ifFreq"])
        message_format = struct.Struct(self.all_strcks.strFormats['Admv4420FreqMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.Admv4420FreqMsg["opcode"]).replace('0x', '').zfill(8))

    def send_MxFEAxiRegMsg(self):
        message = (self.all_strcks.MxFEAxiRegMsg["cmd"], self.all_strcks.MxFEAxiRegMsg["addr"],
                   self.all_strcks.MxFEAxiRegMsg["data"])
        message_format = struct.Struct(self.all_strcks.strFormats['MxFEAxiRegMsg'])
        self.SendCommand2(message, message_format,
                          hex(self.all_strcks.MxFEAxiRegMsg["opcode"]).replace('0x', '').zfill(8))

    def turn_fn_calib(self):
        opcode = 'b6'
        message = f'0000000{self.all_strcks.setFnPllCalib["data"]}'
        self.SendCommand(message, opcode)

    def poly_searchmode_calib(self):
        try:
            print(f'poly_searchmode_calib')
            self.poly_and_enable_status()
            self.turn_search_mode()
            self.disable_tpc()
        except:
            return -1
        return 1

    def check_tx_state(self):
        tx = True
        counter_bool = True
        data_packets_status = 0
        counter = 0
        while tx and counter_bool:
            self.disconnect()
            self.connect2device()
            self.send_receive_order()
            self.poly_searchmode_calib()
            data_packets_status = self.get_data_packets_status()
            from Tests.commFunctions import get_file_debugger
            if data_packets_status != -1:
                # get_file_debugger().debug(f"data_packets_status:{data_packets_status[1]}")
                print(f'data_packets_status:{data_packets_status[1]}')
                if data_packets_status[1] != 0:
                    # get_file_debugger().debug(f"data_packets_status2:{data_packets_status[1]}")
                    print(f'data_packets_status2:{data_packets_status[1]}')
                    tx = False
            else:
                self.disconnect()
                self.connect2device()
                self.send_receive_order()
                self.poly_searchmode_calib()
                print(f'data_packets_status3:{data_packets_status}')
                # get_file_debugger().debug(f"data_packets_status3:{data_packets_status}")
            counter = counter + 1
            print(f'counter:{counter}')
            # get_file_debugger().debug(f"counter:{counter}")
            if counter > 20:
                counter_bool = False
        return [tx,data_packets_status]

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
        print(f"self.totPacksT1, self.crcT1, self.dropedT1 : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")

    def signal_select(self,
                      cmd='005000000000af'):  # cw freq 005000000000af = 0 ,00508026c2061d, 3 = 0050333333135b,6 = 00506666662607
        # cmd = '00508026c2061d' # '00500000000af'
        try:
            self.SendCommand(cmd, '27')
        except:
            print("signal_select fail")
            return -1
        return 1


if __name__ == '__main__':
    import pdb
    from Drivers.Terminal.terminalStrucks import icd_strucks
    from Tests.commFunctions import ConfigHubTxAtt, check_ping_exist

    # check_ping_exist('192.168.1.35')
    all_strck = icd_strucks()
    ter = TerminalDevice(all_strck, '192.168.1.5', 8889)
    ter.connect2device()
    ter.send_receive_order()
    ter.poly_searchmode_calib()
    ver = ter.get_ver("0")
    print(ver)
    # all_strck.PICReadWriteMsg["cmd"] = all_strck.iCD.TX_SPI_WRITE
    # all_strck.PICReadWriteMsg["addr"] = 4
    # all_strck.PICReadWriteMsg["data"] = 0x300
    # message = (all_strck.PICReadWriteMsg["cmd"], all_strck.PICReadWriteMsg["addr"],
    #            all_strck.PICReadWriteMsg["data"])
    # message_format = struct.Struct(all_strck.strFormats['PICReadWriteMsg'])
    # ter.SendCommand2(message, message_format,
    #                   hex(all_strck.PICReadWriteMsg["opcode"]).replace('0x', '').zfill(8))
    # time.sleep(0.2)
    # all_strck.MxFEAxiRegMsg["cmd"] = all_strck.iCD.TX_SPI_WRITE
    # all_strck.MxFEAxiRegMsg["addr"] = 0x71
    # all_strck.MxFEAxiRegMsg["data"] = 0x10
    # message = (all_strck.MxFEAxiRegMsg["cmd"], all_strck.MxFEAxiRegMsg["addr"],
    #            all_strck.MxFEAxiRegMsg["data"])
    # message_format = struct.Struct(all_strck.strFormats['MxFEAxiRegMsg'])
    # ter.SendCommand2(message, message_format,
    #                   hex(all_strck.MxFEAxiRegMsg["opcode"]).replace('0x', '').zfill(8))
    # all_strck.modemConfigMsg_v2["modType"] = all_strck.iCD.MOD_BPSK
    # all_strck.modemConfigMsg_v2["symRate"] = 22
    # all_strck.modemConfigMsg_v2["spreadFact"] = 32
    # all_strck.modemConfigMsg_v2["preIntrvl"] = 50
    # ter.config_modem_rx()
    # ter.signal_select('00508026c2061d')
    # pdb.set_trace()
    # ter.signal_select()
    # pdb.set_trace()
    # ter.update_link_params_T()
    # all_strck.modemConfigMsg_v2["modType"] = all_strck.iCD.MOD_BPSK
    # all_strck.modemConfigMsg_v2["symRate"] = 40
    # all_strck.modemConfigMsg_v2["spreadFact"] = 16
    # all_strck.modemConfigMsg_v2["preIntrvl"] = 50
    # ter.config_modem_tx()
    # all_strck.modemConfigMsg_v2["modType"] = all_strck.iCD.MOD_BPSK
    # all_strck.modemConfigMsg_v2["symRate"] = 40
    # all_strck.modemConfigMsg_v2["spreadFact"] = 16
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
    # ter.get_ver("0")  # sw
    # ter.get_ver("1")  # fpga
    # ter.get_IQ()
    # ter.get_terminal_ebno()
    # while True:
    #     ter.get_imu()
    #     ter.get_ver("0")  # sw
    #     ter.get_data_packets_status()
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
    # ter.sauSelectRadioDeviceMsg(0,1)
    # ter.dynamic_antenna(rxtx=4, leftright=0, freq=29000)
    # all_strck.Lmx2592FreqMsg["val"] = 29000
    # ter.send_lmx2592()
    # ter.sau_change_tx_state(0)
    # ter.sau_change_tx_state(2)

    # set_is_sau(1)
    # ter.change_tx_state(1)
    # from Drivers.testerCardDriver import TestCard
    # testCard = TestCard()
    # testCard.config_ka_downconverter(rfFreq=29000 * 1e6, ifFreq=3100 * 1e6)

