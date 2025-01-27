import logging
import binascii
import time
import threading
import math
import json

from SWU.icd_mt_uda import IcdMtUda
from SWU.idc_swu_udm import SwuUdmProto

from SWU.target_state import Target, Target_state
from SWU.fileop import DownloadFileOp
from SWU.configuration import Configuration

comm_end = False
ka_printout = False
import pdb
ka_lock = threading.Lock()


def thread_status_function(name):
    while not comm_end:
        try:
            ka_lock.acquire()
            status_req_packed_data = SwuUdmProto.encode_status_request_message(target.message_counter)
            # logging.info(f'Uses           :{status_req_packed_data.__len__()} bytes')
            # logging.info(f'Packed Value   :{binascii.hexlify(status_req_packed_data)}')
            target.send_udp(status_req_packed_data)
            status_resp_received_data_ok, status_resp_received_data = target.recive_udp_rx()
            if status_resp_received_data_ok:
                # logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                status_resp_decoded_data = SwuUdmProto.decode_target_date(status_resp_received_data)
                # logging.info(f'decoded data: {status_resp_decoded_data}')
                if ka_printout:
                    dict = json.loads(status_resp_decoded_data[4])
                    print(json.dumps(dict, indent = 4, sort_keys=True))
        except Exception as e:
            logging.info(f"error udp send target {target.ip_addr}: status {e}")
        finally:
            ka_lock.release()
            time.sleep(2)


