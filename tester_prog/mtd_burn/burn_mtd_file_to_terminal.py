import logging
import binascii
import time
import math
from mtd_burn.configuration import Configuration
from mtd_burn.fileop import DownloadFileOp
from mtd_burn.icd_gui import IcdGui_Req, IcdGui_Req_opcode, IcdGui_Resp, IcdGui_Resp_opcode, IcdGui_Resp_status
from mtd_burn.tpc_target_state import Target_state, Target
from Tests.commFunctions import get_file_debugger


def burn_mtd_file(download_file_type, download_sw_file,rcvD):
    # ToDo Add to configuration!!
    segment_size: int = 1000
    conf = ''
    ### Obtain the configuration and init ###
    try:
        conf = Configuration(download_file_type, download_sw_file)
    except Exception as e:
        print(f"Can't parse the config file:{e}!!")
        get_file_debugger().debug(f"Can't parse the config file:{e}!!")
        exit(-1)

    myformat = "%(asctime)s:%(filename)s:%(lineno)s:%(message)s"
    logging.basicConfig(format=myformat, level=logging.INFO,
                        datefmt="%H:%M:%S")
    print(f'rcvD:{rcvD}')
    get_file_debugger().debug(f'rcvD:{rcvD}')
    target = Target(ip_addr=conf.target_ip_addr, port=conf.target_ip_port, rcvD=rcvD)
    target.target_state = Target_state.OFF

    ### Test the target IP connectivity first ###
    while not target.response_to_ping:
        try:
            target.test_ip_connectivity()
            # logging.info(f"target {target.ip_addr}: status {target.get_conectivity_status()}")
            get_file_debugger().debug(f"target {target.ip_addr}: status {target}")
        except Exception as e:
            logging.error(f"error ping target {target.ip_addr}: status {e}")
            get_file_debugger().error(f"error ping target {target.ip_addr}: status {e}")
        time.sleep(3)

    logging.info(f"Ping to {target.ip_addr} OK")
    print(f"Ping to {target.ip_addr} OK")
    get_file_debugger().debug(f"Ping to {target.ip_addr} OK")

    ### Connect to the target ###
    while target.target_state != Target_state.CONNECT:
        print('mtd Connect to the target')
        get_file_debugger().debug('mtd Connect to the target')
        try:
            tx_packet = IcdGui_Req(IcdGui_Req_opcode.CONNECT_MSG)
            tx_packet.calculate_checksum()
            target.send_udp(tx_packet.get_bytes())
            recive_ok, recieved_data = target.recive_udp()
            if recive_ok:
                rx_packet = IcdGui_Resp(recieved_data)
                opcode = rx_packet.get_opcode()
                if (opcode == IcdGui_Resp_opcode.MODEM_PARAM.value or \
                        opcode == IcdGui_Resp_opcode.GPS_MSG_TO_ARM.value or \
                        opcode == IcdGui_Resp_opcode.MEMS_REP.value or \
                        opcode == IcdGui_Resp_opcode.POINT_PARAM_REP.value):
                    target.target_state = Target_state.CONNECT
                    logging.info(f'GUI MSG (opcode {opcode}) received from {target.ip_addr}')
                    print(f'GUI MSG (opcode {opcode}) received from {target.ip_addr}')
                    get_file_debugger().debug('mtd Connect to the target')
        except Exception as e:
            logging.error(f"Connect to {target.ip_addr}:{target.port} FAIL!! status {e}")
            get_file_debugger().error(f"Connect to {target.ip_addr}:{target.port} FAIL!! status {e}")
        finally:
            time.sleep(3)

    logging.info(f"GUI protocol Connection to {target.ip_addr} OK")
    print(f"GUI protocol Connection to {target.ip_addr} OK")
    get_file_debugger().debug(f"GUI protocol Connection to {target.ip_addr} OK")
    ### Send the File Streaming Request ###
    downloadFile = ''
    try:
        downloadFile = DownloadFileOp(conf.download_sw_file, segment_size)
    except OSError as e:
        # --- ToDo: Process FILE i/O errors!!---#
        logging.error(f"File {conf.download_sw_file} opening FAIL!! status {e}")
        exit(-1)
    last_segment_size: int = 0

    num_of_pkt = ''
    try:
        logging.info(f'File {downloadFile.get_filename()} size is {downloadFile.get_file_size()}')
        print(f'File {downloadFile.get_filename()} size is {downloadFile.get_file_size()}')
        get_file_debugger().debug(f'File {downloadFile.get_filename()} size is {downloadFile.get_file_size()}')
        num_of_pkt = downloadFile.get_file_size() / downloadFile.get_segment_size()
    except OSError as e:
        # --- ToDo: Process FILE i/O errors!!---#
        logging.error(f"File {downloadFile.get_filename()} get_file_size FAIL!! status {e}")
        get_file_debugger().error(f"File {downloadFile.get_filename()} get_file_size FAIL!! status {e}")
        exit(-1)

    frac, whole = math.modf(num_of_pkt)
    if frac > 0:
        total_num_of_pkt = int(whole + 1)
        last_segment_size = round(frac * downloadFile.get_segment_size())
    else:
        total_num_of_pkt = int(whole)

    last_segment_size: int = round(frac * downloadFile.get_segment_size())

    if total_num_of_pkt == 1:
        segment_size = last_segment_size
    else:
        segment_size = downloadFile.get_segment_size()

    logging.info(f'Total segments: {int(total_num_of_pkt)}; Segment size {segment_size}; Last segment size {last_segment_size}')
    print(f'Total segments: {int(total_num_of_pkt)}; Segment size {segment_size}; Last segment size {last_segment_size}')
    get_file_debugger().debug(f'Total segments: {int(total_num_of_pkt)}; Segment size {segment_size}; Last segment size {last_segment_size}')

    tx_packet = IcdGui_Req(IcdGui_Req_opcode.FILE_STREAMING_REQ)
    should_send: bool = True
    while target.target_state != Target_state.FILE_DOWNLOADING:
        print('mtd transfer package file')
        get_file_debugger().debug('mtd transfer package file')
        try:
            if (should_send):
                tx_packet.encode_file_streaming_request_message(int(conf.download_file_type), \
                                                                downloadFile.get_file_size(), \
                                                                segment_size)
                tx_packet.calculate_checksum()
                #   logging.info(f'File Streaming Req:{binascii.hexlify(tx_packet.packet_data, " ")}')
                target.send_udp(tx_packet.get_bytes())
                should_send = False

            recive_ok, recieved_data = target.recive_udp()
            if recive_ok:
                # There may be the unsolicited GUI reports!!
                rx_packet = IcdGui_Resp(recieved_data)
                opcode = rx_packet.get_opcode()
                if (opcode == IcdGui_Resp_opcode.FILE_STREAMING_REQ_ACK.value):
                    logging.info(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                    print(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                    get_file_debugger().debug(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                    status = rx_packet.get_status()
                    logging.info(f'Opcode:{opcode} Status:{status.name}')
                    print(f'Opcode:{opcode} Status:{status.name}')
                    get_file_debugger().debug(f'Opcode:{opcode} Status:{status.name}')
                    if (status == IcdGui_Resp_status.OK):
                        target.target_state = Target_state.FILE_DOWNLOADING
                    else:
                        should_send = True
                # else: unsolicited GUI reports are just ignopred

        except Exception as e:
            # --- ToDo: Process error statuses!!---#
            logging.error(f"error File Transfer establishing FAIL!! status {e}")
            get_file_debugger().error(f"error File Transfer establishing FAIL!! status {e}")

    logging.info(f"File {downloadFile.filename} Streaming Request sent OK")
    print(f"File {downloadFile.filename} Streaming Request sent OK")
    get_file_debugger().debug(f"File {downloadFile.filename} Streaming Request sent OK")

    ### Stream the file to the target - segment after segment ##
    downloadFile.open_file()

    for tx_segnum in range(0, total_num_of_pkt):
        segment_ok: bool = False
        should_send = True
        while not segment_ok:
            # print('mtd segments is not ok')
            try:
                if (should_send):
                    read_bytes = downloadFile.read_data()
                    logging.info(f'Read chunk {tx_segnum} Len:{len(read_bytes)}')
                    print(f'Read chunk {tx_segnum} Len:{len(read_bytes)}')
                    get_file_debugger().debug(f'Read chunk {tx_segnum} Len:{len(read_bytes)}')
                    tx_packet = IcdGui_Req(IcdGui_Req_opcode.FILE_PACKET_TRANSFER)
                    tx_packet.encode_file_stream_message(tx_segnum, len(read_bytes), read_bytes)
                    tx_packet.calculate_checksum()
                    #                    logging.info(f'File packet transfer Req:{binascii.hexlify(tx_packet.packet_data, " ")}')
                    target.send_udp(tx_packet.get_bytes())
                    should_send = False

                recive_ok, recieved_data = target.recive_udp()
                if recive_ok:
                    # There may be the unsolicited GUI reports!!
                    rx_packet = IcdGui_Resp(recieved_data)
                    opcode = rx_packet.get_opcode()
                    if (opcode == IcdGui_Resp_opcode.FILE_PACKET_TRANSFER_ACK.value):
                        should_send = True
                        logging.info(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                        print(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                        get_file_debugger().debug(f'UDP reply: {binascii.hexlify(recieved_data, " ")}')
                        status = rx_packet.get_status()
                        if (status == IcdGui_Resp_status.OK):
                            # Is the packet received OK?
                            rx_segnum: int = rx_packet.get_segment()
                            if rx_segnum < 0 or rx_segnum > total_num_of_pkt:
                                # ERROR
                                raise RuntimeError(f"Invalid segnum:{rx_segnum} returned by the target!!")
                            elif rx_segnum == tx_segnum:
                                # The segment just sent is confirmed OK!
                                logging.info(f'Segment {tx_segnum} OK')
                                print(f'Segment {tx_segnum} OK')
                                get_file_debugger().debug(f'Segment {tx_segnum} OK')
                                tx_segnum += 1
                                segment_ok = True
                            elif rx_segnum < tx_segnum:
                                # Retransmission request
                                tx_segnum = rx_segnum + 1
                                logging.info(f'Retransmitting segment {tx_segnum}')
                                print(f'Retransmitting segment {tx_segnum}')
                                get_file_debugger().debug(f'Retransmitting segment {tx_segnum}')
            except Exception as e:
                # --- ToDo: Process error statuses!!---#
                logging.error(f"error udp send target {target.ip_addr}: status {e}")
                get_file_debugger().error(f"error udp send target {target.ip_addr}: status {e}")

    # Streaming completed OK
    logging.info(f"File Streaming Request completed OK")
    print(f"File Streaming Request completed OK")
    get_file_debugger().debug(f"File Streaming Request completed OK")
    target.target_state = Target_state.FILE_DOWNLOADING_END

    ### Finish the process by sending the End of File Streaming to the target ##
    downloadFile.close_file()
    should_send = True
    while target.target_state == Target_state.FILE_DOWNLOADING_END:
        try:
            if (should_send):
                tx_packet = IcdGui_Req(IcdGui_Req_opcode.END_OF_FILE_STREAMING)
                tx_packet.calculate_checksum()
                target.send_udp(tx_packet.get_bytes())
                should_send = False
                logging.info(f"End of File Streaming sent")
                print(f"End of File Streaming sent")
                get_file_debugger().debug(f"End of File Streaming sent")
            recive_ok, recieved_data = target.recive_udp()
            if recive_ok:
                # There may be the unsolicited GUI reports!!
                rx_packet = IcdGui_Resp(recieved_data)
                if (rx_packet.get_opcode() == IcdGui_Resp_opcode.END_OF_FILE_STREAMING_ACK.value):
                    should_send = True
                    target.target_state = Target_state.OFF  # Back to initial state
                    if (rx_packet.get_status() == IcdGui_Resp_status.OK):
                        logging.info(f"File Transfer DONE OK")
                        print(f"File Transfer DONE OK")
                        get_file_debugger().debug(f"File Transfer DONE OK")
                    else:
                        logging.error(f"File Transfer finalishing Target returns ERROR({rx_packet.get_status()})!!")
                        get_file_debugger().error(f"File Transfer finalishing Target returns ERROR({rx_packet.get_status()})!!")
        except Exception as e:
            # --- ToDo: Process error statuses!!---#
            logging.error(f"File Transfer finalishing FAIL!! status {e}")
            get_file_debugger().error(f"File Transfer finalishing FAIL!! status {e}")
    target.close_udp_comm()
    print("Done burnning mtd")
    get_file_debugger().debug("Done burnning mtd")

# if __name__ == '__main__':
#     burn_mtd_file('3', 'D:\PycharmProjects\mvp\ERP_Project_Card_DB\mtd_burn\download\mtd2.json')
