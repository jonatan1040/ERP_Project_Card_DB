from Tests.commFunctions import *
from Tests.all_init import *
import datetime
import TesterGUI.init_gui as im
import pdb
from datetime import datetime


class down_link(allInitDefinitions):
    def __init__(self, stOrDy, down_linkStatus, downLinkLbl, product_type, hw_version, all_strck, rcvD, rcvDH, rcvC,
                 is_downlink_active, downlink_evm, downlink_evmStatus, downlink_evmLbl):
        self.exit_downlink_or_evm = False
        self.stat = {}
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        self.parameters = get_params_file()
        self.hub_att_calib = self.parameters["tests"][8]["down_link"]["hub_att_calib"]
        self.get_terminal_ebno_res = 0
        self.modemSnr = -1
        self.modemEstFreq = 0
        self.modemSync = 0
        self.modemEnN0Rem = 0
        self.prodType = product_type
        self.freq_tx = self.parameters["tests"][8]["down_link"]["freq_tx_tested"][0]
        self.freq_rx = self.parameters["tests"][8]["down_link"]["freq_rx_tested"]
        self.droped_crc_precentage_from_total = self.parameters["tests"][8]["down_link"][
            "droped_crc_precentage_from_total"]
        self.downlink_rx_freq_offset_limit = self.parameters["tests"][8]["down_link"]["downlink_rx_freq_offset_limit"]
        self.hub_att_upper_limit = self.parameters["tests"][8]["down_link"]["hub_att_upper_limit"]
        self.hub_att_lower_limit = self.parameters["tests"][8]["down_link"]["hub_att_lower_limit"]
        self.downlink_pass = False
        self.down_linkStatus = down_linkStatus
        self.downLinkLabl = downLinkLbl
        self.start_ebno_avg = False
        self.modemSnr_avg = -1
        self.terminal_ebno__flag = True
        self.stOrDy = stOrDy
        self.downlink_status = []
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.hub_att_calculated = 0
        self.id_general = get_id_for_db_doc()
        self.stop_thread = False
        self.mytestercard = get_testercard()
        self.hub_att = 60
        self.hub_tx = 1370
        self.hub_rx = self.parameters["tests"][8]["down_link"]["hub_rx"]
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"down Link Test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.totPacksT = 0
        self.crcT = 0
        self.dropedT = 0
        self.rcvD.disconnect_reconnect()
        self.all_strck.MxFEAxiRegMsg["addr"] = 0x6e
        self.all_strck.MxFEAxiRegMsg["data"] = 0
        self.rcvD.send_MxFEAxiRegMsg()
        print(f"start time:{datetime.now().strftime('%d-%m-%Y,%H-%M-%S')}")
        self.full_link_DL_toTerminal_dynamic = {}
        self.downlink_doc_reset()
        self.downlink_att_selected = {}
        self.downlink_evm = downlink_evm
        self.downlink_evmStatus = downlink_evmStatus
        self.downlink_evmLbl = downlink_evmLbl
        self.downlink_evm_test_results = {}

    def downlink_doc_reset(self):
        self.full_link_DL_toTerminal_dynamic2 = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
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

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))
        self.init_time = datetime.now()

    def modem_config(self):
        get_file_debugger().debug(f"modem_config")
        self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"][
            "modType"]
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"][
            "symRate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = \
        self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["spreadFact"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = \
        self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["preIntrvl"]
        self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"][
            "codeRate"]
        get_file_debugger().debug(
            f"self.all_strck.modemConfigMsg_v2['modType']:{self.all_strck.modemConfigMsg_v2['modType']},"
            f"self.all_strck.modemConfigMsg_v2['symRate']:{self.all_strck.modemConfigMsg_v2['symRate']},"
            f"self.all_strck.modemConfigMsg_v2['spreadFact']:{self.all_strck.modemConfigMsg_v2['spreadFact']},"
            f"self.all_strck.modemConfigMsg_v2['preIntrvl']:{self.all_strck.modemConfigMsg_v2['preIntrvl']},"
            f"self.all_strck.modemConfigMsg_v2['codeRate']:{self.all_strck.modemConfigMsg_v2['codeRate']},")

    def config_terminal(self, freq):
        self.rcvD.dynamic_antenna(rxtx=0, leftright=1, freq=freq, verShift=0, horShift=0)
        self.modem_config()
        self.rcvD.config_modem_rx()
        config_Hub_modem_rx(self.rcvDH, self.all_strck, 'downlink')
        config_Hub_modem_tx(self.rcvDH, self.all_strck, 'downlink')
        # Config the UUT Terminal :
        self.all_strck.setFnPllCalib["data"] = 0
        self.rcvD.turn_fn_calib()  # disable fnpll
        self.rcvD.turn_tpc_calib(0)  # disable tpc
        self.rcvD.turn_lo_calib(0)  # disable lo
        self.rcvD.change_tx_state(0)  # change it from save to off
        self.all_strck.Admv4420FreqMsg["rfFreq"] = freq
        self.rcvD.send_Admv4420FreqMsg()

    def config_hub(self):
        ConfigHubRxFreq(self.rcvC, self.all_strck, self.hub_rx)
        time.sleep(0.5)
        ConfigHubTxFreq(self.rcvC, self.all_strck, self.hub_tx)
        self.all_strck.setTxGainMsg["txGain"] = float(80.0)
        ConfigHubTxAtt(self.rcvC, self.all_strck, float(80))

    def config_tester_card_downlink(self, freq):
        print(f"freq is: {freq}, config_tester_card_downlink")
        print("freq is: {freq}, config tester card downlink...")
        get_file_debugger().debug(f"freq is: {freq}, config tester card downlink...")
        print(f"freq:{freq}")
        get_file_debugger().debug(f"freq:{freq}")
        print(f"freq is: {freq}, self.hub_tx:{self.hub_tx}")
        get_file_debugger().debug(f"freq is: {freq}, self.hub_tx:{self.hub_tx}")
        self.mytestercard.recover_connection()
        self.mytestercard.set_upConverterATT1(0)
        time.sleep(0.5)
        self.mytestercard.set_upConverterATT2(0)
        time.sleep(0.5)
        self.mytestercard.config_upconverter(rfFreq=freq * 1e6, ifFreq=self.hub_tx * 1e6)

    def update_link_params_T(self):
        start_time = datetime.now()
        time_diff = 0
        while self.totPacksT < 500 and time_diff < 60:
            print(f"update_link_params_T")
            data_packets_status = self.rcvD.get_data_packets_status()
            print(f'data_packets_status:{data_packets_status}')
            self.totPacksT += data_packets_status[2]
            self.crcT += data_packets_status[3]
            self.dropedT += data_packets_status[5]
            time_diff = int((datetime.now() - start_time).total_seconds())
            print(f"self.totPacksT, self.crcT, self.dropedT : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")
            get_file_debugger().debug(
                f"self.totPacksT, self.crcT, self.dropedT : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")
        get_file_debugger().debug(
            f"self.totPacksT1, self.crcT1, self.dropedT1 : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")
        print(f"self.totPacksT1, self.crcT1, self.dropedT1 : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")

    def destract_terminal_ebno_res(self):
        if self.get_terminal_ebno_res == -1:
            self.modemSnr = None
            self.modemEstFreq = None
            self.modemSync = None
            self.modemEnN0Rem = None
            print(f"self.get_terminal_ebno_res == -1:{self.get_terminal_ebno_res}")
            get_file_debugger().debug(f"self.get_terminal_ebno_res == -1:{self.get_terminal_ebno_res}")
        else:
            self.modemSnr = self.get_terminal_ebno_res[1]
            self.modemEstFreq = self.get_terminal_ebno_res[2]
            self.modemSync = self.get_terminal_ebno_res[3]
            self.modemEnN0Rem = self.get_terminal_ebno_res[4]
            print(f"self.modemSnr:{self.modemSnr}")
            print(f"self.modemEstFreq:{self.modemEstFreq}")
            print(f"self.modemSync:{self.modemSync}")
            print(f"self.modemEnN0Rem:{self.modemEnN0Rem}")
            get_file_debugger().debug(f"self.modemSnr:{self.modemSnr},"
                                      f"self.modemEstFreq:{self.modemEstFreq}, "
                                      f"self.modemSync:{self.modemSync}, "
                                      f"self.modemEnN0Rem:{self.modemEnN0Rem}, ")

    def create_downlink_ku(self, freq):
        print(f"freq is: {freq}, create_downlink_ku")
        get_file_debugger().debug(f"freq is: {freq}, create_downlink_ku")
        self.rcvDH.disconnect_reconnect()
        self.config_hub()
        self.config_terminal(freq)
        time.sleep(1)
        self.config_tester_card_downlink(freq)  # updownconverter emulator

        for self.hub_att in range(60, -10, -10):
            print(f"freq is: {freq}, hub att is: {self.hub_att}")
            get_file_debugger().debug(f"hub att is: {self.hub_att}")
            ConfigHubTxAtt(self.rcvC, self.all_strck, float(self.hub_att))
            self.modem_config()
            self.rcvD.disconnect_reconnect()
            self.rcvD.config_modem_rx()
            self.rcvD.change_tx_state(0)
            self.rcvD.disconnect_reconnect()
            self.get_terminal_ebno_res = self.rcvD.get_terminal_ebno()
            self.destract_terminal_ebno_res()
            if self.modemSync == 1:
                im.logger.log(logging.INFO, f"terminal is synced: {self.modemSync}")
                print(f"freq is: {freq}, modemSync is: {self.modemSync},att is:{self.hub_att} and EBNO is: {self.modemSnr}")
                get_file_debugger().debug(
                    f"freq is: {freq}, modemSync is: {self.modemSync},att is:{self.hub_att} and EBNO is: {self.modemSnr}")
                while self.modemSnr > 0.25 or -0.25 > self.modemSnr:  # and times < 6:
                    if 0 <= self.hub_att <= 60:  # and times < 6:
                        print(f"freq is: {freq}, modemSync1 is: {self.modemSync},att1 is:{self.hub_att} and EBNO1 is: {self.modemSnr}")
                        get_file_debugger().debug(
                            f"freq is: {freq}, modemSync1 is: {self.modemSync},att1 is:{self.hub_att} and EBNO1 is: {self.modemSnr}")
                        self.hub_att += self.modemSnr
                        print(f"freq is: {freq}, modemSync2 is: {self.modemSync},att2 is:{self.hub_att} and EBNO2 is: {self.modemSnr}")
                        get_file_debugger().debug(
                            f"freq is: {freq}, modemSync2 is: {self.modemSync},att2 is:{self.hub_att} and EBNO2 is: {self.modemSnr}")
                        ConfigHubTxAtt(self.rcvC, self.all_strck, float(self.hub_att))
                        time.sleep(5)
                        count = 0
                        self.modemSnr_avg = -1
                        im.logger.log(logging.INFO, f"checking SNR...SNR is:{self.modemSnr}")
                        while count < 8:
                            get_file_debugger().debug(f"count:{count}")
                            self.rcvD.disconnect_reconnect()
                            self.get_terminal_ebno_res = self.rcvD.get_terminal_ebno()
                            self.destract_terminal_ebno_res()
                            self.modemSnr_avg = self.modemSnr_avg + self.modemSnr
                            count += 1
                        self.modemSnr_avg = self.modemSnr_avg / (count + 1)
                        get_file_debugger().debug(f"self.modemSnr_avg:{self.modemSnr_avg}")
                    else:
                        break
            if self.modemSync == 1 and -0.5 < self.modemSnr_avg < 0.5:
                im.logger.log(logging.INFO,
                              f"terminal is synced: {self.modemSync}. SNR in range,SNR is:  {self.modemSnr}")
                self.hub_att_calculated = self.hub_att + self.hub_att_calib - self.modemSnr_avg
                print(
                    f'freq is: {freq}, self.hub_att: {self.hub_att},self.hub_att_calib: {self.hub_att_calib},self.modemSnr_avg: {self.modemSnr_avg}')
                get_file_debugger().debug(
                    f"freq is: {freq}, self.hub_att: {self.hub_att},self.hub_att_calib: {self.hub_att_calib},self.modemSnr_avg: {self.modemSnr_avg}")
                print(f'freq is: {freq}, self.hub_att_calculated: {self.hub_att_calculated}')
                get_file_debugger().debug(f"freq is: {freq}, self.hub_att_calculated: {self.hub_att_calculated}")
                self.update_link_params_T()
                if abs(self.modemEstFreq) < self.downlink_rx_freq_offset_limit and \
                        self.totPacksT * self.droped_crc_precentage_from_total / 100 > \
                        self.crcT and self.totPacksT * self.droped_crc_precentage_from_total / 100 > self.dropedT and self.hub_att_lower_limit <= self.hub_att_calculated <= self.hub_att_upper_limit:
                    get_file_debugger().debug(
                        f"abs(self.modemEstFreq) is: {abs(self.modemEstFreq)},self.downlink_rx_freq_offset_limit is:{self.downlink_rx_freq_offset_limit},"
                        f"self.totPacksT is: {self.totPacksT},"
                        f"self.droped_crc_precentage_from_total / 100 is: {self.droped_crc_precentage_from_total / 100},"
                        f"self.dropedT is: {self.dropedT},self.hub_att_lower_limit is: {self.hub_att_lower_limit},self.hub_att_calculated is: {self.hub_att_calculated},self.hub_att_upper_limit is: {self.hub_att_upper_limit},"
                        )
                    print(f"------------DOWNLINK ESTABLISHED--------------- "
                          f"freq is: {freq}, modemSync is: {self.modemSync} , modemSnr is: {self.modemSnr},modemSnr_avg is: {self.modemSnr_avg},hub_att_calculated is: {self.hub_att_calculated}, att is: {self.hub_att}, terminal freq offset is: {self.modemEstFreq}, self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
                    im.logger.log(logging.INFO, f"------------DOWNLINK ESTABLISHED--------------- "
                                                f"freq is: {freq}, modemSync is: {self.modemSync} , modemSnr  is: {self.modemSnr},modemSnr_avg is: {self.modemSnr_avg}, hub_att_calculated is: {self.hub_att_calculated},att is: {self.hub_att}, terminal freq offset is: {self.modemEstFreq}, self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
                    get_file_debugger().debug(f"------------DOWNLINK ESTABLISHED--------------- "
                                              f"freq is: {freq}, modemSync is: {self.modemSync} , modemSnr  is: {self.modemSnr},modemSnr_avg is: {self.modemSnr_avg}, hub_att_calculated is: {self.hub_att_calculated},att is: {self.hub_att}, terminal freq offset is: {self.modemEstFreq}, self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT}, self.dropedT: {self.dropedT}")
                    self.downlink_pass = True
                    if self.downlink_evm == 1:
                        import Tests.EVM as evm_test
                        self.evm_test = evm_test.downlink_evm(self.rcvDH, self.rcvC, self.rcvD, freq, self.all_strck, self.downlink_evm,
                                                     self.downlink_evmStatus, self.downlink_evmLbl, self.hub_att_calculated)
                        self.downlink_evm_test_res = self.evm_test.activate_downlink_evm_test()
                        get_file_debugger().debug(f"self.downlink_evm_test_res: {self.downlink_evm_test_res}")
                        print(f'self.downlink_evm_test_res: {self.downlink_evm_test_res}')
                        if self.downlink_evm_test_res["status"].lower() == "fail":
                            self.exit_downlink_or_evm = True
                        self.downlink_evm_test_results[f'{freq}'] = self.downlink_evm_test_res
                        get_file_debugger().debug(f"self.downlink_evm_test_results: {self.downlink_evm_test_results}")
                        print(f'self.downlink_evm_test_results: {self.downlink_evm_test_results}')
                print('break')
                break
        print(f"freq is: {freq}, hub att5: {self.hub_att}")
        get_file_debugger().debug(f"hub att5: {self.hub_att}")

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

    def activate_down_link(self):
        get_file_debugger().debug(f"down Link Test Started at {self.init_time}! ")
        # play_text('down Link Test Started')
        self.down_linkStatus.set("Execution")
        self.downLinkLabl.config(bg="gold2")

        for i, freq in enumerate(self.freq_rx):
            self.downlink_pass = False
            self.exit_downlink_or_evm = False
            # if i == 0 or (i>0 and self.stat and self.downlink_evm_test_results and self.stat[self.freq_rx[i-1]].lower() == "pass" and self.downlink_evm_test_results[str(self.freq_rx[i-1])]['status'].lower() == "pass"):
            if get_params_file()["tests"][11]["gps"]["run_amulator"] == 1:
                turn_gps_amulator_off()
            self.mytestercard.turn_gps(0)
            time.sleep(2)
            self.mytestercard.turn_off_amp_to_sa()
            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            reset_check_ping_ext_count()
            [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            if addr and rtt != '':
                reset_hub_card()
                reset_tester_card()
                self.mytestercard.recover_connection()

                self.create_downlink_ku(freq)
                # self.mtd2_burn_invert(invert, rx_freq_offset)
                if not self.downlink_pass:
                    print(f"---DOWNLINK IS NOT ESTABLISHED---"
                          f"freq is: {freq}, modemSync is: {self.modemSync} - should be 1, EBNO is: {self.modemSnr} should be in the rang of -0.5 to 0.5,modemSnr_avg is: {self.modemSnr_avg} should be in the rang of -0.25 to 0.25,hub_att_calculated is: {self.hub_att_calculated} "
                          f"should be in the rang of {self.hub_att_lower_limit} to {self.hub_att_upper_limit}, att is: {self.hub_att}, terminal freq offset is: {abs(self.modemEstFreq)} should be < {self.downlink_rx_freq_offset_limit}, "
                          f"self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT} should be < {self.totPacksT * self.droped_crc_precentage_from_total / 100}, self.dropedT: {self.dropedT} should be < {self.totPacksT * self.droped_crc_precentage_from_total / 100}")
                    im.logger.log(logging.INFO, f"---DOWNLINK IS NOT ESTABLISHED---"
                                                f"freq is: {freq}, modemSync is: {self.modemSync} - should be 1, EBNO is: {self.modemSnr} should be in the rang of -0.5 to 0.5,modemSnr_avg is: {self.modemSnr_avg} should be in the rang of -0.25 to 0.25,hub_att_calculated is: {self.hub_att_calculated} "
                                                f"should be in the rang of {self.hub_att_lower_limit} to {self.hub_att_upper_limit}, att is: {self.hub_att}, terminal freq offset is: {abs(self.modemEstFreq)} should be < {self.downlink_rx_freq_offset_limit}, "
                                                f"self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT} should be < {self.totPacksT * self.droped_crc_precentage_from_total / 100}, self.dropedT: {self.dropedT} should be < {self.totPacksT * self.droped_crc_precentage_from_total / 100}")
                    self.downlink_status.append(f"---DOWNLINK IS NOT ESTABLISHED---"
                                                f"freq is: {freq}, modemSync is: {self.modemSync} - should be 1, EBNO is: {self.modemSnr} should be in the rang of -0.5 to 0.5,modemSnr_avg is: {self.modemSnr_avg} should be in the rang of -0.25 to 0.25,hub_att_calculated is: {self.hub_att_calculated} "
                                                f"should be in the rang of {self.hub_att_lower_limit} to {self.hub_att_upper_limit}, att is: {self.hub_att}, terminal freq offset is: {abs(self.modemEstFreq)} should be < {self.downlink_rx_freq_offset_limit}, "
                                                f"self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT} should be < {self.totPacksT * self.droped_crc_precentage_from_total / 100}, self.dropedT: {self.dropedT} should be < {self.totPacksT * self.droped_crc_precentage_from_total / 100}")
                    get_file_debugger().debug(f"---DOWNLINK IS NOT ESTABLISHED---"
                                              f"freq is: {freq}, modemSync is: {self.modemSync} - should be 1, EBNO is: {self.modemSnr} should be in the rang of -0.5 to 0.5,modemSnr_avg is: {self.modemSnr_avg} should be in the rang of -0.25 to 0.25,hub_att_calculated is: {self.hub_att_calculated} "
                                              f"should be in the rang of {self.hub_att_lower_limit} to {self.hub_att_upper_limit}, att is: {self.hub_att}, terminal freq offset is: {abs(self.modemEstFreq)} should be < {self.downlink_rx_freq_offset_limit}, "
                                              f"self.totPacksT: {self.totPacksT}, self.crcT: {self.crcT} should be < {self.totPacksT * self.droped_crc_precentage_from_total / 100}, self.dropedT: {self.dropedT} should be < {self.totPacksT * self.droped_crc_precentage_from_total / 100}")
            else:
                self.downlink_status.append(f'could not ping to terminal in downlink test start')
            # else:
            #     if not self.downlink_evm_test_results:
            #         self.downlink_status.append(f'for freq array index {i} downlink evm self.downlink_evm_test_results is {self.downlink_evm_test_results}')
            #     elif not self.stat:
            #         self.downlink_status.append(f'for freq array index {i} downlink self.stat is {self.stat}')
            #     elif self.stat[self.freq_rx[i-1]].lower() == "fail" and self.downlink_evm_test_results[self.freq_rx[i-1]].lower() == "fail":
            #         self.downlink_status.append(f'for {self.freq_rx[i-1]} downlink and downlink evm are fail')
            #     elif self.stat[self.freq_rx[i-1]].lower() == "pass" and self.downlink_evm_test_results[self.freq_rx[i-1]].lower() == "fail":
            #         self.downlink_status.append(f'for {self.freq_rx[i-1]} downlink evm is fail')
            #     elif self.stat[self.freq_rx[i-1]].lower() == "fail" and self.downlink_evm_test_results[self.freq_rx[i-1]].lower() == "pass":
            #         self.downlink_status.append(f'for {self.freq_rx[i-1]} downlink is fail')
            #     else:
            #         self.downlink_status.append(f'for {self.freq_rx[i-1]} downlink is {self.stat[self.freq_rx[i-1]].lower()} and downlink evm is {self.downlink_evm_test_results[self.freq_rx[i-1]].lower()}')
            self.downlink_doc_reset()

            if not self.downlink_pass:
                self.stat[freq] = "Fail"
                self.exit_downlink_or_evm = True
            else:
                self.stat[freq] = "Pass"

            self.create_test_duration()
            self.full_link_DL_toTerminal_dynamic2["EbNo"].append(float(self.modemSnr))
            self.full_link_DL_toTerminal_dynamic2["avg_EbNo"].append(float(self.modemSnr_avg))
            self.full_link_DL_toTerminal_dynamic2["Freq_Offset"].append(float(self.modemEstFreq))
            self.full_link_DL_toTerminal_dynamic2["sync"].append(float(self.modemSync))
            self.full_link_DL_toTerminal_dynamic2["packets_total"].append(float(self.totPacksT))
            self.full_link_DL_toTerminal_dynamic2["crc"].append(float(self.crcT))
            self.full_link_DL_toTerminal_dynamic2["droped"].append(float(self.dropedT))
            self.full_link_DL_toTerminal_dynamic2["HW_att"].append(self.hub_att)
            self.full_link_DL_toTerminal_dynamic2["HW_att_calculated"].append(self.hub_att_calculated)
            self.full_link_DL_toTerminal_dynamic2["details"].append(self.downlink_status)
            self.full_link_DL_toTerminal_dynamic2["status"] = self.stat[freq]
            self.full_link_DL_toTerminal_dynamic2["start_date"] = self.init_time
            self.full_link_DL_toTerminal_dynamic2["end_date"] = self.end_time
            self.full_link_DL_toTerminal_dynamic2["duration"] = self.test_duration
            self.full_link_DL_toTerminal_dynamic[f"{freq}"] = self.full_link_DL_toTerminal_dynamic2
            self.downlink_att_selected[str(freq)] = self.hub_att

            if self.exit_downlink_or_evm:
                break

        # if any(status.lower() == "fail" for status in self.stat.values()):
        # self.down_linkStatus.set("Fail")
        # play_text('down Link Test Fail')
        # self.downLinkLabl.config(bg="tomato")
        # set_has_test_failed(True)
        # else:
        # self.down_linkStatus.set("Pass")
        # play_text('down Link Test Pass')
        # self.downLinkLabl.config(bg="pale green")

        downlink_total_res = 'Pass' if self.stat and all(v.lower() == 'pass' for v in self.stat.values()) else 'Fail'
        if downlink_total_res.lower() == 'pass':
            self.full_link_DL_toTerminal_dynamic["status"] = 'pass'
        else:
            self.full_link_DL_toTerminal_dynamic["status"] = 'fail'

        # add test results to downlink for downlink
        col_name = self.collection_names[11]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.full_link_DL_toTerminal_dynamic.copy())

        # add test results to general_tester_data for downlink
        myquery = {"_id": self.id_general}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'downlink_results': self.full_link_DL_toTerminal_dynamic}}
        mycol.update_one(myquery, newvalues)

        if self.downlink_evm == 1:
            download_evm_status_result = bool(self.downlink_evm_test_results) and all(
                v.get("status", "").lower() == "pass" for v in self.downlink_evm_test_results.values())
            if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 0:
                if self.downlink_evm_test_results:
                    if download_evm_status_result:
                        self.downlink_evmLbl.config(bg="pale green")
                        self.downlink_evm_test_results["status"] = "pass"
                        self.downlink_evmStatus.set("Pass")
                    else:
                        self.downlink_evmLbl.config(bg="tomato")
                        self.downlink_evm_test_results["status"] = "fail"
                        self.downlink_evmStatus.set("Fail")
                        set_has_test_failed(True)
                # else:
                #     self.downlink_evmLbl.config(bg="tomato")
                #     self.downlink_evm_test_results["status"] = "fail"
                #     self.downlink_evmStatus.set("Fail")
                #     set_has_test_failed(True)
            else:
                if self.downlink_evm_test_results:
                    set_has_test_failed(False)
                    self.downlink_evmLbl.config(bg="pale green")
                    self.downlink_evmStatus.set("Pass")
                    self.downlink_evm_test_results["status"] = "pass"
                    set_real_test_status('downlink_evmStatus', self.downlink_evmStatus)

            # add test results to downlink_evm for downlink evm
            col_name = self.collection_names[45]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.downlink_evm_test_results.copy())

            # add test results to general_tester_data for downlink evm
            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {f'downlink_evm_results': self.downlink_evm_test_results}}
            mycol.update_one(myquery, newvalues)

        get_file_debugger().debug(f"down Link ended at {self.end_time}")
        print(f"down Link test duration: {self.test_duration}")
        get_file_debugger().debug(f"down Link test duration: {self.test_duration}")
        # self.rcvD.disconnect()
        # play_text('down Link Test finished')
        print(f"down link test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"down link test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"down Link test duration: {self.test_duration}")
        get_file_debugger().debug(f"down link test finished at {datetime.now()} !")

        if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.down_linkStatus.set("Pass")
            self.downLinkLabl.config(bg="pale green")
            set_has_test_failed(False)
            set_real_test_status('down_linkStatus', self.down_linkStatus)
        else:
            if any(status.lower() == "fail" for status in self.stat.values()):
                set_has_test_failed(True)
                self.down_linkStatus.set("Fail")
                self.downLinkLabl.config(bg="tomato")
            else:
                self.down_linkStatus.set("Pass")
                self.downLinkLabl.config(bg="pale green")
        return self.downlink_evm_test_results
