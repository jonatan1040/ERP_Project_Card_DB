from Tests.commFunctions import *
from Tests.all_init import *
import datetime
import pdb


class down_link(allInitDefinitions):
    def __init__(self, stOrDy, down_linkStatus, downLinkLbl, id_general, product_type, hw_version, all_strck, rcvD,rcvDH,rcvC):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        self.parameters = get_params_file()
        self.hub_att_calib = self.parameters["tests"][8]["down_link"]["hub_att_calib"]
        self.get_terminal_ebno_res = 0
        self.modemSnr = 0
        self.modemEstFreq = 0
        self.modemSync = 0
        self.modemEnN0Rem = 0
        self.prodType = product_type
        self.freq_tx = self.parameters["tests"][8]["down_link"]["freq_tx_tested"][0]
        self.freq_rx = self.parameters["tests"][8]["down_link"]["freq_rx_tested"][0]
        self.droped_crc_precentage_from_total = self.parameters["tests"][8]["down_link"][
            "droped_crc_precentage_from_total"]
        self.downlink_rx_freq_offset_limit = self.parameters["tests"][8]["down_link"]["downlink_rx_freq_offset_limit"]
        self.hub_att_upper_limit = self.parameters["tests"][8]["down_link"]["hub_att_upper_limit"]
        self.hub_att_lower_limit = self.parameters["tests"][8]["down_link"]["hub_att_lower_limit"]
        self.downlink_pass = False
        self.down_linkStatus = down_linkStatus
        self.downLinkLabl = downLinkLbl
        self.start_ebno_avg = False
        self.modemSnr_avg = 0
        self.terminal_ebno__flag = True
        self.stOrDy = stOrDy
        self.downlink_status = []
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.hub_att_calculated = 0
        self.status = []
        self.id_general = id_general
        self.stop_thread = False
        self.mytestercard = get_testercard()

        # freq definition:
        if product_type == "Ka":
            self.term_tx = 29000
            self.term_rx = 19000
        elif product_type == "Ku":
            self.term_tx = self.freq_tx
            self.term_rx = self.freq_rx
        self.hub_tx = 1370
        self.hub_rx = self.parameters["tests"][8]["down_link"]["hub_rx"]

        self.full_link_DL_toTerminal_dynamic = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "date": datetime.datetime.now(),
            "status": "null",
            "EbNo": [],
            "avg_EbNo": [],
            "Freq_Offset": [],
            "sync": [],
            "packets_total": [],
            "crc": [],
            "droped": [],
            "HW_att": [],
            "HW_att_calculated": [],
            'details': []
        }

        self.totPacksT = 0
        self.crcT = 0
        self.dropedT = 0

        self.rcvD.disconnect()
        self.rcvD.connect2device()
        self.rcvD.send_receive_order()
        self.rcvD.poly_searchmode_calib()
        self.all_strck.MxFEAxiRegMsg["addr"] = 0x6e
        self.all_strck.MxFEAxiRegMsg["data"] = 0
        self.rcvD.send_MxFEAxiRegMsg()
        print(f"start time:{datetime.datetime.now().strftime('%d-%m-%Y,%H-%M-%S')}")

    def create_downlink_ku(self):
        print(f"create_downlink_ku")
        # ------------------------------------------------------
        # ----------- create Downlink (UUT RX)------------------
        # ------------------------------------------------------

        self.rcvD.dynamic_antenna(rxtx=0, leftright=1, freq=self.freq_rx, verShift=0, horShift=0)
        self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["terminal_modemconfig"]["modType"]
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["terminal_modemconfig"]["symRate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["terminal_modemconfig"]["spreadFact"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["terminal_modemconfig"]["preIntrvl"]
        self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["terminal_modemconfig"]["codeRate"]
        self.rcvD.config_modem_rx()
        config_Hub_modem_rx(self.rcvDH,self.all_strck)
        config_Hub_modem_tx(self.rcvDH,self.all_strck)
        # Config the UUT Terminal :
        self.all_strck.setFnPllCalib["data"] = 0
        self.rcvD.turn_fn_calib()  # disable fnpll
        self.rcvD.turn_tpc_calib(0)  # disable tpc
        self.rcvD.turn_lo_calib(0)  # disable lo
        self.rcvD.change_tx_state(0)  # change it from save to off
        freq_rx = self.term_rx
        self.all_strck.Admv4420FreqMsg["rfFreq"] = freq_rx
        self.rcvD.send_Admv4420FreqMsg()
        ConfigHubRxFreq(self.rcvC,self.all_strck,self.hub_rx)
        ConfigHubTxFreq(self.rcvC,self.all_strck,self.hub_tx)
        self.all_strck.setTxGainMsg["txGain"] = float(80.0)
        ConfigHubTxAtt(self.rcvC,self.all_strck,float(80))
        self.config_tester_card_downlink()  # updownconverter emulator

        for self.hub_att in range(60, -10, -10):
            print(f"hub att is: {self.hub_att}")
            ConfigHubTxAtt(self.rcvC,self.all_strck,float(self.hub_att))
            self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["terminal_modemconfig"]["modType"]
            self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["terminal_modemconfig"]["symRate"]
            self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["terminal_modemconfig"]["spreadFact"]
            self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["terminal_modemconfig"]["preIntrvl"]
            self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["terminal_modemconfig"]["codeRate"]
            self.rcvD.config_modem_rx()
            self.rcvD.disconnect()
            self.rcvD.connect2device()
            self.rcvD.send_receive_order()
            self.rcvD.poly_searchmode_calib()
            self.rcvD.change_tx_state(0)
            self.get_terminal_ebno_res = self.rcvD.get_terminal_ebno()
            self.modemSnr = self.get_terminal_ebno_res[1]
            self.modemEstFreq = self.get_terminal_ebno_res[2]
            self.modemSync = self.get_terminal_ebno_res[3]
            self.modemEnN0Rem = self.get_terminal_ebno_res[4]
            print(f"self.modemSnr:{self.modemSnr}")
            print(f"self.modemEstFreq:{self.modemEstFreq}")
            print(f"self.modemSync:{self.modemSync}")
            print(f"self.modemEnN0Rem:{self.modemEnN0Rem}")
            if self.modemSync == 1:
                print(f"modemSync is: {self.modemSync} and EBNO is: {self.modemSnr}")
                print(f"self.hub_att + self.terminal_sync_data['modemSnr2]:{self.hub_att, self.modemSnr}")
                print(f"self.terminal_sync_data['modemSnr2:{self.modemSnr}")
                print(f"self.terminal_is_synced 2:{self.modemSync}")
                while self.modemSnr > 0.25 or -0.25 > self.modemSnr:  # and times < 6:
                    if 0 <= self.hub_att <= 60:  # and times < 6:
                        # while 0<self.modemSnr<1 :
                        #     times += 1
                        print(f"got you: {self.modemSync}")
                        print(f"got you2: {self.modemSnr}")
                        print(
                            f"self.terminal_sync_data['modemSnr3:{self.modemSnr}")
                        print(
                            f"self.hub_att + self.terminal_sync_data['modemSnr3]:{self.hub_att, self.modemSnr}")
                        print(f"hub att2: {self.hub_att}")
                        print(
                            f"self.hub_att + self.terminal_sync_data['modemSnr3:{self.hub_att, self.modemSnr}")
                        # pdb.set_trace()
                        self.hub_att += self.modemSnr
                        print(f"hub att3: {self.hub_att}")
                        # self.all_strck.setTxGainMsg["txGain"] = float(self.hub_att)
                        ConfigHubTxAtt(self.rcvC,self.all_strck,float(self.hub_att))
                        time.sleep(5)
                        count = 0
                        self.modemSnr_avg = 0
                        while count < 8:
                            self.rcvD.disconnect()
                            self.rcvD.connect2device()
                            self.rcvD.send_receive_order()
                            self.rcvD.poly_searchmode_calib()
                            # self.rcvD.change_tx_state(0)
                            self.get_terminal_ebno_res = self.rcvD.get_terminal_ebno()
                            self.modemSnr = self.get_terminal_ebno_res[1]
                            self.modemEstFreq = self.get_terminal_ebno_res[2]
                            self.modemSync = self.get_terminal_ebno_res[3]
                            self.modemEnN0Rem = self.get_terminal_ebno_res[4]
                            self.modemSnr_avg += self.rcvD.get_terminal_ebno()[1]
                            print(f"self.modemSnr1:{self.modemSnr}")
                            print(f"self.modemEstFreq1:{self.modemEstFreq}")
                            print(f"self.modemSync1:{self.modemSync}")
                            print(f"self.modemEnN0Rem1:{self.modemEnN0Rem}")
                            count += 1
                        self.modemSnr_avg = self.modemSnr_avg / (count + 1)
                        # self.modemSnr = self.modemSnr_avg
                    else:
                        break
            if self.modemSync == 1 and -0.5 < self.modemSnr_avg < 0.5:
                self.hub_att_calculated = self.hub_att + self.hub_att_calib - self.modemSnr_avg
                print(f'self.hub_att_calculated: {self.hub_att_calculated}')
                self.update_link_params_T()
                if abs(self.modemEstFreq) < self.downlink_rx_freq_offset_limit and \
                        self.totPacksT * self.droped_crc_precentage_from_total / 100 > \
                        self.crcT and self.totPacksT * self.droped_crc_precentage_from_total / 100 > self.dropedT and self.hub_att_lower_limit <= self.hub_att_calculated <= self.hub_att_upper_limit:
                    print(f"hub fixed: {self.hub_att}")
                    print(f"self.modemEstFreq:{self.modemEstFreq}")
                    print(
                        f"type(self.modemEstFreq):{type(self.modemEstFreq)}")
                    print(
                        f"self.terminal_sync_data['totPacksT']: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
                    print(f"------------DOWNLINK ESTABLISHED--------------- "
                          f"modemSync is: {self.modemSync} , modemSnr is: {self.modemSnr},modemSnr_avg is: {self.modemSnr_avg},hub_att_calculated is: {self.hub_att_calculated}, att is: {self.hub_att}, terminal freq offset is: {self.modemEstFreq}, self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
                    im.logger.log(logging.INFO, f"------------DOWNLINK ESTABLISHED--------------- "
                                                f"modemSync is: {self.modemSync} , modemSnr  is: {self.modemSnr},modemSnr_avg is: {self.modemSnr_avg}, hub_att_calculated is: {self.hub_att_calculated},att is: {self.hub_att}, terminal freq offset is: {self.modemEstFreq}, self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
                    self.downlink_pass = True
                print('break')
                break
        print(f"hub att5: {self.hub_att}")

    def config_tester_card_downlink(self):
        print(f"config_tester_card_downlink")
        print("config tester card downlink...")
        im.logger.log(logging.INFO, "config tester card downlink...")
        self.mytestercard.recover_connection()
        self.mytestercard.set_upConverterATT1(0)
        time.sleep(0.5)
        self.mytestercard.set_upConverterATT2(0)
        time.sleep(0.5)
        self.mytestercard.config_upconverter(rfFreq=self.term_rx * 1e6, ifFreq=self.hub_tx * 1e6)

    def update_link_params_T(self):
        start_time = datetime.datetime.now()
        time_diff = 0
        while self.totPacksT < 500 and time_diff < 60:
            print(f"update_link_params_T")
            data_packets_status = self.rcvD.get_data_packets_status()
            print(f'data_packets_status:{data_packets_status}')
            self.totPacksT += data_packets_status[2]
            self.crcT += data_packets_status[3]
            self.dropedT += data_packets_status[5]
            time_diff = int((datetime.datetime.now() - start_time).total_seconds())
            print(f"self.totPacksT, self.crcT, self.dropedT : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")
        print(f"self.totPacksT1, self.crcT1, self.dropedT1 : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")

    def activate_down_link(self):
        im.logger.log(logging.INFO, f"down Link Test Started at {datetime.datetime.now()}! ")
        self.down_linkStatus.set("Execution")
        self.downLinkLabl.config(bg="gold2")
        self.mytestercard.turn_gps(0)
        time.sleep(2)
        self.mytestercard.turn_off_amp_to_sa()

        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        self.config_tester_card_downlink()  # updownconverter emulator
        reset_hub_card()
        reset_tester_card()

        print(f"activate_full_link")
        self.dlindx = 0

        dt = datetime.datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), self.parameters['paths']['debug_folder'])
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename)
        filename.parent.mkdir(exist_ok=True, parents=True)
        logging.basicConfig(filename=filename, level=logging.DEBUG)

        init_time = datetime.datetime.now()
        print(init_time)
        im.logger.log(logging.INFO, f"activate_full_link starts at {init_time}")
        logging.info(init_time)

        self.create_downlink_ku()
        if not self.downlink_pass:
            print(f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
                  f"modemSync is: {self.modemSync} , EBNO is: {self.modemSnr},modemSnr_avg is: {self.modemSnr_avg},hub_att_calculated is: {self.hub_att_calculated}, att is: {self.hub_att}, terminal freq offset is: {self.modemEstFreq}, self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
            im.logger.log(logging.INFO, f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
                                        f"modemSync is: {self.modemSync} , modemSnr is: {self.modemSnr},modemSnr_avg is: {self.modemSnr_avg},hub_att_calculated is: {self.hub_att_calculated} att is: {self.hub_att}, terminal freq offset is: {self.modemEstFreq}, self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
            self.downlink_status.append(f"------------DOWNLINK IS NOT ESTABLISHED--------------- "
                                        f"modemSync is: {self.modemSync} , modemSnr is: {self.modemSnr},modemSnr_avg is: {self.modemSnr_avg},hub_att_calculated is: {self.hub_att_calculated}, att is: {self.hub_att}, terminal freq offset is: {self.modemEstFreq}, self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
            self.downlink_pass = False
        try:
            # -------------------------db-------------------------------------
            self.full_link_DL_toTerminal_dynamic["EbNo"].append(float(self.modemSnr))
            self.full_link_DL_toTerminal_dynamic["avg_EbNo"].append(float(self.modemSnr_avg))
            self.full_link_DL_toTerminal_dynamic["Freq_Offset"].append(float(self.modemEstFreq))
            self.full_link_DL_toTerminal_dynamic["sync"].append(float(self.modemSync))
            self.full_link_DL_toTerminal_dynamic["packets_total"].append(float(self.totPacksT))
            self.full_link_DL_toTerminal_dynamic["crc"].append(float(self.crcT))
            self.full_link_DL_toTerminal_dynamic["droped"].append(float(self.dropedT))
            self.full_link_DL_toTerminal_dynamic["HW_att"].append(self.hub_att)
            self.full_link_DL_toTerminal_dynamic["HW_att_calculated"].append(self.hub_att_calculated)
            self.full_link_DL_toTerminal_dynamic["details"].append(self.downlink_status)

        finally:
            if not self.downlink_pass:
                self.down_linkStatus.set("Fail")
                self.downLinkLabl.config(bg="tomato")
                set_has_test_failed(True)
            else:
                self.down_linkStatus.set("Pass")
                self.downLinkLabl.config(bg="pale green")

            im.logger.log(logging.INFO, "saving full_link_DL_toTerminal_dynamic to DB...")
            self.full_link_DL_toTerminal_dynamic["status"] = self.down_linkStatus.get()

            col_name = self.collection_names[11]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.full_link_DL_toTerminal_dynamic.copy())

            # add test results to general_tester_data
            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {'downlink_results': self.full_link_DL_toTerminal_dynamic}}
            mycol.update_one(myquery, newvalues)

        end_time = datetime.datetime.now()
        print(end_time)
        im.logger.log(logging.INFO, f"ends at {end_time}")
        logging.info(end_time)
        print(f"sum ot time is: {end_time - init_time}")
        im.logger.log(logging.INFO, f"sum ot time is: {end_time - init_time}")
        logging.info(f"sum ot time is: {end_time - init_time}")
        self.rcvD.disconnect()
        print("Done !")
        im.logger.log(logging.INFO, "Done !")
        logging.info("Done !")

        self.me.set_product_type(self.prodType)
        self.me.saveTheWorkBookWithtimestamp()

