import logging
import struct
import numpy as np
from enum import Enum, IntEnum


#################################### REQUESTS##################################
class IcdGui_Req_opcode(Enum):
    """ This application -> target commands opcodes """
    CONNECT_MSG = 99  # DEBUG_CONNECT_MSG
    FILE_STREAMING_REQ = 58  # 0X3A
    FILE_PACKET_TRANSFER = 59  # 0X3B
    END_OF_FILE_STREAMING = 60  # 0X3C


class IcdGui_Req_filetype(IntEnum):
    """ File types """
    TPC = 0  # Same as FILE_TRANSFER_FILETYPE_MTD2
    MTD0 = 1
    MTD1 = 2
    MTD2 = 3
    MAX = 4


class IcdGui_Req:
    """ Produce the Request messages (This application -> target) """

    #    preamble:bytes = (0xde, 0xad, 0xbe, 0xef)

    def __init__(self, op_code: IcdGui_Req_opcode):
        """ Generate the basic Gui_Req object. Includes the preamble and opcode only."""
        # uint8_t [4] preamble = '\xde\xad\xbe\xef';
        # uint8_t op_code;
        values = (np.uint8(0xde), np.uint8(0xad), np.uint8(0xbe), np.uint8(0xef), np.uint8(op_code.value))
        self.packet_data: bytearray = struct.pack('<' + f'5B', *values)

    #        self.packet_data = values

    """ Finalize the Gui_Req object by appending the 8-bit checksum to the end """

    def calculate_checksum(self):
        checksum: int = 0
        for c in self.packet_data:
            checksum += c

        # append the checksum
        temp_packet: bytearray = bytearray(self.packet_data)
        temp_packet.append(checksum % 256)
        self.packet_data = temp_packet

    """ Return the packet as a bytes vector"""

    def get_bytes(self):
        return (self.packet_data)

    #
    #  Requests generators
    #
    def encode_file_streaming_request_message(self, file_type: int, file_size: int, max_segment_size: int):
        """ Generate the File Streaming Request message

            This message serves as
            the file transfer initiation command
        """

        # uint16_t    file_type; - as IcdGui_Req_filetype
        # uint64_t    file_size;
        # uint16_t    max_segment_size;
        try:
            #            type = IcdGui_Req_filetype(file_type)
            payload: bytes = struct.pack('<' + 'HQH', np.uint16(file_type), file_size, max_segment_size)
            # append the payload
            temp_packet: bytes = self.packet_data + payload
            self.packet_data = temp_packet
        except Exception as e:
            logging.error(f"error Invalid File type:{file_type}!! status {e}")
            exit(-1)

    def encode_file_stream_message(self, seg_number: int, seg_size: int, payload: bytes):
        """ Generate the File Packet Transfer message

            This message transfers one file' chunk
        """

        # uint64_t    segment_num;
        # uint16_t    segment_size;
        # uint8_t     payload[0];     //Variable-length: [segment_size]
        header: bytes = struct.pack('<' + 'QH', seg_number, seg_size)
        # append the payload
        temp_packet: bytes = self.packet_data + header + payload
        self.packet_data = temp_packet


#################################### RESPONSES ##################################
class IcdGui_Resp_opcode(IntEnum):
    """ Target -> this application messages' opcodes """
    PACKET_INVALID = 0
    # unsolicited periodic messages from Target. Used as the Connect success indication
    MODEM_PARAM = 38  # 0x26
    GPS_MSG_TO_ARM = 173
    MEMS_REP = 201
    POINT_PARAM_REP = 206

    FILE_STREAMING_REQ_ACK = 58  # 0X3A
    FILE_PACKET_TRANSFER_ACK = 59  # 0X3B
    END_OF_FILE_STREAMING_ACK = 60  # 0X3C


class IcdGui_Resp_status(IntEnum):
    """ Statuses codes, returned by the Target replies """
    OK = 0
    INVALID_PARAM = 1
    NO_MEM = 2  # Can' allocate buffer
    IN_PROGRESS = 3
    IO_ERROR = 4  # Write error
    INVALID_STATUS = 5


class IcdGui_Resp:
    """ Parse the Reply messages (Target -> this application) """

    def __init__(self, packet: bytes):
        """ Verify the packet correctness.
            If OK, import the packet into the object.
            Return: 0       - invalid packet;
                    1...255 - the packet' opcode
        """

        self.packet_data: bytes = packet
        self.opcode: int = (self.packet_data[0])

    def get_opcode(self):
        return self.opcode

    def get_status(self):
        if (self.opcode == IcdGui_Resp_opcode.FILE_STREAMING_REQ_ACK.value or \
                self.opcode == IcdGui_Resp_opcode.FILE_PACKET_TRANSFER_ACK.value or \
                self.opcode == IcdGui_Resp_opcode.END_OF_FILE_STREAMING_ACK.value):
            status = struct.unpack('<H', self.packet_data[1:3])
            return IcdGui_Resp_status(status[0])
        else:
            return IcdGui_Resp_status.INVALID_STATUS

    def get_segment(self):
        if (self.opcode == IcdGui_Resp_opcode.FILE_PACKET_TRANSFER_ACK.value):
            status = struct.unpack('<Q', self.packet_data[3:11])
            return status[0]
        else:
            return -1