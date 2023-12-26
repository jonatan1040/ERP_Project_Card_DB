import json
import logging
import pathlib
import time

import matplotlib.pyplot as plt

from Drivers.mac_add_assign import mac_management
# from Drivers.testerCardDriver import TestCard
from Drivers.test import get_terminal_packets
import numpy as np
from Tests.commFunctions import *
from Drivers.Terminal.ReadEth import *
from Drivers.Terminal.ReadEthData import *
import tkinter.messagebox
from Tests.all_init import *
import pdb
import datetime

from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file


#
#
# class LinkError(Exception):
#     pass
#
#
class up_link(allInitDefinitions):
    def __init__(self, stOrDy, up_linkStatus, upLinkLbl, id_general, product_type, hw_version, all_strck, rcvD, rcvDH,
                 rcvC):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        # self.hub_att_calib = get_params_file()["tests"][9]["up_link"]["hub_att_calib"]
        self.digital_att_calib = get_params_file()["tests"][9]["up_link"]["digital_att_calib"]
        # self.modemSync = 0,
        # self.modemSnr = 0,
        # self.modemSync_count = 0,
        # print(f"start up_link")
        self.prodType = product_type
        self.freq_tx = get_params_file()["tests"][9]["up_link"]["freq_tx_tested"][0]
        self.freq_rx = get_params_file()["tests"][9]["up_link"]["freq_rx_tested"][0]
<<<<<<< Updated upstream
        # # self.EbNo2Test = get_params_file()["tests"][9]["up_link"]["EbNo_tested"][0]
        self.droped_crc_precentage_from_total = get_params_file()["tests"][9]["up_link"]["droped_crc_precentage_from_total"]
        # self.downlink_rx_freq_offset_limit = get_params_file()["tests"][9]["up_link"]["downlink_rx_freq_offset_limit"]
=======
        self.droped_crc_precentage_from_total = get_params_file()["tests"][9]["up_link"][
            "droped_crc_precentage_from_total"]
>>>>>>> Stashed changes
        self.uplink_rx_freq_offset_limit = get_params_file()["tests"][9]["up_link"]["uplink_rx_freq_offset_limit"]
        # self.hub_att_upper_limit = get_params_file()["tests"][9]["up_link"]["hub_att_upper_limit"]
        # self.hub_att_lower_limit = get_params_file()["tests"][9]["up_link"]["hub_att_lower_limit"]
        self.digital_att_upper_limit = get_params_file()["tests"][9]["up_link"]["digital_att_upper_limit"]
        self.digital_att_lower_limit = get_params_file()["tests"][9]["up_link"]["digital_att_lower_limit"]
        # # self.dacval = get_params_file()["cells"][3]["general_results"]["tcxo_cal"]["val2dac"]
        self.digital_att_calculated = 0
        self.uplink_pass = False
        # self.downlink_pass = False
        self.up_linkStatus = up_linkStatus
        self.upLinkLabl = upLinkLbl
        self.modemSnr_avg = 0
        self.hub_ebno__flag = True
        # self.stop_terminal_thread = False
        # self.stop_hub_thread = False
        # self.start_ebno_avg = False
        # self.start_packet_info = False
        # self.get_uplink_snr = False
        # self.sample_uplink_snr = False
        # self.uplink_snr = 100
        # self.uplink_averaged_ebno = 100
        self.stOrDy = stOrDy
        # self.hwVersion = hw_version
        # self.downlink_snr = 100
        # self.downlink_averaged_ebno = 0
        self.uplink_status = []
        # self.downlink_status = []
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.get_hub_ebno_res = 0
        self.modemSnr = 100
        self.modemEstFreq = 0
        self.modemSync = 0
        self.modemEnN0Rem = 0
        # # self.uplink_snr_sampls = []
        # self.hub_att_calculated = 0
        # self.terminal_is_synced = 0
        self.numOfTry = 0
        # self.ebnoTarget = 0
        # self.cur_att = 80
        # self.dig_temp = 0
        # self.RfTemp_Adr8 = 0
        # self.anoki_temp_tx = 0
        # self.anoki_temp_rx = 0
        # self.ebno_tolimit_find = 1
        self.status = []
        # self.index59 = 0
        # self.dlindx = 0
        self.id_general = id_general
        # self.freq_offset_terminal = 0
        self.digital_att = 0
        # self.rcvD.turn_search_mode()

        # freq definition:
        if product_type == "Ka":
            self.term_tx = 29000
            self.term_rx = 19000
        elif product_type == "Ku":
            self.term_tx = self.freq_tx
            self.term_rx = self.freq_rx
        self.hub_tx = 1370
        self.hub_rx = get_params_file()["tests"][8]["down_link"]["hub_rx"]
        self.hub_rx_ku_downconverter = get_params_file()["tests"][9]["up_link"]["hub_rx_ku_downconverter"]

        # -------------------------db dictionaries-------------------------------------
        # self.up_link_DL_toTerminal_static = {
        #     "_id": self.id_general,
        #     "location": get_tester_db_name(),
        #     "SN": get_serial_number(),
        #     "date": datetime.now(),
        #     "target_EbNo": [],
        #     "EbNo": [],
        #     "Freq_Offset": [],
        #     "sync": [],
        #     "packets_total": [],
        #     "crc": [],
        #     "droped": [],
        #     "HW_att": [],
        #     "dig_Att": [],
        #     "dig_Temp": [],
        #     "Rf_Temp": []
        # }
        #
        # self.up_link_UL_toHub_static = {
        #     "_id": self.id_general,
        #     "location": get_tester_db_name(),
        #     "SN": get_serial_number(),
        #     "date": datetime.now(),
        #     "target_EbNo": [],
        #     "EbNo": [],
        #     "Freq_Offset": [],
        #     "sync": [1],
        #     "packets_total": [],
        #     "crc": [],
        #     "droped": [],
        #     "HW_att": [],
        #     "dig_Att": [],
        #     "dig_Temp": [],
        #     "Rf_Temp": []
        # }

        # self.up_link_DL_toTerminal_dynamic = {
        #     "_id": self.id_general,
        #     "location": get_tester_db_name(),
        #     "SN": get_serial_number(),
        #     "date": datetime.now(),
        #     "status": "null",
        #     # "target_EbNo": [],
        #     "EbNo": [],
        #     "avg_EbNo": [],
        #     "Freq_Offset": [],
        #     "sync": [],
        #     "packets_total": [],
        #     "crc": [],
        #     "droped": [],
        #     "HW_att": [],
        #     "HW_att_calculated":[],
        #     'details': []
        #     # "dig_Att": [],
        #     # "dig_Temp": [],
        #     # "Rf_Temp": [],
        #     # "Rf_anoki_tx": [],
        #     # "Rf_anoki_rx": []
        # }

        self.up_link_UL_toHub_dynamic = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "date": datetime.datetime.now(),
            "status": "null",
            # "target_EbNo": [],
            "EbNo": [],
            "avg_EbNo": [],
            "Freq_Offset": [],
            "sync": [],
            "packets_total": [],
            "crc": [],
            "droped": [],
            # "HW_att": [],
            "dig_Att": [],
            "dig_att_calculated": [],
            'details': []
            # "dig_Temp": [],
            # "Rf_Temp": [],
            # "Rf_anoki_tx": [],
            # "Rf_anoki_rx": []
        }

        # self.cross_poll_test_dict = {
        #     "_id": self.id_general,
        #     "location": get_tester_db_name(),
        #     "SN": get_serial_number(),
        #     'date': datetime.now(),
        #     "Start_date": "16/03/2022 22:00:00 PM",
        #     "freq_left_pol_GHz": [],
        #     "results_left_pol_dbm": [],
        #     "freq_right_pol_GHz": [],
        #     "results_right_pol_dbm": [],
        #     "delta_pwr": [],
        #     "result": [],
        #     "End_date": "16/3/2022 22:00:00 PM"
        # }

<<<<<<< Updated upstream
        # ---------------------------------------------------------------
        # ---------------- Variables of the link ------------------------
        # ---------------------------------------------------------------
        # self.totPacksT = 0
        # self.crcT = 0
        # self.dropedT = 0
        self.totPacksH = 0
        self.crcH = 0
        self.dropedH = 0
        # ---------------------------------------------------------------

        # ConfigHubTxAtt(self.cur_att)
        # self.dsn = self.myAtt.read_sn()
        # while len(self.dsn) < 5:
        #     self.dsn = self.myAtt.read_sn()
        # da = self.read_dig_att()
        #
        # self.cur_digatt = float(da)
        # print(f"cur_digatt is {self.cur_digatt}")
        # im.logger.log(logging.INFO,f"cur_digatt is {self.cur_digatt}")
        # self.deb_i = 0
        # self.ws9.append(["", "full link test"])
        # # connect to both wifi-s: terminal and hub
        # # checkWifi()
        # # connectToHubWifi()
        # time.sleep(3)

        # pingToUUT = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)
        # while pingToUUT == -1:
        #     tkinter.messagebox.showwarning(title="Aotumation", message="check UUT wifi and press ENTER...")
        #     pingToUUT = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)
        #     time.sleep(0.5)
        #
        # print(f"pingToUUT - {pingToUUT}")
        # im.logger.log(logging.DEBUG, f"pingToUUT - {pingToUUT}")
        # logging.info(f"pingToUUT - {pingToUUT}")
        #
        # pingToHUB = CheckPingAllAngles(get_params_file()["ips"]["hub_ip"], 5)
        # while pingToHUB == -1:
        #     tkinter.messagebox.showwarning(title="Aotumation", message="check HUB connection and press ENTER...")
        #     pingToHUB = CheckPingAllAngles(get_params_file()["ips"]["hub_ip"], 5)
        #     time.sleep(0.5)
        #
        # print(f"pingToHUB - {pingToHUB}")
        # im.logger.log(logging.INFO, f"pingToHUB - {pingToHUB}")
        # logging.info(f"pingToHUB - {pingToHUB}")
=======
    def config_tester_card_uplink(self):
        print("config tester card uplink...")
        get_file_debugger().debug(f"config tester card uplink...")
        self.mytestercard.recover_connection()
        if self.prodType == "Ka":
            self.mytestercard.config_ka_downconverter(rfFreq=self.term_tx * 1e6,
                                                      ifFreq=self.hub_rx_ku_downconverter * 1e6 + (
                                                                  self.parameters["downconverter_config"][
                                                                      "symbol_rate"] *
                                                                  self.parameters["downconverter_config"][
                                                                      "spread_factor"] *
                                                                  self.parameters["downconverter_config"][
                                                                      "constant"] * 1000))
            self.rcvD.signal_select()
        elif self.prodType == "Ku":
            self.mytestercard.config_ku_downconverter(rfFreq=self.term_tx * 1e6,
                                                      ifFreq=self.hub_rx_ku_downconverter * 1e6 + (
                                                                  self.parameters["downconverter_config"][
                                                                      "symbol_rate"] *
                                                                  self.parameters["downconverter_config"][
                                                                      "spread_factor"] *
                                                                  self.parameters["downconverter_config"][
                                                                      "constant"] * 1000))
            if self.antena_type == 'dynamic':
                self.rcvD.signal_select()
            elif self.antena_type == 'static':
                self.rcvD.signal_select('00508026c2061d')

    def update_link_params_H(self):
        print(f"update_link_params_H")
        get_file_debugger().debug(f"update_link_params_H")
        start_time = datetime.now()
        time_diff = 0
        while self.totPacksH < 500 and time_diff < 60:
            self.rcvDH.disconnect_reconnect()
            data_packets_status = self.rcvDH.get_hub_data_packets_status()
            print(f'data_packets_status:{data_packets_status}')
            get_file_debugger().debug(f"data_packets_status:{data_packets_status}")
            self.totPacksH += data_packets_status[2]
            self.crcH += data_packets_status[3]
            self.dropedH += data_packets_status[5]
            time_diff = int((datetime.now() - start_time).total_seconds())
            print(f"self.totPacksH, self.crcH, self.dropedH : {self.totPacksH}, {self.crcH}, {self.dropedH}\n")
            get_file_debugger().debug(
                f"self.totPacksH, self.crcH, self.dropedH : {self.totPacksH}, {self.crcH}, {self.dropedH}\n")
        print(f"self.totPacksH, self.crcH, self.dropedH : {self.totPacksH}, {self.crcH}, {self.dropedH}\n")
        get_file_debugger().debug(
            f"self.totPacksH, self.crcH, self.dropedH : {self.totPacksH}, {self.crcH}, {self.dropedH}\n")
