import logging
import pdb
import tkinter.messagebox
import time
import threading
from struct import unpack
import TesterGUI.init_gui as im

from Drivers.Terminal.ReadEthData import ReceiveData
from Tests.all_init import allInitDefinitions


# def get_terminal_packets():
#     FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
#     # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
#     print("receiving ...")
#     rcvD = ReceiveData()
#     rcvD.send_receive_order()
#     for [data, addr] in rcvD.start_receiving():
#         logging.debug(f"data {data[0]} addr {addr}")
#         print(f"data {data} addr {addr}")
#         # logging.info(f"{data[0]}")
#         rcvD.updateFeildsFromInputMsg()
#
#
# if __name__ == "__main__":
#     get_terminal_packets()


class get_terminal_packets(allInitDefinitions):
    def __init__(self):
        self.timer = 10
        self.modemSync_count = 0
        self.modemSync = 0
        self.modemSnr = 0
        self.totPacksT = 0
        self.crcT = 0
        self.dropedT = 0
        self.rx_freq_offset = 0
        # self.config_tester_card_downlink = config_tester_card_downlink
        print("init ...")
        # self.rcvD = ReceiveData()
        self.rcvD.send_receive_order()

    # def get_packets(self, timer=10,get_downlink_snr=False,start_ebno_avg=False):
    #     self.timer = timer
    #     print("receiving ...")
    #     self.modemSync_count = 0
    #     start = time.time()
    #     averaging_ebno_arr = []
    #     # self.config_tester_card_downlink()
    #     for [data, addr] in self.rcvD.start_receiving():
    #         logging.debug(f"data {data[0]} addr {addr}")
    #         print(f"data {data} addr {addr}")
    #         # logging.info(f"{data[0]}")
    #         # self.update_link_params_T()
    #         self.rcvD.updateFeildsFromInputMsg()
    #         if data[0] == 38:
    #             self.strFormats = self.all_strck.strFormats
    #             params_var = unpack(self.strFormats["modemParamMsg"], data)
    #             # print(f'38 modemParamMsg - {params_var}')
    #             # print(f'type(38 modemParamMsg) - {type(params_var)}')
    #             # self.all_strck.modemParamMsg["opcode"] = params_var[0]
    #             self.modemSnr = params_var[1] / 16  # --- textBox_EbN0_Graph
    #             self.rx_freq_offset = params_var[2]
    #             self.modemSync = params_var[3]
    #             # self.all_strck.modemParamMsg["modemEnN0Rem"] = params_var[4]
    #             print(f"self.modemSnr:{self.modemSnr}")
    #             print(f"self.modemSync:{self.modemSync}")
    #             print(f"self.rx_freq_offset:{self.rx_freq_offset}")
    #         if get_downlink_snr:
    #             self.downlink_snr = self.rcvD.all_strck.modemParamMsg['modemSnr']
    #             print(f'rcv_the_packets_hub self.downlink_snr:{self.downlink_snr}')
    #             print(
    #                 f'rcv_the_packets_hub self.rcvD.all_strck.modemParamMsg["modemSnr"]:{self.rcvD.all_strck.modemParamMsg["modemSnr"]}')
    #         self.update_link_params_T()
    #         if start_ebno_avg:
    #             print('her1')
    #             averaging_ebno_arr.append(self.rcvD.all_strck.modemParamMsg['modemSnr'])
    #         end = time.time()
    #         if end - start > float(self.timer):
    #             print(f"start:{start},end:{end},end-start:{end - start}")
    #             break
    #     if start_ebno_avg and get_downlink_snr:
    #         print('her3')
    #         print(f'averaging_ebno_arr:{averaging_ebno_arr}')
    #         print(f'len(averaging_ebno_arr):{len(averaging_ebno_arr)}')
    #         averaged_ebno = sum(averaging_ebno_arr) / len(averaging_ebno_arr)
    #         self.terminal_sync_data = {'modemSync':self.modemSync,'modemSnr':self.modemSnr,
    #                                    'rx_freq_offset':self.rx_freq_offset,'totPacksT':self.totPacksT,
    #                                    'crcT':self.crcT,'dropedT':self.dropedT,'avg_ebno':averaged_ebno,'downlink_snr':self.downlink_snr}
    #     elif start_ebno_avg and not get_downlink_snr:
    #         print('her3')
    #         print(f'averaging_ebno_arr:{averaging_ebno_arr}')
    #         print(f'len(averaging_ebno_arr):{len(averaging_ebno_arr)}')
    #         averaged_ebno = sum(averaging_ebno_arr) / len(averaging_ebno_arr)
    #         self.terminal_sync_data = {'modemSync': self.modemSync, 'modemSnr': self.modemSnr,
    #                                    'rx_freq_offset': self.rx_freq_offset, 'totPacksT': self.totPacksT,
    #                                    'crcT': self.crcT, 'dropedT': self.dropedT,'avg_ebno':averaged_ebno}
    #     elif get_downlink_snr and not start_ebno_avg:
    #         self.terminal_sync_data = {'modemSync': self.modemSync, 'modemSnr': self.modemSnr,
    #                                    'rx_freq_offset': self.rx_freq_offset, 'totPacksT': self.totPacksT,
    #                                    'crcT': self.crcT, 'dropedT': self.dropedT,'downlink_snr':self.downlink_snr}
    #     else:
    #         self.terminal_sync_data = {'modemSync':self.modemSync,'modemSnr':self.modemSnr,
    #                                    'rx_freq_offset':self.rx_freq_offset,'totPacksT':self.totPacksT,
    #                                    'crcT':self.crcT,'dropedT':self.dropedT}
    #     # pdb.set_trace()
    #     return self.terminal_sync_data

    def update_link_params_T(self):
        print(f"update_link_params_T")

        self.totPacksT += self.rcvD.all_strck.dataStatusRepMsg["rcvMsgCnt"]
        if self.totPacksT > 65535:
            self.totPacksT = 0
        print(f"self.totPacksT:{self.totPacksT}")
        self.crcT += self.rcvD.all_strck.dataStatusRepMsg["crcErrCnt"]
        if self.crcT > 65535:
            self.crcT = 0
        self.dropedT += self.rcvD.all_strck.dataStatusRepMsg["dropPackCnt"]
        print(f"self.crcT:{self.crcT}")
        if self.dropedT > 65535:
            self.dropedT = 0
        print(f"self.dropedT:{self.dropedT}")
        print(f"self.totPacksT, self.crcT, self.dropedT : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")


