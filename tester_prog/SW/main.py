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


class BurnSwVersion:
    def __init__(self,rcvD):
        import pdb
        self.comm_end = False
        self.ka_printout = False
        self.rcvD = rcvD

        self.ka_lock = threading.Lock()
        # pdb.set_trace()

    def thread_status_function(self,name,target):
        while not self.comm_end:
            try:
                self.ka_lock.acquire()
                status_req_packed_data = SwuUdmProto.encode_status_request_message(target.message_counter)
                # logging.info(f'Uses           :{status_req_packed_data.__len__()} bytes')
                # logging.info(f'Packed Value   :{binascii.hexlify(status_req_packed_data)}')
                target.send_udp(status_req_packed_data)
                status_resp_received_data_ok, status_resp_received_data = target.recive_udp_rx()
                if status_resp_received_data_ok:
                    # logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    status_resp_decoded_data = SwuUdmProto.decode_target_date(status_resp_received_data)
                    # logging.info(f'decoded data: {status_resp_decoded_data}')
                    if self.ka_printout:
                        dict = json.loads(status_resp_decoded_data[4])
                        print(json.dumps(dict, indent=4, sort_keys=True))
                        x = json.dumps(dict, indent=4, sort_keys=True)
                        print(x)
                        exit(0)
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
            finally:
                self.ka_lock.release()
                time.sleep(2)

    def burn_sw_version(self):
        # try:
        # conf = Configuration(r'D:\PycharmProjects\mvp\ERP_Project_Card_DB\tester_prog\ZviSW\sw_download.ini')
        # pdb.set_trace()
        conf = Configuration()
        # except Exception as e:
        #     print(e)
        #     exit(-1)
        print(f"conf.target_ip_addr: {conf.target_ip_addr}")  # '192.168.1.5'
        print(
            f"conf.download_sw_file: {conf.download_sw_file}")  # 'D:\PycharmProjects\mvp\ERP_Project_Card_DB\burn_versions\download\KU9992.zip'
        filename = conf.download_sw_file.split('/')[-1].upper()
        print(f"this is the filename: {filename}")  # 'KU9992.ZIP'
        # print(f"conf.target_ip_addr: {conf.target_ip_addr}")
        # print(f"conf.download_sw_file: {conf.download_sw_file}")
        # filename = conf.download_sw_file.split('/')[-1]
        # print(f"this is the filename: {filename}")
        # pdb.set_trace()
        myformat = "%(asctime)s:%(filename)s:%(lineno)s:%(message)s"
        logging.basicConfig(format=myformat, level=logging.INFO,
                            datefmt="%H:%M:%S")

        target = Target(ip_addr=conf.target_ip_addr, rx_port=20000, tx_port=Target.SWU_TX_RX_PORT)
        target.target_state = Target_state.OFF
        # don't start if the target is not responding to ping
        # while not target.response_to_ping:
        #     try:
        #         target.test_ip_connectivity()
        #         logging.info(f"target {target.ip_addr}: status {target.get_conectivity_status()}")
        #     except Exception as e:
        #         logging.info(f"error ping target {target.ip_addr}: status {e}")
        #     time.sleep(5)

        from Tests.commFunctions import turn_ps_on
        # turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        # pdb.set_trace()
        # time.sleep(70)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        print(f'after_reboot')

        while Target_state.NORMAL_CONNECT != target.target_state:
            try:
                print('1')
                # pdb.set_trace()
                packed_data = IcdMtUda.encode_connect_message(target.message_counter, 2)
                logging.info(f'Uses           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                print(f'Uses           :{packed_data.__len__()} bytes')
                print(f'Packed Value   :{binascii.hexlify(packed_data)}')
                target.send_udp(packed_data)
                recive_ok, recieved_data = target.recive_udp()
                print(f'recive_ok:{recive_ok}')
                print(f'recieved_data:{recieved_data}')
                if recive_ok:
                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    print(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = IcdMtUda.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    print(f'decoded data: {decoded_data}')
                    if decoded_data[1] == IcdMtUda.TX_MSG_CONNECTION_STT:
                        target.target_state = Target_state.NORMAL_CONNECT
                else:
                    print(f'NOT CONNECTED')
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
                print(f"error udp send target {target.ip_addr}: status {e}")
            finally:
                time.sleep(1)

        # from SW.get_versio_bundel import GetVersion
        # d = GetVersion()
        # t1 = threading.Thread(target=d.rcv_the_packets, daemon=True)
        # t1.start()
        # t2 = threading.Thread(target=d.send_packets, daemon=True)
        # t2.start()
        # time.sleep(40)

        while Target_state.REBOOT_TO_SWU != target.target_state:
            try:
                print('2')
                # pdb.set_trace()
                packed_data = IcdMtUda.encode_swu_mode_message(target.message_counter)
                logging.info(f'Uses1           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                print(f'Uses1           :{packed_data.__len__()} bytes')
                print(f'Packed Value   :{binascii.hexlify(packed_data)}')
                target.send_udp(packed_data)
                recive_ok, recieved_data = target.recive_udp()
                print(f'recive_ok1:{recive_ok}')
                print(f'recieved_data1:{recieved_data}')
                if recive_ok:
                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    print(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = IcdMtUda.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    print(f'decoded data: {decoded_data}')
                    if decoded_data[1] == IcdMtUda.TX_MSG_SWU_MODE_ACK:
                        target.target_state = Target_state.REBOOT_TO_SWU
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
                print(f"error udp send target {target.ip_addr}: status {e}")
            finally:
                time.sleep(1)

        time.sleep(3)
        target.flash_tx_socket()
        # time.sleep(30)
        # pdb.set_trace()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        target.close_udp_comm()
        target.rx_port = 20000

        while Target_state.SWU_INIT != target.target_state:
            try:
                from Tests.commFunctions import turn_ps_on
                # turn_ps_on(0)
                # time.sleep(0.1)
                # turn_ps_on()
                # time.sleep(18)
                # pdb.set_trace()
                # from Drivers.test import CheckSwHwPicRegs
                # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
                # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                print('3.')
                time.sleep(2)
                # pdb.set_trace()
                packed_data = SwuUdmProto.encode_connect_message(target.message_counter, 1, 20000, 20001, bytes(8),
                                                                 'tester')
                print(f'packed_data:{packed_data}')
                logging.info(f'Uses2           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                print(f'Uses2           :{packed_data.__len__()} bytes')
                print(f'Packed Value   :{binascii.hexlify(packed_data)}')
                # pdb.set_trace()
                target.send_udp(packed_data)
                # pdb.set_trace()
                recive_ok, recieved_data = target.recive_udp_rx()
                print(f'recive_ok2:{recive_ok}')
                print(f'recieved_data2:{recieved_data}')
                if recive_ok:
                    # pdb.set_trace()
                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    print(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    print(f'decoded data: {decoded_data}')
                    if decoded_data[1] == SwuUdmProto.CONNECTION_RSPNS:
                        target.target_state = Target_state.SWU_INIT
            except Exception as e:
                # pdb.set_trace()
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
                print(f"error udp send target {target.ip_addr}: status {e}")
        # pdb.set_trace()
        x = threading.Thread(target=self.thread_status_function, args=('Status', target))
        x.start()

        time.sleep(30)
        # pdb.set_trace()
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        downloadFile = DownloadFileOp(conf.download_sw_file, 1452)
        downloadFile.get_file_size()
        print(f'File {downloadFile.filename},filetype is:{type({downloadFile.filename})}, size is {downloadFile.file_size}')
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
            try:
                print('4')
                time.sleep(2)
                # pdb.set_trace()
                packed_data = SwuUdmProto.encode_file_streaming_request_message(target.message_counter,
                                                                                downloadFile.file_size,filename) # downloadFile.filename)
                logging.info(f'Uses3           :{packed_data.__len__()} bytes')
                logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                print(f'packed_data {packed_data}')
                print(f"target.send_udp(packed_data){target.send_udp(packed_data)}")
                target.send_udp(packed_data)
                print('6')

                recive_ok, recieved_data = target.recive_udp_stream()
                print(f'recive_ok3{recive_ok}')
                print(f'recieved_data3{recieved_data}')

                if recive_ok:
                    print('8')

                    logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                    logging.info(f'decoded data: {decoded_data}')
                    if decoded_data[1] == SwuUdmProto.FILE_STREAM_RSPNS:
                        print('9')

                        target.target_state = Target_state.SOFTWARE_DOWNLOADING
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")

        print('10')

        downloadFile.open_file()

        for i in range(1, total_num_of_pkt+1):
            read_bytes = downloadFile.read_data()
            logging.info(f'Read {i} got {len(read_bytes)}')

            try:
                packed_data = SwuUdmProto.encode_file_stream_message(target.message_counter,i,total_num_of_pkt,read_bytes)
                # logging.info(f'Uses           :{packed_data.__len__()} bytes')
                # logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
                try:
                    self.ka_lock.acquire()
                    target.send_udp(packed_data)
                    recive_ok, recieved_data = target.recive_udp_stream()
                finally:
                    self.ka_lock.release()
                if recive_ok:
                    # logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
                    decoded_data = SwuUdmProto.decode_target_date(recieved_data)
                    # logging.info(f'decoded data: {decoded_data}')
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")
        print('11')

        downloadFile.close_file()
        print('12')

        while Target_state.SOFTWARE_DOWNLOADING_END != target.target_state:
            try:
                print('5')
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
            except Exception as e:
                logging.info(f"error udp send target {target.ip_addr}: status {e}")

        print('after')
        self.ka_printout = True
        print('after1')

        time.sleep(10)
        # turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        # pdb.set_trace()
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        print('after2')

        # while Target_state.REBOOT_TO_SWU != target.target_state:
        #     try:
        #         time.sleep(2)
        #         packed_data = SwuUdmProto.encode_terminal_reboot_request_message(target.message_counter)
        #         logging.info(f'Uses           :{packed_data.__len__()} bytes')
        #         logging.info(f'Packed Value   :{binascii.hexlify(packed_data)}')
        #         target.send_udp(packed_data)
        #         recive_ok, recieved_data = target.recive_udp_stream()
        #         if recive_ok:
        #             logging.info(f'got udp data target {target.ip_addr}: {recieved_data}')
        #             decoded_data = SwuUdmProto.decode_target_date(recieved_data)
        #             logging.info(f'decoded data: {decoded_data}')
        #             if decoded_data[1] == SwuUdmProto.TERMINAL_REBOOT_RSPNS:
        #                 target.target_state = Target_state.REBOOT_TO_SWU
        #     except Exception as e:
        #         logging.info(f"error udp send target {target.ip_addr}: status {e}")
        print('after3')

        time.sleep(90)
        # pdb.set_trace()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        print('after4')

        self.comm_end = True
        # self.comm_end = False
        print('after5')

        x.join()
        print('after6')
        print('End')

        logging.info('End')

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


if __name__ == '__main__':
    from Tests.terminal_communication import TerminalDevice
    from Drivers.Terminal.terminalStrucks import icd_strucks
    import pdb
    all_strck = icd_strucks()
    rcvD = TerminalDevice(all_strck)
    rcvD.disconnect()
    rcvD.connect2device('192.168.1.5', 8889)
    rcvD.send_receive_order()
    rcvD.poly_searchmode_calib()
    rcvD.get_ver("0")
    #pdb.set_trace()
    b = BurnSwVersion(rcvD)
    b.burn_sw_version()
    rcvD.disconnect()
    rcvD.connect2device('192.168.1.5', 8889)
    rcvD.send_receive_order()
    rcvD.poly_searchmode_calib()
    rcvD.get_ver("0")
    # pdb.set_trace()


