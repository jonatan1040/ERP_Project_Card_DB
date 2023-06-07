import logging
import time
from datetime import datetime
from tkinter import messagebox
from Drivers.ExcelCtrl import *
from Drivers.Terminal.SendDataMsg import *
from Drivers.Terminal.ReadEthData import *
from Tests.commFunctions import *
from Drivers.StepEngineCtrl import *
from Drivers.DigAtt64bit import *
from Drivers.Spectrum_bb60c import *
import TesterGUI.init_gui as im
from Tests.all_init import *
from Tests.commFunctions import get_params_file
import json
import pdb


class tcxo_cal(allInitDefinitions):
    def __init__(self, TcxoCalStatus, tcxoCalLbl, unitSnum, product_type, hw_version,all_strck,rcvD):
        self.all_strck=all_strck
        self.rcvD=rcvD
        self.stop_thread = False
        self.unitSnum = unitSnum
        self.Signal_freq = 26.0
        self.ang_x = self.ang_y = 0
        self.tpc_val = 3
        self.TcxoCalStatus = TcxoCalStatus
        self.tcxocalLbl = tcxoCalLbl
        self.hwVersion = hw_version
        self.sa_test_index = 0
        self.status = []
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.prodType = product_type
        self.rx_freq_offset = 0
        self.tx_offset_invert = 0
        self.parameters = get_params_file()

        self.unit_Freq = self.parameters["tests"][2]["tcxo_freq_cal"]["tx_freq"]
        self.rx_freq_max_limit = self.parameters["tests"][2]["tcxo_freq_cal"]["rx_freq_max_limit"]
        self.center = self.parameters["tests"][2]["bb_device_configs"][0]['center']
        self.span = self.parameters["tests"][2]["bb_device_configs"][0]['span']
        self.ref_level = self.parameters["tests"][2]["bb_device_configs"][0]['ref_level']
        self.rbw = self.parameters["tests"][2]["bb_device_configs"][0]['rbw']
        self.vbw = self.parameters["tests"][2]["bb_device_configs"][0]['vbw']
        self.sweep_time = self.parameters["tests"][2]["bb_device_configs"][0]['sweep_time']
        # self.mybb60csa = bb60c_scpi()
        # from bb_series.examples.python.bb60c import bb60c_scpi2
        # self.bb60c = bb60c_scpi2()
        self.tx_check_arr = []
        super().__init__()

    # def rcv_the_packets(self):
    #     for [data, addr] in self.rcvD.start_receiving():
    #         self.rcvD.updateFeildsFromInputMsg()
    #         self.update_temp()
    #         if self.stop_thread:
    #             break
    #
    # def update_temp(self):
    #     RfTemp = 0
    #     if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8:
    #         RfTemp = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #     self.temp = [self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15,
    #                  self.rcvD.all_strck.batParamRep["digTemp"], RfTemp]
    #
    # def send_packets(self):
    #     time_to_wait = 0.5
    #     while True:
    #         self.rcvD.send_receive_order()
    #         # read rf temp
    #         self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #         self.all_strck.PICReadWriteMsg["addr"] = 8
    #         self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #         time.sleep(time_to_wait)
    #         if self.stop_thread:
    #             break

    def config_uut(self):
        # calib to default -> off
        print('enter config uut')
        self.rcvD.disconnect()
        self.rcvD.connect2device()
        self.rcvD.send_receive_order()
        self.rcvD.poly_searchmode_calib()
        self.rcvD.turn_tpc_calib(0)
        self.rcvD.turn_lo_calib(0)
        from Tests.commFunctions import set_TPC
        self.rcvD.set_TPC(self.tpc_val,'tcxo')

        # open_Tx_pic()
        # self.rcvD.change_tx_state(2)
        # if self.prodType == "Ku":
        #     self.unit_Freq = 14000
        # pdb.set_trace()

        self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.unit_Freq)
        # pdb.set_trace()

        self.all_strck.Lmx2592FreqMsg["val"] = self.unit_Freq
        # pdb.set_trace()
        self.rcvD.send_lmx2592()
        # self.rcvD.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
        # transmit LO (MB register)
        # print("turn LO on...")
        # im.logger.log(logging.INFO, "turn LO on")
        # self.all_strck.MxFEAxiRegMsg["addr"] = 0x71
        # self.all_strck.MxFEAxiRegMsg["data"] = 0x0
        # # self.rcvD.send_the_message("MxFEAxiRegMsg", self.all_strck.MxFEAxiRegMsg)
        # self.rcvD.send_MxFEAxiRegMsg()
        # time.sleep(0.1)
        # # turn off modem (PIC register)
        # print("turn off modem...")
        # im.logger.log(logging.INFO, "turn off modem")
        # self.all_strck.PICReadWriteMsg["opcode"] = self.iCD.PIC_REG_SET_GET
        # self.all_strck.PICReadWriteMsg["addr"] = 4
        # self.all_strck.PICReadWriteMsg["data"] = 0x708
        # self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
        # self.rcvD.get_PICReadWriteMsg()
        self.rcvD.change_tx_state(2)
        counter = 0
        # pdb.set_trace()
        # while (not self.rcvD.check_tx_state() or not (sum_ch_i(self.parameters["tx_check_current"]))) and (counter < 10):
        while (self.rcvD.check_tx_state() or not (sum_ch_i(self.tpc_val,'tcxo'))) and (counter < 10):
            self.rcvD.set_TPC(20)
            self.rcvD.change_tx_state(2)
            time.sleep(3)
            self.rcvD.set_TPC(self.tpc_val,'tcxo')
            counter = counter + 1
        if (self.rcvD.check_tx_state() or not (sum_ch_i(self.tpc_val,'tcxo'))) and counter == 10:
            self.tx_check_arr.append('tx_is_off')
        else:
            self.tx_check_arr.append('tx_is_on')
    # def get_sa_result(self):
    #     try:
    #         result = self.mybb60csa.peak_search()
    #         while result == None:
    #             time.sleep(5)
    #             result = self.get_result_from_sa()
    #             time.sleep(5)
    #         while result[1] == 0 or result[0] == 0:
    #             time.sleep(5)
    #             result = self.get_result_from_sa()
    #             time.sleep(5)
    #         return result
    #     except TypeError:
    #         print("caught TypeError")
    #         time.sleep(8)
    #         self.mybb60csa.recover()
    #         self.get_sa_result()
    #     except:
    #         print("caught Exception")
    #         time.sleep(8)
    #         self.mybb60csa.recover()
    #         self.get_sa_result()

    def activate(self, id_general):
        im.logger.log(logging.INFO, f"TCXO Test Started at {datetime.now()}! ")

        self.TcxoCalStatus.set("Execution")
        self.tcxocalLbl.config(bg="gold2")

        # turn_ps_on(0)
        # turn_ps_on()
        # time.sleep(18)
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # pdb.set_trace()
        # self.rcvD.send_receive_order()
        # self.rcvD.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_hub_receive_order()
        # time.sleep(0.5)
        # pdb.set_trace()
        reset_tester_card()
        # import pdb
        # pdb.set_trace()
        # self.sdm.send_the_message("polygon_update_search", self.sdm.all_strck.polygozn_update_search)
        # time.sleep(2)
        # self.sdm.send_the_message("write_enable_status", self.sdm.all_strck.write_enable_status)
        # print(f"tcxo isdue:{CheckPingAllAngles(self.unitSnum, 3)}")
        # self.rcvD.poly_and_enable_status()
        # self.rcvD.turn_search_mode()  # 1Xd1
        # pdb.set_trace()
        self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
        # self.all_strck.modemConfigMsg_v2["opcode"] = self.all_strck.iCD.IOT_MODEM_CONFIG_TX
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["downconverter_config"]["symbol_rate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["downconverter_config"]["spread_factor"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
        self.rcvD.config_modem_tx()

        # pdb.set_trace()
        val2Dac = 0

        start_time = datetime.now()
        print(start_time)
        im.logger.log(logging.INFO, f"start time: {start_time}")
        # self.ws3.append(["start time", start_time])
        try:
            print("config tester card ...")
            im.logger.log(logging.INFO, "config tester card ...")

            self.mytestercard.recover_connection()
            self.mytestercard.turn_on_amp_to_sa()

            self.mytestercard.config_ku_downconverter(rfFreq=self.unit_Freq * 1e6, ifFreq=3000 * 1e6)
            # time.sleep(5)

            dt = datetime.now().strftime('%d-%m-%Y')
            filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['debug_folder'])
            filename = str(filename).replace('{dt}', dt)
            filename = pathlib.Path(filename)
            filename.parent.mkdir(exist_ok=True, parents=True)
            logging.basicConfig(filename=filename, level=logging.DEBUG)

            # for n in range(2):
            self.config_uut()
            time.sleep(0.5)
            self.rcvD.signal_select()
            # pdb.set_trace()

            # ref_lvl = -30.0
            # # config sa:
            # span = 20.0 * 1e6
            # expected_freq_in_sa = 3.0
            # self.mybb60csa.freq(expected_freq_in_sa * 1e9)
            # time.sleep(0.3)
            # self.mybb60csa.span(span)
            # time.sleep(0.3)
            # self.mybb60csa.ref_lvl(ref_lvl)
            # time.sleep(0.3)
            # self.mybb60csa.rbw(0.1 * 1e3)
            # time.sleep(0.1)
            # self.mybb60csa.vbw_auto()

            # self.stop_thread = False
            # t1 = threading.Thread(target=self.rcv_the_packets)
            # t1.start()
            # t2 = threading.Thread(target=self.send_packets)
            # t2.start()
            # pdb.set_trace()

            # peak search in narrow span
            print("configure bb60c sa...V2")
            im.logger.log(logging.INFO, "configure bb60c sa...V2")

            # sa_results = self.get_sa_result()
            # print(f'spike sa_result:{sa_results}')
            # import pdb
            # pdb.set_trace()
            # self.mybb60csa.close_spike()
            # self.mybb60csa.close_device()
            self.bb60c.open_device()
            time.sleep(0.5)
            self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
            time.sleep(0.5)
            # pdb.set_trace()
            # time.sleep(0.5)
            # self.bb60c.device_initialize()
            # time.sleep(0.5)
            # self.rcvD.change_tx_state(2)
            # self.rcvD.check_tx_state()


            # pdb.set_trace()
            # from Tests.commFunctions import get_product_type,get_static_or_dynamic
            # self.rcvD.set_TPC(20)
            # self.rcvD.change_tx_state(2)
            # time.sleep(3)
            # a = []
            # r=0
            # if get_product_type() == 'Ku' and get_static_or_dynamic() == 'dynamic':
            #     r = len(self.iCD.TPC_VEC_KU)
            # elif get_product_type() == 'Ku' and get_static_or_dynamic() == 'static':
            #     r = len(self.iCD.TPC_VEC_KU_STATIC)
            # elif get_product_type() == 'Ka' and get_static_or_dynamic() == 'dynamic':
            #     r = len(self.iCD.TPC_VEC_KA)
            # elif get_product_type() == 'Ka' and get_static_or_dynamic() == 'static':
            #     r = len(self.iCD.TPC_VEC_KA_STATIC)
            # for x in range(r):
            #     self.rcvD.set_TPC(x, 'tcxo')
            #     time.sleep(3)
            #     print(f'tpc val is: {x}')
            #     a.append(sum_ch_i_original())
            # print(f'len(a) is: {len(a)}')
            # print(f'a is: {a}')
            # pdb.set_trace()

            print(f'self.tpc_val:{self.tpc_val}')
            self.rcvD.set_TPC(self.tpc_val, 'tcxo')
            counter = 0
            while (self.rcvD.check_tx_state() or not (sum_ch_i(self.tpc_val,'tcxo'))) and (counter < 10):
                self.rcvD.set_TPC(20)
                self.rcvD.change_tx_state(2)
                time.sleep(3)
                self.rcvD.set_TPC(self.tpc_val, 'tcxo')
                counter = counter + 1
            if (self.rcvD.check_tx_state() or not (sum_ch_i(self.tpc_val,'tcxo'))) and counter == 10:
                self.tx_check_arr.append('tx_is_off')
            else:
                self.tx_check_arr.append('tx_is_on')
            print(f'self.tpc_val2:{self.tpc_val}')
            sa_results = self.bb60c.peak_search()
            print(f'tcxo sa_results:{sa_results}')
            self.pout = sa_results[1]
            print(f'self.pout:{self.pout}')
            self.bb60c.plot(f'TCXO pout for freq {str(self.unit_Freq)}')
            self.bb60c.close_device()
            # pdb.set_trace()

            # print('stop here')
            # pdb.set_trace()

            # ping_eth = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)  # returns -1 if no ping
            # if ping_eth != -1:
            #     round_ping_eth = round(ping_eth * 1000, 5)
            #     print(f"round_ping_eth:{round_ping_eth}")
            # else:
            #     print('can not ping')
            # print(f"sa_results: {sa_results}")
            if sa_results[1] < get_params_file()["tests"][2]["tcxo_freq_cal"]["sa_min_limit"]:
                # reset_tester_card()
                # time.sleep(3)
                # self.rcvD.send_receive_order()
                # self.rcvD.poly_and_enable_status()
                # self.rcvD.turn_search_mode()  # 1Xd1
                # # pdb.set_trace()
                # self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
                # self.all_strck.modemConfigMsg_v2["symRate"] = 22
                # self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
                # self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
                # self.rcvD.config_modem_tx()
                # print(f"smaller then 80")
                # pdb.set_trace()
                # self.config_uut()
                # time.sleep(0.5)
                # sa_results = self.get_sa_result()
                tkinter.messagebox.showwarning(title="Automation Warning",
                                               message=f"TCXO - sa result is under {get_params_file()['tests'][2]['tcxo_freq_cal']['sa_min_limit']} cretiria,sa result is:{sa_results[1]} please check system")
                self.status.append(f'sa result is under -80,sa result is:{sa_results[1]}')

            # ref_lvl = sa_results[1] + 25
            # self.mybb60csa.ref_lvl(ref_lvl)
            logging.info(sa_results)
            # time.sleep(180)
            # print(f"sa_results1: {sa_results}")
            print(f"sa_results[0]: {sa_results[0]}")
            print(f"self.center: {self.center}")
            tcxo_res = sa_results[0] - self.center
            print(f"tcxo_res: {tcxo_res}")
            # default_tx = 14137.757e6
            # default_rx = 11086.273e6
            # crystal_freq = 40e6
            # pdb.set_trace()
            self.rx_freq_offset = round(float(self.center-(sa_results[0])),2)
            # self.rx_freq_offset = round(float((sa_results[0])-self.center),2)
            if abs(self.rx_freq_offset)>self.rx_freq_max_limit:
                self.status.append(f'self.rx_freq_offset is {self.rx_freq_offset},should be less then {self.rx_freq_max_limit}')
            print(f"self.rx_freq_offset: {self.rx_freq_offset}")
            val2Dac = 0

            print("Done tcxo cal process !")
            im.logger.log(logging.INFO, "Done tcxo cal process !")
            # pdb.set_trace()

        finally:
            # self.stop_thread = True
            # t1.join()
            # t2.join()
            self.rcvD.change_tx_state(1)
            # pdb.set_trace()

            # change params in mtd2 file
            from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
            mtd_to_burn = "2"
            extention_type = get_params_file()["paths"]["mtd2_extention"]
            db3 = MongoConn_mtd(mtd_to_burn, extention_type)
            kwargs = {"dac_val": val2Dac, "rx_freq_offset": self.rx_freq_offset, "tx_offset_invert": self.tx_offset_invert}
            db3.change_mtd2_file(**kwargs)

            # burn mtd2 file to terminal
            from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
            file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
            file_name = str(file_name).replace('{num}', mtd_to_burn)
            download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
            file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            try:
                self.me.saveMtdFile(file_location)
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
                print('mtd2 was changed and burn to terminal')
                im.logger.log(logging.INFO, "mtd2 was changed and burn to terminal")
            except:
                self.status.append("burn mtd2 failed")
                print("burn mtd2 failed")
                im.logger.log(logging.ERROR, "burn mtd1 failed")
           #print(f"rebooting terminal after mtd2 burn")
           #im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
           #turn_ps_on(0)
           #time.sleep(2)
           #turn_ps_on()
           ## time.sleep(18)
           #from Drivers.test import CheckSwHwPicRegs
           #CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
           #CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

            # pdb.set_trace()
            # self.rcvD.send_receive_order()
            # time.sleep(0.5)
            # self.rcvDH.send_receive_order()
            # time.sleep(0.5)
            # self.rcvDH.send_hub_receive_order()
            # time.sleep(0.5)
            # pdb.set_trace()

            print(datetime.now())
            im.logger.log(logging.INFO, f"datetime.now() {datetime.now()}")
            im.logger.log(logging.INFO, f"all time that test took: {datetime.now() - start_time}")
            # self.ws3.append(["end time", datetime.now()])
            # self.mybb60csa.close_spike()
            # self.mybb60csa.close_device()
            # save results to excel
            # print("saving to excel...")
            # im.logger.log(logging.INFO, "saving to excel...")
            # self.ws3.append(["X", "Y", "clkDac val", "Tpc", "rx_freq_offset", "tx_offset_invert", "Tpc-ref 71",
            #                  "Tpc-PIC reg 4", "Dig Temp", "Rf temp"])
            # self.ws3.append([float(self.ang_x), float(self.ang_y), float(val2Dac), self.tpc_val, rx_freq_offset,
            #                  tx_offset_invert, self.iCD.TPC_VEC[self.tpc_val][0], self.iCD.TPC_VEC[self.tpc_val][1],
            #                  self.temp[1], self.temp[2]])
            # self.ws3.append(["", "status"])

            # db
            tcxo_cal_dict = {
                "location": get_tester_db_name(),
                "SN": get_serial_number(),
                'date': datetime.now(),
                "_id": id_general,
                "start_time": start_time,
                # "x": float(self.ang_x),
                # "y": float(self.ang_y),
                "clkDac val": float(val2Dac),
                "tpc": self.tpc_val,
                "rx_freq_offset": self.rx_freq_offset,
                "pout": float(self.pout),
                "tx_offset_invert": self.tx_offset_invert,
                # "Tpc-ref 71": self.iCD.TPC_VEC[self.tpc_val][0],
                # "Tpc-PIC reg 4": self.iCD.TPC_VEC[self.tpc_val][1],
                # "dig_temp": self.temp[1],
                # "rf_temp": self.temp[2],
                "status": '',  # pass / fail
                "details": self.status,  # reasons of fail
                "end_time": datetime.now()
            }

            # pdb.set_trace()

            if len(self.status) == 0:
                self.TcxoCalStatus.set("Pass")
                self.tcxocalLbl.config(bg="pale green")
                # self.ws3.append(["", "Pass"])
                # self.ws3.append(["", "The status is:"])
                # self.ws3.append(["", "Pass"])
                tcxo_cal_dict["status"] = 'Pass'
            else:
                self.TcxoCalStatus.set("Fail")
                self.tcxocalLbl.config(bg="tomato")
                occurrences = []
                for index, element in enumerate(self.tx_check_arr):
                    if element == 'tx_is_off':
                        self.status.append(
                            f'the tx check array is {self.tx_check_arr} and in index: {index},we got value of: {element}')
                # self.ws3.append(["", "Fail"])
                # self.ws3.append(["", "The status is:"])
                # self.ws3.append(self.status)
                tcxo_cal_dict["status"] = 'Fail'
                set_has_test_failed(True)

            set_product_type(self.prodType)
            # self.me.set_product_type(self.prodType)
            # self.me.saveTheWorkBookWithtimestamp()

            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[17]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            mycol.insert_one(tcxo_cal_dict)

            # add test results to general_tester_data
            myquery = {"_id": id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            newvalues = {"$set": {'tcxo_test_result': {'tcxo_result': tcxo_cal_dict}}}
            mycol.update_one(myquery, newvalues)

            # self.parameters["cells"][3]["general_results"]["tcxo_cal"]["val2dac"] = val2Dac
            im.logger.log(logging.INFO, "saving to parameters json...")
            # with open(self.params_file_path, 'w') as json_file:
            #     json.dump(self.parameters, json_file, indent=4)
            # save_json(self.parameters,)
            print(f'Done TCXO Test At {datetime.now()}!')
            im.logger.log(logging.INFO, f'Done TCXO Test At {datetime.now()}!')
            # pdb.set_trace()