from Tests.all_init import allInitDefinitions


class CheckSwHwPicRegs(allInitDefinitions):
    def __init__(self,rcvD):
        self.rcvD = rcvD
        self.stop_thread = False
        self.pic_reg_1 = 255

    def rcv_the_packets(self):
        ctime = time.time()
        print("thread rcv started...")
        im.logger.log(logging.INFO, "thread rcv started...")
        try:
            start_timer = time.time()
            for [data, addr] in self.rcvD.start_receiving():
                # logging.debug(f"data {data} addr {addr}")
                self.rcvD.updateFeildsFromInputMsg()
                self.update_pic_regs()
                end_timer = time.time()
                print(f"end_timer:{end_timer}")
                print(f"start_timer:{start_timer}")
                print(f"end_timer - start_timer:{end_timer - start_timer}")
                print(f"type end_timer - start_timer:{type(end_timer - start_timer)}")
                print(f'self.pic_reg_1:{self.pic_reg_1}')
                if end_timer - start_timer > 10 or self.pic_reg_1 == 3:
                    print(f'self.pic_reg_12:{self.pic_reg_1}')
                    print(f"STOPED")
                    self.stop_thread = True
                if self.stop_thread:
                    break
        except:
            im.logger.log(logging.WARNING, "wrong version in SD card ! stop and start again")
            # tkinter.messagebox.showerror(title="Automation",
            #                              message="wrong version in SD card ! stop and start again.")

    def update_pic_regs(self):
        if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 1:  # hw
            self.pic_reg_1 = self.rcvD.all_strck.PICReadWriteMsg["data"]

    def send_packets(self):
        time_to_wait = 0.5
        start_timer = time.time()
        while True:
            self.rcvD.send_receive_order()
            self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
            self.all_strck.PICReadWriteMsg["addr"] = 1
            self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            time.sleep(time_to_wait)
            end_timer = time.time()
            if end_timer - start_timer > 10 or self.pic_reg_1 == 3:
                self.stop_thread = True
            if self.stop_thread:
                break

    def check_sw_hw_pic_regs(self):
        self.rcvD.all_strck.PICReadWriteMsg["data"] = 255
        self.stop_thread = False
        print("waiting to recoonect to terminal")
        im.logger.log(logging.INFO, "waiting to recoonect to terminal")
        t5 = threading.Thread(target=self.rcv_the_packets)
        t5.start()
        t6 = threading.Thread(target=self.send_packets)
        t6.start()
        t5.join()
        t6.join()
        # self.stop_thread = True
        print(f'self.pic_reg_1:{self.pic_reg_1}')
        print(f'type(self.pic_reg_1):{type(self.pic_reg_1)}')
        # print(f'could not establish connection to terminal')
        # im.logger.log(logging.INFO, "could not establish connection to terminal")
        return self.pic_reg_1

    def terminal_reconnect(self):
        self.rcvD.send_receive_order()
        time.sleep(0.5)
        self.rcvD.poly_and_enable_status()

    def create_check_sw_hw_pic_regs_class(self):
        from Tests.commFunctions import get_params_file, check_ping_exist
        # print(f'terminal disconnect')
        # pdb.set_trace()
        check_ping_exist(get_params_file()["ips"]["unit_ip"])
        # check_sw_hw_pic_reg = CheckSwHwPicRegs(self.rcvD)
        # res = True
        # check_sw_hw_pic_reg.terminal_reconnect()
        # num_of_times = 0
        # while (check_sw_hw_pic_reg.check_sw_hw_pic_regs() != get_params_file()["pic_regs_info"]['hw_ver']) and (num_of_times < 10):
        #     res = False
        #     print(f"num_of_times rebooting terminal:{num_of_times}")
        #     im.logger.log(logging.WARNING, "rebooting terminal")
        #     from Tests.commFunctions import turn_ps_on
        #     turn_ps_on(0)
        #     time.sleep(3)
        #     turn_ps_on()
        #     # time.sleep(35)
        #     check_sw_hw_pic_reg.terminal_reconnect()
        #     print(f'could not establish connection to terminal')
        #     im.logger.log(logging.INFO, "could not establish connection to terminal")
        #     num_of_times = num_of_times + 1
        #     check_ping_exist(get_params_file()["ips"]["unit_ip"])
        self.rcvD.disconnect()
        self.rcvD.connect2device('192.168.1.5', 8889)
        self.rcvD.send_receive_order()
        self.rcvD.poly_searchmode_calib()
        print(f'connection to terminal established')
        im.logger.log(logging.INFO, "connection to terminal established")
        # from Tests.commFunctions import poly_and_enable_status
        # self.rcvD.send_receive_order()
        # self.rcvD.poly_and_enable_status()
        # self.rcvD.send_receive_order()


# if __name__ == "__main__":
#     create_check_sw_hw_pic_regs_class()
    # from Tests.full_link import full_link
    # fl = full_link()
    # print(f'11111111{fl.config_tester_card_downlink}')
    # print(f'22222222{type(fl.config_tester_card_downlink)}')
    # l = get_terminal_packets(fl.config_tester_card_downlink)
    # l = get_terminal_packets()
    # l.get_packets()