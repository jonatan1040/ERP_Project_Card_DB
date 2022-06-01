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
from Tests.commFunctions import get_params_path
import json
import pdb


class tcxo_cal(allInitDefinitions):
    def __init__(self, TcxoCalStatus, tcxoCalLbl, unitSnum, product_type, hw_version):
        self.stop_thread = False
        self.unitSnum = unitSnum
        self.Signal_freq = 26.0
        self.ang_x = self.ang_y = 0
        self.tpc_val = 0
        self.TcxoCalStatus = TcxoCalStatus
        self.tcxocalLbl = tcxoCalLbl
        self.hwVersion = hw_version
        self.sa_test_index = 0
        self.status = []

        self.prodType = product_type

        self.parameters = get_params_path()

        self.unit_Freq = get_params_file()["cells"][2]["tests"][2]["tcxo_freq_cal"]["tx_freq"]

        self.mybb60csa = bb60c_scpi()
        super().__init__()

    def rcv_the_packets(self):
        for [data, addr] in self.rcvD.start_receiving():
            self.rcvD.updateFeildsFromInputMsg()
            self.update_temp()
            if self.stop_thread:
                break

    def update_temp(self):
        RfTemp = 0
        if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8:
            RfTemp = self.rcvD.all_strck.PICReadWriteMsg["data"]
        self.temp = [self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15,
                     self.rcvD.all_strck.batParamRep["digTemp"], RfTemp]

    def send_packets(self):
        time_to_wait = 0.5
        while True:
            self.rcvD.send_receive_order()
            # read rf temp
            self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
            self.all_strck.PICReadWriteMsg["addr"] = 8
            self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            time.sleep(time_to_wait)
            if self.stop_thread:
                break

    def config_uut(self):
        # calib to default -> off
        print('enter config uut')
        turn_tpc_calib(0)
        turn_lo_calib(0)

        # open_Tx_pic()
        change_tx_state(2)
        # if self.prodType == "Ku":
        #     self.unit_Freq = 14000
        # pdb.set_trace()
        dynamic_antenna(rxtx=4, leftright=0, freq=self.unit_Freq)
        # pdb.set_trace()

        self.all_strck.Lmx2592FreqMsg["val"] = self.unit_Freq
        self.rcvD.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
        time.sleep(1)
        # transmit LO (MB register)
        print("turn LO on...")
        im.logger.log(logging.INFO, "turn LO on")
        self.all_strck.MxFEAxiRegMsg["addr"] = 0x71
        self.all_strck.MxFEAxiRegMsg["data"] = 0x0
        self.rcvD.send_the_message("MxFEAxiRegMsg", self.all_strck.MxFEAxiRegMsg)
        time.sleep(1)
        # turn off modem (PIC register)
        print("turn off modem...")
        im.logger.log(logging.INFO, "turn off modem")
        self.all_strck.PICReadWriteMsg["opcode"] = self.iCD.PIC_REG_SET_GET
        self.all_strck.PICReadWriteMsg["addr"] = 4
        self.all_strck.PICReadWriteMsg["data"] = 0x708
        self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
        time.sleep(1)

    def get_sa_result(self):
        print("Trying to get result from signal analyzer.")
        try:
            time.sleep(0.3)
            result = self.mybb60csa.peak_search()
            while result is None:
                time.sleep(5)
                print(f"while result is None: result is {result}")
                self.sa_test_index += 1
                if self.sa_test_index >= 10:
                    tkinter.messagebox(logging.ERROR, title="sa error",
                                       message="reconnect spectrum and continue.")
                    self.sa_test_index = 0
                result = self.get_sa_result()
                time.sleep(5)
            while result[1] == 0 or result[0] == 0:
                time.sleep(5)
                print(f"while result[1] == 0 or result[0] == 0: result is {result}")
                self.sa_test_index += 1
                if self.sa_test_index >= 10:
                    tkinter.messagebox(logging.ERROR, title="sa error",
                                       message="reconnect spectrum and continue.")
                    self.sa_test_index = 0
                result = self.get_sa_result()
                time.sleep(1)
                # pdb.set_trace()
            return result
        except TypeError:
            print("caught TypeError")
            print(f"result is {result}")
            time.sleep(8)
            self.mybb60csa.recover()
            self.get_sa_result()
        except:
            print("caught Exception")
            print(f"result is {result}")
            time.sleep(8)
            self.mybb60csa.recover()
            self.get_sa_result()

    def activate(self, id_general):
        # import pdb
        # pdb.set_trace()
        poly_and_enable_status(self.rcvD)
        # pdb.set_trace()
        turn_search_mode() # 1Xd1
        config_modem_tx()

        # pdb.set_trace()
        val2Dac = 0
        rx_freq_offset = 0
        tx_offset_invert = 0
        start_time = datetime.now()
        print(start_time)
        im.logger.log(logging.INFO, f"start time: {start_time}")
        self.ws3.append(["start time", start_time])
        try:
            print("config tester card ...")
            im.logger.log(logging.INFO, "config tester card ...")

            self.mytestercard.recover_connection()
            self.mytestercard.turn_on_amp_to_sa()

            self.mytestercard.config_ku_downconverter(rfFreq=self.unit_Freq * 1e6, ifFreq=3000 * 1e6)
            # time.sleep(5)

            dt = datetime.now().strftime('%d-%m-%Y')
            filename = pathlib.Path(get_base_dir(), get_params_path()['paths']['TCXO_Cal'])
            filename = str(filename).replace('{dt}', dt)
            filename = pathlib.Path(filename)
            filename.parent.mkdir(exist_ok=True, parents=True)
            logging.basicConfig(filename=filename, level=logging.DEBUG)

            # for n in range(2):
            self.config_uut()
            time.sleep(0.5)
            # if self.prodType == "Ka":
            #     self.mytestercard.config_ka_downconverter(rfFreq=self.unit_Freq * 1e6, ifFreq=3000 * 1e6)
            # elif self.prodType == "Ku":
            #     self.mytestercard.config_ku_downconverter(rfFreq=self.unit_Freq * 1e6, ifFreq=3000 * 1e6)
            # time.sleep(5)
            # pdb.set_trace()

            ref_lvl = -40.0
            # config sa:
            span = 0.2 * 1e6
            expected_freq_in_sa = 3.0
            self.mybb60csa.freq(expected_freq_in_sa * 1e9)
            time.sleep(0.3)
            self.mybb60csa.span(span)
            time.sleep(0.3)
            self.mybb60csa.ref_lvl(ref_lvl)
            time.sleep(0.3)
            self.mybb60csa.rbw(0.1 * 1e3)
            # time.sleep(0.1)
            # self.mybb60csa.vbw_auto()

            self.stop_thread = False
            t1 = threading.Thread(target=self.rcv_the_packets)
            t1.start()
            t2 = threading.Thread(target=self.send_packets)
            t2.start()
            # pdb.set_trace()

            if self.hwVersion == "V1":
                val2Dac = 1500
                self.all_strck.clkDacMsg["val"] = val2Dac
                print(f"value to clkDacMsg = {val2Dac}")
                im.logger.log(logging.INFO, f"value to clkDacMsg = {val2Dac}")
                self.rcvD.send_the_message("clkDacMsg", self.all_strck.clkDacMsg)
                time.sleep(1)
                # check freq precision

                # peak search in narrow span
                print("configure bb60c sa...")
                im.logger.log(logging.INFO, "configure bb60c sa...")

                sa_results = self.get_sa_result()
                if sa_results[1] < -80:
                    self.config_uut()
                    time.sleep(0.5)
                    sa_results = self.get_sa_result()
                ref_lvl = sa_results[1] + 25
                self.mybb60csa.ref_lvl(ref_lvl)
                logging.info(sa_results)

                tcxo_res = sa_results[0] - expected_freq_in_sa * 1e9
                print(f"freq is {sa_results[0]} expected is {expected_freq_in_sa * 1e9}")
                print(tcxo_res)
                im.logger.log(logging.INFO, f"tcxo_res {tcxo_res}")

                ctime1 = datetime.now()
                unit_react = 0
                #  to cancel the next line after SW fix.
                if self.prodType != "Ku":
                    while self.rcvD.all_strck.batParamRep["digTemp"] == 0 or self.rcvD.all_strck.PICReadWriteMsg[
                        "data"] == 255:
                        time.sleep(0.01)
                        unit_react += 1
                        if unit_react > 2000:
                            print("unit didn't react...")
                            im.logger.log(logging.ERROR,
                                          f"unit didn't react for {2000 * 0.01} sec... stopping the test.")
                            tkinter.messagebox.showerror(logging.ERROR,
                                                         f"unit didn't react for {2000 * 0.01} sec... stop the test !")
                            return
                            # break
                print(f"time waiting : {datetime.now() - ctime1}")

                max_times = 0
                print("taking results...")
                im.logger.log(logging.INFO, "taking results...")
                timesNegative = 0
                while abs(tcxo_res) > 1000:
                    if tcxo_res < 0:
                        val2Dac = val2Dac + 10
                    else:
                        val2Dac = val2Dac - 10
                    if val2Dac < 0:
                        print(f"value of val2Dac was  {val2Dac} < 0!")
                        im.logger.log(logging.WARNING, f"value of val2Dac was  {val2Dac} < 0!")
                        self.config_uut()
                        time.sleep(1)
                        timesNegative += 1
                    if timesNegative > 5:
                        print("couldn't config uut !! check SMA is connected to SA.")
                        im.logger.log(logging.ERROR, "couldn't config uut !!check SMA is connected to SA.")
                    self.all_strck.clkDacMsg["val"] = val2Dac
                    print(f"value to clkDacMsg = {val2Dac}")
                    im.logger.log(logging.INFO, f"value to clkDacMsg = {val2Dac}")
                    self.rcvD.send_the_message("clkDacMsg", self.all_strck.clkDacMsg)
                    self.mybb60csa.freq(expected_freq_in_sa * 1e9)
                    sa_results = self.get_sa_result()
                    tcxo_res = sa_results[0] - expected_freq_in_sa * 1e9
                    print(f"freq is {sa_results[0]} expected is {expected_freq_in_sa * 1e9}")
                    print(tcxo_res)
                    im.logger.log(logging.INFO, f"tcxo_res {tcxo_res}")
                    logging.info(tcxo_res)
                    time.sleep(1)
                    max_times += 1
                    if max_times > 250:
                        self.status.append(f"couldn't get below 1kHz to target after {max_times} times.")
                        im.logger.log(logging.WARNING, f"couldn't get below 1kHz to target after {max_times} times.")
                        logging.debug(f"couldn't get below 1kHz to target after {max_times} times.")
                        break

            elif self.hwVersion == "V2":

                # peak search in narrow span
                print("configure bb60c sa...V2")
                im.logger.log(logging.INFO, "configure bb60c sa...V2")
                # self.stop_thread = True
                # t1.join()
                # t2.join()
                # pdb.set_trace()
                sa_results = self.get_sa_result()
                # start = time.time()
                # while sa_results[0]<3*1e9:
                #     print(f"sa_results: {sa_results}")
                # end = time.time()
                # print(f"this is the timelapsed: {end - start}")
                print(f"sa_results: {sa_results}")
                # pdb.set_trace()
                if sa_results[1] < -80:
                    self.config_uut()
                    time.sleep(0.5)
                    sa_results = self.get_sa_result()
                # pdb.set_trace()
                ref_lvl = sa_results[1] + 25
                self.mybb60csa.ref_lvl(ref_lvl)
                logging.info(sa_results)
                #time.sleep(180)
                print(f"sa_results1: {sa_results}")
                print(f"sa_results[0]: {sa_results[0]}")
                print(f"expected_freq_in_sa: {expected_freq_in_sa}")
                tcxo_res = sa_results[0] - expected_freq_in_sa * 1e9
                print(f"tcxo_res: {tcxo_res}")
                default_tx = 14137.757e6
                default_rx = 11086.273e6
                # crystal_freq = 40e6
                # pdb.set_trace()
                rx_freq_offset = round(float((sa_results[0])-expected_freq_in_sa * 1e9),2)
                print(f"rx_freq_offset: {rx_freq_offset}")
                val2Dac = 0

            # check_if_exist(self.unitSnum)
            # self.file_name = get_params_path()["paths"]["mtd_download"].split('\\')[-1]
            # self.file_name = str(self.file_name).replace('{num}', '2')
            # self.file = pathlib.Path(pathlib.Path(get_base_dir(), get_params_path()["paths"]["mtd_download"]).parent,
            #                          self.file_name + get_params_path()['paths']['mtd2_extention'])
            # with open(self.file) as f:
            #     self.tpc_data = json.load(f)
            # self.tpc_data["cells"][0]["system info"]["dac_val"] = val2Dac
            # self.tpc_data["cells"][0]["system info"]["rx_freq_offset"] = rx_freq_offset
            # self.tpc_data["cells"][0]["system info"]["tx_offset_invert"] = tx_offset_invert
            # print(
            #     f"self.tpc_data['cells'][0]['system info']['dac_val'] is {self.tpc_data['cells'][0]['system info']['dac_val']} in {get_unit_path(self.unitSnum)}/tpc.json, val2dac is {val2Dac}")
            #
            # # save tpc file to mtd_burn\download:
            # save_json(self.tpc_data, self.file)
            #
            # # save tpc file to TesterResults folder for log observation
            # save_json(self.tpc_data, f'{get_unit_path(self.unitSnum)}/tpc.json')

            print("Done tcxo cal process !")
            im.logger.log(logging.INFO, "Done tcxo cal process !")

        finally:
            self.stop_thread = True
            t1.join()
            t2.join()
            change_tx_state(1)

            # change params in mtd2 file
            from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
            mtd_to_burn = "2"
            extention_type = get_params_path()["paths"]["mtd2_extention"]
            db3 = MongoConn_mtd(mtd_to_burn, extention_type)
            kwargs = {"dac_val": val2Dac,"rx_freq_offset": rx_freq_offset,"tx_offset_invert": tx_offset_invert}
            db3.change_mtd2_file(**kwargs)

            # burn mtd2 file to terminal
            from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
            file_name = get_params_path()["paths"]["mtd_download"].split('\\')[-1]
            file_name = str(file_name).replace('{num}', mtd_to_burn)
            download_file_path_object = pathlib.Path(base_dir, get_params_path()["paths"]["mtd_download"])
            file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location)
            print(f"rebooting terminal after mtd2 burn")
            im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
            turn_ps_on(0)
            turn_ps_on()
            time.sleep(18)

            self.rcvD.send_receive_order()
            time.sleep(0.5)
            self.rcvDH.send_receive_order()
            time.sleep(0.5)
            self.rcvDH.send_hub_receive_order()
            time.sleep(0.5)

            print(datetime.now())
            im.logger.log(logging.INFO, f"datetime.now() {datetime.now()}")
            im.logger.log(logging.INFO, f"all time that test took: {datetime.now() - start_time}")
            self.ws3.append(["end time", datetime.now()])
            self.mybb60csa.close_spike()
            self.mybb60csa.close_device()
            # save results to excel
            print("saving to excel...")
            im.logger.log(logging.INFO, "saving to excel...")
            self.ws3.append(["X", "Y", "clkDac val", "Tpc", "rx_freq_offset", "tx_offset_invert", "Tpc-ref 71",
                             "Tpc-PIC reg 4", "Dig Temp", "Rf temp"])
            self.ws3.append([float(self.ang_x), float(self.ang_y), float(val2Dac), self.tpc_val, rx_freq_offset,
                             tx_offset_invert, self.iCD.TPC_VEC[self.tpc_val][0], self.iCD.TPC_VEC[self.tpc_val][1],
                             self.temp[1], self.temp[2]])
            self.ws3.append(["", "status"])
            if len(self.status) > 0:
                self.TcxoCalStatus.set("Fail")
                self.TcxoCalStatus.set("Fail")
                self.tcxocalLbl.config(bg="tomato")
                self.ws3.append(["", "Fail"])
                self.ws3.append(["", "The status is:"])
                self.ws3.append(self.status)
            else:
                self.TcxoCalStatus.set("Pass")
                self.tcxocalLbl.config(bg="pale green")
                self.ws3.append(["", "Pass"])
                self.ws3.append(["", "The status is:"])
                self.ws3.append(["", "Pass"])

            self.me.set_product_type(self.prodType)
            self.me.saveTheWorkBookWithtimestamp()

            # db
            tcxo_cal_dict = {
                "location": get_params_path()['location'],
                "SN": get_serial_number(),
                'date': datetime.now(),
                "_id": id_general,
                "start_time": start_time,
                "x": float(self.ang_x),
                "y": float(self.ang_y),
                "clkDac val": float(val2Dac),
                "tpc": self.tpc_val,
                "rx_freq_offset": rx_freq_offset,
                "tx_offset_invert": tx_offset_invert,
                "Tpc-ref 71": self.iCD.TPC_VEC[self.tpc_val][0],
                "Tpc-PIC reg 4": self.iCD.TPC_VEC[self.tpc_val][1],
                "dig_temp": self.temp[1],
                "rf_temp": self.temp[2],
                "status": '',  # pass / fail
                "details": self.status,  # reasons of fail
                "end_time": datetime.now()
            }


            if self.TcxoCalStatus.get() == 'Pass':
                tcxo_cal_dict["status"] = 'Pass'
            else:
                tcxo_cal_dict["status"] = 'Fail'

            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[17]
            mycol = self.mydb[col_name]
            mycol.insert_one(tcxo_cal_dict)

            # self.parameters["cells"][3]["general_results"]["tcxo_cal"]["val2dac"] = val2Dac
            im.logger.log(logging.INFO, "saving to parameters json...")
            # with open(self.params_file_path, 'w') as json_file:
            #     json.dump(self.parameters, json_file, indent=4)
            # save_json(self.parameters,)
            im.logger.log(logging.INFO, "Done Tcxo Cal...")