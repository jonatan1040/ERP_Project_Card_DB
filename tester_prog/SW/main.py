import logging
import binascii
import pdb
import time
import threading
import math
import json
from SW.configuration import Configuration
from SW.fileop import DownloadFileOp
from SW.icd_mt_uda import IcdMtUda
from SW.idc_swu_udm import SwuUdmProto
from SW.target_state import Target, Target_state
from Tests.terminal_communication import TerminalDevice
from Drivers.Terminal.terminalStrucks import icd_strucks
from Tests.commFunctions import get_file_debugger, reset_check_ping_ext_count, turn_ps_on, get_is_sau


class BurnSwVersion:
    def __init__(self,rcvD):
        self.comm_end = False
        self.ka_printout = False
        self.rcvD = rcvD
        self.ka_lock = threading.Lock()

    def thread_status_function(self,name,target):
        while not self.comm_end:
            try:
                self.ka_lock.acquire()
                status_req_packed_data = SwuUdmProto.encode_status_request_message(target.message_counter)
                logging.info(f'Uses           :{status_req_packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(status_req_packed_data)}')
                target.send_udp(status_req_packed_data)
                status_resp_received_data_ok, status_resp_received_data = target.recive_udp_rx()
                if status_resp_received_data_ok:
                    logging.info(f'got udp data target {target.ip_addr}')
                    status_resp_decoded_data = SwuUdmProto.decode_target_date(status_resp_received_data)
                    logging.info(f'decoded data: {status_resp_decoded_data}')
                    if self.ka_printout:
                        dict = json.loads(status_resp_decoded_data[4])
                        print(json.dumps(dict, indent=4, sort_keys=True))
                        x = json.dumps(dict, indent=4, sort_keys=True)
                        print(x)
                        # get_file_debugger().debug(f"json debug: {x}")
                        exit(0)
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
            finally:
                self.ka_lock.release()
                time.sleep(2)

    def burn_sw_version(self, partial_burn,sw_zip_path):
        from Drivers.test import CheckSwHwPicRegs
        conf = Configuration()
        print(f"conf.target_ip_addr: {conf.target_ip_addr}")  # '192.168.1.5'
        # get_file_debugger().debug(f"conf.target_ip_addr: {conf.target_ip_addr}")
        print(
            f"sw_zip_path: {sw_zip_path}")  # 'D:\PycharmProjects\mvp\ERP_Project_Card_DB\burn_versions\download\KU9992.zip'
        # get_file_debugger().debug(f"sw_zip_path: {sw_zip_path}")
        filename = sw_zip_path.split('/')[-1].upper()
        print(f"this is the filename: {filename}")  # 'KU9992.ZIP'
        # get_file_debugger().debug(f"this is the filename: {filename}")
        myformat = "%(asctime)s:%(filename)s:%(lineno)s:%(message)s"
        logging.basicConfig(format=myformat, level=logging.INFO,
                            datefmt="%H:%M:%S")
        target = Target(ip_addr=conf.target_ip_addr, rx_port=20000, tx_port=Target.SWU_TX_RX_PORT)
        target.target_state = Target_state.OFF
        print(f'after_reboot')
        # get_file_debugger().debug(f'after_reboot')
        flag_out = False

        pdb.set_trace()
        while Target_state.NORMAL_CONNECT != target.target_state and not flag_out and not get_is_sau() and not partial_burn:
            try:
                print('1.')
                # get_file_debugger().debug(f'1')
                packed_data = IcdMtUda.encode_connect_message(target.message_counter, 2)
                logging.info(f'Uses           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                print(f'Uses           :{packed_data.__len__()} bytes')
                # get_file_debugger().debug(f'Uses           :{packed_data.__len__()} bytes')
                print(f'Packed Value   :{binascii.hexlify(packed_data)}')
                # get_file_debugger().debug(f'Packed Value   :{binascii.hexlify(packed_data)}')
                target.send_udp(packed_data)
                recive_ok, recieved_data = target.recive_udp()
                print(f'recive_ok:{recive_ok}')
                # get_file_debugger().debug(f'recive_ok:{recive_ok}')
                print(f'recieved_data:{recieved_data}')
                # get_file_debugger().debug(f'recieved_data:{recieved_data}')
                if recive_ok:
                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    print(f'got udp data target {target.ip_addr}: {recieved_data}')
                    # get_file_debugger().debug(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = IcdMtUda.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    print(f'decoded data: {decoded_data}')
                    # get_file_debugger().debug(f'decoded data: {decoded_data}')
                    if decoded_data[1] == IcdMtUda.TX_MSG_CONNECTION_STT:
                        target.target_state = Target_state.NORMAL_CONNECT
                else:
                    print(f'NOT CONNECTED')
                    # get_file_debugger().debug(f'NOT CONNECTED')
                    print(f'out with break0.5 {recive_ok}')
                    flag_out = True
                    break
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
                print(f"error udp send target {target.ip_addr}: status {e}")
                # get_file_debugger().debug(f'error udp send target {target.ip_addr}: status {e}')
            finally:
                time.sleep(1)

        while Target_state.REBOOT_TO_SWU != target.target_state and not flag_out and not get_is_sau() and not partial_burn:
            try:
                print('2.')
                # get_file_debugger().debug(f'decoded data: {decoded_data}')
                packed_data = IcdMtUda.encode_swu_mode_message(target.message_counter)
                logging.info(f'Uses1           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                print(f'Uses1           :{packed_data.__len__()} bytes')
                # get_file_debugger().debug(f'decoded data: {decoded_data}')

                print(f'Packed Value   :{binascii.hexlify(packed_data)}')
                # get_file_debugger().debug(f'decoded data: {decoded_data}')

                target.send_udp(packed_data)
                recive_ok, recieved_data = target.recive_udp()
                print(f'recive_ok1:{recive_ok}')
                # get_file_debugger().debug(f'decoded data: {decoded_data}')

                print(f'recieved_data1:{recieved_data}')
                # get_file_debugger().debug(f'decoded data: {decoded_data}')

                if recive_ok:
                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    print(f'got udp data target {target.ip_addr}: {recieved_data}')
                    # get_file_debugger().debug(f'decoded data: {decoded_data}')

                    decoded_data = IcdMtUda.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    print(f'decoded data: {decoded_data}')
                    # get_file_debugger().debug(f'decoded data: {decoded_data}')

                    if decoded_data[1] == IcdMtUda.TX_MSG_SWU_MODE_ACK:
                        target.target_state = Target_state.REBOOT_TO_SWU
                else:
                    print(f'NOT CONNECTED')
                    # get_file_debugger().debug(f'NOT CONNECTED')
                    print(f'out with break0.5 {recive_ok}')
                    flag_out = True
                    break
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
                print(f"error udp send target {target.ip_addr}: status {e}")
                # get_file_debugger().debug(f'decoded data: {decoded_data}')

            finally:
                time.sleep(1)

        if not flag_out:
            time.sleep(3)
            target.flash_tx_socket()
            time.sleep(10)
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            reset_check_ping_ext_count()
            CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class(False)

            target.close_udp_comm()
            target.rx_port = 20000

        while Target_state.SWU_INIT != target.target_state and not flag_out:
            try:
                print('3.')
                # get_file_debugger().debug('3.')
                time.sleep(2)
                packed_data = SwuUdmProto.encode_connect_message(target.message_counter, 1, 20000, 20001, bytes(8),
                                                                 'tester')
                print(f'packed_data:{packed_data}')
                # get_file_debugger().debug(f'packed_data:{packed_data}')
                logging.info(f'Uses2           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                print(f'Uses2           :{packed_data.__len__()} bytes')
                # get_file_debugger().debug(f'Uses2           :{packed_data.__len__()} bytes')
                print(f'Packed Value   :{binascii.hexlify(packed_data)}')
                # get_file_debugger().debug(f'Packed Value   :{binascii.hexlify(packed_data)}')
                target.send_udp(packed_data)
                recive_ok, recieved_data = target.recive_udp_rx()
                print(f'recive_ok2:{recive_ok}')
                # get_file_debugger().debug(f'recive_ok2:{recive_ok}')
                print(f'recieved_data2:{recieved_data}')
                # get_file_debugger().debug(f'recieved_data2:{recieved_data}')
                if recive_ok:
                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    print(f'got udp data target {target.ip_addr}: {recieved_data}')
                    # get_file_debugger().debug(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    print(f'decoded data: {decoded_data}')
                    # get_file_debugger().debug(f'decoded data: {decoded_data}')
                    if decoded_data[1] == SwuUdmProto.CONNECTION_RSPNS:
                        target.target_state = Target_state.SWU_INIT
                else:
                    print(f'NOT CONNECTED')
                    # get_file_debugger().debug(f'NOT CONNECTED')
                    print(f'out with break0.5 {recive_ok}')
                    flag_out = True
                    break
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
                print(f"error udp send target {target.ip_addr}: status {e}")
                # get_file_debugger().debug(f"error udp send target {target.ip_addr}: status {e}")

        if not flag_out:
            self.x = threading.Thread(target=self.thread_status_function, args=('Status', target))
            self.x.start()

            time.sleep(30)
            downloadFile = DownloadFileOp(sw_zip_path, 1452)
            downloadFile.get_file_size()
            print(f'File {downloadFile.filename},filetype is:{type({downloadFile.filename})}, size is {downloadFile.file_size}')
            # get_file_debugger().debug(f'File {downloadFile.filename},filetype is:{type({downloadFile.filename})}, '
            #                           f'size is {downloadFile.file_size}')

            num_of_pkt = downloadFile.file_size / downloadFile.read_count
            frac, whole = math.modf(num_of_pkt)
            if frac > 0:
                total_num_of_pkt = int(whole + 1)
            else:
                total_num_of_pkt = int(whole)
            print(f'Total pkt num {int(total_num_of_pkt)}')
            # get_file_debugger().debug(f'Total pkt num {int(total_num_of_pkt)}')
            print(f'Pkt size {downloadFile.read_count}')
            # get_file_debugger().debug(f'Pkt size {downloadFile.read_count}')
            if frac > 0:
                print(f'Last pkt size {round(frac * downloadFile.read_count)}')
                # get_file_debugger().debug(f'Last pkt size {round(frac * downloadFile.read_count)}')

        while Target_state.SOFTWARE_DOWNLOADING != target.target_state and not flag_out:
            try:
                print('4')
                # get_file_debugger().debug('4')
                time.sleep(2)
                packed_data = SwuUdmProto.encode_file_streaming_request_message(target.message_counter,
                                                                                downloadFile.file_size,filename) # downloadFile.filename)
                logging.info(f'Uses3           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                print(f'packed_data {packed_data}')
                # get_file_debugger().debug(f'packed_data {packed_data}')
                print(f"target.send_udp(packed_data){target.send_udp(packed_data)}")
                # get_file_debugger().debug(f"target.send_udp(packed_data){target.send_udp(packed_data)}")
                target.send_udp(packed_data)
                print('6')
                # get_file_debugger().debug('6')
                recive_ok, recieved_data = target.recive_udp_stream()
                print(f'recive_ok3{recive_ok}')
                # get_file_debugger().debug(f'recive_ok3{recive_ok}')
                print(f'recieved_data3{recieved_data}')
                # get_file_debugger().debug(f'recieved_data3{recieved_data}')

                if recive_ok:
                    print('8')
                    # get_file_debugger().debug('8')
                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    if decoded_data[1] == SwuUdmProto.FILE_STREAM_RSPNS:
                        print('9')
                        # get_file_debugger().debug(f'9')
                        target.target_state = Target_state.SOFTWARE_DOWNLOADING
                else:
                    print(f'NOT CONNECTED')
                    # get_file_debugger().debug(f'NOT CONNECTED')
                    print(f'out with break0.5 {recive_ok}')
                    flag_out = True
                    break
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")

        if not flag_out:
            print('10')
            # get_file_debugger().debug(f'10')
            downloadFile.open_file()

            for i in range(1, total_num_of_pkt+1):
                read_bytes = downloadFile.read_data()
                logging.info(f'Read {i} got {len(read_bytes)}')

                try:
                    packed_data = SwuUdmProto.encode_file_stream_message(target.message_counter,i,total_num_of_pkt,read_bytes)
                    logging.info(f'Uses           :{packed_data.__len__()} bytes')
                    logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                    try:
                        self.ka_lock.acquire()
                        target.send_udp(packed_data)
                        recive_ok, recieved_data = target.recive_udp_stream()
                    finally:
                        self.ka_lock.release()
                    if recive_ok:
                        logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                        decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                        logging.info(f'decoded data: {decoded_data}')
                except Exception as e:
                    logging.info(f"error udp send target {target.ip_addr}: status {e}")
            print('11')
            # get_file_debugger().debug(f'11')

            downloadFile.close_file()
            print('12')
            # get_file_debugger().debug(f'12')

        while Target_state.SOFTWARE_DOWNLOADING_END != target.target_state and not flag_out:
            try:
                print('5')
                # get_file_debugger().debug(f'5')
                time.sleep(2)
                packed_data = SwuUdmProto.encode_file_streaming_end_message(target.message_counter)
                logging.info(f'Uses4           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                target.send_udp(packed_data)
                recive_ok, recieved_data = target.recive_udp_stream()
                if recive_ok:
                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    if decoded_data[1] == SwuUdmProto.FILE_STREAM_END_RSPNS:
                        target.target_state = Target_state.SOFTWARE_DOWNLOADING_END
                else:
                    print(f'NOT CONNECTED')
                    # get_file_debugger().debug(f'NOT CONNECTED')
                    print(f'out with break0.5 {recive_ok}')
                    flag_out = True
                    break
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")

        if not flag_out:
            print('after')
            # get_file_debugger().debug(f'after')
            self.ka_printout = True
            print('after1')
            # get_file_debugger().debug(f'after1')
            time.sleep(10)
            print('after2')
            # get_file_debugger().debug(f'after2')
            time.sleep(90)
            print(f'after sleep 90 flag_out: {flag_out}')
            # get_file_debugger().debug(f'after sleep 90 flag_out: {flag_out}')
            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            print(f'after reboot flag_out: {flag_out}')
            # get_file_debugger().debug(f'after reboot flag_out: {flag_out}')
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            reset_check_ping_ext_count()
            CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        print(f'after all')
        # get_file_debugger().debug(f'after all')
        self.comm_end = True
        print('after5')
        # get_file_debugger().debug(f'after5')
        if not flag_out:
            self.x.join()
        print('after6')
        # get_file_debugger().debug(f'after6')
        print('End')
        # get_file_debugger().debug(f'End')
        logging.info('End')
        return flag_out


if __name__ == '__main__':
    all_strck = icd_strucks()
    rcvD = TerminalDevice(all_strck,'192.168.1.5', 8889)
    rcvD.disconnect()
    rcvD.connect2device()
    rcvD.send_receive_order()
    rcvD.poly_searchmode_calib()
    rcvD.get_ver("0")
    b = BurnSwVersion(rcvD)
    b.burn_sw_version()
    rcvD.disconnect()
    rcvD.connect2device()
    rcvD.send_receive_order()
    rcvD.poly_searchmode_calib()
    rcvD.get_ver("0")