>>>>>>> Stashed changes

        # self.rcvD.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_hub_receive_order()
        # time.sleep(0.5)
        # set_cw(0)
        # calib to default -> off
        # turn_tpc_calib(1)
        # turn_lo_calib(1)
        print(f"start time:{datetime.datetime.now().strftime('%d-%m-%Y,%H-%M-%S')}")

    #
    #     def read_dig_att(self):
    #         print(f"read_dig_att")
    #
    #         print(f"dig att sn is: {self.dsn}")
    #         im.logger.log(logging.INFO, f"dig att sn is: {self.dsn}")
    #         da = self.myAtt.get_att()
    #         # if '1' in da:
    #         #     self.myAtt.set_attenuation(40)
    #         # print(f"da is {da} with type {type(da)}")
    #         # logging.log(logging.INFO, f"da is {da} with type {type(da)}")
    #         # index_da = 0
    #         # while 'DAT' in da or self.dsn in da or da == '1' or not self.is_float(da) :
    #         #     time.sleep(1)
    #         #     da = self.myAtt.get_att()
    #         #     print(f"da is {da} with type {type(da)}")
    #         #     logging.log(logging.INFO, f"da is {da} with type {type(da)}")
    #         #     index_da += 1
    #         #     if index_da % 20 == 0:
    #         #         im.logger.log(logging.INFO, f"Trying to get digital att. [value is {da}]")
    #         #
    #         # im.logger.log(logging.INFO, f"digital att. value is {da} with type {type(da)}")
    #         # if float(da) > 60 or float(da) < 0:
    #         #     self.read_dig_att()
    #         # if float(da) == 59:
    #         #     if self.index59 == 0:
    #         #         self.index59 += 1
    #         #         self.read_dig_att()
    #         #     else:
    #         #         self.index59 = 0
    #         self.myAtt.set_attenuation(59)
    #         return da
    #
    #     def is_float(self, text):
    #         # check for nan/infinity etc.
    #         if text.isalpha():
    #             return False
    #         try:
    #             float(text)
    #             return True
    #         except ValueError:
    #             return False
    #
    #     def zero_link_params(self):
    #         self.totPacksT = 0
    #         self.crcT = 0
    #         self.dropedT = 0
    #         self.totPacksH = 0
    #         self.crcH = 0
    #         self.dropedH = 0
    #
    #     def config_hub(self):
    #         print(f"config_hub")
    #
    #         # connectToHubWifi()
    #         # time.sleep(5)
    #         print("configuring hub...")
    #         im.logger.log(logging.INFO, "configuring hub...")
    #         logging.info("configuring hub...")
    #         # for n in range(2):
    #         # ConfigHubRxFreq(self.hub_rx)
    #         # ConfigHubTxFreq(self.hub_tx)
    #         # ConfigHubTxAtt(80.0)
    #         # modemSelCW(1)
    #
    #         config_Hub_modem_rx()
    #         config_Hub_modem_tx()
    #         time.sleep(2)
    #
    #         logging.info("finished configuring hub.")
    #         im.logger.log(logging.INFO, "finished configuring hub.")
    #
    #
    #
    #     def create_downLink(self):
    #         print(f"create_downLink")
    #
    #         # connectToHubWifi()
    #         start_point = 50
    #         self.cur_att = 0
    #         change_tx_state(1)  # making sure that unit tx is off when RX is tested.
    #         # config_Hub_modem_tx()  # sends reset to modem
    #         # time.sleep(0.5)
    #         # config_Hub_modem_rx()  # sends reset to modem
    #
    #         for i in range(start_point, self.cur_att - 10, -10):
    #             print(f"Att i is:{i}")
    #             ConfigHubTxAtt(i)
    #             print(f"HUB att is {i}")
    #             time.sleep(10)
    #             im.logger.log(logging.INFO, f"HUB att is {i}")
    #             logging.info(f"HUB att is {i}")
    #             print(f"self.rcvD.all_strck.modemParamMsg['modemSync']:{self.rcvD.all_strck.modemParamMsg['modemSync']}")
    #             print(f"self.rcvD.all_strck.modemParamMsg['modemSnr']:{self.rcvD.all_strck.modemParamMsg['modemSnr']}")
    #             if self.rcvD.all_strck.modemParamMsg["modemSync"] == 1:
    #                 self.cur_att = i
    #                 print(f"------------------downlink was established------------")
    #                 im.logger.log(logging.INFO, f"----------------downlink was established-------------")
    #                 logging.info(f"---------------downlink was established------------------")
    #                 break
    #
    #         # config_Hub_modem_tx()
    #         # time.sleep(0.5)
    #         # config_Hub_modem_rx()
    #         # time.sleep(0.5)
    #         # config_modem_rx()
    #         # time.sleep(0.5)
    #         # self.rcvD.config_modem_tx()
    #         # if self.prodType == "Ku":
    #         change_tx_state(1)  # making sure that unit tx is off when RX is tested.
    #
    #     def create_uplink(self):
    #         print(f"create_uplink")
    #
    #         self.config_tester_card_uplink()
    #         for i in range(60, -10, -10):
    #             self.myAtt.set_attenuation(float(i))
    #             self.cur_digatt = float(i)
    #             # if i % 4 == 0:
    #             #     print(f"RUDAT Dig atten is {float(i)}")
    #             #     im.logger.log(logging.INFO, f"RUDAT Dig atten is {float(i)} and decreasing...")
    #             #     logging.info(f"RUDAT Dig atten is {float(i)}")
    #             #     # config_Hub_modem_tx()
    #             #     # config_Hub_modem_tx()
    #             #     time.sleep(2)
    #             time.sleep(1)
    #             if self.modemSync == 1:
    #                 print(f"--------------uplink was established----------------")
    #                 im.logger.log(logging.INFO, f"------------uplink was established----------------")
    #                 logging.info(f"----------------uplink was established--------------------")
    #                 break
    #         time.sleep(3)
    #
    #     def config_uut_ka(self):
    #         print(f"config_uut_ka")
    #
    #         # Config the UUT Terminal :
    #         im.logger.log(logging.INFO, "Configuring terminal...")
    #         turn_fn_calib()
    #         dynamic_antenna(rxtx=0, leftright=1, freq=self.term_rx, verShift=0, horShift=0)
    #         config_modem_rx()  # sends reset to modem
    #         self.rcvD.config_modem_tx()  # sends reset to modem
    #         self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
    #         time.sleep(0.1)
    #         self.sdm.send_the_message("Admv4420FreqMsg", self.all_strck.Admv4420FreqMsg)
    #         time.sleep(0.1)
    #         self.sdm.send_the_message("clkDacMsg", self.all_strck.clkDacMsg)
    #         time.sleep(0.1)
    #
    #     def create_link(self):
    #         print(f"create_link")
    #
    #         # ------------------------------------------------------
    #         # ----------- create Downlink (UUT RX)------------------
    #         # ------------------------------------------------------
    #         self.myAtt.set_attenuation(59.0)
    #         print(f"dig att is {self.read_dig_att()}")
    #         self.config_hub()
    #
    #         self.configTesterCard()
    #
    #         self.config_uut_ka()
    #
    #         freq_tx = self.term_tx
    #         freq_rx = self.term_rx
    #         self.all_strck.Lmx2592FreqMsg["val"] = freq_tx
    #         self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
    #         time.sleep(0.1)
    #
    #         self.all_strck.Admv4420FreqMsg["rfFreq"] = freq_rx
    #         self.sdm.send_the_message("Admv4420FreqMsg", self.all_strck.Admv4420FreqMsg)
    #         time.sleep(0.1)
    #
    #         print(f"configuring dacval: {self.dacval}")
    #         im.logger.log(logging.INFO, f"configuring dacval: {self.dacval}")
    #         for n in range(2):
    #             self.all_strck.clkDacMsg["val"] = self.dacval
    #             self.sdm.send_the_message("clkDacMsg", self.all_strck.clkDacMsg)
    #             time.sleep(0.1)
    #
    #         # change_tx_state(2) - will happen automatically if downlink will be established
    #
    #         time.sleep(0.1)
    #         # read status of link in RX:
    #         pingToUUT = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)
    #         while pingToUUT == -1:
    #             tk.messagebox.showwarning(title="Automation", message="check UUT wifi and press ENTER...")
    #             pingToUUT = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)
    #             self.config_uut_ka()
    #
    #         print(f"pingToUUT - {pingToUUT}")
    #         im.logger.log(logging.INFO, f"pingToUUT - {pingToUUT}")
    #         logging.info(f"pingToUUT - {pingToUUT}")
    #
    #         self.stop_terminal_thread = False
    #         t1 = threading.Thread(target=self.rcv_the_packets_terminal)
    #         t1.start()
    #         t2 = threading.Thread(target=self.send_packets_tereminal)
    #         t2.start()
    #         time.sleep(20)
    #         print("trying to establish downlink...")
    #         im.logger.log(logging.INFO, f"trying to establish downlink...")
    #         self.rcvD.config_modem_tx()
    #         config_modem_rx()
    #         self.create_downLink()
    #         time.sleep(20)  # updating modemParamMsg["modemSync"]
    #         if self.rcvD.all_strck.modemParamMsg["modemSync"] != 1 and self.dlindx == 0:
    #             print("failed to establish downlink, trying again...")
    #             im.logger.log(logging.INFO, f"failed to establish downlink, trying again...")
    #             self.dlindx += 1
    #             # self.reboot_units()
    #             self.create_link()
    #         time.sleep(20)  # updating modemParamMsg["modemSync"]
    #         if self.rcvD.all_strck.modemParamMsg["modemSync"] != 1:
    #             raise LinkError('failed to establish downlink, check the unit.')
    #         self.stop_terminal_thread = True
    #         t1.join()
    #         t2.join()
    #
    #         config_modem_rx()
    #         self.rcvD.config_modem_tx()
    #         self.all_strck.Lmx2592FreqMsg["val"] = freq_tx
    #         self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
    #
    #         # -----------------------------------------------------
    #         # ----------- create Uplink (UUT TX) ------------------
    #         # -----------------------------------------------------
    #         # self.create_uplink()
    #
    #         # self.configTesterCard()
    #
    #         # read status of link in TX:
    #         # connectToHubWifi()
    #         time.sleep(1)
    #         dynamic_antenna(rxtx=4, leftright=1, freq=self.term_tx, verShift=0, horShift=0)
    #         pingToHUB = CheckPingAllAngles(get_params_file()["ips"]["hub_ip"], 5)
    #         while pingToHUB == -1:
    #             # connectToHubWifi()
    #             pingToHUB = CheckPingAllAngles(get_params_file()["ips"]["hub_ip"], 5)
    #             self.config_hub()
    #
    #         print(f"pingToHUB - {pingToHUB}")
    #         im.logger.log(logging.INFO, f"pingToHUB - {pingToHUB}")
    #         logging.info(f"ping - {pingToHUB}")
    #         self.stop_hub_thread = False
    #         t2 = threading.Thread(target=self.rcv_the_packets_hub)
    #         t2.start()
    #         t3 = threading.Thread(target=self.send_packets_hub)
    #         t3.start()
    #         time.sleep(20)
    #         print("trying to establish uplink...")
    #         im.logger.log(logging.INFO, f"trying to establish uplink...")
    #         config_Hub_modem_tx()
    #         config_Hub_modem_tx()
    #         self.create_uplink()
    #         time.sleep(20)  # updating modemParamMsg["modemSync"]
    #         if self.modemSync != 1:
    #             print("failed to establish uplink, trying again...")
    #             im.logger.log(logging.INFO, f"failed to establish uplink, trying again...")
    #             config_Hub_modem_tx()
    #             config_Hub_modem_tx()
    #             self.create_uplink()
    #         time.sleep(20) # updating modemParamMsg["modemSync"]
    #         if self.modemSync != 1:
    #             raise LinkError('failed to establish uplink, check the unit.')
    #         self.stop_hub_thread = True
    #         t2.join()
    #         t3.join()
    #
    # self.times=0

    # def create_downlink_ku(self):
    #     print(f"create_downlink_ku")
    #
    #     # ------------------------------------------------------
    #     # ----------- create Downlink (UUT RX)------------------
    #     # ------------------------------------------------------
    #
    #     # self.config_hub() # hub mini catalina card
    #
    #     # print("this is for benny")
    #     # time.sleep(180)
    #     dynamic_antenna(rxtx=0, leftright=1, freq=self.freq_rx, verShift=0, horShift=0)
    #     dynamic_antenna(rxtx=4, leftright=0, freq=self.freq_tx, verShift=0, horShift=0)
    #
    #     config_modem_rx()
    #     self.rcvD.config_modem_tx()
    #     config_Hub_modem_rx()
    #     config_Hub_modem_tx()
    #
    #     # Config the UUT Terminal :
    #     turn_fn_calib(0)  # disable fnpll
    #     turn_tpc_calib(0)  # disable tpc
    #     turn_lo_calib(0)  # disable lo
    #     change_tx_state(0)  # change it from save to off
    #     # print(f"before config_modem_rx")
    #     #
    #     # config_modem_rx()  # sends reset to modem
    #     # self.rcvD.config_modem_tx()  # sends reset to modem
    #     # print(f"after config_modem_rx")
    #     #
    #
    #     # freq_tx = self.term_tx
    #     freq_rx = self.term_rx
    #     # self.all_strck.Lmx2592FreqMsg["val"] = freq_tx
    #     # self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
    #     # time.sleep(0.1)
    #
    #     self.all_strck.Admv4420FreqMsg["rfFreq"] = freq_rx
    #     self.sdm.send_the_message("Admv4420FreqMsg", self.all_strck.Admv4420FreqMsg)
    #     time.sleep(0.1)
    #
    #     ConfigHubRxFreq(self.hub_rx)
    #     ConfigHubTxFreq(self.hub_tx)
    #     self.myAtt.set_attenuation(60.0)
    #     # print(f"dig att is {self.read_dig_att()}")
    #
    #     ConfigHubTxAtt(80.0)
    #
    #     self.config_tester_card_downlink()  # updownconverter emulator
    #     #
    #
    #     # t1 = threading.Thread(target=self.rcv_the_packets_terminal)
    #     # t1.start()
    #     # t1.join()
    #     #
    #     print("t1.start()")
    #     start = time.time()
    #     for self.hub_att in range(60, -10, -10):
    #         self.rcvD.send_receive_order()
    #         # self.stop_terminal_thread = False
    #         print(f"self.modemSync:{self.modemSync}")
    #         print(f"hub att is: {self.hub_att}")
    #         ConfigHubTxAtt(self.hub_att)
    #         config_Hub_modem_tx()
    #         config_modem_rx()
    #         # pdb.set_trace()
    #
    #         self.get_terminal_packets = get_terminal_packets()
    #         self.terminal_sync_data = self.get_terminal_packets.get_packets(timer=40)
    #         print(f"self.terminal_sync_data:{self.terminal_sync_data}")
    #         # pdb.set_trace()
    #         # self.rcv_the_packets_terminal(timer=40)
    #         #
    #         if self.terminal_sync_data['modemSync'] == 1:
    #             end = time.time()
    #             print(f"start333333333:{start},end:{end},end-start:{end - start}")
    #             print(
    #                 f"modemSync is: {self.terminal_sync_data['modemSync']} and EBNO is: {self.terminal_sync_data['modemSnr']}")
    #             print(
    #                 f"self.hub_att + self.terminal_sync_data['modemSnr2]:{self.hub_att, self.terminal_sync_data['modemSnr']}")
    #             print(f"self.terminal_sync_data['modemSnr2:{self.terminal_sync_data['modemSnr']}")
    #             print(
    #                 f"self.terminal_is_synced 2:{self.terminal_sync_data['modemSync']}")
    #             # self.rcvD.all_strck.modemParamMsg["modemSnr"]:
    #             times = 0
    #             while self.terminal_sync_data['modemSnr'] > 1 or -1 > self.terminal_sync_data[
    #                 'modemSnr']:  # and times < 6:
    #             # while 0<self.terminal_sync_data['modemSnr']<1 :
    #                 times += 1
    #                 print(f"got you: {self.terminal_sync_data['modemSync']}")
    #                 print(f"got you2: {self.terminal_sync_data['modemSnr']}")
    #                 print(
    #                     f"self.terminal_sync_data['modemSnr3:{self.terminal_sync_data['modemSnr']}")
    #                 print(
    #                     f"self.hub_att + self.terminal_sync_data['modemSnr3]:{self.hub_att, self.terminal_sync_data['modemSnr']}")
    #                 print(f"hub att2: {self.hub_att}")
    #                 print(
    #                     f"self.hub_att + self.terminal_sync_data['modemSnr3:{self.hub_att, self.terminal_sync_data['modemSnr']}")
    #                 # pdb.set_trace()
    #                 self.hub_att = self.hub_att + self.terminal_sync_data['modemSnr']
    #                 print(f"hub att3: {self.hub_att}")
    #                 ConfigHubTxAtt(self.hub_att)
    #                 config_Hub_modem_tx()
    #                 config_modem_rx()
    #                 # pdb.set_trace()
    #                 # self.rcvD.closeSock()
    #                 self.rcvD.send_receive_order()
    #                 self.get_downlink_snr = True
    #                 self.terminal_sync_data = self.get_terminal_packets.get_packets(timer=40,get_downlink_snr=self.get_downlink_snr,start_ebno_avg=self.start_ebno_avg)
    #                 self.downlink_snr = self.terminal_sync_data['downlink_snr']
    #                 self.get_downlink_snr = False
    #                 print(f"self.terminal_sync_data: {self.terminal_sync_data}")
    #         print('before')
    #         print(f"hub att4: {self.hub_att}")
    #         # pdb.set_trace()
    #         if self.terminal_sync_data['modemSync'] == 1 and -1 < self.downlink_snr < 1:
    #         # if self.terminal_sync_data['modemSync'] == 1 and 0 < self.downlink_snr < 1:
    #             self.start_ebno_avg = True
    #             self.terminal_sync_data = self.get_terminal_packets.get_packets(timer=40,get_downlink_snr=self.get_downlink_snr,start_ebno_avg=self.start_ebno_avg)
    #             self.downlink_averaged_ebno = self.terminal_sync_data['avg_ebno']
    #             print(f'self.downlink_averaged_ebno2: {self.downlink_averaged_ebno}')
    #             self.start_ebno_avg = False
    #             # pdb.set_trace()
    #             self.hub_att_calculated = self.hub_att + self.downlink_averaged_ebno + self.hub_att_calib
    #             print(f'self.hub_att_calculated: {self.hub_att_calculated}')
    #
    #             if abs(self.terminal_sync_data['rx_freq_offset']) < self.downlink_rx_freq_offset_limit and \
    #             self.terminal_sync_data['totPacksT'] * self.droped_crc_precentage_from_total / 100 > \
    #             self.terminal_sync_data['crcT'] and self.terminal_sync_data[
    #         'totPacksT'] * self.droped_crc_precentage_from_total / 100 > self.terminal_sync_data[
    #         'dropedT'] and self.hub_att_lower_limit <= self.hub_att_calculated <= self.hub_att_upper_limit:
    #                 print(f"hub fixed: {self.hub_att}")
    #                 print(f"self.terminal_sync_data['rx_freq_offset']:{self.terminal_sync_data['rx_freq_offset']}")
    #                 print(
    #                     f"type(self.terminal_sync_data['rx_freq_offset']):{type(self.terminal_sync_data['rx_freq_offset'])}")
    #                 print(
    #                     f"self.terminal_sync_data['totPacksT']: {self.terminal_sync_data['totPacksT']}, self.terminal_sync_data['crcT']: {self.terminal_sync_data['crcT']}, self.terminal_sync_data['dropedT']: {self.terminal_sync_data['dropedT']}")
    #                 print(f"------------DOWNLINK ESTABLISHED--------------- "
    #                       f"modemSync is: {self.terminal_sync_data['modemSync']} , modemSnr  is: {self.terminal_sync_data['modemSnr']}, Ebno is: {self.downlink_snr},avg Ebno is: {self.downlink_averaged_ebno},hub_att_calculated is: {self.hub_att_calculated}, att is: {self.hub_att}, terminal freq offset is: {self.terminal_sync_data['rx_freq_offset']}, self.terminal_sync_data['totPacksT']: {self.terminal_sync_data['totPacksT']}, self.terminal_sync_data['crcT']: {self.terminal_sync_data['crcT']}, self.terminal_sync_data['dropedT']: {self.terminal_sync_data['dropedT']}")
    #                 im.logger.log(logging.INFO, f"------------DOWNLINK ESTABLISHED--------------- "
    #                                             f"modemSync is: {self.terminal_sync_data['modemSync']} , modemSnr  is: {self.terminal_sync_data['modemSnr']}, Ebno is: {self.downlink_snr},avg Ebno is: {self.downlink_averaged_ebno} , hub_att_calculated is: {self.hub_att_calculated},att is: {self.hub_att}, terminal freq offset is: {self.terminal_sync_data['rx_freq_offset']}, self.terminal_sync_data['totPacksT']: {self.terminal_sync_data['totPacksT']}, self.terminal_sync_data['crcT']: {self.terminal_sync_data['crcT']}, self.terminal_sync_data['dropedT']: {self.terminal_sync_data['dropedT']}")
    #                 # self.status.append(f"DOWNLINK ESTABLISHED SUCCESSFULLY")
    #                 self.downlink_pass = True
    #                 # pdb.set_trace()
    #             print('break')
    #             break
    #         # if self.downlink_pass:
            #     print('break2')
            #     break
        # pdb.set_trace()

        # elif self.modemSync == 0 or not -1 < self.modemSnr < 1 and self.times<3:
        #     print(f"retries downlink {3 -self.times} more times")
        #     im.logger.log(logging.INFO, f"retries downlink {3 -self.times} more times")
        #     self.times += 1
        #     self.create_downlink_ku()
        # else:
        #     print(f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
        #           f"modemSync end is: {self.rcvD.all_strck.modemParamMsg['modemSync']} and EBNO end is: {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
        #     im.logger.log(logging.INFO, f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
        #                                 f"modemSync end is: {self.rcvD.all_strck.modemParamMsg['modemSync']} and EBNO end is: {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
        #     break

        # print(f"hub att5: {self.hub_att}")
        # change_tx_state(0)  # off not save
        #
        # # self.rcvD.config_modem_tx()
        # # config_Hub_modem_rx()
        # #
        # # ConfigHubTxAtt(80.0)
        # # config_Hub_modem_tx()
        # # config_modem_rx()
        # # change_tx_state(0) #off not save
        #
        #     # change_tx_state(0)  # off not save
        #
        #
        #
        #     # self.rcvD.config_modem_tx()
        #     # config_modem_rx()
        #
        #     # print(f"configuring dacval: {self.dacval}")
        #     # im.logger.log(logging.INFO, f"configuring dacval: {self.dacval}")
        #     # for n in range(2):
        #     #     self.all_strck.clkDacMsg["val"] = self.dacval
        #     #     self.sdm.send_the_message("clkDacMsg", self.all_strck.clkDacMsg)
        #     #     time.sleep(0.1)
        #
        #     # change_tx_state(2) #- will happen automatically if downlink will be established
        #
        #     # time.sleep(0.1)
        #     # read status of link in RX:
        #     # pingToUUT = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)
        #     # while pingToUUT == -1:
        #     #     tk.messagebox.showwarning(title="Automation", message="check UUT wifi and press ENTER...")
        #     #     pingToUUT = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)
        #
        #     # print(f"pingToUUT - {pingToUUT}")
        #     # im.logger.log(logging.INFO, f"pingToUUT - {pingToUUT}")
        #     # logging.info(f"pingToUUT - {pingToUUT}")
        #     self.stop_terminal_thread = False
        #     # print("before threads")
        #     t1 = threading.Thread(target=self.rcv_the_packets_terminal)
        #     t1.start()
        #     print("t1.start()")
        #     # t2 = threading.Thread(target=self.send_packets_tereminal)
        #     # t2.start()
        #     # print("t2.start()")
        #     # self.config_tester_card_downlink()
        #     print("trying to establish downlink...")
        #     im.logger.log(logging.INFO, f"trying to establish downlink...")
        #     # self.rcvD.config_modem_tx()
        #     # config_modem_rx()
        #     self.create_downLink()
        #     time.sleep(20)  # updating modemParamMsg["modemSync"]
        #     print(f"self.rcvD.all_strck.modemParamMsg['modemSync']1: {self.rcvD.all_strck.modemParamMsg['modemSync']}")
        #     if self.rcvD.all_strck.modemParamMsg["modemSync"] != 1 and self.dlindx == 0:
        #         print("failed to establish downlink, trying again...")
        #         im.logger.log(logging.INFO, f"failed to establish downlink, trying again...")
        #         self.dlindx += 1
        #     #   self.reboot_units()
        #         self.create_downlink_ku()
        #     time.sleep(20)  # updating modemParamMsg["modemSync"]
        #
        #     # if self.rcvD.all_strck.modemParamMsg["modemSync"] != 1:
        #     #     raise LinkError('failed to establish downlink, check the unit.')
        #     self.stop_terminal_thread = True
        #     t1.join()
        #     print(f"finished rcv_the_packets_terminal thread")
        #     #
        #     # t2.join()
        #
        #     # config_modem_rx()
        #     # self.rcvD.config_modem_tx()
        #     # self.all_strck.Lmx2592FreqMsg["val"] = freq_tx
        #     # self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)

    def create_uplink_ku(self):
        print(f"create_uplink_ku")
        # pdb.set_trace()
        self.rcvD.disconnect()
        self.rcvD.connect2device('192.168.1.5', 8889)
        self.rcvD.send_receive_order()
        self.rcvD.poly_searchmode_calib()
        self.all_strck.MxFEAxiRegMsg["addr"] = 0x6e
        self.all_strck.MxFEAxiRegMsg["data"] = 0
        self.rcvD.send_MxFEAxiRegMsg()
        self.rcvD.dynamic_antenna(rxtx=0, leftright=1, freq=self.freq_rx, verShift=0, horShift=0)
        self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.freq_tx, verShift=0, horShift=0)
        self.rcvD.config_modem_rx()
        self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
        self.all_strck.modemConfigMsg_v2["symRate"] = 22
        self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
        self.rcvD.config_modem_tx()
        self.all_strck.setFnPllCalib["data"] = 0
        self.rcvD.turn_fn_calib()  # disable fnpll
        self.rcvD.turn_tpc_calib(0)  # disable tpc
        self.rcvD.turn_lo_calib(0)  # disable lo
        self.rcvD.turn_rx_off()  # rx off
        freq_tx = self.term_tx
        self.all_strck.Lmx2592FreqMsg["val"] = freq_tx
        self.rcvD.send_lmx2592()
        time.sleep(0.1)
        self.config_tester_card_uplink()
        config_Hub_modem_rx(self.rcvDH, self.all_strck)
