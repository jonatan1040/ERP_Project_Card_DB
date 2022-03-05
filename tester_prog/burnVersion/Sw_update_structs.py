import Sw_update_iCD as sw_iCD
from struct import *


class SwUpdateStructs:
    def __init__(self):
        # little endian   <
        self.strFormats = {
            # incoming
            "gotoSwUpdate": '<HBB',
            "status_request": '<HBB',
            "connectionRequst": '<HBBBHHBBBBBBBBHs',
            "fileStreamingRequest": '<HBBQH12s',
            "filePacketTransfer": '<HBBQQs',
            "fileStreamingEnd": '<HBB',
            "unitConnect": '<HBB',
            "unitReboot": '<HB',
            "unitRebootSWupdate": '<HBB',

            # outgoing
            "connectionResponse": '<HBBBBBB',
            "fileTransferResponse": '<HBBHB'
        }

        # ======================== incoming ==================================
        self.gotoSwUpdate = {
            "seq_number": 22,
            "opcode": sw_iCD.GOTO_SW_UPDATE,
            "reserved": 0,
        }

        self.connectionRequst = {
            "seq_number": 22,
            "opcode": sw_iCD.CONNECTION_REQUEST,
            "reserved": 0,
            "app_id": 51,  # 0 - disconnect, 1 - 255 app id
            "uma_rx_port": 10101,
            "uma_stream_port": 11101,
            "session_id_1": 123,
            "session_id_2": 0,
            "session_id_3": 0,
            "session_id_4": 0,
            "session_id_5": 0,
            "session_id_6": 0,
            "session_id_7": 0,
            "session_id_8": 0,
            "umd_id_length": 0,  # user's mobile device unique identifier length
            "umd_id": b''  # unique identifier
        }

        self.status_request = {
            "seq_number": 0,
            "opcode": sw_iCD.STATUS_REQUEST,
            "reserved": 0,
        }

        self.fileStreamingRequest = {
            "seq_number": 22,
            "opcode": sw_iCD.FILE_STREAMING_REQUEST,
            "reserved": 0,
            "file_size": 10245864,
            "file_name_length": 12,
            "file_name": b'KU0.8.zip'
        }

        self.filePacketTransfer = {
            "seq_number": 22,
            "opcode": sw_iCD.FILE_PACKET_TRANSFER,
            "reserved": 0,
            "segment_number": 0,
            "segment_count_total": 0,
            "payload": b''
        }

        self.fileStreamingEnd = {
            "seq_number": 22,
            "opcode": sw_iCD.FILE_STREAMING_END,
            "reserved": 0,
        }

        self.unitConnect = {
            "seq_number": 1,
            "opcode": 1,  # sw_iCD.TERMINAL_REBOOT_REQUEST,
            "reserved": 1,
        }

        self.unitReboot = {
            "seq_number": 1,
            "opcode": 5,  # sw_iCD.TERMINAL_REBOOT_REQUEST,
        }

        self.unitRebootSWupdate = {
            "seq_number": 1,
            "opcode": sw_iCD.TERMINAL_REBOOT_REQUEST,
            "reserved": 0
        }

        # ======================== outgoing ==================================
        self.connectionResponse = {
            "seq_number": 0,
            "opcode": sw_iCD.CONNECTION_RESPONSE,
            "reserved": 0,
            "connection_status": 0,  # 0 - Already Connected, 1 - Confirming the connection, 2 - Battery too low,
                                     # 3 - Upgrading
            "power_source": 0,
            "battery_status": 0,
            "swu_mode": 0
        }

        self.fileTransferResponse = {
            "seq_number": 0,
            "opcode": sw_iCD.FILE_STREAMING_RESPONSE,
            "reserved": 0,
            "payload_max_size": 0,
            "file_transfer_status": 0
        }


if __name__ == "__main__":
    swus = SwUpdateStructs()
    packed = pack(swus.strFormats["connectionRequst"], *swus.connectionRequst.values())
    current_buf = [int(element) for element in packed]
    print(current_buf)