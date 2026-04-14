from SW.sw_burn_via_ssh import SwViaSsh
from Tests.commFunctions import *
from Tests.all_init import *
import datetime
from Drivers.DigAtt64bit import DigAtt64
from datetime import datetime
import TesterGUI.init_gui as im
import pdb


class up_link(allInitDefinitions):
    def __init__(self, stOrDy, up_linkStatus, upLinkLbl, id_general, product_type, hw_version, all_strck, rcvD, rcvDH,
                 rcvC, uplink_evm, uplink_evmStatus, uplink_evmLbl):
        self.stat = {}
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        self.digital_att_calib = get_params_file()["tests"][9]["up_link"]["digital_att_calib"]
        self.prodType = product_type
        self.antena_type = get_static_or_dynamic()
        self.parameters = get_params_file()
        self.freq_tx = get_params_file()["tests"][9]["up_link"]["freq_tx_tested"]
        self.freq_rx = get_params_file()["tests"][9]["up_link"]["freq_rx_tested"][0]
        self.droped_crc_precentage_from_total = get_params_file()["tests"][9]["up_link"][
            "droped_crc_precentage_from_total"]
        self.uplink_rx_freq_offset_limit = get_params_file()["tests"][9]["up_link"]["uplink_rx_freq_offset_limit"]
        self.digital_att_upper_limit = get_params_file()["tests"][9]["up_link"]["digital_att_upper_limit"]
        self.digital_att_lower_limit = get_params_file()["tests"][9]["up_link"]["digital_att_lower_limit"]
        self.digital_att_calculated = None
        self.uplink_pass = False
        self.up_linkStatus = up_linkStatus
        self.upLinkLabl = upLinkLbl
        self.modemSnr_avg = None
        self.stOrDy = stOrDy
        self.uplink_status = []
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.get_hub_ebno_res = None
        self.modemSnr = None
        self.modemEstFreq = None
        self.modemSync = None
        self.modemEnN0Rem = None
        self.numOfTry = None
        self.my_eng = MyStepEngine("azimuth")
        self.p1db_tpc_val_arr = get_arr_tpc_from_p1db()
        print(f"self.p1db_tpc_val_arr: {self.p1db_tpc_val_arr}")
        get_file_debugger().debug(f"self.p1db_tpc_val_arr: {self.p1db_tpc_val_arr}")
        print(f"self.p1db_tpc_val_arr[1]: {self.p1db_tpc_val_arr[1]}")
        get_file_debugger().debug(f"self.p1db_tpc_val_arr[1]: {self.p1db_tpc_val_arr[1]}")
        self.working_point = get_working_point()
        print(f"self.working_point uplink: {self.working_point}")
        get_file_debugger().debug(f"self.working_point uplink: {self.working_point}")
        self.id_general = id_general
        self.digital_att = None
        self.mytestercard = get_testercard()
        self.totPacksH = 0
        self.crcH = 0
        self.dropedH = 0
        self.hub_tx = 1370
        self.hub_rx = get_params_file()["tests"][9]["up_link"]["hub_rx"]
        self.hub_rx_ku_downconverter = get_params_file()["tests"][9]["up_link"]["hub_rx_ku_downconverter"]
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"uplink Test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.tx_check_arr = []
        self.myAtt = DigAtt64()
        self.up_link_UL_toHub_dynamic = {}
        self.uplink_doc_reset()
        self.uplink_att_selected = {}
        self.uplink_evm = uplink_evm
        self.uplink_evmStatus = uplink_evmStatus
        self.uplink_evmLbl = uplink_evmLbl
        self.evm_test_results = {}
        self.exit_uplink_or_evm = False

    def uplink_doc_reset(self):
        self.up_link_UL_toHub_dynamic2 = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "status": "",
            "EbNo": [],
            "avg_EbNo": [],
            "Freq_Offset": [],
            "sync": [],
            "packets_total": [],
            "crc": [],
            "droped": [],
            "dig_Att": [],
            "dig_att_calculated": [],
            "selected_tpc": None,
            'details': []
        }

    def modem_config_mesage(self):
        self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["tests"][9]["up_link"]["terminal_modemconfig"]["modType"]
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["tests"][9]["up_link"]["terminal_modemconfig"]["symRate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["tests"][9]["up_link"]["terminal_modemconfig"]["spreadFact"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["tests"][9]["up_link"]["terminal_modemconfig"]["preIntrvl"]
        self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["tests"][9]["up_link"]["terminal_modemconfig"]["codeRate"]

    def config_tester_card_uplink(self,term_tx):
        print("config tester card uplink...")
        get_file_debugger().debug(f"config tester card uplink...")
        self.mytestercard.recover_connection()
        if self.prodType == "Ka".lower():
            if get_is_sau():
                self.mytestercard.config_ka_downconverter(rfFreq=term_tx * 1e6,
                                                          ifFreq=self.hub_rx_ku_downconverter * 1e6)
            else:
                self.mytestercard.config_ka_downconverter(rfFreq=term_tx * 1e6 - 6 * 1e6,
                                                          ifFreq=self.hub_rx_ku_downconverter * 1e6
                                                                 # + (
                                                                 #      self.parameters["downconverter_config"][
                                                                 #          "symbol_rate"] *
                                                                 #      self.parameters["downconverter_config"][
                                                                 #          "spread_factor"] *
                                                                 #      self.parameters["downconverter_config"][
                                                                 #          "constant"] * 1000)
                                                          )
                self.rcvD.signal_select('00506666662607')
        elif self.prodType == "Ku".lower():
            self.mytestercard.config_ku_downconverter(rfFreq=term_tx * 1e6,
                                                      ifFreq=self.hub_rx_ku_downconverter * 1e6 + (
                                                                  self.parameters["tests"][9]["up_link"]["downconverter_config"][
                                                                      "symbol_rate"] *
                                                                  self.parameters["tests"][9]["up_link"]["downconverter_config"][
                                                                      "spread_factor"] *
                                                                  self.parameters["tests"][9]["up_link"]["downconverter_config"][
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

    def terminal_config(self,freq_tx,term_tx):
        self.rcvD.disconnect_reconnect()
        self.rcvD.dynamic_antenna(rxtx=0, leftright=1, freq=self.freq_rx, verShift=0, horShift=0) # for rx
        self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=freq_tx, verShift=0, horShift=0) # for tx
        self.modem_config_mesage()
        self.rcvD.config_modem_rx()
        self.rcvD.config_modem_tx()
        self.all_strck.setFnPllCalib["data"] = 0
        self.rcvD.turn_fn_calib()
        self.rcvD.turn_tpc_calib(0)
        self.rcvD.turn_lo_calib(0)
        self.rcvD.turn_rx_off()
        self.all_strck.Lmx2592FreqMsg["val"] = term_tx
        self.rcvD.send_lmx2592()
        self.config_tester_card_uplink(term_tx)

    def hub_config(self):
        config_Hub_modem_tx(self.rcvDH, self.all_strck,'uplink')
        config_Hub_modem_rx(self.rcvDH, self.all_strck,'uplink')
        ConfigHubTxAtt(self.rcvC, self.all_strck, float(89))
        ConfigHubRxFreq(self.rcvC, self.all_strck, self.hub_rx)
        ConfigHubTxFreq(self.rcvC, self.all_strck, self.hub_tx)

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))
        self.init_time = datetime.now()

    def create_uplink_ku(self,freq_tx,term_tx):
        print(f"create_uplink_ku")
        get_file_debugger().debug(f"create_uplink_ku")
        self.terminal_config(freq_tx,term_tx)
        self.myAtt.set_attenuation(60.0)
        self.hub_config()

        # pdb.set_trace()
        # tx_check_current_options(self.rcvD, 'uplink', self.iCD)
        # pdb.set_trace()

        self.rcvD.set_TPC(20)
        if get_is_sau():
            self.rcvD.change_tx_state(0) # in sau there is a bug that amit needs to handel after setting tx modulation i need to send tx turn oof and only then tx turn on in order for packets to continue sending
        self.rcvD.change_tx_state(2)
        time.sleep(3)
        counter = 0
        counter_bool = True
        while (self.rcvD.check_tx_state()[0] or not (sum_ch_i(self.p1db_tpc_val_arr[1],"uplink"))[0]) and counter_bool:
            self.rcvD.set_TPC(20)
            if get_is_sau():
                self.rcvD.change_tx_state(0)
            self.rcvD.change_tx_state(2)
            time.sleep(3)
            self.rcvD.set_TPC(self.p1db_tpc_val_arr[1])
            counter = counter + 1
            if counter == 10:
                counter_bool = False
                self.tx_check_arr.append('tx_is_off')
        self.rcvD.set_TPC(self.p1db_tpc_val_arr[1])
        if len(self.tx_check_arr) == 0:
            print(f"freq_tx:{freq_tx},term_tx:{term_tx}")
            get_file_debugger().debug(f"freq_tx:{freq_tx},term_tx:{term_tx}")
            for self.digital_att in range(60, -10, -10):
                print(f"self.digital_att: {self.digital_att}")
                get_file_debugger().debug(f"self.digital_att: {self.digital_att}")
                print(f"self.modemSync11:{self.modemSync}")
                get_file_debugger().debug(f"self.modemSync11:{self.modemSync}")
                self.myAtt.set_attenuation(float(self.digital_att))
                time.sleep(5)
                self.rcvDH.disconnect_reconnect()
                self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                # Check for -1 and break out if true
                if self.get_hub_ebno_res == -1:
                    self.uplink_status.append(f'no communication with hub 1, self.get_hub_ebno_res == -1')
                    break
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
                    print(f"freq_tx2:{freq_tx},term_tx2:{term_tx}")
                    get_file_debugger().debug(f"freq_tx2:{freq_tx},term_tx2:{term_tx}")
                    outer_count = 0
                    while -0.25 > self.modemSnr or self.modemSnr > 0.25 and outer_count <= 50:
                        print(f"self.digital_att567: {self.digital_att}")
                        get_file_debugger().debug(f"self.digital_att567: {self.digital_att}")
                        print(f"outer_count: {outer_count}")
                        get_file_debugger().debug(f"outer_count: {outer_count}")
                        print(f"self.modemSnr777: {self.modemSnr}")
                        get_file_debugger().debug(f"self.modemSnr777: {self.modemSnr}")
                        if 0 <= self.digital_att <= 60:  # and times < 6:
                            self.digital_att += self.modemSnr
                            self.myAtt.set_attenuation(float(self.digital_att))
                            time.sleep(5)
                            self.rcvDH.disconnect_reconnect()
                            self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                            print(f"self.digital_att2: {self.digital_att}")
                            print(f"self.modemSnr2:{self.modemSnr}")
                            print(f"self.modemEstFreq2:{self.modemEstFreq}")
                            print(f"self.modemSync2:{self.modemSync}")
                            print(f"self.modemEnN0Rem2:{self.modemEnN0Rem}")
                            get_file_debugger().debug(f"self.digital_att2: {self.digital_att}")
                            get_file_debugger().debug(f"self.modemSnr2:{self.modemSnr}")
                            get_file_debugger().debug(f"self.modemEstFreq2:{self.modemEstFreq}")
                            get_file_debugger().debug(f"self.modemSync2:{self.modemSync}")
                            get_file_debugger().debug(f"self.modemEnN0Rem2:{self.modemEnN0Rem}")
                            # Check for -1 and break out if true
                            if self.get_hub_ebno_res == -1:
                                self.uplink_status.append(f'no communication with hub 2, self.get_hub_ebno_res == -1')
                                break
                            self.modemSnr = self.get_hub_ebno_res[1]
                        else:
                            self.digital_att -= abs(self.modemSnr)
                            self.myAtt.set_attenuation(float(self.digital_att))
                            time.sleep(5)
                            self.rcvDH.disconnect_reconnect()
                            self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                            print(f"self.digital_att3: {self.digital_att}")
                            print(f"self.modemSnr3:{self.modemSnr}")
                            print(f"self.modemEstFreq3:{self.modemEstFreq}")
                            print(f"self.modemSync3:{self.modemSync}")
                            print(f"self.modemEnN0Rem3:{self.modemEnN0Rem}")
                            get_file_debugger().debug(f"self.digital_att3: {self.digital_att}")
                            get_file_debugger().debug(f"self.modemSnr3:{self.modemSnr}")
                            get_file_debugger().debug(f"self.modemEstFreq3:{self.modemEstFreq}")
                            get_file_debugger().debug(f"self.modemSync3:{self.modemSync}")
                            get_file_debugger().debug(f"self.modemEnN0Rem3:{self.modemEnN0Rem}")
                        outer_count = outer_count + 1
                    print(f"self.modemSnr888: {self.modemSnr}")
                    get_file_debugger().debug(f"self.modemSnr888: {self.modemSnr}")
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
                count = 0
                self.modemSnr_avg = 0
                # pdb.set_trace()
                while count < 8:
                    self.rcvDH.disconnect_reconnect()
                    self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                    # Check for -1 and break out if true
                    if self.get_hub_ebno_res == -1:
                        self.uplink_status.append(f'no communication with hub 3, self.get_hub_ebno_res == -1')
                        break
                    self.modemSnr = self.get_hub_ebno_res[1]
                    self.modemSnr_avg += self.get_hub_ebno_res[1]
                    count = count + 1
                self.modemSnr_avg = self.modemSnr_avg / (count + 1)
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
                        if self.uplink_evm == 1:
                            import Tests.EVM as uplink_evm_test
                            self.evm_test = uplink_evm_test.uplink_evm(self.rcvDH, self.rcvC, self.rcvD, freq_tx, self.all_strck,
                                                         self.uplink_evm,
                                                         self.uplink_evmStatus, self.uplink_evmLbl, self.digital_att_calculated)
                            self.evm_test_res = self.evm_test.activate_uplink_evm_test()
                            get_file_debugger().debug(f"self.evm_test_res: {self.evm_test_res}")
                            print(f'self.evm_test_res: {self.evm_test_res}')
                            if self.evm_test_res["status"].lower() == "fail":
                                self.exit_uplink_or_evm = True
                            self.evm_test_results[f'{freq_tx}'] = self.evm_test_res
                            get_file_debugger().debug(f"self.evm_test_results: {self.evm_test_results}")
                            print(f'self.evm_test_results: {self.evm_test_results}')
                    break
                print(f"self.modemEstFreq:{self.modemEstFreq}")
                print(f"self.totPacksH2: {self.totPacksH}, self.crcH2: {self.crcH}, self.dropedH2: {self.dropedH}")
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
        # if self.modemSync == 0:
        # pdb.set_trace()

    def mtd2_burn(self,rx_freq_offset):
        # change params in mtd2 file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        if get_is_sau():
            kwargs = {"dac_val": 0, "rx_freq_offset": 20000, "tx_offset_invert": 0}
        else:
            kwargs = {"dac_val": 0, "rx_freq_offset": rx_freq_offset,
                      "tx_offset_invert": 0}
        db3.change_mtd2_file(**kwargs)

        # burn mtd2 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            saveMtdFile(file_location)
            if get_is_sau():
                from mtd_burn.burn_mtd_file_to_terminal import SauBurnMtd
                sau = SauBurnMtd()
                sau.conn_to_host()
                sau.sau_burn_mtd2()
                sau.close_ssh_conn()
                print('mtd2 was changed and burn to terminal')
            else:
                from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                print('mtd2 was changed and burn to terminal')
                get_file_debugger().debug(f'mtd2 was changed and burn to terminal')
        finally:
            print('end')
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

    def mtd2_burn_invert(self, invert, rx_freq_offset):
        # change params in mtd2 file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        if get_is_sau():
            kwargs = {"dac_val": 0, "rx_freq_offset": 20000, "tx_offset_invert": 0}
        else:
            kwargs = {"dac_val": 0, "rx_freq_offset": rx_freq_offset,
                      "tx_offset_invert": invert}
        db3.change_mtd2_file(**kwargs)

        # burn mtd2 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            saveMtdFile(file_location)
            if get_is_sau():
                from mtd_burn.burn_mtd_file_to_terminal import SauBurnMtd
                sau = SauBurnMtd()
                sau.conn_to_host()
                sau.sau_burn_mtd2()
                sau.close_ssh_conn()
                print('mtd2 was changed and burn to terminal')
            else:
                from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                print('mtd2 was changed and burn to terminal')
                get_file_debugger().debug(f'mtd2 was changed and burn to terminal')
        finally:
            print('end')
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

    def activate_up_link(self):
        get_file_debugger().debug(f"Up Link Test Started at {datetime.now()}! ")
        print(f"Up Link Test Started at {datetime.now()}! ")
        # play_text('up link Test Started')

        self.up_linkStatus.set("Execution")
        self.upLinkLabl.config(bg="gold2")

        if get_is_sau():
            sw = SwViaSsh()
            sw.create_ssh_conn()
            sw.conn_to_host()
            sw.create_ftp_conn()
            sw.change_remote_path("/media/SDcard/json_files/rcp_db.json")
            sw.ftp_download_file()
            sw.modify_json("rcp","uplink")
            sw.ftp_upload_file()
            sw.delete_dir_files_from_device("/media/configs/")
            sw.close_ftp_conn()
            sw.ssh_sync()
            sw.ssh_reboot_device()
            sw.close_ssh_conn()
            check_ping_exist(get_params_file()['ips']['unit_ip'])

        stat = []
        for index,freq_tx in enumerate(self.freq_tx):
            term_tx = self.term_tx[index]
            # self.mtd2_burn(get_rx_freq_offset())
            # self.mtd2_burn_invert(1,get_rx_freq_offset())
            self.exit_uplink_or_evm = False
            print(f"rebooting terminal before uplink")
            get_file_debugger().debug(f"rebooting terminal before uplink")
            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            reset_check_ping_ext_count()
            [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            if addr and rtt != '':
                reset_tester_card()
                reset_hub_card()
                self.mytestercard.recover_connection()
                ConfigHubTxAtt(self.rcvC, self.all_strck, float(89.75))
                # move the engine to the working point x,y
                print(f"self.working_point uplink2: {self.working_point}")
                get_file_debugger().debug(f"self.working_point uplink2: {self.working_point}")
                self.my_eng.rotate_absolute(str(self.working_point[0]))
                self.my_eng.change_engine_type()
                self.my_eng.rotate_absolute(str(self.working_point[1]))
                self.my_eng.change_engine_type()

                # pdb.set_trace()
                # self.mtd2_burn(-get_rx_freq_offset())
                self.create_uplink_ku(freq_tx,term_tx)

                # rx_freq_offset = 0
                if not self.uplink_pass:
                    print(f"self.modemEstFreq is555: {self.modemEstFreq}")
                    print(f"---UPLINK IS NOT ESTABLISHED---"
                    f"modemSync is: {self.modemSync} - should be 1, EBNO is: {self.modemSnr} should be in the rang of -0.5 to 0.5,modemSnr_avg is: {self.modemSnr_avg} should be in the rang of -0.25 to 0.25," \
                    f"terminal freq offset is: {abs(self.modemEstFreq)} should be < {self.uplink_rx_freq_offset_limit}, digital_att_calculated is {self.digital_att_calculated} "
                    f"should be in the rang of {self.digital_att_lower_limit} to {self.digital_att_upper_limit}, att is: {self.digital_att}, "
                    f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH} should be < {self.totPacksH * self.droped_crc_precentage_from_total / 100}, self.dropedH: {self.dropedH} should be < {self.totPacksH * self.droped_crc_precentage_from_total / 100}")
                    im.logger.log(logging.INFO, f"---UPLINK IS NOT ESTABLISHED---"
                    f"modemSync is: {self.modemSync} - should be 1, EBNO is: {self.modemSnr} should be in the rang of -0.5 to 0.5,modemSnr_avg is: {self.modemSnr_avg} should be in the rang of -0.25 to 0.25," \
                    f"terminal freq offset is: {abs(self.modemEstFreq)} should be < {self.uplink_rx_freq_offset_limit}, digital_att_calculated is {self.digital_att_calculated} "
                    f"should be in the rang of {self.digital_att_lower_limit} to {self.digital_att_upper_limit}, att is: {self.digital_att}, "
                    f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH} should be < {self.totPacksH * self.droped_crc_precentage_from_total / 100}, self.dropedH: {self.dropedH} should be < {self.totPacksH * self.droped_crc_precentage_from_total / 100}")
                    get_file_debugger().debug(f"---UPLINK IS NOT ESTABLISHED---"
                    f"modemSync is: {self.modemSync} - should be 1, EBNO is: {self.modemSnr} should be in the rang of -0.5 to 0.5,modemSnr_avg is: {self.modemSnr_avg} should be in the rang of -0.25 to 0.25," \
                    f"terminal freq offset is: {abs(self.modemEstFreq)} should be < {self.uplink_rx_freq_offset_limit}, digital_att_calculated is {self.digital_att_calculated} "
                    f"should be in the rang of {self.digital_att_lower_limit} to {self.digital_att_upper_limit}, att is: {self.digital_att}, "
                    f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH} should be < {self.totPacksH * self.droped_crc_precentage_from_total / 100}, self.dropedH: {self.dropedH} should be < {self.totPacksH * self.droped_crc_precentage_from_total / 100}")
                    self.uplink_status.append(f"---UPLINK IS NOT ESTABLISHED---"
                    f"modemSync is: {self.modemSync} - should be 1, EBNO is: {self.modemSnr} should be in the rang of -0.5 to 0.5,modemSnr_avg is: {self.modemSnr_avg} should be in the rang of -0.25 to 0.25," \
                    f"terminal freq offset is: {abs(self.modemEstFreq)} should be < {self.uplink_rx_freq_offset_limit}, digital_att_calculated is {self.digital_att_calculated} "
                    f"should be in the rang of {self.digital_att_lower_limit} to {self.digital_att_upper_limit}, att is: {self.digital_att}, "
                    f"self.totPacksH: {self.totPacksH}, self.crcH: {self.crcH} should be < {self.totPacksH * self.droped_crc_precentage_from_total / 100}, self.dropedH: {self.dropedH} should be < {self.totPacksH * self.droped_crc_precentage_from_total / 100}")
            else:
                self.uplink_status.append(f'could not ping to terminal in uplink test start')
            self.uplink_doc_reset()

            self.uplink_doc_reset()

            if not self.uplink_pass:
                self.stat[freq_tx] = "Fail"
                self.exit_uplink_or_evm = True
            else:
                self.stat[freq_tx] = "Pass"

            self.create_test_duration()
            self.up_link_UL_toHub_dynamic2['start_date'] = self.init_time
            self.up_link_UL_toHub_dynamic2['end_date'] = self.end_time
            self.up_link_UL_toHub_dynamic2['duration'] = self.test_duration
            self.up_link_UL_toHub_dynamic2["status"] = stat[freq_tx]
            if self.modemSnr is not None:
                self.up_link_UL_toHub_dynamic2["EbNo"].append(float(self.modemSnr))
            else:
                self.up_link_UL_toHub_dynamic2["EbNo"].append(self.modemSnr)
            if self.modemSnr_avg is not None:
                self.up_link_UL_toHub_dynamic2["avg_EbNo"].append(float(self.modemSnr_avg))
            else:
                self.up_link_UL_toHub_dynamic2["avg_EbNo"].append(self.modemSnr_avg)
            if self.modemEstFreq is not None:
                self.up_link_UL_toHub_dynamic2["Freq_Offset"].append(float(self.modemEstFreq))
            else:
                self.up_link_UL_toHub_dynamic2["Freq_Offset"].append(self.modemEstFreq)
            if self.modemSync is not None:
                self.up_link_UL_toHub_dynamic2["sync"].append(float(self.modemSync))
            else:
                self.up_link_UL_toHub_dynamic2["sync"].append(self.modemSync)
            if self.totPacksH is not None:
                self.up_link_UL_toHub_dynamic2["packets_total"].append(float(self.totPacksH))
            else:
                self.up_link_UL_toHub_dynamic2["packets_total"].append(self.totPacksH)
            if self.crcH is not None:
                self.up_link_UL_toHub_dynamic2["crc"].append(float(self.crcH))
            else:
                self.up_link_UL_toHub_dynamic2["crc"].append(self.crcH)
            if self.dropedH is not None:
                self.up_link_UL_toHub_dynamic2["droped"].append(float(self.dropedH))
            else:
                self.up_link_UL_toHub_dynamic2["droped"].append(self.dropedH)
            self.up_link_UL_toHub_dynamic2["dig_Att"].append(self.digital_att)
            self.up_link_UL_toHub_dynamic2["dig_att_calculated"].append(self.digital_att_calculated)
            self.up_link_UL_toHub_dynamic2["selected_tpc"] = (self.p1db_tpc_val_arr[1])
            self.up_link_UL_toHub_dynamic2["details"].append(self.uplink_status)
            self.up_link_UL_toHub_dynamic[f"{freq_tx}"] = self.up_link_UL_toHub_dynamic2
            self.uplink_att_selected[str(freq_tx)] = self.digital_att

            if self.exit_uplink_or_evm:
                break

        uplink_total_res = 'Pass' if self.stat and all(v.lower() == 'pass' for v in self.stat.values()) else 'Fail'
        if uplink_total_res.lower() == 'pass':
            self.up_link_UL_toHub_dynamic["status"] = 'pass'
        else:
            self.up_link_UL_toHub_dynamic["status"] = 'fail'

        if "fail" in [s.lower() for s in stat]:
            # self.up_linkStatus.set("Fail")
            # self.upLinkLabl.config(bg="tomato")
            if len(self.tx_check_arr) != 0:
                self.uplink_status.append(f'tx on has failed')
            set_has_test_failed(True)
            # play_text('up link Test fail')
        # else:
            # self.up_linkStatus.set("Pass")
            # self.upLinkLabl.config(bg="pale green")
            # play_text('up link Test pass')

        col_name = self.collection_names[12]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.up_link_UL_toHub_dynamic.copy())

        myquery = {"_id": self.id_general}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'uplink results': self.up_link_UL_toHub_dynamic}}
        mycol.update_one(myquery, newvalues)

        # self.mtd2_burn_invert(0,-get_rx_freq_offset())
        # self.mtd2_burn_invert(1,-get_rx_freq_offset())
        # pdb.set_trace()
        self.rcvDH.disconnect()
        self.rcvC.disconnect()

        if self.uplink_evm == 1:
            upload_evm_status_result = bool(self.evm_test_results) and all(
                v.get("status", "").lower() == "pass" for v in self.evm_test_results.values())
            if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 0:
                if self.evm_test_results:
                    if upload_evm_status_result:
                        self.uplink_evmLbl.config(bg="pale green")
                        self.evm_test_results["status"] = "pass"
                        self.uplink_evmStatus.set("Pass")
                    else:
                        self.uplink_evmLbl.config(bg="tomato")
                        self.evm_test_results["status"] = "fail"
                        self.uplink_evmStatus.set("Fail")
                        set_has_test_failed(True)
                # else:
                #     self.uplink_evmLbl.config(bg="tomato")
                #     self.evm_test_results["status"] = "fail"
                #     self.uplink_evmStatus.set("Fail")
                #     set_has_test_failed(True)
            else:
                if self.evm_test_results:
                    set_has_test_failed(False)
                    self.uplink_evmLbl.config(bg="pale green")
                    self.uplink_evmStatus.set("Pass")
                    self.evm_test_results["status"] = "pass"
                    set_real_test_status('uplink_evmStatus', self.uplink_evmStatus)

            # add test results to downlink_evm for downlink evm
            col_name = self.collection_names[45]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.evm_test_results.copy())

            # add test results to general_tester_data for downlink evm
            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {f'downlink_evm_results': self.evm_test_results}}
            mycol.update_one(myquery, newvalues)

        pdb.set_trace()
        get_file_debugger().debug(f"uplink ended at {self.end_time}")
        print(f"uplink test duration: {self.test_duration}")
        get_file_debugger().debug(f"uplink test duration: {self.test_duration}")
        # play_text('up link Test finished')
        print(f"uplink test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"uplink test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"uplink test duration: {self.test_duration}")
        get_file_debugger().debug(f"uplink test finished at {datetime.now()} !")

        if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.up_linkStatus.set("Pass")
            self.upLinkLabl.config(bg="pale green")
            set_has_test_failed(False)
            set_real_test_status('up_linkStatus', self.up_linkStatus)
        else:
            if "fail" in [s.lower() for s in stat]:
                self.up_linkStatus.set("Fail")
                self.upLinkLabl.config(bg="tomato")
            else:
                self.up_linkStatus.set("Pass")
                self.upLinkLabl.config(bg="pale green")
        return self.evm_test_results