<<<<<<< Updated upstream
        self.myAtt.set_attenuation(60.0)
        ConfigHubTxAtt(self.rcvC,self.all_strck,float(89))
=======
        ConfigHubTxAtt(self.rcvC, self.all_strck, float(89))
>>>>>>> Stashed changes
        ConfigHubRxFreq(self.rcvC, self.all_strck, self.hub_rx)
        ConfigHubTxFreq(self.rcvC, self.all_strck, self.hub_tx)
        self.rcvD.set_TPC(11)  #[0x122a, 0x7d0]
        self.rcvD.change_tx_state(2)
        self.rcvD.check_tx_state()
        # self.create_uplink_ku()
        # pdb.set_trace()

        for self.digital_att in range(30, -10, -10):
            # self.stop_terminal_thread = False
            print(f"self.digital_att: {self.digital_att}")
            print(
                f"self.modemSync11:{self.modemSync}")
            # if self.modemSync != 1:
            self.myAtt.set_attenuation(float(self.digital_att))
            # self.rcvD.config_modem_tx()
            # config_Hub_modem_rx(self.rcvDH,self.all_strck)
            # pdb.set_trace()
            # self.rcvDH.send_hub_receive_order()
            # time.sleep(0.1)
            # self.rcvDH.send_receive_order()
            # self.sample_uplink_snr = True
            # pdb.set_trace()

