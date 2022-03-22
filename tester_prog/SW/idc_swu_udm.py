import logging
import struct
import binascii
import numpy as np
import json

class SwuUdmProto:
    UNUSED = 0x20
    CONNECTION_REQST = 0x21
    STATUS_REQST = 0x22
    STREAM_REQST = 0x23
    PCKT_TRNSFR = 0x24
    FILE_STREAM_END = 0x25
    ERROR_RECEIVED = 0x26
    TERMINAL_REBOOT_REQ = 0x27
    LOG_STREAM_REQUEST = 0x28

    SWU_SELF_ADVERTISE_OPCD = 0x70
    CONNECTION_RSPNS = 0x71
    STATUS_RSPNS = 0x72
    FILE_STREAM_RSPNS = 0x73
    PCKT_TRNSFR_ACK = 0x74
    FILE_STREAM_END_RSPNS = 0x75
    RESTARTING_UPDATE_PROC = 0x76
    TERMINAL_REBOOT_RSPNS = 0x77
    LOG_STREAM_RESPONSE = 0x78

    @staticmethod
    def basic_header_struct():
        # uint16_t seq_num;
        # uint8_t  opcode;
        # uint8_t  reserved;
        return struct.Struct('<' + 'HBB')

    @staticmethod
    def encode_basic_header(seq_num: int, op_code: int):
        # uint16_t seq_num;
        # uint8_t op_code;
        values = (np.uint16(seq_num), np.uint8(op_code), np.uint8(0))
        # return struct.pack('<' + 'HB', *values)
        return SwuUdmProto.basic_header_struct().pack(*values)

    # Requests
    @staticmethod
    def encode_connect_message(seq_num: int, app_id: int, uma_rx_port: int, uma_stream_port: int, session_id: bytes, umd_id: str):
        # struct message_header hdr;
        # uint8_t               app_id;
        # uint16_t              uma_rx_port;
        # uint16_t              uma_stream_port;
        # uint8_t               session_id[8];
        # uint16_t              umd_id_len;
        # char*                 umd_id;
        header = SwuUdmProto.encode_basic_header(seq_num, SwuUdmProto.CONNECTION_REQST)
        umd_id_len = umd_id.__len__()
        session_id_len = session_id.__len__()
        if 8 != session_id_len:
            raise Exception(f'Session id len {session_id_len} != 8')

        values = (header, np.uint8(app_id), np.uint16(uma_rx_port), np.uint16(uma_stream_port), session_id,bytearray(umd_id, "ascii"))
        return struct.pack('<' + f'4sBHH8s{umd_id_len}s', *values)

    @staticmethod
    def encode_status_request_message(seq_num: int):
        # struct message_header hdr;
        return SwuUdmProto.encode_basic_header(seq_num, SwuUdmProto.STATUS_REQST)

    @staticmethod
    def encode_file_streaming_request_message(seq_num: int, file_size: int, filename: str):
        # msg_hdr_t hdr;
        # uint64_t  fsize;
        # uint16_t  fname_len;
        # char      fname[];
        header = SwuUdmProto.encode_basic_header(seq_num, SwuUdmProto.STREAM_REQST)
        filename_len = filename.__len__()

        values = (header, np.uint64(file_size), np.uint16(filename_len), bytearray(filename, "ascii"))
        return struct.pack('<' + f'4sqH{filename_len}s', *values)

    def encode_terminal_reboot_request_message(seq_num: int):
        # struct message_header hdr;
        return SwuUdmProto.encode_basic_header(seq_num, SwuUdmProto.TERMINAL_REBOOT_REQ)

    @staticmethod
    def encode_file_stream_message(seq_num: int, seg_number: int, seg_count: int, payload: bytes):
        # msg_hdr_t hdr;
        # uint64_t  seg_number;
        # uint64_t  seg_count;
        # char      payload[];
        header = SwuUdmProto.encode_basic_header(seq_num, SwuUdmProto.PCKT_TRNSFR)
        payload_len = payload.__len__()

        values = (header, np.uint64(seg_number),np.uint64(seg_count),payload)
        return struct.pack('<' + f'4sqq{payload_len}s', *values)

    @staticmethod
    def encode_file_streaming_end_message(seq_num: int):
        # msg_hdr_t hdr;
        return SwuUdmProto.encode_basic_header(seq_num, SwuUdmProto.FILE_STREAM_END)

    #
    #  Reply
    #
    @staticmethod
    def decode_header(data : bytes):
        if len(data) < 4:
            logging.error(f"data len too short {data.__len__}")
            raise Exception('Data too short')
        header = SwuUdmProto.basic_header_struct()
        return header.unpack(data)

    @staticmethod
    def decode_con_response_message(data : bytes):
        # struct message_header hdr;
        # uint8_t               connection_status;
        # uint8_t               power_source;
        # uint8_t               bettery_status;
        # uint8_t               swu_mode_reason_bitfield;

        s = struct.Struct('<' + 'HBB' + 'BBBB')
        return s.unpack(data)

    @staticmethod
    def decode_status_response_message(data : bytes):
        # struct message_header hdr;
        # uint16_t              data_length;
        # char                  buffer[];

        s = struct.Struct('<' + 'HBB' + 'H')
        values = s.unpack(data[:6])
        # data_len = values[3]
        data_len = data.__len__() - 6
        s = struct.Struct('<' + 'HBB' + f'H{data_len}s')
        return s.unpack(data)

    @staticmethod
    def decode_file_transfer_response_message(data : bytes):
        # struct message_header hdr;
        # uint16_t              payload_max;
        # uint8_t               file_transfer_status;

        s = struct.Struct('<' + 'HBB' + 'HB')
        return s.unpack(data)

    @staticmethod
    def decode_file_transfer_ack_message(data : bytes):
        # msg_hdr_t hdr;
        # uint64_t  seg_number;

        s = struct.Struct('<' + 'HBB' + 'q')
        return s.unpack(data)

    @staticmethod
    def decode_target_date(data: bytes):
        header = SwuUdmProto.decode_header(data[:4])
        logging.info(f"Received Header {header}")
        match header[1]:
            case SwuUdmProto.SWU_SELF_ADVERTISE_OPCD:
                logging.info("Received SWU_SELF_ADVERTISE_OPCD")
                return None
            case SwuUdmProto.CONNECTION_RSPNS:
                logging.info("Received CONNECTION_RSPNS")
                return SwuUdmProto.decode_con_response_message(data)
            case SwuUdmProto.STATUS_RSPNS:
                logging.info("Received STATUS_RSPNS")
                return SwuUdmProto.decode_status_response_message(data)
            case SwuUdmProto.FILE_STREAM_RSPNS:
                logging.info("Received FILE_STREAM_RSPNS")
                return SwuUdmProto.decode_file_transfer_response_message(data)
            case SwuUdmProto.PCKT_TRNSFR_ACK:
                logging.info("Received PCKT_TRNSFR_ACK")
                return SwuUdmProto.decode_file_transfer_ack_message(data)
            case SwuUdmProto.FILE_STREAM_END_RSPNS:
                logging.info("Received FILE_STREAM_END_RSPNS")
                return header
            case SwuUdmProto.RESTARTING_UPDATE_PROC:
                return None
            case SwuUdmProto.TERMINAL_REBOOT_RSPNS:
                logging.info("Received TERMINAL_REBOOT_RSPNS")
                return header
            case SwuUdmProto.LOG_STREAM_RESPONSE:
                return None
        raise Exception('Unsupported opcode')