if __name__ == '__main__':
    try:
        conf = Configuration(r'C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\tester_prog\SWU\sw_download.ini')
    except Exception as e:
        print(e)
        exit(-1)

    print(conf.target_ip_addr)
    print(conf.download_sw_file)

    myformat = "%(asctime)s:%(filename)s:%(lineno)s:%(message)s"
    logging.basicConfig(format=myformat, level=logging.INFO,
                        datefmt="%H:%M:%S")

    target = Target(ip_addr=conf.target_ip_addr, rx_port=20000, tx_port=Target.SWU_TX_RX_PORT)
    target.target_state = Target_state.OFF

    # don't start if the target is not responding to ping

    while not target.response_to_ping:
        try:
            target.test_ip_connectivity()
            logging.info(f"target {target.ip_addr}: status {target.get_conectivity_status()}")
        except Exception as e:
            logging.info(f"error ping target {target.ip_addr}: status {e}")
        time.sleep(5)

    # while Target_state.NORMAL_CONNECT != target.target_state:
    #     print('SW version Connect to the target')
    #     try:
    #         packed_data = IcdMtUda.encode_connect_message(target.message_counter, 2)
    #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
    #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    #         target.send_udp(packed_data)
    #         recive_ok, recieved_data = target.recive_udp()
    #         if recive_ok:
    #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    #             decoded_data = IcdMtUda.decode_target_date(recieved_data)
    #             logging.info(f'decoded data: {decoded_data}')
    #             if decoded_data[1] == IcdMtUda.TX_MSG_CONNECTION_STT:
    #                 target.target_state = Target_state.NORMAL_CONNECT
    #     except Exception as e:
    #         logging.info(f"error udp send target {target.ip_addr}: status {e}")
    #     finally:
    #         time.sleep(1)
    #
    # while Target_state.REBOOT_TO_SWU != target.target_state:
    #     print('SW version reboot to enter swu mode') #do reboot
    #     try:
    #         packed_data = IcdMtUda.encode_swu_mode_message(target.message_counter)
    #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
    #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    #         target.send_udp(packed_data)
    #         recive_ok, recieved_data = target.recive_udp()
    #         if recive_ok:
    #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    #             decoded_data = IcdMtUda.decode_target_date(recieved_data)
    #             logging.info(f'decoded data: {decoded_data}')
    #             if decoded_data[1] == IcdMtUda.TX_MSG_SWU_MODE_ACK:
    #                 target.target_state = Target_state.REBOOT_TO_SWU
    #     except Exception as e:
    #         logging.info(f"error udp send target {target.ip_addr}: status {e}")
    #     finally:
    #         time.sleep(1)
    #
    # time.sleep(3)
    # target.flash_tx_socket()
    # time.sleep(30)
    #
    # target.close_udp_comm()
    # target.rx_port = 20000
    #
    # while Target_state.SWU_INIT != target.target_state:
    #     print('SW version swu init')
    #     try:
    #         time.sleep(2)
    #         packed_data = SwuUdmProto.encode_connect_message(target.message_counter, 1, 20000, 20001, bytes(8),
    #                                                          'tester')
    #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
    #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    #         target.send_udp(packed_data)
    #         recive_ok, recieved_data = target.recive_udp_rx()
    #         if recive_ok:
    #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    #             decoded_data = SwuUdmProto.decode_target_date(recieved_data)
    #             logging.info(f'decoded data: {decoded_data}')
    #             if decoded_data[1] == SwuUdmProto.CONNECTION_RSPNS:
    #                 target.target_state = Target_state.SWU_INIT
    #     except Exception as e:
    #         logging.info(f"error udp send target {target.ip_addr}: status {e}")
    #
    # x = threading.Thread(target=thread_status_function, args=('Status',))
    # x.start()
    #
    # time.sleep(10)
    #
    # downloadFile = DownloadFileOp(conf.download_sw_file, 1452)
    # downloadFile.get_file_size()
    # print(f'File {downloadFile.filename} size is {downloadFile.file_size}')
    # num_of_pkt = downloadFile.file_size / downloadFile.read_count
    # frac, whole = math.modf(num_of_pkt)
    # if frac > 0:
    #     total_num_of_pkt = int(whole + 1)
    # else:
    #     total_num_of_pkt = int(whole)
    #
    # print(f'Total pkt num {int(total_num_of_pkt)}')
    # print(f'Pkt size {downloadFile.read_count}')
    # if frac > 0:
    #     print(f'Last pkt size {round(frac * downloadFile.read_count)}')
    #
    # while Target_state.SOFTWARE_DOWNLOADING != target.target_state:
    #     print('SW version transfer package file')
    #     try:
    #         time.sleep(2)
    #         packed_data = SwuUdmProto.encode_file_streaming_request_message(target.message_counter,
    #                                                                         downloadFile.file_size,
    #                                                                         "KU16x16_177.ZIP")  # downloadFile.filename)
    #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
    #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    #         target.send_udp(packed_data)
    #         recive_ok, recieved_data = target.recive_udp_stream()
    #         if recive_ok:
    #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    #             decoded_data = SwuUdmProto.decode_target_date(recieved_data)
    #             logging.info(f'decoded data: {decoded_data}')
    #             if decoded_data[1] == SwuUdmProto.FILE_STREAM_RSPNS:
    #                 target.target_state = Target_state.SOFTWARE_DOWNLOADING
    #     except Exception as e:
    #         logging.info(f"error udp send target {target.ip_addr}: status {e}")
    #
    # downloadFile.open_file()
    #
    # for i in range(1, total_num_of_pkt+1):
    #     read_bytes = downloadFile.read_data()
    #     logging.info(f'Read {i} got {len(read_bytes)}')
    #     try:
    #         packed_data = SwuUdmProto.encode_file_stream_message(target.message_counter,i,total_num_of_pkt,read_bytes)
    #         # logging.info(f'Uses           :{packed_data.__len__()} bytes')
    #         # logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    #         try:
    #             ka_lock.acquire()
    #             target.send_udp(packed_data)
    #             recive_ok, recieved_data = target.recive_udp_stream()
    #         finally:
    #             ka_lock.release()
    #         if recive_ok:
    #             # logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    #             decoded_data = SwuUdmProto.decode_target_date(recieved_data)
    #             # logging.info(f'decoded data: {decoded_data}')
    #     except Exception as e:
    #         logging.info(f"error udp send target {target.ip_addr}: status {e}")
    #
    # downloadFile.close_file()
    #
    # while Target_state.SOFTWARE_DOWNLOADING_END != target.target_state:
    #     print('SW version transfer package finished')
    #     try:
    #         time.sleep(2)
    #         packed_data = SwuUdmProto.encode_file_streaming_end_message(target.message_counter)
    #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
    #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    #         target.send_udp(packed_data)
    #         recive_ok, recieved_data = target.recive_udp_stream()
    #         if recive_ok:
    #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    #             decoded_data = SwuUdmProto.decode_target_date(recieved_data)
    #             logging.info(f'decoded data: {decoded_data}')
    #             if decoded_data[1] == SwuUdmProto.FILE_STREAM_END_RSPNS:
    #                 target.target_state = Target_state.SOFTWARE_DOWNLOADING_END
    #                 print(f'5 target.target_state:{target.target_state}')
    #     except Exception as e:
    #         logging.info(f"error udp send target {target.ip_addr}: status {e}")
    #
    # ka_printout = True
    #
    # time.sleep(10)
    #
    # # while Target_state.REBOOT_TO_SWU != target.target_state:
    # #     print('6')
    # #     try:
    # #         time.sleep(2)
    # #         packed_data = SwuUdmProto.encode_terminal_reboot_request_message(target.message_counter)
    # #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
    # #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    # #         target.send_udp(packed_data)
    # #         recive_ok, recieved_data = target.recive_udp_stream()
    # #         print(f'packed_data:{packed_data}')
    # #         print(f'recive_ok:{recive_ok}')
    # #         print(f'recieved_data:{recieved_data}')
    # #         if recive_ok:
    # #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    # #             decoded_data = SwuUdmProto.decode_target_date(recieved_data)
    # #             logging.info(f'decoded data: {decoded_data}')
    # #             if decoded_data[1] == SwuUdmProto.TERMINAL_REBOOT_RSPNS:
    # #                 target.target_state = Target_state.REBOOT_TO_SWU
    # #     except Exception as e:
    # #         logging.info(f"error udp send target {target.ip_addr}: status {e}")
    #
    # time.sleep(120)
    #
    # comm_end = True
    # x.join()
    # logging.info('End')

    # while True:
    #     try:
    #         packed_data = SwuUdmProto.encode_status_request_message(target.message_counter)
    #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
    #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    #         target.send_udp(packed_data)
    #         recive_ok, recieved_data = target.recive_udp_rx()
    #         if recive_ok:
    #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    #             decoded_data = SwuUdmProto.decode_target_date(recieved_data)
    #             dict = json.loads(decoded_data[4])
    #             print(json.dumps(dict, indent = 4, sort_keys=True))
    #             logging.info(f'decoded data: {decoded_data}')
    #     except Exception as e:
    #         logging.info(f"error udp send target {target.ip_addr}: status {e}")

    comm_end = False
    ka_printout = False
    x = threading.Thread(target=thread_status_function, args=('Status',))
    x.start()

    time.sleep(3)
    target.flash_tx_socket()
    time.sleep(30)

    target.close_udp_comm()
    target.rx_port = 20000

    while Target_state.SWU_INIT != target.target_state:
        print('SW version swu init')
        try:
            time.sleep(2)
            packed_data = SwuUdmProto.encode_connect_message(target.message_counter, 1, 20000, 20001, bytes(8),
                                                             'tester')
            logging.info(f'Uses           :{packed_data.__len__()} bytes')
            logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
            target.send_udp(packed_data)
            recive_ok, recieved_data = target.recive_udp_rx()
            if recive_ok:
                logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                logging.info(f'decoded data: {decoded_data}')
                if decoded_data[1] == SwuUdmProto.CONNECTION_RSPNS:
                    target.target_state = Target_state.SWU_INIT
        except Exception as e:
            logging.info(f"error udp send target {target.ip_addr}: status {e}")

    x = threading.Thread(target=thread_status_function, args=('Status',))
    x.start()

    time.sleep(10)

    downloadFile = DownloadFileOp(conf.download_sw_file, 1452)
    downloadFile.get_file_size()
    print(f'File {downloadFile.filename} size is {downloadFile.file_size}')
    num_of_pkt = downloadFile.file_size / downloadFile.read_count
    frac, whole = math.modf(num_of_pkt)
    if frac > 0:
        total_num_of_pkt = int(whole + 1)
    else:
        total_num_of_pkt = int(whole)

    print(f'Total pkt num {int(total_num_of_pkt)}')
    print(f'Pkt size {downloadFile.read_count}')
    if frac > 0:
        print(f'Last pkt size {round(frac * downloadFile.read_count)}')

    while Target_state.SOFTWARE_DOWNLOADING != target.target_state:
        print('SW version transfer package file')
        try:
            time.sleep(2)
            packed_data = SwuUdmProto.encode_file_streaming_request_message(target.message_counter,
                                                                            downloadFile.file_size,
                                                                            "2.0.3.ZIP")  # downloadFile.filename)
            logging.info(f'Uses           :{packed_data.__len__()} bytes')
            logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
            target.send_udp(packed_data)
            recive_ok, recieved_data = target.recive_udp_stream()
            if recive_ok:
                logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                logging.info(f'decoded data: {decoded_data}')
                if decoded_data[1] == SwuUdmProto.FILE_STREAM_RSPNS:
                    target.target_state = Target_state.SOFTWARE_DOWNLOADING
        except Exception as e:
            logging.info(f"error udp send target {target.ip_addr}: status {e}")

    downloadFile.open_file()

    for i in range(1, total_num_of_pkt+1):
        read_bytes = downloadFile.read_data()
        logging.info(f'Read {i} got {len(read_bytes)}')
        try:
            packed_data = SwuUdmProto.encode_file_stream_message(target.message_counter,i,total_num_of_pkt,read_bytes)
            # logging.info(f'Uses           :{packed_data.__len__()} bytes')
            # logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
            try:
                ka_lock.acquire()
                target.send_udp(packed_data)
                recive_ok, recieved_data = target.recive_udp_stream()
            finally:
                ka_lock.release()
            if recive_ok:
                # logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                # logging.info(f'decoded data: {decoded_data}')
        except Exception as e:
            logging.info(f"error udp send target {target.ip_addr}: status {e}")

    downloadFile.close_file()

    while Target_state.SOFTWARE_DOWNLOADING_END != target.target_state:
        print('SW version transfer package finished')
        try:
            time.sleep(2)
            packed_data = SwuUdmProto.encode_file_streaming_end_message(target.message_counter)
            logging.info(f'Uses           :{packed_data.__len__()} bytes')
            logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
            target.send_udp(packed_data)
            recive_ok, recieved_data = target.recive_udp_stream()
            if recive_ok:
                logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                logging.info(f'decoded data: {decoded_data}')
                if decoded_data[1] == SwuUdmProto.FILE_STREAM_END_RSPNS:
                    target.target_state = Target_state.SOFTWARE_DOWNLOADING_END
                    print(f'5 target.target_state:{target.target_state}')
        except Exception as e:
            logging.info(f"error udp send target {target.ip_addr}: status {e}")

    ka_printout = True

    time.sleep(10)

    # while Target_state.REBOOT_TO_SWU != target.target_state:
    #     print('6')
    #     try:
    #         time.sleep(2)
    #         packed_data = SwuUdmProto.encode_terminal_reboot_request_message(target.message_counter)
    #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
    #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
    #         target.send_udp(packed_data)
    #         recive_ok, recieved_data = target.recive_udp_stream()
    #         print(f'packed_data:{packed_data}')
    #         print(f'recive_ok:{recive_ok}')
    #         print(f'recieved_data:{recieved_data}')
    #         if recive_ok:
    #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
    #             decoded_data = SwuUdmProto.decode_target_date(recieved_data)
    #             logging.info(f'decoded data: {decoded_data}')
    #             if decoded_data[1] == SwuUdmProto.TERMINAL_REBOOT_RSPNS:
    #                 target.target_state = Target_state.REBOOT_TO_SWU
    #     except Exception as e:
    #         logging.info(f"error udp send target {target.ip_addr}: status {e}")

    time.sleep(120)

    comm_end = True
    x.join()
    logging.info('End')