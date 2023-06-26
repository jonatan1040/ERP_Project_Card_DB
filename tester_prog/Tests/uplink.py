from Tests.commFunctions import *
from Tests.all_init import *
import datetime


class up_link(allInitDefinitions):
    def __init__(self, stOrDy, up_linkStatus, upLinkLbl, id_general, product_type, hw_version,all_strck,rcvD,rcvDH,rcvC):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        self.digital_att_calib = get_params_file()["tests"][9]["up_link"]["digital_att_calib"]
        self.prodType = product_type
        self.antena_type = get_static_or_dynamic()
        self.parameters = get_params_file()
        self.freq_tx = get_params_file()["tests"][9]["up_link"]["freq_tx_tested"][0]
        self.freq_rx = get_params_file()["tests"][9]["up_link"]["freq_rx_tested"][0]
        # # self.EbNo2Test = get_params_file()["tests"][9]["up_link"]["EbNo_tested"][0]
        self.droped_crc_precentage_from_total = get_params_file()["tests"][9]["up_link"]["droped_crc_precentage_from_total"]
        # self.downlink_rx_freq_offset_limit = get_params_file()["tests"][9]["up_link"]["downlink_rx_freq_offset_limit"]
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
        # self.hub_ebno__flag = True
        self.stOrDy = stOrDy
        # self.hwVersion = hw_version
        # self.downlink_snr = 100
        # self.downlink_averaged_ebno = 0
        self.uplink_status = []
        # self.downlink_status = []
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.get_hub_ebno_res = 0
        self.modemSnr = 0
        self.modemEstFreq = 0
        self.modemSync = 0
        self.modemEnN0Rem = 0
        self.numOfTry = 0
        self.my_eng = MyStepEngine("azimuth")
        self.p1db_tpc_val_arr = get_arr_tpc_from_p1db()
        print(f"self.p1db_tpc_val_arr: {self.p1db_tpc_val_arr}")
        print(f"self.p1db_tpc_val_arr[1]: {self.p1db_tpc_val_arr[1]}")
        self.working_point = get_working_point()  # [0,1]
        print(f"self.working_point uplink: {self.working_point}")
        # if get_product_type() == 'Ku' and get_static_or_dynamic() == 'dynamic':
        #     self.tpc_val = 11
        # elif get_product_type() == 'Ku' and get_static_or_dynamic() == 'static':
        #     self.tpc_val = 5
        # elif get_product_type() == 'Ka' and get_static_or_dynamic() == 'dynamic':
        #     self.tpc_val = 11
        # elif get_product_type() == 'Ka' and get_static_or_dynamic() == 'static':
        #     self.tpc_val = 11
        self.status = []
        # self.index59 = 0
        # self.dlindx = 0
        self.id_general = id_general
        # self.freq_offset_terminal = 0
        self.digital_att = 0
        # self.rcvD.turn_search_mode()
        self.tx_check_arr = []
        self.mytestercard = get_testercard()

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
        }

        self.totPacksH = 0
        self.crcH = 0
        self.dropedH = 0
        print(f"start time:{datetime.datetime.now().strftime('%d-%m-%Y,%H-%M-%S')}")

    def create_uplink_ku(self):
        print(f"create_uplink_ku")
        # pdb.set_trace()
        self.rcvD.disconnect()
        self.rcvD.connect2device()
        self.rcvD.send_receive_order()
        self.rcvD.poly_searchmode_calib()
        self.rcvD.dynamic_antenna(rxtx=0, leftright=1, freq=self.freq_rx, verShift=0, horShift=0)
        self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.freq_tx, verShift=0, horShift=0)
        self.rcvD.config_modem_rx()
        self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["downconverter_config"]["symbol_rate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["downconverter_config"]["spread_factor"]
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
        self.myAtt.set_attenuation(60.0)
        config_Hub_modem_tx(self.rcvDH, self.all_strck,self.parameters["downconverter_config"]["symbol_rate"],self.parameters["downconverter_config"]["spread_factor"])
        config_Hub_modem_rx(self.rcvDH, self.all_strck,self.parameters["downconverter_config"]["symbol_rate"],self.parameters["downconverter_config"]["spread_factor"])
        ConfigHubTxAtt(self.rcvC,self.all_strck,float(89))
        ConfigHubRxFreq(self.rcvC, self.all_strck, self.hub_rx)
        ConfigHubTxFreq(self.rcvC, self.all_strck, self.hub_tx)
        self.rcvD.set_TPC(20)
        self.rcvD.change_tx_state(2)
        time.sleep(3)
        self.rcvD.set_TPC(self.p1db_tpc_val_arr[1])  #[0x122a, 0x7d0]
        counter = 0
        while (self.rcvD.check_tx_state() or not (sum_ch_i(self.p1db_tpc_val_arr[1]))) and (counter < 10):
            self.rcvD.disconnect()
            self.rcvD.connect2device()
            self.rcvD.send_receive_order()
            self.rcvD.set_TPC(20)
            self.rcvD.change_tx_state(2)
            time.sleep(3)
            self.rcvD.set_TPC(self.p1db_tpc_val_arr[1])
            counter = counter + 1
        if (self.rcvD.check_tx_state() or not (sum_ch_i(self.p1db_tpc_val_arr[1]))) and counter == 10:
            self.tx_check_arr.append('tx_is_off')
        else:
            self.tx_check_arr.append('tx_is_on')

        for self.digital_att in range(40, -10, -10):
            print(f"self.digital_att: {self.digital_att}")
            print(f"self.modemSync11:{self.modemSync}")
            self.myAtt.set_attenuation(float(self.digital_att))
            time.sleep(5)
            self.rcvDH.disconnect()
            self.rcvDH.hub_connect_socket('192.168.1.35', 8889)
            self.rcvDH.hub_send_receive_order()  # arm
            self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
            self.modemSnr = self.get_hub_ebno_res[1]
            self.modemEstFreq = self.get_hub_ebno_res[2]
            self.modemSync = self.get_hub_ebno_res[3]
            self.modemEnN0Rem = self.get_hub_ebno_res[4]
            print(f"self.modemSnr:{self.modemSnr}")
            print(f"self.modemEstFreq:{self.modemEstFreq}")
            print(f"self.modemSync:{self.modemSync}")
            print(f"self.modemEnN0Rem:{self.modemEnN0Rem}")
            if self.modemSync == 1:
                while -0.25 > self.modemSnr or self.modemSnr > 0.25:
                    print(f"self.digital_att: {self.digital_att}")
                    if 0 <= self.digital_att <= 40:  # and times < 6:
                        self.digital_att += self.modemSnr
                        self.myAtt.set_attenuation(float(self.digital_att))
                        time.sleep(5)
                        count = 0
                        self.modemSnr_avg = 0
                        while count < 8:
                            self.rcvDH.disconnect()
                            self.rcvDH.hub_connect_socket('192.168.1.35', 8889)
                            self.rcvDH.hub_send_receive_order()  # arm
                            self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                            self.modemSnr = self.get_hub_ebno_res[1]
                            self.modemSnr_avg += self.get_hub_ebno_res[1]
                            count += 1
                        self.modemSnr_avg = self.modemSnr_avg / (count + 1)
                        # self.modemSnr = self.modemSnr_avg
                    else:
                        break
            else:
                self.rcvDH.disconnect()
                self.rcvDH.hub_connect_socket('192.168.1.35', 8889)
                self.rcvDH.hub_send_receive_order()  # arm
                self.myAtt.reconnect()
                self.digital_att = float(self.myAtt.get_att())
                print(f"digital_att222:{self.digital_att}")
                print(f"digital_att222:{type(self.digital_att)}")
                print(f"self.digit_att2: {self.digital_att}")

            if self.modemSync == 1 and -0.5 < self.modemSnr_avg < 0.5:
                self.digital_att = float(self.myAtt.get_att())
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
                break
            print(f"self.modemEstFreq:{self.modemEstFreq}")
            print(f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH}, self.dropedH: {self.dropedH}")
            print(f"digital_att1: {self.digital_att}")
            print(f"self.digit_att2: {self.digital_att_calculated}")

    def config_tester_card_uplink(self):
        print("config tester card uplink...")
        im.logger.log(logging.INFO, "config tester card uplink...")
        self.mytestercard.recover_connection()
        if self.prodType == "Ka":
            self.mytestercard.config_ka_downconverter(rfFreq=self.term_tx * 1e6, ifFreq=self.hub_rx_ku_downconverter * 1e6 + (self.parameters["downconverter_config"]["symbol_rate"] * self.parameters["downconverter_config"]["spread_factor"] * self.parameters["downconverter_config"]["constant"]*1000))
            self.rcvD.signal_select('00508026c2061d')
        elif self.prodType == "Ku":
            # pdb.set_trace()
            if self.antena_type == 'dynamic':
                self.mytestercard.config_ku_downconverter(rfFreq=self.term_tx * 1e6, ifFreq=self.hub_rx_ku_downconverter * 1e6)
                self.rcvD.signal_select()
                # pdb.set_trace()
            elif self.antena_type == 'static':
                self.mytestercard.config_ku_downconverter(rfFreq=self.term_tx * 1e6, ifFreq=self.hub_rx_ku_downconverter * 1e6 + (self.parameters["downconverter_config"]["symbol_rate"] * self.parameters["downconverter_config"]["spread_factor"] * self.parameters["downconverter_config"]["constant"]*1000))
                self.rcvD.signal_select('00508026c2061d')

    def update_link_params_H(self):
        print(f"update_link_params_H")
        start_time = datetime.datetime.now()
        time_diff = 0
        while self.totPacksH < 500 and time_diff < 60:
            data_packets_status = self.rcvDH.get_hub_data_packets_status()
            print(f'data_packets_status:{data_packets_status}')
            self.totPacksH += data_packets_status[2]
            self.crcH += data_packets_status[3]
            self.dropedH += data_packets_status[5]
            time_diff = int((datetime.datetime.now() - start_time).total_seconds())
            print(f"self.totPacksH, self.crcH, self.dropedH : {self.totPacksH}, {self.crcH}, {self.dropedH}\n")
        print(f"self.totPacksH, self.crcH, self.dropedH : {self.totPacksH}, {self.crcH}, {self.dropedH}\n")

    def activate_up_link(self):
        im.logger.log(logging.INFO, f"up Link Test Started at {datetime.datetime.now()}! ")
        self.up_linkStatus.set("Execution")
        self.upLinkLabl.config(bg="gold2")
        print(f"activate_up_link")
        self.dlindx = 0
        dt = datetime.datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['debug_folder'])
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename)
        filename.parent.mkdir(exist_ok=True, parents=True)
        logging.basicConfig(filename=filename, level=logging.DEBUG)

        init_time = datetime.datetime.now()
        print(init_time)
        im.logger.log(logging.INFO, f"activate_up_link starts at {init_time}")
        logging.info(init_time)
        try:
            print(f"rebooting terminal before uplink")
            im.logger.log(logging.INFO, "rebooting terminal before uplink")
            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            reset_tester_card()
            reset_hub_card()

            # move the engine to the working point x,y
            print(f"self.working_point uplink2: {self.working_point}")
            self.my_eng.rotate_absolute(str(self.working_point[0]))
            self.my_eng.change_engine_type()
            self.my_eng.rotate_absolute(str(self.working_point[1]))
            self.my_eng.change_engine_type()

            self.create_uplink_ku()
            # pdb.set_trace()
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
                self.uplink_pass = False

            self.up_link_UL_toHub_dynamic["EbNo"].append(float(self.modemSnr))
            self.up_link_UL_toHub_dynamic["avg_EbNo"].append(float(self.modemSnr_avg))
            self.up_link_UL_toHub_dynamic["Freq_Offset"].append(float(self.modemEstFreq))  # float((self.modemEstFreq / pow(2, 16)) * 40000)
            self.up_link_UL_toHub_dynamic["sync"].append(float(self.modemSync))
            self.up_link_UL_toHub_dynamic["packets_total"].append(float(self.totPacksH))
            self.up_link_UL_toHub_dynamic["crc"].append(float(self.crcH))
            self.up_link_UL_toHub_dynamic["droped"].append(float(self.dropedH))
            self.up_link_UL_toHub_dynamic["dig_Att"].append(self.digital_att)
            self.up_link_UL_toHub_dynamic["dig_att_calculated"].append(self.digital_att_calculated)
            self.up_link_UL_toHub_dynamic["details"].append(self.uplink_status)

        finally:
            if self.uplink_pass == False:
                self.up_linkStatus.set("Fail")
                self.upLinkLabl.config(bg="tomato")
                occurrences = []
                for index, element in enumerate(self.tx_check_arr):
                    if element == 'tx_is_off':
                        self.status.append(
                            f'the tx check array is {self.tx_check_arr} and in index: {index},we got value of: {element}')
                set_has_test_failed(True)
            else:
                self.up_linkStatus.set("Pass")
                self.upLinkLabl.config(bg="pale green")


            im.logger.log(logging.INFO, "saving up_link_UL_toHub_dynamic to DB...")
            self.up_link_UL_toHub_dynamic["status"] = self.up_linkStatus.get()

            col_name = self.collection_names[12]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            mycol.insert_one(self.up_link_UL_toHub_dynamic.copy())

            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            newvalues = {"$set": {'uplink results':self.up_link_UL_toHub_dynamic}}
            mycol.update_one(myquery, newvalues)

        end_time = datetime.datetime.now()
        print(end_time)
        im.logger.log(logging.INFO, f"ends at {end_time}")
        logging.info(end_time)
        print(f"sum ot time is: {end_time - init_time}")
        im.logger.log(logging.INFO, f"sum ot time is: {end_time - init_time}")
        logging.info(f"sum ot time is: {end_time - init_time}")
        self.rcvDH.disconnect()
        self.rcvC.disconnect()
        print("Done !")
        im.logger.log(logging.INFO, "Done !")
        logging.info("Done !")
