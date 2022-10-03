import logging
import struct
import binascii
import numpy as np


class IcdMtUda:
    RX_MSG_LOGIN = 0xF
    RX_MSG_CONNECT = 0x1
    RX_MSG_TERM_CONF_SET = 0x2
    RX_MSG_GPS_CONF_REQ = 0x3
    RX_MSG_TERMINAL_LOG_REQ = 0x4
    RX_MSG_GET_TERM_STT = 0x5
    RX_MSG_REBOOT = 0x6
    RX_MSG_FILE_STREAM_REQ = 0x7
    RX_MSG_ACTIVATE_PLAN = 0x8
    RX_MSG_PLAN_STATUS_GET = 0x9
    RX_MSG_ENTER_SWU_MODE = 0xA
    RX_MSG_SERVICE_ACTIVITY_REQ = 0xB
    RX_MSG_FILE_PKT_ACK = 0xC
    RX_MSG_MANUAL_BEAM_CONFG = 0xD
    RX_MSG_TERM_STAT_REQ = 0x0E
    RX_MSG_UDP_SERVICE_STAT_REQ = 0x11
    RX_MSG_TRUST_GPS_SPEED_CONFG = 0x12

    TX_MSG_LOGIN_STATUS = 0x8F
    TX_MSG_SELF_ADVERTISE = 0x80
    TX_MSG_CONNECTION_STT = 0x81
    TX_MSG_TERM_CONF_REPORT = 0x82
    TX_MSG_GPS_CONF_RESP = 0x83
    TX_MSG_TERMINAL_LOG_RESP = 0x84
    TX_MSG_TERM_STT_REPORT = 0x85
    TX_MSG_UNUSED = 0x86
    TX_MSG_LOG_FILE_STREAM_RESP = 0x87
    TX_MSG_ACTIVATE_PLAN_ACK = 0x88
    TX_MSG_PLAN_STATUS_REPORT = 0x89
    TX_MSG_SWU_MODE_ACK = 0x8A
    TX_MSG_SERVICE_ACTIVITY_REPORT = 0x8B
    TX_MSG_FILE_PKT = 0x8C
    TX_MSG_MANUAL_BEAM_CONFG_RESP = 0x8D
    TX_MSG_TERM_STAT_RES = 0x8E
    TX_MSG_UDP_SERVICE_STAT_RESP = 0x91
    TX_MSG_TRUST_GPS_SPEED_RESP = 0x92

    TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9" \
            ".eyJsb2dpbl91c2VybmFtZSI6ImVlZTI2ZTc0LTNkMTctNGIzMS04ZDhlLTNiNzAwOWFiYTRhNCIsImV4cCI6MTU5NDI5MDI5N30" \
            ".qmUcEis7wb1rNvqpjTKUK0hY4iczhOfczAQQetd0w98"

    @staticmethod
    def basic_header_struct():
        # uint16_t seq_num;
        # uint8_t op_code;
        return struct.Struct('<' + 'HB')

    @staticmethod
    def encode_basic_header(seq_num: int, op_code: int):
        # uint16_t seq_num;
        # uint8_t op_code;
        values = (np.uint16(seq_num), np.uint8(op_code))
        # return struct.pack('<' + 'HB', *values)
        return IcdMtUda.basic_header_struct().pack(*values)

    #
    #  Requests
    #

    @staticmethod
    def encode_login_message(seq_num: int, username: str, password: str):
        # basic_header_t        hdr;
        # uint8_t        uname_len;
        # uint8_t        pswd_len;
        # char        uname_pswd[];

        header = IcdMtUda.encode_basic_header(seq_num, IcdMtUda.RX_MSG_LOGIN)
        user_password = username + password
        username_len = username.__len__()
        password_len = password.__len__()
        values = (header, np.uint8(username_len), np.uint8(password_len), bytearray(user_password, "ascii"))
        return struct.pack('<' + f'3sBB{username_len + password_len}s', *values)

    @staticmethod
    def encode_connect_message(seq_num: int, app_id: int, token: str = TOKEN):
        # basic_header_t        hdr;
        # uint8_t        app_id;
        # uint16_t        token_len;
        # char        token[];
        header = IcdMtUda.encode_basic_header(seq_num, IcdMtUda.RX_MSG_CONNECT)
        token_len = token.__len__()
        values = (header, np.uint8(app_id), np.uint8(token_len), bytearray(token, "ascii"))
        return struct.pack('<' + f'3sBB{token_len}s', *values)

    @staticmethod
    def encode_terminal_status_message(seq_num: int):
        # basic_header_t        hdr;
        header = IcdMtUda.encode_basic_header(seq_num, IcdMtUda.RX_MSG_GET_TERM_STT)
        return struct.pack('<' + '3s', header)

    @staticmethod
    def encode_swu_mode_message(seq_num: int, is_battery_override: bool = False):
        # basic_header_t    hdr;
        # uint8_t    battery_override;
        header = IcdMtUda.encode_basic_header(seq_num, IcdMtUda.RX_MSG_ENTER_SWU_MODE)
        battery_override = 0
        if is_battery_override:
            battery_override = 1
        return struct.pack('<' + '3sB', header, np.uint8(battery_override))
    #
    #  Reply
    #
    @staticmethod
    def decode_header(data : bytes):
        if len(data) < 3:
            logging.error(f"data len too short {data.__len__}")
            raise Exception('Data too short')
        header = IcdMtUda.basic_header_struct()
        return header.unpack(data)

    @staticmethod
    def decode_con_status_message(data : bytes):
        # basic_header_t    hdr;
        # uint8_t        wifi_conn_status;
        # uint8_t        user_recognized;
        # uint8_t        nbn0ValLen;
        # char           nbn0Val[32];
        # header = IcdMtUda.basic_header_struct()
        # s = struct.Struct('<' + '{}BBB32s'.format(header.size))
        s = struct.Struct('<' + 'HB' + 'BBB32s')
        return s.unpack(data)

    @staticmethod
    def decode_swu_mode_ack_message(data: bytes):
        # basic_header_t    hdr;
        # uint8_t    status;
        s = struct.Struct('<' + 'HB' + 'B')
        return s.unpack(data)

    @staticmethod
    def decode_target_date(data: bytes):
        header = IcdMtUda.decode_header(data[:3])
        logging.info(f"Received Header {header}")
        if header[1] == IcdMtUda.TX_MSG_CONNECTION_STT:
            logging.info("Received CONNECTION_STT")
            return IcdMtUda.decode_con_status_message(data)
        elif header[1] == IcdMtUda.TX_MSG_LOGIN_STATUS:
            return None
        elif header[1] == IcdMtUda.TX_MSG_SELF_ADVERTISE:
            return None
        elif header[1] == IcdMtUda.TX_MSG_CONNECTION_STT:
            return None
        elif header[1] == IcdMtUda.TX_MSG_TERM_CONF_REPORT:
            return None
        elif header[1] == IcdMtUda.TX_MSG_GPS_CONF_RESP:
            return None
        elif header[1] == IcdMtUda.TX_MSG_TERMINAL_LOG_RESP:
            return None
        elif header[1] == IcdMtUda.TX_MSG_TERM_STT_REPORT:
            return None
        elif header[1] == IcdMtUda.TX_MSG_UNUSED:
            return None
        elif header[1] == IcdMtUda.TX_MSG_LOG_FILE_STREAM_RESP:
            return None
        elif header[1] == IcdMtUda.TX_MSG_ACTIVATE_PLAN_ACK:
            return None
        elif header[1] == IcdMtUda.TX_MSG_PLAN_STATUS_REPORT:
            return None
        elif header[1] == IcdMtUda.TX_MSG_SWU_MODE_ACK:
            return IcdMtUda.decode_swu_mode_ack_message(data)
        elif header[1] == IcdMtUda.TX_MSG_SERVICE_ACTIVITY_REPORT:
            return None
        elif header[1] == IcdMtUda.TX_MSG_FILE_PKT:
            return None
        elif header[1] == IcdMtUda.TX_MSG_MANUAL_BEAM_CONFG_RESP:
            return None
        elif header[1] == IcdMtUda.TX_MSG_TERM_STAT_RES:
            return None
        elif header[1] == IcdMtUda.TX_MSG_UDP_SERVICE_STAT_RESP:
            return None
        elif header[1] == IcdMtUda.TX_MSG_TRUST_GPS_SPEED_RESP:
            return None
        raise Exception('Unsupported opcode')