<<<<<<< Updated upstream
            # self.rcv_the_packets_hub()
            self.rcvDH.disconnect()
            self.rcvDH.hub_connect_socket('192.168.1.35', 8889)
            self.rcvDH.hub_send_receive_order() #arm
            # self.rcvC.disconnect()
            # self.rcvC.catalina_connect_socket('192.168.1.35', 8888)
            # self.rcvC.send_hub_receive_order()  # catlina
            self.rcvD.change_tx_state(2)
            self.rcvD.check_tx_state()
            time.sleep(1)
            self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
            # time.sleep(2)
            # pdb.set_trace()
            # count = 0
            # while count < 10:
            #     self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
            #     count = count + 1
            self.modemSnr = self.get_hub_ebno_res[1]
            self.modemEstFreq = self.get_hub_ebno_res[2]
            self.modemSync = self.get_hub_ebno_res[3]
            self.modemEnN0Rem = self.get_hub_ebno_res[4]
            print(f"self.modemSnr:{self.modemSnr}")
            print(f"self.modemEstFreq:{self.modemEstFreq}")
            print(f"self.modemSync:{self.modemSync}")
            print(f"self.modemEnN0Rem:{self.modemEnN0Rem}")
            # self.rcvDH.get_hub_data_packets_status()
            # self.sample_uplink_snr = False
            # pdb.set_trace()
            print(f"self.modemSnr:{self.modemSnr}")
            print(
                f"self.modemSync:{self.modemSync}")
            # pdb.set_trace()
            if self.modemSync == 1:
                print(
                    f"modemSync is: {self.modemSync} and EBNO is: {self.modemSnr}")
                print(
                    f"digital_att1.5 + self.modemSnr2:{self.digital_att, self.modemSnr}")
                print(
                    f"self.modemSnr2:{self.modemSnr}")
                print(
                    f"self.modemSync2:{self.modemSync}")
                while self.modemSnr > 1 or -1 > self.modemSnr:
                    if 0 <= self.digital_att <= 30:  # and times < 6:
                        # times += 1
                        print(f"self.modemSnr3:{self.modemSnr}")
                        print(f"digital_att2 + self.modemSnr3:{self.digital_att, self.modemSnr}")
                        print(f"digital_att2: {float(self.digital_att + self.modemSnr)}")
                        print(f"digital_att2 + self.modemSnr3:{self.digital_att, self.modemSnr}")
                        print(f"digital_att3:{self.digital_att}")
                        self.digital_att += self.modemSnr
                        print(f"digital_att4:{self.digital_att}")
                        self.myAtt.set_attenuation(float(self.digital_att))
                        self.rcvDH.disconnect()
                        self.rcvDH.hub_connect_socket('192.168.1.35', 8889)
                        self.rcvDH.hub_send_receive_order()  # arm
                        # time.sleep(2)
                        # count = 0
                        # while count < 10:
                        self.rcvD.change_tx_state(2)
                        self.rcvD.check_tx_state()
                        time.sleep(1)
                        self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                        #     count = count + 1
                        self.modemSnr = self.get_hub_ebno_res[1]
                        self.modemEstFreq = self.get_hub_ebno_res[2]
                        self.modemSync = self.get_hub_ebno_res[3]
                        self.modemEnN0Rem = self.get_hub_ebno_res[4]
                        print(f"self.modemSnr1:{self.modemSnr}")
                        print(f"self.modemEstFreq1:{self.modemEstFreq}")
                        print(f"self.modemSync1:{self.modemSync}")
                        print(f"self.modemEnN0Rem1:{self.modemEnN0Rem}")

                    else:
                        print(f"self.modemSnr8:{self.modemSnr}")
                        # pdb.set_trace()
                        break
            print(f"digital_att3: {self.digital_att}")
            # print(f'uplink self.uplink_snr2:{self.uplink_snr}')
            print(f"uplink self.modemSnrself.uplink_snr2:{self.modemSnr}")
            # self.uplink_snr = self.modemSnr
            # print(f'uplink self.uplink_snr3:{self.uplink_snr}')
            self.myAtt.reconnect()
            self.digital_att = float(self.myAtt.get_att())
            # self.digital_att = float(self.digital_att)
            print(f"digital_att222:{self.digital_att}")
            print(f"digital_att222:{type(self.digital_att)}")

            print(f"self.digit_att2: {self.digital_att}")
            if self.modemSync == 1 and -1 < self.modemSnr < 1:
                print(f"self.modemSnrself.uplink_snr21:{self.modemSnr}")
                count = 0
                while self.hub_ebno__flag:
                    self.rcvD.change_tx_state(2)
                    self.rcvD.check_tx_state()
                    time.sleep(1)
                    self.modemSnr_avg = self.modemSnr_avg+self.rcvDH.get_hub_ebno()[1]
                    count += 1
                    if count > 10:
                        self.hub_ebno__flag = False
                self.modemSnr_avg = self.modemSnr_avg/10
                self.digital_att_calculated = float(self.digital_att) + self.digital_att_calib - self.modemSnr_avg
                print(f'self.digital_att_calculated: {self.digital_att_calculated}')
                self.update_link_params_H()
                if abs(self.modemEstFreq) < self.uplink_rx_freq_offset_limit and \
                        self.totPacksH * self.droped_crc_precentage_from_total / 100 > self.crcH \
                        and self.totPacksH * self.droped_crc_precentage_from_total / 100 > self.dropedH and \
                        self.digital_att_lower_limit <= self.digital_att_calculated <= self.digital_att_upper_limit:
                    print(f"digital fixed: {self.digital_att}")
                    print(f"self.modemEstFreq:{self.modemEstFreq}")
                    print(f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                    print(f"------------UPLINK ESTABLISHED--------------- "
                          f"modemSync is: {self.modemSync},modemSnr is: {self.modemSnr} ,modemSnr_avg is: {self.modemSnr_avg}, freq offset is: {self.modemEstFreq}, digital_att_calculated is: {self.digital_att_calculated}, att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                    im.logger.log(logging.INFO, f"------------UPLINK ESTABLISHED--------------- "
                                                f"modemSync is: {self.modemSync},modemSnr is: {self.modemSnr}, "
                                                f"modemSnr_avg is: {self.modemSnr_avg}, freq offset is: "
                                                f"{self.modemEstFreq}, digital_att_calculated is: "
                                                f"{self.digital_att_calculated}, att is: {self.digital_att}, "
                                                f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, "
                                                f"self.dropedH: {self.dropedH}")
                    self.uplink_pass = True
                print('break2')
                break
            print(
                f"self.modemEstFreq:{self.modemEstFreq}")
            print(f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
            print(f"digital_att1: {self.digital_att}")
            print(f"self.digit_att2: {self.digital_att_calculated}")

    #     self.config_hub()
    #     self.config_tester_card_uplink()
    #     time.sleep(1)
    #     turn_rx_off()
    #     change_tx_state(2)
    #     dynamic_antenna(rxtx=4, leftright=1, freq=self.term_tx, verShift=0, horShift=0)
    #
    #     freq_tx = self.term_tx
    #     freq_rx = self.term_rx
    #     self.all_strck.Lmx2592FreqMsg["val"] = freq_tx
    #     self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
    #     time.sleep(0.1)
    #
    #     self.all_strck.Admv4420FreqMsg["rfFreq"] = freq_rx
    #     self.sdm.send_the_message("Admv4420FreqMsg", self.all_strck.Admv4420FreqMsg)
    #     time.sleep(0.1)
    #     self.rcvD.config_modem_tx()
    #     config_modem_rx()
    #     config_Hub_modem_tx()
    #     config_Hub_modem_rx()
    #
    #     # pingToHUB = CheckPingAllAngles(get_params_file()["ips"]["hub_ip"], 5)
    #     # while pingToHUB == -1:
    #     #     # connectToHubWifi()
    #     #     pingToHUB = CheckPingAllAngles(get_params_file()["ips"]["hub_ip"], 5)
    #     #
    #     # print(f"pingToHUB - {pingToHUB}")
    #     # im.logger.log(logging.INFO, f"pingToHUB - {pingToHUB}")
    #     # logging.info(f"ping - {pingToHUB}")
    #     #
    #     self.stop_hub_thread = False
    #     t2 = threading.Thread(target=self.rcv_the_packets_hub)
    #     t2.start()
    #     # t3 = threading.Thread(target=self.send_packets_hub)
    #     # t3.start()
    #     time.sleep(20)
    #     print("trying to establish uplink...")
    #     im.logger.log(logging.INFO, f"trying to establish uplink...")
    #     config_Hub_modem_tx()
    #     config_Hub_modem_rx()
    #
    #     self.create_uplink()
    #     time.sleep(20)  # updating modemParamMsg["modemSync"]
    #     if self.modemSync != 1:
    #         print("failed to establish uplink, trying again...")
    #         im.logger.log(logging.INFO, f"failed to establish uplink, trying again...")
    #         config_Hub_modem_tx()
    #         config_Hub_modem_tx()
    #         self.create_uplink()
    #     time.sleep(20)  # updating modemParamMsg["modemSync"]
    #     if self.modemSync != 1:
    #         raise LinkError('failed to establish uplink, check the unit.')
    #     self.stop_hub_thread = True
    #     t2.join()
    #     # t3.join()
    #
    def config_tester_card_uplink(self):
        print(f"config_tester_card_uplink")

        # reset_tester_card()

        print("config tester card uplink...")
        im.logger.log(logging.INFO, "config tester card uplink...")
        self.mytestercard.recover_connection()
        # self.mytestercard.turn_on_amp_to_sa()

        # if self.prodType == "Ka":
        #     self.mytestercard.config_upconverter(rfFreq=self.term_rx * 1e6, ifFreq=self.hub_tx * 1e6)
        #     time.sleep(5)
        #     self.config_card_att(self.cur_att)
        #     time.sleep(0.5)
        #     self.mytestercard.config_ka_downconverter(rfFreq=self.term_tx * 1e6, ifFreq=self.hub_rx * 1e6)
        # self.prodType == "Ku":
        self.mytestercard.config_ku_downconverter(rfFreq=self.term_tx * 1e6, ifFreq=self.hub_rx_ku_downconverter * 1e6)

        # time.sleep(5)

    # def config_tester_card_downlink(self):
    #     print(f"config_tester_card_downlink")
    #
    #     # reset_tester_card()
    #     print("config tester card downlink...")
    #     im.logger.log(logging.INFO, "config tester card downlink...")
    #     self.mytestercard.recover_connection()
    #     # self.mytestercard.turn_on_amp_to_sa()
    #     # time.sleep(1)
    #     self.mytestercard.set_upConverterATT1(0)
    #     time.sleep(0.5)
    #     self.mytestercard.set_upConverterATT2(0)
    #     # time.sleep(1)
    #     time.sleep(0.5)
    #     self.mytestercard.config_upconverter(rfFreq=self.term_rx * 1e6, ifFreq=self.hub_tx * 1e6)

    #     def configTesterCard(self):
    #         print(f"configTesterCard")
    #
    #         reset_tester_card()
    #         print("config tester card ...")
    #         im.logger.log(logging.INFO, "config tester card ...")
    #         self.mytestercard.recover_connection()
    #         self.mytestercard.turn_on_amp_to_sa()
    #         time.sleep(1)
    #         self.mytestercard.config_upconverter(rfFreq=self.term_rx * 1e6, ifFreq=self.hub_tx * 1e6)
    #         time.sleep(5)
    #         self.mytestercard.set_upConverterATT1(30)
    #         time.sleep(1)
    #         self.mytestercard.set_upConverterATT2(0)
    #         time.sleep(1)
    #         # self.mytestercard.recover_connection()
    #
    #         if self.prodType == "Ka":
    #             self.mytestercard.config_ka_downconverter(rfFreq=self.term_tx * 1e6, ifFreq=self.hub_rx * 1e6)
    #         elif self.prodType == "Ku":
    #             self.mytestercard.config_ku_downconverter(rfFreq=self.term_tx * 1e6, ifFreq=self.hub_rx * 1e6)
    #         time.sleep(10)
    #
    # def rcv_the_packets_terminal(self, timer=5):
    #     print(f"rcv_the_packets_terminal")
    #     print("receiving terminal ...")
    #     im.logger.log(logging.DEBUG, "receiving terminal ...")
    #     logging.info("receiving terminal ...")
    #     # self.rcvD.send_receive_order()
    #     # time.sleep(0.1)
    #     # self.rcvDH.send_hub_receive_order()
    #     # time.sleep(0.1)
    #     # self.rcvDH.send_receive_order()
    #     # time.sleep(0.1)
    #     try:
    #         # self.deb_i = 0
    #         start = time.time()
    #         for [data, addr] in self.rcvD.start_receiving():
    #             print(f"rcv_the_packets_terminal data:{data}")
    #             print(f"rcv_the_packets_terminal data2:{data[0]}")
    #             # print(
    #             #     f"rcv_the_packets_terminal self.rcvD.all_strck.modemParamMsg['modemSnr']:{self.rcvD.all_strck.modemParamMsg['modemSnr']}")
    #             # print(
    #             #     f"rcv_the_packets_terminal self.rcvD.all_strck.modemParamMsg['modemSync']:{self.rcvD.all_strck.modemParamMsg['modemSync']}")
    #             # print(f"rcv_the_packets_terminal data {data} addr {addr}")
    #             time.sleep(0.05)
    #             # self.rcvD.updateFeildsFromInputMsg()
    #             if data[0] == 38:
    #                 self.strFormats = self.all_strck.strFormats
    #                 params_var = unpack(self.strFormats["modemParamMsg"], data)
    #                 print(f'38 modemParamMsg - {params_var}')
    #                 print(f'type(38 modemParamMsg) - {type(params_var)}')
    #                 # self.all_strck.modemParamMsg["opcode"] = params_var[0]
    #                 self.modemSnr = params_var[1] / 16  # --- textBox_EbN0_Graph
    #                 # self.all_strck.modemParamMsg["modemEstFreq"] = params_var[2]
    #                 self.modemSync = params_var[3]
    #                 # self.all_strck.modemParamMsg["modemEnN0Rem"] = params_var[4]
    #                 print(
    #                     f"self.modemSnr:{self.modemSnr}")
    #                 print(
    #                     f"self.modemSync:{self.modemSync}")
    #                 # self.terminal_is_synced = 1
    #                 # end = time.time()
    #                 # print(f"start33333333333:{start},end:{end},end-start:{end - start}")
    #                 # break
    #             self.update_link_params_T()
    #             end = time.time()
    #             if self.modemSync == 1 and self.modemSync_count > 3:
    #                 break
    #             elif self.modemSync == 1:
    #                 self.modemSync_count += 1
    #             if end - start > float(timer):
    #                 print(f"start:{start},end:{end},end-start:{end - start}")
    #                 break
    #     except ValueError:
    #         print(f"Error in rcv_the_packets_terminal: {ValueError}")
    #         im.logger.log(logging.INFO, f"Error in rcv_the_packets_terminal: {ValueError}")
    #     except:
    #         print("trying receive again...")
    #         im.logger.log(logging.INFO, "trying receive again...")
    #         logging.debug("trying receive again...")
    #         self.numOfTry += 1
    #         if self.numOfTry > 5:
    #             self.rcvD.send_receive_order()
    #             time.sleep(0.5)
    #             logging.debug("trying too many times, restart...")
    #             tkinter.messagebox.showwarning(title="Automation", message="trying too many times, restart...")
    #             self.numOfTry = 0
    #         time.sleep(1)
    #         self.rcv_the_packets_terminal()

    #     def update_temp_terminal(self):
    #         print(f"update_temp_terminal")
    #
    #         if self.stOrDy != 1:
    #             if self.rcvD.all_strck.dynamicAnokiTemp["dynamicAntType"] == 0:
    #                 self.anoki_temp_rx = self.rcvD.all_strck.dynamicAnokiTemp["tempAnoki"]
    #             if self.rcvD.all_strck.dynamicAnokiTemp["dynamicAntType"] == 4:
    #                 self.anoki_temp_tx = self.rcvD.all_strck.dynamicAnokiTemp["tempAnoki"]
    #         self.dig_temp = self.rcvD.all_strck.batParamRep["digTemp"]
    #         if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8:
    #             self.RfTemp_Adr8 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #
    #     def update_freq_offset_terminal(self):
    #         print(f"update_freq_offset_terminal")
    #
    #         if self.hwVersion == "V1" :
    #             if self.rcvD.all_strck.modemParamMsg["modemEstFreq"] != 0:
    #                 self.freq_offset_terminal = float((self.rcvD.all_strck.modemParamMsg["modemEstFreq"] *
    #                                                    pow(2, 16)) / 40000)
    #         elif self.hwVersion == "V2":
    #             self.freq_offset_terminal = float(self.rcvD.all_strck.modemParamMsg["modemEstFreq"])

    # def update_EbNo_CRC_Link_terminal(self):
    #     print(f"update_EbNo_CRC_Link_terminal")
    #
    #     self.link_params = [self.rcvD.all_strck.modemParamMsg["modemSnr"], (self.rcvD.all_strck.modemParamMsg["modemEstFreq"] / math.pow(2, 16)) * 40000,
    #                         self.rcvD.all_strck.modemParamMsg["modemSync"], self.rcvD.all_strck.dataStatusRepMsg["rcvMsgCnt"],
    #                         self.rcvD.all_strck.dataStatusRepMsg["crcErrCnt"], self.rcvD.all_strck.dataStatusRepMsg["dropPackCnt"]]
    #     print(f"self.link_params: {self.link_params}")
    #     self.update_link_params_T()
    #     if self.rcvD.all_strck.modemParamMsg["modemSnr"] != 0 and self.rcvD.all_strck.modemParamMsg["modemSync"] != 0:
    #         print(f"EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt1: {self.link_params} \n")
    #         logging.info(f"EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt1: {self.link_params} \n")
    #         # if self.rcvD.all_strck.modemParamMsg["modemSync"] == 1:
    #         #     self.cur_att = i
    #         #     print(f"------------------downlink was established------------")
    #         #     im.logger.log(logging.INFO, f"----------------downlink was established-------------")
    #         #     logging.info(f"---------------downlink was established------------------")
    #         #     break
    #     elif self.rcvD.all_strck.modemParamMsg["modemSnr"] != 0 and self.rcvD.all_strck.modemParamMsg["modemSync"] == 0:
    #         print(f"no link - EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt1: {self.link_params} \n")
    #         logging.info(f"no link - EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt1: {self.link_params} \n")
    #     else:
    #         print(f"jibrish - EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt1: {self.link_params} \n")
    #         logging.info(f"jibrish - EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt1: {self.link_params} \n")
    #         self.deb_i += 1
    #         if self.deb_i % 20 == 0:
    #             self.rcvD.send_receive_order()
    #             time.sleep(0.1)

    # def update_link_params_T(self):
    #     print(f"update_link_params_T")
    #
    #     self.totPacksT += self.rcvD.all_strck.dataStatusRepMsg["rcvMsgCnt"]
    #     if self.totPacksT > 65535:
    #         self.totPacksT = 0
    #     self.crcT += self.rcvD.all_strck.dataStatusRepMsg["crcErrCnt"]
    #     if self.crcT > 65535:
    #         self.crcT = 0
    #     self.dropedT += self.rcvD.all_strck.dataStatusRepMsg["dropPackCnt"]
    #     if self.dropedT > 65535:
    #         self.dropedT = 0
    #     print(f"self.totPacksT, self.crcT, self.dropedT : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")
=======
    def create_uplink_ku(self):
        print(f"create_uplink_ku")
        get_file_debugger().debug(f"create_uplink_ku")
        self.terminal_config()
        self.myAtt.set_attenuation(60.0)
        self.hub_config()
        self.rcvD.set_TPC(20)
        self.rcvD.change_tx_state(2)
        counter = 0
        counter_bool = True
        while (self.rcvD.check_tx_state() or not (sum_ch_i(self.p1db_tpc_val_arr[1]))[0]) and counter_bool:
            self.rcvD.set_TPC(20)
            self.rcvD.change_tx_state(2)
            time.sleep(3)
            self.rcvD.set_TPC(self.p1db_tpc_val_arr[1])
            counter = counter + 1
            if counter == 10:
                counter_bool = False
                self.tx_check_arr.append('tx_is_off')
        self.rcvD.set_TPC(self.p1db_tpc_val_arr[1])
        if len(self.tx_check_arr) == 0:
            for self.digital_att in range(40, -10, -10):
                print(f"self.digital_att: {self.digital_att}")
                get_file_debugger().debug(f"self.digital_att: {self.digital_att}")
                print(f"self.modemSync11:{self.modemSync}")
                get_file_debugger().debug(f"self.modemSync11:{self.modemSync}")
                self.myAtt.set_attenuation(float(self.digital_att))
                time.sleep(5)
                self.rcvDH.disconnect_reconnect()
                self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                self.modemSnr = self.get_hub_ebno_res[1]
                self.modemEstFreq = self.get_hub_ebno_res[2]
                self.modemSync = self.get_hub_ebno_res[3]
                self.modemEnN0Rem = self.get_hub_ebno_res[4]
                print(f"self.modemSnr:{self.modemSnr}")
                print(f"self.modemEstFreq:{self.modemEstFreq}")
                print(f"self.modemSync:{self.modemSync}")
                print(f"self.modemEnN0Rem:{self.modemEnN0Rem}")
                get_file_debugger().debug(f"self.modemSnr:{self.modemSnr}")
                get_file_debugger().debug(f"self.modemEstFreq:{self.modemEstFreq}")
                get_file_debugger().debug(f"self.modemSync:{self.modemSync}")
                get_file_debugger().debug(f"self.modemEnN0Rem:{self.modemEnN0Rem}")
                if self.modemSync == 1:
                    outer_count = 0
                    while -0.25 > self.modemSnr or self.modemSnr > 0.25 and outer_count <= 50:
                        print(f"self.digital_att: {self.digital_att}")
                        get_file_debugger().debug(f"self.digital_att: {self.digital_att}")
                        if 0 <= self.digital_att <= 40:  # and times < 6:
                            self.digital_att += self.modemSnr
                            self.myAtt.set_attenuation(float(self.digital_att))
                            time.sleep(5)
                            count = 0
                            self.modemSnr_avg = 0
                            while count < 8:
                                self.rcvDH.disconnect_reconnect()
                                self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                                self.modemSnr = self.get_hub_ebno_res[1]
                                self.modemSnr_avg += self.get_hub_ebno_res[1]
                                count += 1
                            self.modemSnr_avg = self.modemSnr_avg / (count + 1)
                        else:
                            break
                        outer_count = + 1
                else:
                    self.rcvDH.disconnect_reconnect()
                    self.myAtt.reconnect()
                    self.digital_att = float(self.myAtt.get_att())
                    print(f"digital_att222:{self.digital_att}")
                    print(f"digital_att222:{type(self.digital_att)}")
                    print(f"self.digit_att2: {self.digital_att}")
                    get_file_debugger().debug(f"digital_att222:{self.digital_att}")
                    get_file_debugger().debug(f"digital_att222:{type(self.digital_att)}")
                    get_file_debugger().debug(f"self.digit_att2: {self.digital_att}")
                if self.modemSync == 1 and -0.5 < self.modemSnr_avg < 0.5:
                    self.digital_att = float(self.myAtt.get_att())
                    self.digital_att_calculated = float(self.digital_att) + self.digital_att_calib - self.modemSnr_avg
                    print(f'self.digital_att_calculated: {self.digital_att_calculated}')
                    get_file_debugger().debug(f"self.digital_att_calculated: {self.digital_att_calculated}")
                    self.update_link_params_H()
                    if abs(self.modemEstFreq) < self.uplink_rx_freq_offset_limit and \
                            self.totPacksH * self.droped_crc_precentage_from_total / 100 > self.crcH \
                            and self.totPacksH * self.droped_crc_precentage_from_total / 100 > self.dropedH and \
                            self.digital_att_lower_limit <= self.digital_att_calculated <= self.digital_att_upper_limit:
                        print(f"digital fixed: {self.digital_att}")
                        print(f"self.modemEstFreq:{self.modemEstFreq}")
                        print(f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                        print(f"------------UPLINK ESTABLISHED--------------- "
                              f"modemSync is: {self.modemSync},modemSnr is: {self.modemSnr} ,modemSnr_avg is: {self.modemSnr_avg}, freq offset is: {self.modemEstFreq}, digital_att_calculated is: {self.digital_att_calculated}, att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                        get_file_debugger().debug(f"digital fixed: {self.digital_att}")
                        get_file_debugger().debug(f"self.modemEstFreq:{self.modemEstFreq}")
                        get_file_debugger().debug(
                            f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                        get_file_debugger().debug(f"------------UPLINK ESTABLISHED--------------- "
                                                  f"modemSync is: {self.modemSync},modemSnr is: {self.modemSnr} ,modemSnr_avg is: {self.modemSnr_avg}, freq offset is: {self.modemEstFreq}, digital_att_calculated is: {self.digital_att_calculated}, att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                        im.logger.log(logging.INFO, f"------------UPLINK ESTABLISHED--------------- "
                                                    f"modemSync is: {self.modemSync},modemSnr is: {self.modemSnr}, "
                                                    f"modemSnr_avg is: {self.modemSnr_avg}, freq offset is: "
                                                    f"{self.modemEstFreq}, digital_att_calculated is: "
                                                    f"{self.digital_att_calculated}, att is: {self.digital_att}, "
                                                    f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, "
                                                    f"self.dropedH: {self.dropedH}")
                        get_file_debugger().debug(f"------------UPLINK ESTABLISHED--------------- "
                                                  f"modemSync is: {self.modemSync},modemSnr is: {self.modemSnr}, "
                                                  f"modemSnr_avg is: {self.modemSnr_avg}, freq offset is: "
                                                  f"{self.modemEstFreq}, digital_att_calculated is: "
                                                  f"{self.digital_att_calculated}, att is: {self.digital_att}, "
                                                  f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, "
                                                  f"self.dropedH: {self.dropedH}")
                        self.uplink_pass = True
                    break
                print(f"self.modemEstFreq:{self.modemEstFreq}")
                print(f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                print(f"digital_att1: {self.digital_att}")
                print(f"self.digit_att2: {self.digital_att_calculated}")
                get_file_debugger().debug(f"self.modemEstFreq:{self.modemEstFreq}")
                get_file_debugger().debug(
                    f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                get_file_debugger().debug(f"digital_att1: {self.digital_att}")
                get_file_debugger().debug(f"self.digit_att2: {self.digital_att_calculated}")
        else:
            self.uplink_status.append(f'tx check did not pass at test uplink, tx is off')
            get_file_debugger().debug(f"tx check did not pass at test uplink, tx is off")
>>>>>>> Stashed changes

    #
    #     def send_packets_tereminal(self):
    #         print(f"send_packets_tereminal")
    #
    #         print("send_packets_tereminal")
    #         time_to_wait = 0.5
    #         while not self.stop_terminal_thread:
    #             print("sending to terminal...")
    #             # im.logger.log(logging.DEBUG, "sending to terminal...")
    #             logging.info("sending to terminal...")
    #             self.rcvD.send_receive_order()
    #             #send receive temperature orders
    #             # read rf temp
    #             self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #             self.all_strck.PICReadWriteMsg["addr"] = 8
    #             self.sdm.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             time.sleep(0.2)
    #             if self.stOrDy != 1:
    #                 # read anoki tx temp
    #                 self.all_strck.dynamicAnokiTemp["dynamicAntType"] = 4
    #                 self.sdm.send_the_message("dynamicAnokiTemp", self.all_strck.dynamicAnokiTemp)
    #                 time.sleep(0.2)
    #                 # read anoki rx temp
    #                 self.all_strck.dynamicAnokiTemp["dynamicAntType"] = 0
    #                 self.sdm.send_the_message("dynamicAnokiTemp", self.all_strck.dynamicAnokiTemp)
    #             time.sleep(time_to_wait)
    #             if self.stop_terminal_thread:
    #                 break
    #
    # def rcv_the_packets_hub(self):
    #     print(f"rcv_the_packets_hub")
    #     print("receiving hub ...")
    #     im.logger.log(logging.DEBUG, "receiving hub ...")
    #     logging.info("receiving hub ...")
    #     self.rcvDH.send_hub_receive_order()
    #     time.sleep(0.1)
    #     self.rcvDH.send_receive_order()
    #     time.sleep(0.1)
    #     try:
    #         # self.deb_i = 0
    #         start = time.time()
    #         averaging_ebno_arr = []
    #         for [data, addr] in self.rcvDH.start_receiving():
    #             print(
    #                 f"rcv_the_packets_hub self.modemSnr:{self.modemSnr}")
    #             print(
    #                 f"rcv_the_packets_hub self.modemSync:{self.modemSync}")
    #             # print(f"rcv_the_packets_hub data {data} addr {addr}")
    #             self.rcvDH.updateFeildsFromInputMsg()
    #             # self.update_temp_terminal()
    #             # self.update_freq_offset_terminal()
    #             # if self.stop_terminal_thread:
    #             if self.get_uplink_snr:
    #                 self.uplink_snr = self.modemSnr
    #                 # print(f'rcv_the_packets_hub self.uplink_snr:{self.uplink_snr}')
    #                 # print(
    #                 #     f'rcv_the_packets_hub self.rcvDH.all_strck.modemParamMsg["modemSnr"]:{self.rcvDH.all_strck.modemParamMsg["modemSnr"]}')
    #             if self.start_packet_info:
    #                 self.update_link_params_H()
    #             # if self.sample_uplink_snr:
    #             #     print('her0.5')
    #             #     if len(self.uplink_snr_sampls) < 50:
    #             #         self.uplink_snr_sampls.append(self.modemSnr)
    #             if self.start_ebno_avg:
    #                 # print('her1')
    #                 averaging_ebno_arr.append(self.modemSnr)
    #             end = time.time()
    #             if end - start > float(timer):
    #                 # print('her2')
    #                 print(f"start2:{start},end2:{end},end-start2:{end - start}")
    #                 break
    #         if self.start_ebno_avg:
    #             print('her3')
    #             # print(f'averaging_ebno_arr:{averaging_ebno_arr}')
    #             # print(f'len(averaging_ebno_arr):{len(averaging_ebno_arr)}')
    #             averaged_ebno = sum(averaging_ebno_arr) / len(averaging_ebno_arr)
    #             return averaged_ebno
    #     # try:
    #     #     self.deb_i = 0
    #     #     for [data, addr] in self.rcvDH.start_receiving():
    #     #         #print(f"data {data} addr {addr}")
    #     #         self.rcvDH.updateFeildsFromInputMsg()
    #     #         self.update_EbNo_CRC_Link_hub()
    #     #         if self.stop_hub_thread:
    #     #             break
    #     except TimeoutError:
    #         print(f"Error in rcv_the_packets_hub: {TimeoutError}")
    #         print("trying receive again...")
    #         im.logger.log(logging.ERROR, f"Error in rcv_the_packets_hub: {TimeoutError}, trying receive again...")
    #         logging.debug("trying receive again...")
    #         self.numOfTry += 1
    #         if self.numOfTry > 5:
    #             self.rcvDH.send_receive_order()
    #             time.sleep(0.5)
    #             self.rcvDH.send_hub_receive_order()
    #             time.sleep(0.5)
    #             tkinter.messagebox.showerror(logging.ERROR,
    #                                          "trying too many times, restart or check wifi and press any key...")
    #             logging.debug("trying too many times, restart or check wifi and press any key...")
    #             time.sleep(10)
    #             self.numOfTry = 0
    #         time.sleep(1)
    #         self.rcv_the_packets_hub()
    #     except ValueError:
    #         print(f"Error in rcv_the_packets_hub: {ValueError}")
    #         print("trying receive again...")
    #         im.logger.log(logging.ERROR, f"Error in rcv_the_packets_hub: {ValueError}, trying receive again...")
    #         logging.debug("trying receive again...")
    #         self.numOfTry += 1
    #         if self.numOfTry > 5:
    #             self.rcvDH.send_receive_order()
    #             time.sleep(0.5)
    #             self.rcvDH.send_hub_receive_order()
    #             time.sleep(0.5)
    #             logging.debug("trying too many times, restart or check wifi and press any key...")
    #             tkinter.messagebox.showerror(logging.ERROR,
    #                                          "trying too many times, restart or check wifi and press any key...")
    #             self.numOfTry = 0
    #         time.sleep(1)
    #         self.rcv_the_packets_hub()
    #     except:
    #         print("trying receive again...")
    #         logging.debug("trying receive again...")
    #         im.logger.log(logging.ERROR, f"trying receive again...")
    #         self.numOfTry += 1
    #         if self.numOfTry > 5:
    #             self.rcvDH.send_receive_order()
    #             time.sleep(0.5)
    #             self.rcvDH.send_hub_receive_order()
    #             time.sleep(0.5)
    #             logging.debug("trying too many times, restart or check wifi and press any key...")
    #             tkinter.messagebox.showerror(logging.ERROR,
    #                                          "trying too many times, restart or check wifi and press any key...")
    #             self.numOfTry = 0
    #         time.sleep(1)
    #         self.rcv_the_packets_hub()
    #     self.rcvDH.disconnect()

    # def update_EbNo_CRC_Link_hub(self):
    #     print(f"update_EbNo_CRC_Link_hub")
    #
    #     self.link_params = [self.rcvDH.all_strck.modemParamMsg["modemSnr"], (self.rcvDH.all_strck.modemParamMsg["modemEstFreq"] / math.pow(2, 16)) * 40000,
    #                         self.modemSync, self.rcvDH.all_strck.dataStatusRepMsg["rcvMsgCnt"],
    #                         self.rcvDH.all_strck.dataStatusRepMsg["crcErrCnt"], self.rcvDH.all_strck.dataStatusRepMsg["dropPackCnt"]]
    #     self.update_link_params_H()
    #     if self.modemSnr!= 0 and self.modemSync != 0:
    #         print(f"EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt2: {self.link_params} \n")
    #         logging.info(f"EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt2: {self.link_params} \n")
    #     elif self.rcvDH.all_strck.modemParamMsg["modemSnr"] != 0 and self.modemSync == 0:
    #         print(f"no link - EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt2: {self.link_params} \n")
    #         logging.info(f"no link - EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt2: {self.link_params} \n")
    #     else:
    #         print(f"jibrish - EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt2: {self.link_params} \n")
    #         logging.debug(f"jibrish - EbNo, modemEstFreq , Sync, rcvMsgCnt, crcErrCnt, dropPackCnt2: {self.link_params} \n")
    #         self.deb_i += 1
    #         if self.deb_i % 20 == 0:
    #             self.rcvDH.send_receive_order()
    #             time.sleep(0.1)
    #             self.rcvDH.send_hub_receive_order()
    #             time.sleep(0.1)

    def update_link_params_H(self):
        print(f"update_link_params_H")
        start_time = datetime.datetime.now()
        time_diff = 0
        while self.totPacksH < 1000 and time_diff < 60:
            data_packets_status = self.rcvDH.get_hub_data_packets_status()
            print(f'data_packets_status:{data_packets_status}')
            self.totPacksH += data_packets_status[2]
            # if self.totPacksH > 65535:
            #     self.totPacksH = 0
            self.crcH += data_packets_status[3]
            # if self.crcH > 65535:
            #     self.crcH = 0
            self.dropedH += data_packets_status[5]
            # if self.dropedH > 65535:
            #     self.dropedH = 0
            time_diff = int((datetime.datetime.now() - start_time).total_seconds())
            print(f"self.totPacksH, self.crcH, self.dropedH : {self.totPacksH}, {self.crcH}, {self.dropedH}\n")
        print(f"self.totPacksH, self.crcH, self.dropedH : {self.totPacksH}, {self.crcH}, {self.dropedH}\n")

    #     def send_packets_hub(self):
    #         print(f"send_packets_hub")
    #
    #         time_to_wait = 5
    #         while not self.stop_hub_thread:
    #             print("sending to hub...")
    #             #im.logger.log(logging.INFO, "sending to hub...")
    #             logging.info("sending to hub...")
    #             self.rcvDH.send_hub_receive_order()
    #             time.sleep(0.5)
    #             self.rcvDH.send_receive_order()
    #             time.sleep(time_to_wait)
    #             if self.stop_hub_thread:
    #                 break
    #
    #     def terminal_ebno_goto(self, ebNo_trgt = 0):
    #         print(f"terminal_ebno_goto")
    #
    #         self.ebnoTarget = ebNo_trgt
    #         ebno = self.read_ebno_terminal()
    #         print(f"self.ebnoTarget: {type(self.ebnoTarget)}")
    #         print(f"ebno: {type(ebno)}")
    #         print(f"self.ebno_tolimit_find: {type(self.ebno_tolimit_find)}")
    #         # timesTest = 0
    #         while ebno < self.ebnoTarget - self.ebno_tolimit_find or ebno > self.ebnoTarget + self.ebno_tolimit_find:
    #                 # and timesTest < 3:
    #             if ebno > self.ebnoTarget + 1:
    #                 self.dec_att(ebno)
    #             elif ebno < self.ebnoTarget - 1:
    #                 self.inc_att(ebno)
    #             print(f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno},  cur_att is {self.cur_att}")
    #             im.logger.log(logging.INFO,
    #                           f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno},  cur_att is {self.cur_att}")
    #             logging.info(f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, Test cur_att is {self.cur_att}")
    #             # timesTest += 1
    #             ebno = self.read_ebno_terminal()
    #
    #         # if timesTest >= 30:
    #         #     print("you didn't have link from the first place !")
    #         #     im.logger.log(logging.WARNING, "you don't have link from the first place !")
    #         #     logging.error("you don't have link from the first place !")
    #         # else:
    #         #     print(f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} cur_att is {self.cur_att}")
    #         #     im.logger.log(logging.INFO,
    #         #                   f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} cur_att is {self.cur_att}")
    #         #     logging.info(f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} cur_att is {self.cur_att}")
    #         return ebno
    #
    #     def read_ebno_terminal(self):
    #         print(f"read_ebno_terminal")
    #
    #         sum_ebno = 0
    #         avg_range = 5
    #         #checkWifi()
    #         time.sleep(3)
    #         self.stop_terminal_thread = False
    #         t1 = threading.Thread(target=self.rcv_the_packets_terminal)
    #         t1.start()
    #         t2 = threading.Thread(target=self.send_packets_tereminal)
    #         t2.start()
    #         for n in range(avg_range):
    #             deb_i = 0
    #             self.rcvD.send_receive_order()
    #             time.sleep(2.5)
    #             while self.rcvD.all_strck.modemParamMsg["modemSync"] == 0 :
    #                 print(f"no sync sync = {self.rcvD.all_strck.modemParamMsg['modemSync']}, ebno = {self.modemSnr}")
    #                 im.logger.log(logging.DEBUG,
    #                               f"no sync sync = {self.rcvD.all_strck.modemParamMsg['modemSync']}, ebno = {self.modemSnr}")
    #                 logging.error(f"no sync sync = {self.rcvD.all_strck.modemParamMsg['modemSync']}, ebno = {self.modemSnr}")
    #                 deb_i += 1
    #                 if deb_i % 20 == 0:
    #                     self.rcvD.send_receive_order()
    #                     time.sleep(0.5)
    #                 time.sleep(0.1)
    #             sum_ebno = sum_ebno + self.rcvD.all_strck.modemParamMsg["modemSnr"]
    #             print(f"collecting sample number {n}, sum_ebno is {sum_ebno}, ebno is {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
    #             im.logger.log(logging.INFO, f"collecting sample number {n}, sum_ebno is {sum_ebno}, ebno is {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
    #             logging.info(f"n is {n}, sum_ebno is {sum_ebno}, ebno is {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
    #             time.sleep(0.5) # waiting for change in ebno value
    #         self.stop_terminal_thread = True
    #         t1.join()
    #         t2.join()
    #         return float(sum_ebno / avg_range)
    #
    #     def hub_ebno_goto(self, ebNo_trgt = 0):
    #         print(f"hub_ebno_goto")
    #
    #         da = self.read_dig_att()
    #         self.cur_digatt = float(da)
    #
    #         self.ebnoTarget = ebNo_trgt
    #         ebno = self.read_ebno_hub()
    #         print(f"ebno read is {ebno}")
    #         im.logger.log(logging.INFO, f"ebno read is {ebno}")
    #         logging.info(f"ebno read is {ebno}")
    #         timesTest = 0
    #         while (ebno < self.ebnoTarget - self.ebno_tolimit_find or ebno > self.ebnoTarget + self.ebno_tolimit_find):
    #                 # and timesTest < 100:
    #             if ebno > self.ebnoTarget + 1:
    #                 self.dec_digatt(ebno)
    #             elif ebno < self.ebnoTarget - 1:
    #                 self.inc_digatt(ebno)
    #             print(f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} dig cur_att is {self.cur_digatt}")
    #             im.logger.log(logging.INFO, f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} dig cur_att is {self.cur_digatt}")
    #             logging.info(f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} dig cur_att is {self.cur_digatt}")
    #             timesTest += 1
    #             ebno = self.read_ebno_hub()
    #             print(f"ebno read is {ebno}")
    #             im.logger.log(logging.INFO, f"ebno read is {ebno}")
    #             logging.info(f"ebno read is {ebno}")
    #
    #         if timesTest >= 30:
    #             print("you don't have link from the first place !")
    #             im.logger.log(logging.WARNING, "you don't have link from the first place !")
    #             logging.error("you don't have link from the first place !")
    #         else:
    #             print(f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} dig cur_att is {self.cur_digatt}")
    #             im.logger.log(logging.INFO,
    #                           f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} dig cur_att is {self.cur_digatt}")
    #             logging.info(f"ebnoTarget is {self.ebnoTarget} , ebno is {ebno}, timesTest is {timesTest} dig cur_att is {self.cur_digatt}")
    #             return ebno
    #
    #     def read_ebno_hub(self):
    #         print(f"read_ebno_hub")
    #
    #         sum_ebno = 0
    #         last_ebno = 0
    #         avg_range = 4
    #         #connectToHubWifi()
    #         # time.sleep(15)
    #         self.stop_hub_thread = False
    #         t1 = threading.Thread(target=self.rcv_the_packets_hub)
    #         t1.start()
    #         t2 = threading.Thread(target=self.send_packets_hub)
    #         t2.start()
    #         for n in range(avg_range):
    #             deb_i = 0
    #             self.rcvDH.send_receive_order()
    #             time.sleep(0.5)
    #             self.rcvDH.send_hub_receive_order()
    #             time.sleep(5)
    #             while self.modemSync == 0 :
    #                 print(f"no sync sync = {self.modemSync}, ebno = {self.modemSnr}")
    #                 im.logger.log(logging.INFO,
    #                               f"no sync sync = {self.modemSync}, ebno = {self.modemSnr}")
    #                 logging.error(f"no sync sync = {self.modemSync}, ebno = {self.modemSnr}")
    #                 deb_i += 1
    #                 if deb_i % 20 == 0:
    #                     self.rcvDH.send_receive_order()
    #                     time.sleep(0.5)
    #                     self.rcvDH.send_hub_receive_order()
    #                     time.sleep(0.5)
    #                     da = self.read_dig_att()
    #                     self.cur_digatt = float(da)
    #                     ebno = self.modemSnr
    #                     while ebno < -7 :
    #                         self.inc_digatt(ebno)
    #                         ebno = self.modemSnr
    #                         time.sleep(15)
    #                 time.sleep(0.1)
    #             sum_ebno = sum_ebno + self.rcvDH.all_strck.modemParamMsg["modemSnr"]
    #             last_ebno = self.rcvDH.all_strck.modemParamMsg["modemSnr"]
    #             print(f"collecting sample number {n}, sum_ebno is {sum_ebno}, ebno is {self.modemSnr}")
    #             im.logger.log(logging.INFO,
    #                           f"collecting sample number {n}, sum_ebno is {sum_ebno}, ebno is {self.modemSnr}")
    #             logging.info(f"n is {n}, sum_ebno is {sum_ebno}, ebno is {self.modemSnr}")
    #             time.sleep(0.5) # waiting for change in ebno value
    #         self.stop_hub_thread = True
    #         t1.join()
    #         t2.join()
    #         return last_ebno # float(sum_ebno / avg_range)
    #
    # def dec_att(self, cur_ebno):
    #     print(f"dec_att")
    #
    #     resolution = abs(cur_ebno - self.ebnoTarget)
    #     logging.info(f"dec_att with resolution {resolution}")
    #     print(f"dec_att with resolution {resolution}")
    #     if resolution < 4:
    #         att_change = 1
    #     else:
    #         att_change = 4
    #
    #     # change hardware att according to requirements
    #     # connectToHubWifi()
    #
    #     self.cur_att = self.cur_att + att_change
    #     # self.config_card_att(self.cur_att)
    #     ConfigHubTxAtt(self.cur_att)
    #
    # def inc_att(self, cur_ebno):
    #     print(f"inc_att")
    #
    #     resolution = abs(cur_ebno - self.ebnoTarget)
    #     logging.info(f"inc_att with resolution {resolution}")
    #     print(f"inc_att with resolution {resolution}")
    #     if resolution < 5:
    #         att_change = 1
    #     else:
    #         att_change = 5
    #
    #     # change hardware att according to requirements
    #     # connectToHubWifi()
    #     # self.cur_att = self.cur_att - att_change
    #     # self.config_card_att(self.cur_att)
    #     ConfigHubTxAtt(self.cur_att)
    #
    # def dec_digatt(self, cur_ebno):
    #     print(f"dec_digatt")
    #
    #     resolution = abs(cur_ebno - self.ebnoTarget)
    #     logging.info(f"dec_digatt with resolution {resolution}")
    #     if resolution < 5:
    #         att_change = 1
    #     else:
    #         att_change = 5
    #
    #     # change dig att according to requirements
    #
    #     self.cur_digatt = self.cur_digatt + att_change
    #     print(f"dec_digatt config dig att to {self.cur_digatt}")
    #     im.logger.log(logging.INFO, f"dec_digatt config dig att to {self.cur_digatt}")
    #     logging.info(f"dec_digatt config dig att to {self.cur_digatt}")
    #     self.myAtt.set_attenuation(float(self.cur_digatt))
    #
    # def inc_digatt(self, cur_ebno):
    #     print(f"inc_digatt")
    #
    #     resolution = abs(cur_ebno - self.ebnoTarget)
    #     logging.info(f"inc_digatt with resolution {resolution}")
    #     if resolution < 4:
    #         att_change = 1
    #     else:
    #         att_change = 4
    #
    #     # change dig att according to requirements
    #
    #     self.cur_digatt = self.cur_digatt - att_change
    #     if self.cur_digatt < 0:
    #         self.cur_digatt = 0
    #     elif self.cur_digatt > 60:
    #         self.cur_digatt = 60
    #     print(f"inc_digatt config dig att to {self.cur_digatt}")
    #     im.logger.log(logging.INFO, f"inc_digatt config dig att to {self.cur_digatt}")
    #     logging.info(f"inc_digatt config dig att to {self.cur_digatt}")
    #     self.myAtt.set_attenuation(float(self.cur_digatt))

    #     def config_card_att(self, att=0):
    #         print(f"config_card_att")
    #
    #         self.mytestercard.config_upconverter(rfFreq=self.term_rx * 1e6, ifFreq=self.hub_tx * 1e6)
    #         time.sleep(2)
    #         if att <= 30:
    #             self.mytestercard.set_upConverterATT1(att_dB=att)
    #         else:
    #             start_point_att2 = att - 30
    #             self.mytestercard.set_upConverterATT1(att_dB=30)
    #             self.mytestercard.set_upConverterATT2(att_dB=start_point_att2)
    #
    #     def reboot_units(self):
    #         print(f"reboot_units")
    #
    #         # send_reboot()
    #         # tkinter.messagebox.showinfo(title="Automation", message="PLease reboot hub.")
    #         im.logger.log(logging.INFO, f"rebooting hub...")
    #         ctrl_relay(chNum=1, openOclose=2)
    #         time.sleep(5)
    #         ctrl_relay()
    #         im.logger.log(logging.INFO, f"waiting for units to wake up...")
    #         time.sleep(90)
    #         if self.prodType == "Ku":
    #             time.sleep(30)
    #         # checkWifi()
    #         # connectToHubWifi()
    #         self.rcvD.send_receive_order()
    #         time.sleep(15)
    #         self.rcvD.turn_search_mode()  # 1d - 1
    #
    #     def tolerance_limits(self):
    #         print(f"tolerance_limits")
    #
    #         """ Check if unit stands in expected limits """
    #         if self.prodType == "Ka":
    #             if self.stOrDy == 1:
    #                 if self.cur_att < 40:
    #                     self.status.append(f"ststic - rx fail HW att {self.cur_att} < 40.")
    #             else:
    #                 if self.cur_att < 37:
    #                     self.status.append(f"dynamic - rx fail HW att {self.cur_att} < 37.")
    #
    #         if self.prodType == "Ka":
    #             if self.stOrDy != 1:
    #                 if self.cur_digatt < 33 :
    #                     self.status.append(f"ststic - rx fail dig att {self.cur_digatt} < 33.")
    #             else:
    #                 if self.cur_digatt < 35 :
    #                     self.status.append(f"dynamic - rx fail dig att {self.cur_digatt} < 35.")
    #
    #         if self.prodType == "Ku":
    #             if self.cur_att < 17:
    #                 self.status.append(f"KU - rx fail HW att {self.cur_att} < 17.")
    #
    #         if self.prodType == "Ku":
    #             if self.cur_digatt < 33:
    #                 self.status.append(f"KU - tx fail dig att {self.cur_digatt} < 33.")
    #
    def activate_up_link(self):
        im.logger.log(logging.INFO, f"up Link Test Started at {datetime.datetime.now()}! ")

        self.up_linkStatus.set("Execution")
        self.upLinkLabl.config(bg="gold2")

        self.mytestercard.turn_gps(0)
        time.sleep(2)
        self.mytestercard.turn_off_amp_to_sa()

        # from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        # from Tests.commFunctions import get_params_file,get_serial_number,base_dir,turn_ps_on
        # from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        # mtd_to_burn = "2"
        # extention_type = get_params_file()["paths"]["mtd2_extention"]
        # db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        # db3.upload_mtd_file_to_mongo()
        # db3.download_mtd_file_to_mongo()
        # kwargs = {'rx_freq_offset':0.0}
        # db3.change_mtd2_file(**kwargs)

        # # burn mtd2 file to terminal
        # mtd_to_burn = "2"
        # extention_type = get_params_file()["paths"]["mtd2_extention"]
        # file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        # file_name = str(file_name).replace('{num}', mtd_to_burn)
        # download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        # file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        # try:
        #     self.me.saveMtdFile(file_location)
        #     burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
        #     print(f"rebooting terminal after mtd2 burn")
        #     im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
        # except:
        #     self.status.append("burn mtd2 failed")
        #     print("burn mtd2 failed")
        #     im.logger.log(logging.ERROR, "burn mtd2 failed")
        # # reboot after mtd file burn
        # print(f"rebooting terminal after mtd2 burn")
        # im.logger.log(logging.INFO, "rebooting terminal after mtd0 and mtd1 burn")
        # turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        # time.sleep(18)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        # self.config_tester_card_downlink()  # updownconverter emulator

        # reset_hub_card()
        # reset_tester_card()

        #
        # self.rcvD.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_hub_receive_order()
        # time.sleep(0.5)
        #

        print(f"activate_up_link")
        # self.rcvD.poly_and_enable_status()

        # from Tests.commFunctions import create_check_sw_hw_pic_regs_class
        # try:
        #     create_check_sw_hw_pic_regs_class()
        # except:

        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        # self.rcvD.turn_search_mode()
        # self.rcvD.config_modem_tx()
        # print(f"stOrDy is {self.stOrDy}")
        self.dlindx = 0

        dt = datetime.datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['debug_folder'])
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename)
        filename.parent.mkdir(exist_ok=True, parents=True)
        logging.basicConfig(filename=filename, level=logging.DEBUG)

        # self.reboot_units() #turn search mode off  - 1d1

        init_time = datetime.datetime.now()
        print(init_time)
        im.logger.log(logging.INFO, f"activate_up_link starts at {init_time}")
        logging.info(init_time)
        # self.ws9.append(["start time", init_time])
        # if self.stOrDy == 1:
        #     self.ws9.append(
        #         ["target EbNo", "EbNo", "Freq Offset", "sync", "packets total", "crc", "dropped",
        #          "HW att - Terminal Rx/ HUB Tx", "dig Att - Terminal Tx/ HUB Rx", "dig Temp", "Rf Temp"])
        # else:
        #     self.ws9.append(
        #         ["target EbNo", "EbNo", "Freq Offset", "sync", "packets total", "crc", "dropped",
        #          "HW att - Terminal Rx/ HUB Tx", "dig Att - Terminal Tx/ HUB Rx", "dig Temp", "Rf Temp",
        #          "Rf anoki tx", "Rf anoki rx"])

        # self.rcvD.turn_search_mode()  # 1d - 1 #turn search mode off  - 1d1
        # # reset_freq_offset()
        #
        # # print(f"self.prodType:{self.prodType}")
        # # if self.prodType == "Ka":
        # #     try:
        # #         self.create_link()
        # #     except LinkError:
        # #         tkinter.messagebox.showerror(logging.ERROR, f"unit couldn't establish link, stop the test.{LinkError}")
        # #         exit(-1)
        # #         return
        # #
        # # elif self.prodType == "Ku":
        # # for x in range(3):
        # #     if not self.downlink_pass:
        # self.create_downlink_ku()
        # # pdb.set_trace()
        # if not self.downlink_pass:
        #     print(f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
        #           f"modemSync is: {self.terminal_sync_data['modemSync']} , EBNO is: {self.terminal_sync_data['modemSnr']}, att is: {self.hub_att}, terminal freq offset is: {self.terminal_sync_data['rx_freq_offset']}, self.terminal_sync_data['totPacksT']: {self.terminal_sync_data['totPacksT']}, self.terminal_sync_data['crcT']: {self.terminal_sync_data['crcT']}, self.terminal_sync_data['dropedT']: {self.terminal_sync_data['dropedT']}")
        #     im.logger.log(logging.INFO, f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
        #                                 f"modemSync is: {self.terminal_sync_data['modemSync']} , EBNO is: {self.terminal_sync_data['modemSnr']} , att is: {self.hub_att}, terminal freq offset is: {self.terminal_sync_data['rx_freq_offset']}, self.terminal_sync_data['totPacksT']: {self.terminal_sync_data['totPacksT']}, self.terminal_sync_data['crcT']: {self.terminal_sync_data['crcT']}, self.terminal_sync_data['dropedT']: {self.terminal_sync_data['dropedT']}")
        #     self.downlink_status.append(f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
        #                   f"modemSync is: {self.terminal_sync_data['modemSync']} , modemSnr  is: {self.terminal_sync_data['modemSnr']}, Ebno is: {self.downlink_snr},avg Ebno is: {self.downlink_averaged_ebno},hub_att_calculated is: {self.hub_att_calculated}, att is: {self.hub_att}, terminal freq offset is: {self.terminal_sync_data['rx_freq_offset']}, self.terminal_sync_data['totPacksT']: {self.terminal_sync_data['totPacksT']}, self.terminal_sync_data['crcT']: {self.terminal_sync_data['crcT']}, self.terminal_sync_data['dropedT']: {self.terminal_sync_data['dropedT']}")
        #     # print(f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
        #     #       f"modemSync end is: {self.rcvD.all_strck.modemParamMsg['modemSync']} and EBNO end is: {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
        #     # im.logger.log(logging.INFO, f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
        #     #                             f"modemSync end is: {self.rcvD.all_strck.modemParamMsg['modemSync']} and EBNO end is: {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
        #     self.downlink_pass = False
        # # pdb.set_trace()
        try:
        #     # self.ws9.append(["", "", "Terminal Data"])
        #     # print("starting downlink...")
        #     # print(f"self.EbNo2Test:{self.EbNo2Test}")
        #     # for n in self.EbNo2Test:
        #     # print(f"this is n:{n}")
        #     # ebno = self.terminal_ebno_goto(self.EbNo2Test)
        #     #
        #     # link_per = self.get_link_Per_terminal()
        #     #
        #
        #     # if self.stOrDy == 1:
        #     #     self.ws9.append([self.EbNo2Test, float(ebno), self.freq_offset_terminal,
        #     #                      float(self.rcvD.all_strck.modemParamMsg["modemSync"]),
        #     #                      float(link_per[0]),
        #     #                      float(link_per[1]),
        #     #                      float(link_per[2]),
        #     #                      self.cur_att, self.cur_digatt,
        #     #                      self.dig_temp, self.RfTemp_Adr8
        #     #                      ])
        #     #
        #     #     # -------------------------db-------------------------------------
        #     #     self.up_link_DL_toTerminal_static["target_EbNo"].append(self.EbNo2Test)
        #     #     self.up_link_DL_toTerminal_static["EbNo"].append(float(ebno))
        #     #     self.up_link_DL_toTerminal_static["Freq_Offset"].\
        #     #         append(float((self.rcvD.all_strck.modemParamMsg['modemEstFreq'] / pow(2, 16)) * 40000))
        #     #     self.up_link_DL_toTerminal_static["sync"].\
        #     #         append(float(self.rcvD.all_strck.modemParamMsg["modemSync"]))
        #     #     self.up_link_DL_toTerminal_static["packets_total"].append(float(link_per[0]))
        #     #     self.up_link_DL_toTerminal_static["crc"].append(float(link_per[1]))
        #     #     self.up_link_DL_toTerminal_static["droped"].append(float(link_per[2]))
        #     #     self.up_link_DL_toTerminal_static["HW_att"].append(self.cur_att)
        #     #     self.up_link_DL_toTerminal_static["dig_Att"].append(self.cur_digatt)
        #     #     self.up_link_DL_toTerminal_static["dig_Temp"].append(self.dig_temp)
        #     #     self.up_link_DL_toTerminal_static["Rf_Temp"].append(self.RfTemp_Adr8)
        #     #
        #     #     im.logger.log(logging.INFO, "saving up_link_DL_toTerminal_static to DB...")
        #     #
        #     #     col_name = self.collection_names[11]
        #     #     mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
        #     #     mycol.insert_one(self.up_link_DL_toTerminal_static.copy())
        #
        #     # else:
        #     # self.ws9.append([self.EbNo2Test, float(ebno),
        #     #                  float((self.rcvD.all_strck.modemParamMsg['modemEstFreq'] / pow(2, 16)) * 40000),
        #     #                  float(self.rcvD.all_strck.modemParamMsg["modemSync"]),
        #     #                  float(link_per[0]),
        #     #                  float(link_per[1]),
        #     #                  float(link_per[2]),
        #     #                  self.cur_att, round(self.cur_digatt, 1),
        #     #                  self.dig_temp, self.RfTemp_Adr8,
        #     #                  self.anoki_temp_tx, self.anoki_temp_rx
        #     #                  ])
        #
        #     # -------------------------db-------------------------------------
        #     # self.up_link_DL_toTerminal_dynamic["target_EbNo"].append(self.EbNo2Test)
        #     self.up_link_DL_toTerminal_dynamic["EbNo"].append(float(self.downlink_snr))
        #     self.up_link_DL_toTerminal_dynamic["avg_EbNo"].append(float(self.downlink_averaged_ebno))
        #     self.up_link_DL_toTerminal_dynamic["Freq_Offset"].append(float(self.terminal_sync_data['rx_freq_offset']))
        #     self.up_link_DL_toTerminal_dynamic["sync"].append(float(self.terminal_sync_data['modemSync']))
        #     self.up_link_DL_toTerminal_dynamic["packets_total"].append(float(self.terminal_sync_data['totPacksT']))
        #     self.up_link_DL_toTerminal_dynamic["crc"].append(float(self.terminal_sync_data['crcT']))
        #     self.up_link_DL_toTerminal_dynamic["droped"].append(float(self.terminal_sync_data['dropedT']))
        #     self.up_link_DL_toTerminal_dynamic["HW_att"].append(self.hub_att)
        #     self.up_link_DL_toTerminal_dynamic["HW_att_calculated"].append(self.hub_att_calculated)
        #     self.up_link_DL_toTerminal_dynamic["details"].append(self.downlink_status)
        #     # self.up_link_DL_toTerminal_dynamic["dig_Att"].append(self.cur_digatt)
        #     # self.up_link_DL_toTerminal_dynamic["dig_Temp"].append(self.dig_temp)
        #     # self.up_link_DL_toTerminal_dynamic["Rf_Temp"].append(self.RfTemp_Adr8)
        #     # self.up_link_DL_toTerminal_dynamic["Rf_anoki_tx"].append(self.anoki_temp_tx)
        #     # self.up_link_DL_toTerminal_dynamic["Rf_anoki_rx"].append(self.anoki_temp_rx)
        #
        #     #             # self.terminal_ebno_goto()
        #     #             self.ws9.append(["", "", "HUB Data"])
        #     #             print("finished downlink...")
        #     #             #
        #     #             reset_freq_offset()
        #     #             if self.prodType == "Ku":

            print(f"rebooting terminal before uplink")
            im.logger.log(logging.INFO, "rebooting terminal before uplink")
            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            # time.sleep(18)
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
<<<<<<< Updated upstream
            CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

            # self.rcvD.send_receive_order()
            # time.sleep(0.5)
            # self.rcvDH.send_receive_order()
            # time.sleep(0.5)
            # self.rcvDH.send_hub_receive_order()
            # time.sleep(0.5)

            reset_tester_card()

            # self.rcvD.send_receive_order()
            # self.rcvD.send_receive_order()
            # time.sleep(0.5)
            # self.rcvDH.send_receive_order()
            # time.sleep(0.5)
            # self.rcvDH.send_hub_receive_order()
            # time.sleep(0.5)

            # self.rcvD.poly_and_enable_status()
            # self.rcvD.turn_search_mode()
            # self.create_uplink_ku()

            # for x in range(3):
            #     if not self.uplink_pass:
            self.create_uplink_ku()
            # pdb.set_trace()
=======
            [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            if addr and rtt != '':
                reset_tester_card()
                reset_hub_card()
                self.mytestercard.recover_connection()
                # move the engine to the working point x,y
                print(f"self.working_point uplink2: {self.working_point}")
                get_file_debugger().debug(f"self.working_point uplink2: {self.working_point}")
                self.my_eng.rotate_absolute(str(self.working_point[0]))
                self.my_eng.change_engine_type()
                self.my_eng.rotate_absolute(str(self.working_point[1]))
                self.my_eng.change_engine_type()

                self.create_uplink_ku()
                if not self.uplink_pass:
                    print(f"------------UPLINK IS NOT ESTABLISHED--------------- "
                          f"modemSync is: {self.modemSync},modemSnr  is: {self.modemSnr}, modemSnr_avg is: {self.modemSnr_avg}, freq offset is: {self.modemEstFreq},digital_att_calculated is :{self.digital_att_calculated}, att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                    im.logger.log(logging.INFO, f"------------UPLINK IS NOT ESTABLISHED--------------- "
                                                f"modemSync is: {self.modemSync} ,modemSnr_avg is: {self.modemSnr_avg}, "
                                                f"modemSnr  is: {self.modemSnr}, freq offset is: {self.modemEstFreq},"
                                                f"digital_att_calculated is :{self.digital_att_calculated}, "
                                                f"att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, "
                                                f"self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                    get_file_debugger().debug(f"------------UPLINK IS NOT ESTABLISHED--------------- "
                                              f"modemSync is: {self.modemSync} ,modemSnr_avg is: {self.modemSnr_avg}, "
                                              f"modemSnr  is: {self.modemSnr}, freq offset is: {self.modemEstFreq},"
                                              f"digital_att_calculated is :{self.digital_att_calculated}, "
                                              f"att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, "
                                              f"self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                    self.uplink_status.append(f"------------UPLINK IS NOT ESTABLISHED--------------- "
                                              f"modemSync is: {self.modemSync},modemSnr  is: {self.modemSnr} ,modemSnr_avg is: {self.modemSnr_avg}, freq offset is: {self.modemEstFreq}, digital_att_calculated is: {self.digital_att_calculated}, att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
            else:
                self.uplink_status.append(f'could not ping to terminal in uplink test start')
        finally:
>>>>>>> Stashed changes
            if not self.uplink_pass:
                print(f"------------UPLINK IS NOT ESTABLISHED--------------- "
                      f"modemSync is: {self.modemSync},modemSnr  is: {self.modemSnr}, modemSnr_avg is: {self.modemSnr_avg}, freq offset is: {self.modemEstFreq},digital_att_calculated is :{self.digital_att_calculated}, att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                im.logger.log(logging.INFO, f"------------UPLINK IS NOT ESTABLISHED--------------- "
                                            f"modemSync is: {self.modemSync} ,modemSnr_avg is: {self.modemSnr_avg}, "
                                            f"modemSnr  is: {self.modemSnr}, freq offset is: {self.modemEstFreq},"
                                            f"digital_att_calculated is :{self.digital_att_calculated}, "
                                            f"att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, "
                                            f"self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")

                self.uplink_status.append(f"------------UPLINK IS NOT ESTABLISHED--------------- "
                          f"modemSync is: {self.modemSync},modemSnr  is: {self.modemSnr} ,modemSnr_avg is: {self.modemSnr_avg}, freq offset is: {self.modemEstFreq}, digital_att_calculated is: {self.digital_att_calculated}, att is: {self.digital_att}, self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
                # print(f"------------UPLINK IS NOT ESTABLISHED--------------- "
                #       f"modemSync end is: {self.rcvD.all_strck.modemParamMsg['modemSync']} and EBNO end is: {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
                # im.logger.log(logging.INFO, f"------------UPLINK IS NOT ESTABLISHED--------------- "
                #                             f"modemSync end is: {self.rcvD.all_strck.modemParamMsg['modemSync']} and EBNO end is: {self.rcvD.all_strck.modemParamMsg['modemSnr']}")
                self.uplink_pass = False
            # pdb.set_trace()

            #
            #             time.sleep(5)
            #             print("starting uplink...")
            #             # for n in self.EbNo2Test:
            #             ebno = self.hub_ebno_goto(self.EbNo2Test)
            #             #
            #             link_per = self.get_link_Per_hub()
            #             #
            #                 # read real value
            #                 # if self.cur_digatt > 53:
            #                 #     self.cur_digatt = self.read_dig_att()
            #                 # if self.stOrDy == 1:
            #                 #     self.ws9.append([n, float(ebno),
            #                 #                      float((self.modemEstFreq / pow(2, 16)) * 40000),
            #                 #                      float(self.modemSync),
            #                 #                      float(link_per[0]),
            #                 #                      float(link_per[1]),
            #                 #                      float(link_per[2]),
            #                 #                      self.cur_att, self.cur_digatt,
            #                 #                      self.dig_temp, self.RfTemp_Adr8
            #                 #                      ])
            #                 #
            #                 #     # -------------------------db-------------------------------------
            #                 #     self.up_link_UL_toHub_static["target_EbNo"].append(n)
            #                 #     self.up_link_UL_toHub_static["EbNo"].append(float(ebno))
            #                 #     self.up_link_UL_toHub_static["Freq_Offset"]. \
            #                 #         append(float((self.modemEstFreq / pow(2, 16)) * 40000))
            #                 #     self.up_link_UL_toHub_static["sync"]. \
            #                 #         append(float(self.modemSync))
            #                 #     self.up_link_UL_toHub_static["packets_total"].append(float(link_per[0]))
            #                 #     self.up_link_UL_toHub_static["crc"].append(float(link_per[1]))
            #                 #     self.up_link_UL_toHub_static["droped"].append(float(link_per[2]))
            #                 #     self.up_link_UL_toHub_static["HW_att"].append(self.cur_att)
            #                 #     self.up_link_UL_toHub_static["dig_Att"].append(self.cur_digatt)
            #                 #     self.up_link_UL_toHub_static["dig_Temp"].append(self.dig_temp)
            #                 #     self.up_link_UL_toHub_static["Rf_Temp"].append(self.RfTemp_Adr8)
            #                 #
            #                 #     im.logger.log(logging.INFO, "saving up_link_UL_toHub_static to DB...")
            #                 #
            #                 #     col_name = self.collection_names[12]
            #                 #     mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            #                 #     mycol.insert_one(self.up_link_UL_toHub_static.copy())
            #
            #                 # else:
            #             self.ws9.append([self.EbNo2Test, float(ebno),
            #                              float((self.modemEstFreq / pow(2, 16)) * 40000),
            #                              float(self.modemSync),
            #                              float(link_per[0]),
            #                              float(link_per[1]),
            #                              float(link_per[2]),
            #                              self.cur_att, self.cur_digatt,
            #                              self.dig_temp, self.RfTemp_Adr8,
            #                              self.anoki_temp_tx, self.anoki_temp_rx
            #                              ])
            #
            # -------------------------db-------------------------------------
            # self.up_link_UL_toHub_dynamic["target_EbNo"].append(self.EbNo2Test)
            self.up_link_UL_toHub_dynamic["EbNo"].append(float(self.modemSnr))
            self.up_link_UL_toHub_dynamic["avg_EbNo"].append(float(self.modemSnr_avg))
            self.up_link_UL_toHub_dynamic["Freq_Offset"].append(float(self.modemEstFreq))  # float((self.modemEstFreq / pow(2, 16)) * 40000)
            self.up_link_UL_toHub_dynamic["sync"].append(float(self.modemSync))
            self.up_link_UL_toHub_dynamic["packets_total"].append(float(self.totPacksH))
            self.up_link_UL_toHub_dynamic["crc"].append(float(self.crcH))
            self.up_link_UL_toHub_dynamic["droped"].append(float(self.dropedH))
            # self.up_link_UL_toHub_dynamic["HW_att"].append(self.cur_att)
            self.up_link_UL_toHub_dynamic["dig_Att"].append(self.digital_att)
            self.up_link_UL_toHub_dynamic["dig_att_calculated"].append(self.digital_att_calculated)
            self.up_link_UL_toHub_dynamic["details"].append(self.uplink_status)
            # self.up_link_UL_toHub_dynamic["dig_Temp"].append(self.dig_temp)
            # self.up_link_UL_toHub_dynamic["Rf_Temp"].append(self.RfTemp_Adr8)
            # self.up_link_UL_toHub_dynamic["Rf_anoki_tx"].append(self.anoki_temp_tx)
            # self.up_link_UL_toHub_dynamic["Rf_anoki_rx"].append(self.anoki_temp_rx)


        #
        #             self.hub_ebno_goto()
        #             # self.tolerance_limits()
        #
        #             # if self.stOrDy != 1:
        #             #     self.cross_poll_dynamic()
        #
        #             # greenLedStat = self.check_green_color()
        #
        #             if len(self.status) > 0:
        #                 self.up_linkStatus.set("Fail")
        #                 self.fullLinkLabl.config(bg="tomato")
        #                 self.ws9.append(["status:", "Fail"])
        #                 self.ws9.append(self.status)
        #             else:
        #                 self.up_linkStatus.set("Pass")
        #                 self.fullLinkLabl.config(bg="pale green")
        #                 self.ws9.append(["test status is:", "Pass"])
        #                 self.ws9.append(["", "Pass"])
        #
        #             end_time = datetime.now()
        #             # db
        #             up_link_general = {
        #                 "_id": self.id_general,
        #                 "location": get_tester_db_name(),
        #                 "Start_date": init_time,
        #                 "End_date": end_time,
        #                 # "green_led": greenLedStat,  # should be "yes"
        #                 "status": self.up_linkStatus.get(),
        #                 "details": self.status
        #             }
        #             im.logger.log(logging.INFO, "saving up_link_general to DB...")
        #
        #             col_name = self.collection_names[13]
        #             mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
        #             mycol.insert_one(up_link_general)
        #
        finally:
            if self.uplink_pass == False:
                self.up_linkStatus.set("Fail")
                self.upLinkLabl.config(bg="tomato")
                # self.ws9.append(["status:", "Fail"])
                # self.ws9.append(self.status)
                set_has_test_failed(True)
            else:
                self.up_linkStatus.set("Pass")
                self.upLinkLabl.config(bg="pale green")
                # self.ws9.append(["test status is:", "Pass"])
                # self.ws9.append(["", "Pass"])

            # im.logger.log(logging.INFO, "saving up_link_DL_toTerminal_dynamic to DB...")
            # self.up_link_DL_toTerminal_dynamic["status"] = self.up_linkStatus.get()
            #
            # col_name = self.collection_names[11]
            # mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            # # print(f"self.up_link_DL_toTerminal_dynamic.copy(): {self.up_link_DL_toTerminal_dynamic.copy()}")
            # mycol.insert_one(self.up_link_DL_toTerminal_dynamic.copy())

            im.logger.log(logging.INFO, "saving up_link_UL_toHub_dynamic to DB...")
            self.up_link_UL_toHub_dynamic["status"] = self.up_linkStatus.get()

            col_name = self.collection_names[12]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.up_link_UL_toHub_dynamic.copy())

            # add test results to general_tester_data
            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {'uplink results': self.up_link_UL_toHub_dynamic}}
            mycol.update_one(myquery, newvalues)

            # att to snr values
            # snr = []
            # att = []
            # self.myAtt.reconnect()
            # self.myAtt.set_attenuation(16)
            # self.digital_att = self.myAtt.get_att()
            # self.digital_att = float(self.digital_att)
            # self.digital_att = self.digital_att
            # for x in range(15):
            #     self.start_ebno_avg = True
            #     self.uplink_averaged_ebno = self.rcv_the_packets_hub(10)
            #     # print(f'self.uplink_averaged_ebno222: {self.uplink_averaged_ebno}')
            #     self.start_ebno_avg = False
            #     snr.append(self.uplink_averaged_ebno)
            #     att.append(self.digital_att)
            #     self.digital_att = self.digital_att - 1
            #     # print(f'self.digital_att:{self.digital_att}')
            #     self.digital_att = self.digital_att
            #     self.myAtt.set_attenuation(self.digital_att)
            # # print(f'snr:{snr}')
            # # print(f'att:{att}')
            #
            # fig, ax = plt.subplots(figsize=(len(att), len(snr)))
            # plt.xlabel("ATT", size=12)
            # plt.ylabel("SNR", size=12)
            # # plt.title("Learning more about pyplot with random numbers chart", size=15)
            # for index in range(len(att)):
            #     ax.text(att[index], snr[index], snr[index], size=len(att))
            # plt.xticks(att, size=len(att))
            # plt.yticks(snr, size=len(snr))
            # plt.grid()
            # # pdb.set_trace()
            # # plt.plot(att, snr)
            # # plt.show()
            # # from Tests.commFunctions import get_params_file, get_base_dir, get_serial_number
            # # if main unit directory doesn't exist
            # dt = datetime.now().strftime('%d-%m-%Y')
            # filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['plotAchart'])
            # filename = str(filename).replace('{sn}', get_serial_number())
            # filename = str(filename).replace('{dt}', dt)
            # filename = pathlib.Path(filename)
            # filename.mkdir(exist_ok=True, parents=True)
            # # plt.savefig(filename)
            # self.pltC.plotChart(att, snr)
            # self.pltC.saveTheChart('att_to_snr_check')
            # self.pltC.refreshPlot()


            # if self.full_linkStatus.get() == 'Pass':
            #     mac_obj = mac_management()
            #     pdb.set_trace()
            #     terminal_new_mac = mac_obj.add_mac()
            #     mac_obj.checkIfSNExist()
            #
            #     # change params in mtd0 file
            #     from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
            #     mtd_to_burn = "0"
            #     extention_type = get_params_file()["paths"]["mtd0_extention"]
            #     db3 = MongoConn_mtd(mtd_to_burn, extention_type)
            #     kwargs = {"macaddr": terminal_new_mac}
            #     db3.change_mtd0_file(**kwargs)
            #
            #     # burn mtd0 file to terminal
            #     file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
            #     file_name = str(file_name).replace('{num}', mtd_to_burn)
            #     download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
            #     file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            #     burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            #     print('mtd0 was changed and burn to terminal')
            #     im.logger.log(logging.INFO, "mtd0 was changed and burn to terminal")
            #
            #     # change params in mtd1 file
            #     mtd_to_burn = "1"
            #     extention_type = get_params_file()["paths"]["mtd1_extention"]
            #     db3 = MongoConn_mtd(mtd_to_burn, extention_type)
            #     kwargs = {"mac_address": terminal_new_mac}
            #     db3.change_mtd1_file(**kwargs)
            #
            #     # burn mtd1 file to terminal
            #     file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
            #     file_name = str(file_name).replace('{num}', mtd_to_burn)
            #     download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
            #     file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            #     burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            #     print('mtd1 was changed and burn to terminal')
            #     im.logger.log(logging.INFO, "mtd1 was changed and burn to terminal")
            #
            #     # change params in mtd2 file
            #     from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
            #     mtd_to_burn = "2"
            #     extention_type = get_params_file()["paths"]["mtd2_extention"]
            #     db3 = MongoConn_mtd(mtd_to_burn, extention_type)
            #     kwargs = {"mac_address": terminal_new_mac}
            #     db3.change_mtd2_file(**kwargs)
            #
            #     # burn mtd2 file to terminal
            #     file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
            #     file_name = str(file_name).replace('{num}', mtd_to_burn)
            #     download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
            #     file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            #     burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            #
            #     # reboot after mtd file burn
            #     print(f"rebooting terminal after mtd0 and mtd1 burn")
            #     im.logger.log(logging.INFO, "rebooting terminal after mtd0 and mtd1 burn")
            #     turn_ps_on(0)
            #     turn_ps_on()
            #     time.sleep(18)

        end_time = datetime.datetime.now()
        print(end_time)
        im.logger.log(logging.INFO, f"ends at {end_time}")
        logging.info(end_time)
        # self.ws9.append(["end time", end_time])
        print(f"sum ot time is: {end_time - init_time}")
        im.logger.log(logging.INFO, f"sum ot time is: {end_time - init_time}")
        logging.info(f"sum ot time is: {end_time - init_time}")
        # self.ws9.append(["sum ot time:", end_time - init_time])
        self.rcvDH.disconnect()
        self.rcvC.disconnect()
<<<<<<< Updated upstream
        print("Done !")
        im.logger.log(logging.INFO, "Done !")
        logging.info("Done !")
        # pdb.set_trace()
#
#     def get_link_Per_terminal(self, during=30):
#         print(f"get_link_Per_terminal")
#
#         '''count the crc and drop, return total, crc and droped packets'''
#         print("calculating PER...")
#         im.logger.log(logging.INFO, "calculating PER...")
#         self.zero_link_params()
#         self.stop_terminal_thread = False
#         t1 = threading.Thread(target=self.rcv_the_packets_terminal)
#         t1.start()
#         t2 = threading.Thread(target=self.send_packets_tereminal)
#         t2.start()
#         time.sleep(during)
#         self.stop_terminal_thread = True
#         t1.join()
#         t2.join()
#         print(f"[self.totPacksT, self.crcT, self.dropedT] terminal: {[self.totPacksT, self.crcT, self.dropedT]}")
#         return [self.totPacksT, self.crcT, self.dropedT]
#
#     def get_link_Per_hub(self, during=30):
#         print(f"get_link_Per_hub")
#
#         '''count the crc and drop, return total, crc and droped packets'''
#         print("calculating PER...")
#         im.logger.log(logging.INFO, "calculating PER...")
#         self.zero_link_params()
#         self.stop_hub_thread = False
#         t1 = threading.Thread(target=self.rcv_the_packets_hub)
#         t1.start()
#         t2 = threading.Thread(target=self.send_packets_hub)
#         t2.start()
#         time.sleep(during)
#         self.stop_hub_thread = True
#         t1.join()
#         t2.join()
#         print(f"[self.totPacksH, self.crcH, self.dropedH] hub: {[self.totPacksH, self.crcH, self.dropedH]}")
#         return [self.totPacksH, self.crcH, self.dropedH]
#
#     def check_green_color(self):
#         print(f"check_green_color")
#         im.logger.log(logging.INFO, "Do you see green color (if yes - press OK)?")
#
#         greenStatus = tkinter.messagebox.askquestion(title="Automation",
#                                                      message="Do you see green color (if yes - press YES)?",
#                                                      icon='question')
#         self.ws9.append(["greenStatus OK?", "result"])
#         self.ws9.append(["", greenStatus])
#         return greenStatus
#
#     def get_result_from_sa(self):
#         print(f"get_result_from_sa")
#
#         try:
#             result = self.mybb60csa.peak_search()
#             while result == None:
#                 time.sleep(5)
#                 result = self.get_result_from_sa()
#                 time.sleep(5)
#             while result[1] == 0 or result[0] == 0:
#                 time.sleep(5)
#                 result = self.get_result_from_sa()
#                 time.sleep(5)
#             return result
#         except TypeError:
#             print("caught TypeError")
#             time.sleep(8)
#             self.mybb60csa.recover()
#             self.get_result_from_sa()
#         except:
#             print("caught Exception")
#             time.sleep(8)
#             self.mybb60csa.recover()
#             self.get_result_from_sa()
#
#     def cross_poll_dynamic(self):
#         print(f"cross_poll_dynamic")
#
#         init_time = datetime.now()
#         print(init_time)
#         im.logger.log(logging.INFO, f"cross_poll_dynamic starts at {init_time}")
#         logging.info(init_time)
#         self.ws9.append(["", "cross_poll_dynamic test"])
#         self.ws9.append(["start time", init_time])
#
#         if self.prodType == "Ka":
#             self.configTesterCard()
#         elif self.prodType == "Ku":
#             self.mytestercard.turn_on_amp_to_sa()
#             self.mytestercard.config_ku_downconverter(rfFreq=self.term_tx * 1e6, ifFreq=self.hub_rx * 1e6)
#             time.sleep(5)
#
#         self.mybb60csa = bb60c_scpi()
#         time.sleep(0.5)
#         self.mybb60csa.freq(self.hub_rx * 1e6)
#         time.sleep(0.5)
#         self.mybb60csa.rbw(3 * 1e6)
#         time.sleep(0.5)
#         self.mybb60csa.vbw(3 * 1e4)
#         time.sleep(0.5)
#         self.mybb60csa.span(50.0 * 1e6)
#         time.sleep(0.5)
#         self.mybb60csa.ref_lvl(-20.0)
#         time.sleep(0.5)
#
#         # put LEFT polarization
#         dynamic_antenna(rxtx=4, freq=self.term_tx, verShift=0, horShift=0, leftright=1)
#         time.sleep(0.5)
#
#         TxResult1 = self.get_result_from_sa()
#         print(f"TxResult1 is {TxResult1}")
#         im.logger.log(logging.INFO, f"TxResult1 is {TxResult1}")
#         self.ws9.append(["freq", "power"])
#         self.ws9.append([TxResult1[0], TxResult1[1]])
#
#         time.sleep(3)
#
#         # put RIGHT polarization
#         dynamic_antenna(rxtx=4, freq=self.term_tx, verShift=0, horShift=0, leftright=0)
#         time.sleep(0.5)
#
#         TxResult2 = self.get_result_from_sa()
#
#         print(f"TxResult2 is {TxResult2}")
#         im.logger.log(logging.INFO, f"TxResult2 is {TxResult2}")
#         self.ws9.append(["freq", "power"])
#         self.ws9.append([TxResult2[0], TxResult2[1]])
#         print(f"the delta power is: {abs(TxResult1[1] - TxResult2[1])}")
#         im.logger.log(logging.INFO, f"the delta power is: {abs(TxResult1[1] - TxResult2[1])}")
#         self.ws9.append(["", "the delta power is:"])
#
#         delta_cros_pol = abs(TxResult1[1] - TxResult2[1])
#         self.ws9.append(["", delta_cros_pol])
#         delta_cros_pol_limit = 1.5
#         self.ws9.append(["expected", "result"])
#         # decide if test pass or fail
#         cross_poll_test_result = ""
#         if delta_cros_pol >= delta_cros_pol_limit:
#             cross_poll_test_result = "Fail"
#         if delta_cros_pol < delta_cros_pol_limit:
#             cross_poll_test_result = "Pass"
#         self.ws9.append([delta_cros_pol_limit, cross_poll_test_result])
#
#         self.finish_test()
#         # self.mybb60csa.close_device()
#         self.mybb60csa.close_spike()
#         self.mybb60csa.close_device()
#
#         end_time = datetime.now()
#         print(end_time)
#
#         # -----------db --------------------------------
#         self.cross_poll_test_dict = {
#             "_id": self.id_general,
#             "Start_date": init_time,
#             "freq_MHz": self.term_tx,
#             "freq_right_pol_Hz": TxResult1[0],
#             "results_left_pol_dbm": TxResult1[1],
#             "freq_right_pol_Hz": TxResult2[0],
#             "results_right_pol_dbm": TxResult2[1],
#             "delta_pwr": delta_cros_pol,
#             "result": cross_poll_test_result,
#             "End_date": end_time
#         }
#         im.logger.log(logging.INFO, "saving cross_poll_test_dict to DB...")
#         col_name = self.collection_names[19]
#         mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
#         mycol.insert_one(self.cross_poll_test_dict)
#
#         im.logger.log(logging.INFO, f"end_time at {end_time}")
#         logging.info(end_time)
#         self.ws9.append(["end time", end_time])
#         print(f"sum ot time is: {end_time - init_time}")
#         im.logger.log(logging.INFO, f"sum ot time is: {end_time - init_time}")
#
#     def read_both(self):
#         print(f"read_both")
#
#         self.myTxSig.turnRfOn()
#         self.myRxSig.turnRfOn()
#         # self.myAtt.set_attenuation(30.0)
#
#         print("terminal part: ")
#         #checkWifi()
#         self.stop_terminal_thread = False
#         print(f"ping - {CheckPingAllAngles(get_params_file()['ips']['unit_ip'], 5)}")
#         time.sleep(1)
#         t1 = threading.Thread(target=self.rcv_the_packets_terminal)
#         t1.start()
#         #t2 = threading.Thread(target=self.send_packets_tereminal)
#         #t2.start()
#         time.sleep(20)
#         self.stop_terminal_thread = True
#         t1.join()
#         #t2.join()
#
#         time.sleep(2)
#
#         print("hub part: ")
#         #connectToHubWifi()
#         self.stop_hub_thread = False
#         print(f"ping - {CheckPingAllAngles(get_params_file()['ips']['hub_ip'], 5)}")
#         time.sleep(1)
#         t3 = threading.Thread(target=self.rcv_the_packets_hub)
#         t3.start()
#         #t4 = threading.Thread(target=self.send_packets_hub)
#         #t4.start()
#         time.sleep(20)
#         self.stop_hub_thread = True
#         t3.join()
#         #t4.join()
#
#     def finish_test(self):
#         print("finishing test...")
#         im.logger.log(logging.INFO, "finishing test...")
#         logging.info("finishing test...")
#         self.me.set_product_type(self.prodType)
#         self.me.saveTheWorkBookWithtimestamp()
#         print(f"end time:{datetime.now().strftime('%d-%m-%Y,%H-%M-%S')}")
#
#
#
#
=======
        self.my_eng.close_engine()

        get_file_debugger().debug(f"uplink ended at {self.end_time}")
        print(f"uplink test duration: {self.test_duration}")
        get_file_debugger().debug(f"uplink test duration: {self.test_duration}")
        # play_text('up link Test finished')
        print(f"uplink test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"uplink test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"uplink test duration: {self.test_duration}")
        get_file_debugger().debug(f"uplink test finished at {datetime.now()} !")
>>>>>>> Stashed changes