if __name__ == '__main__':
    packed_data = IcdMtUda.encode_basic_header(1, IcdMtUda.RX_MSG_LOGIN)
    print('Uses           :', packed_data.__len__(), 'bytes')
    print('Packed Value   :', binascii.hexlify(packed_data))
    print('Unpacked header:', IcdMtUda.decode_header(packed_data))

    packed_data = IcdMtUda.encode_login_message(1, 'zvi', 'zvsa1966')
    print('Uses           :', packed_data.__len__(), 'bytes')
    print('Packed Value   :', binascii.hexlify(packed_data))

    packed_data = IcdMtUda.encode_connect_message(1, 2, 'AAA')
    print('Uses           :', packed_data.__len__(), 'bytes')
    print('Packed Value   :', binascii.hexlify(packed_data))

    packed_data = IcdMtUda.encode_connect_message(1, 2)
    print('Uses           :', packed_data.__len__(), 'bytes')
    print('Packed Value   :', binascii.hexlify(packed_data))

    packed_data = IcdMtUda.encode_terminal_status_message(1)
    print('Uses           :', packed_data.__len__(), 'bytes')
    print('Packed Value   :', binascii.hexlify(packed_data))

    packed_data = IcdMtUda.encode_swu_mode_message(1)
    print('Uses           :', packed_data.__len__(), 'bytes')
    print('Packed Value   :', binascii.hexlify(packed_data))
