import pathlib

from Drivers.Spectrum_bb60c import *
from Drivers.StepEngineCtrl import *
from Drivers.Terminal.iCDs import *
from Drivers.ExcelCtrl import *
from Drivers.DigAtt64bit import *
from Drivers.Terminal.SendDataMsg import *
from Drivers.Terminal.ReadEthData import *
from Tests.commFunctions import *
from Tests.all_init import *
import TesterGUI.init_gui as im
import logging
import json
import threading
import pdb


class p1db(allInitDefinitions):
    def __init__(self, unitSnum, stOrDy, p1dbStat, p1dbLbl, product_type, hw_version,all_strck,rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.pout_anoki = {}
        self.pout_sa = {}
        self.p1db_selected_tpc = []
        self.all_p1db_pwr_results_dict={}
        self.rf_temp_arr = []
        self.all_freq_sa_res = []
        self.id_p1db_pwr_results = None
        self.tpc_table_size = 0
        if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic':
            self.tpc_table_size = len(self.iCD.TPC_VEC_KU)
        elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static':
            self.tpc_table_size = len(self.iCD.TPC_VEC_KU_STATIC)
        self.tpc_values = list(range(self.tpc_table_size))
        self.unitSnum = unitSnum.get()
        self.stOrDy = stOrDy
        self.p1dbStat = p1dbStat
        self.p1dbLabel = p1dbLbl
        self.hwVersion = hw_version
        self.parameters = get_params_file()
        # check_if_exist(self.unitSnum)
        self.file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
        self.file_name = str(self.file_name).replace('{num}', '2')
        self.file = pathlib.Path(pathlib.Path(get_base_dir(), self.parameters["paths"]["mtd_download"]).parent,
                                 self.file_name + self.parameters['paths']['mtd2_extention'])
        # with open(self.file) as f:
        #     self.tpc_data = json.load(f)
        self.p1db_freqs = []
        self.p1db_Rftemp = []
        self.prodType = get_product_type()
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.freq_s = self.parameters["tests"][4]["p1db"]["freq_tested"]
        self.bb_device_configs = self.parameters["tests"][4]["p1db"]["bb_device_configs"][0]
        self.center = self.bb_device_configs['center']
        self.span = self.bb_device_configs['span']
        self.ref_level = self.bb_device_configs['ref_level']
        self.rbw = self.bb_device_configs['rbw']
        self.vbw = self.bb_device_configs['vbw']
        self.sweep_time = self.bb_device_configs['sweep_time']
        self.stop_thread = False
        self.status = []
        self.tpc_slope = self.parameters["tests"][4]["p1db"]["tpc_slope"]
        from bb_series.examples.python.bb60c import bb60c_scpi2
        self.bb60c = bb60c_scpi2()
        self.my_eng = MyStepEngine("azimuth")
        self.working_point = get_working_point()  # [0,1]
        print(f"self.working_point p1db: {self.working_point}")
        print(f"self.working_point type p1db: {type(self.working_point)}")
        # self.rcvD.turn_search_mode()
        self.get_rf_temp=0
        super().__init__()

    # def rcv_the_packets(self):
    #     # self.lock.acquire()
    #     # self.lock.release()
    #     start = time.time()
    #     stop_seconds = 2
    #     for [data, addr] in self.rcvD.start_receiving():
    #         self.rcvD.send_receive_order()
    #         # send read message to rf temp
    #         self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #         self.all_strck.PICReadWriteMsg["addr"] = 8
    #         self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #
    #         self.rcvD.updateFeildsFromInputMsg()
    #         print(f'rcv_the_packets self.rcvD.all_strck.PICReadWriteMsg["addr"]:{self.rcvD.all_strck.PICReadWriteMsg["addr"]}')
    #         if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8:
    #             self.stop_thread = True
    #         # self.update_temp()
    #         # if time.time() - start >= stop_seconds:
    #         #     self.stop_thread = True
    #         if self.stop_thread:
    #             break

    # def update_temp(self):
    #     if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8 \
    #             and self.rcvD.all_strck.PICReadWriteMsg["data"] != self.rf_det \
    #             and self.rcvD.all_strck.PICReadWriteMsg["data"] != 2155 \
    #             and self.rcvD.all_strck.PICReadWriteMsg["data"] != 0:
    #         self.rfTemp = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #
    #     self.temp = [
    #         self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15,
    #         self.rcvD.all_strck.batParamRep["digTemp"],
    #         self.rfTemp
    #     ]
    #     # for dynamic:
    #     if self.stOrDy == 2 or self.stOrDy == 3:
    #         self.rfDet = \
    #             [
    #                 self.rcvD.all_strck.dynamicAnokiPwr["pwrAnokiAvg"],
    #                 self.rcvD.all_strck.dynamicAnokiTemp["tempAnoki"]
    #             ]
    #         print(f"self.rfDet:{self.rfDet}")
    #         print(
    #             f"self.rcvD.all_strck.dynamicAnokiPwr['pwrAnokiAvg']:{self.rcvD.all_strck.dynamicAnokiPwr['pwrAnokiAvg']}")
    #         print(
    #             f"self.rcvD.all_strck.dynamicAnokiTemp['tempAnoki'']:{self.rcvD.all_strck.dynamicAnokiTemp['tempAnoki']}")
    #     # for static only:
    #     # elif self.stOrDy == 1:
    #     #     if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 7 and self.rcvD.all_strck.PICReadWriteMsg["data"] != self.rfTemp:
    #     #         self.rf_det = self.rcvD.all_strck.PICReadWriteMsg["data"]

    # def send_packets(self):
    #     time_to_wait = 0.2
    #     while True:
    #         self.rcvD.send_receive_order()
    #         # read rf temp
    #         self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #         self.all_strck.PICReadWriteMsg["addr"] = 8
    #         self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #         time.sleep(0.1)
    #         # read rf detector (for static only)
    #         if self.stOrDy == 1:
    #             self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #             self.all_strck.PICReadWriteMsg["addr"] = 7
    #             self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             time.sleep(0.1)
    #
    #         # read rf detector (for dynamic only)
    #         else:
    #             self.all_strck.dynamicAnokiPwr["dynamicAntType"] = 4
    #             self.rcvD.send_the_message("dynamicAnokiPwr", self.all_strck.dynamicAnokiPwr)
    #             time.sleep(0.1)
    #             self.all_strck.dynamicAnokiTemp["dynamicAntType"] = 4
    #             self.rcvD.send_the_message("dynamicAnokiTemp", self.all_strck.dynamicAnokiTemp)
    #         time.sleep(time_to_wait)
    #         if self.stop_thread:
    #             break

    # def setTpcToMB(self):
    #     self.temp_total = 1
    #     tempArr = [25, 0, 0, 0, 0, 0, 0, 0, 0]
    #     self.tpc_total = len(self.all_tpc)
    #     self.freq_total = len(self.freq_s)
    #     self.tpc_p1dB = []
    #     for n in range(9):
    #         if n < len(self.all_tpc):
    #             self.tpc_p1dB.append(self.all_tpc[n])
    #         else:
    #             self.tpc_p1dB.append(0)
    #
    #     self.freqList = []
    #     for n in range(9):
    #         if n < len(self.freq_s):
    #             self.freqList.append(self.freq_s[n])
    #         else:
    #             self.freqList.append(0)
    #
    #     self.slope = 0.3
    #     tpcParamsToMB = []
    #     tpcParamsToMB.append(self.temp_total)
    #     tpcParamsToMB.append(self.tpc_total)
    #     tpcParamsToMB.append(self.freq_total)
    #     tpcParamsToMB.append(self.tpc_p1dB[0])
    #     tpcParamsToMB.append(self.tpc_p1dB[1])
    #     tpcParamsToMB.append(self.tpc_p1dB[2])
    #     tpcParamsToMB.append(self.tpc_p1dB[3])
    #     tpcParamsToMB.append(self.tpc_p1dB[4])
    #     tpcParamsToMB.append(self.tpc_p1dB[5])
    #     tpcParamsToMB.append(self.tpc_p1dB[6])
    #     tpcParamsToMB.append(self.tpc_p1dB[7])
    #     tpcParamsToMB.append(self.tpc_p1dB[8])
    #     tpcParamsToMB.append(tempArr[0])
    #     tpcParamsToMB.append(tempArr[1])
    #     tpcParamsToMB.append(tempArr[2])
    #     tpcParamsToMB.append(tempArr[3])
    #     tpcParamsToMB.append(tempArr[4])
    #     tpcParamsToMB.append(tempArr[5])
    #     tpcParamsToMB.append(tempArr[6])
    #     tpcParamsToMB.append(tempArr[7])
    #     tpcParamsToMB.append(tempArr[8])
    #     tpcParamsToMB.append(self.freqList[0] / 1000)
    #     tpcParamsToMB.append(self.freqList[1] / 1000)
    #     tpcParamsToMB.append(self.freqList[2] / 1000)
    #     tpcParamsToMB.append(self.freqList[3] / 1000)
    #     tpcParamsToMB.append(self.freqList[4] / 1000)
    #     tpcParamsToMB.append(self.freqList[5] / 1000)
    #     tpcParamsToMB.append(self.freqList[6] / 1000)
    #     tpcParamsToMB.append(self.freqList[7] / 1000)
    #     tpcParamsToMB.append(self.freqList[8] / 1000)
    #     tpcParamsToMB.append(self.slope)
    #     print(f"tpcParamsToMB from p1dB is {tpcParamsToMB}")
    #     set_tpc_to_MB(tpcParamsToMB)

    # def setDataToTpcjson(self):
    #     print(self.tpc_data)

    # def get_result_from_sa(self):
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
    #         self.get_result_from_sa()
    #     except:
    #         print("caught Exception")
    #         time.sleep(8)
    #         self.mybb60csa.recover()
    #         self.get_result_from_sa()

    def config_tester_card(self, freqFrom, freqTo):
        logging.info("configuring the tester card...")
        print("configuring the tester card...")
        im.logger.log(logging.INFO, "configuring the tester card...")
        self.mytestercard.recover_connection()
        self.mytestercard.turn_on_amp_to_sa()
        # for i in range(2):
        if self.prodType == "Ka":
            self.mytestercard.config_ka_downconverter(rfFreq=freqFrom * 1e6, ifFreq=freqTo * 1e6)
        elif self.prodType == "Ku":
            self.mytestercard.config_ku_downconverter(rfFreq=freqFrom * 1e6, ifFreq=freqTo * 1e6)
        time.sleep(2)

    # def get_rf_temp(self):
    #     # lock = Lock()
    #     # lock.acquire()
    #     # lock.release()
    #     # self.stop_thread = False
    #     # t1 = threading.Thread(target=self.rcv_the_packets)
    #     # t1.start()
    #     # t1.join()
    #     self.rcvD.send_receive_order()
    #     # send read message to rf temp
    #     self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #     self.all_strck.PICReadWriteMsg["addr"] = 8
    #     self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #     time.sleep(0.3)
    #     self.stop_thread = False
    #     print(f'self.all_strck.PICReadWriteMsg["addr"]:{self.all_strck.PICReadWriteMsg["addr"]}')
    #     # pdb.set_trace()
    #     self.rcv_the_packets()
    #     # self.stop_thread = True
    #     temp = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #     print(f'temp:{temp}')
    #     # pdb.set_trace()
    #     # return temp

    def get_sa_and_temp_results(self,tpc_arr,freq): # ([0,1,2,3...],13750)
        # self.lock = threading.Lock()
        # self.stop_thread = False
        # t1 = threading.Thread(target=self.rcv_the_packets)
        # t1.start()
        # t2 = threading.Thread(target=self.send_packets())
        # t2.start()
        # t1.join()
        # self.bb60c.open_device()
        # self.bb60c.device_configure(3 * 1e9, 10 * 1e6, -30.0, 3 * 1e6, 3 * 1e6)
        p1db_selected_tpc = None
        raw_sa_res_arr = []
        rf_temp_arr = []
        stop = 0
        print(f'tpc_arr:{tpc_arr}')
        print(f'freq:{freq}')

        self.bb60c.open_device()
        # r = []
        # while len(r) < 50:
        self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
        #     time.sleep(0.1)
        #     # self.bb60c.device_initialize()
        #     # time.sleep(0.1)
        #     r.append(self.bb60c.peak_search())
        #     print(f'r:{r}')
        # print(f'r2:{r}')

        for id,val in enumerate(tpc_arr):
            print(f'tpc_arr1:{tpc_arr}')
            self.rcvD.set_TPC(val)
            self.rcvD.change_tx_state(2)
            self.rcvD.check_tx_state()
            # time.sleep(0.1)
            # # send read message to rf temp
            # self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
            # self.all_strck.PICReadWriteMsg["addr"] = 8
            # self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            # time.sleep(0.3)
            self.all_strck.PICReadWriteMsg["cmd"] = 1
            self.all_strck.PICReadWriteMsg["addr"] = 8
            self.all_strck.PICReadWriteMsg["data"] = 0
            self.get_rf_temp = self.rcvD.get_PICReadWriteMsg()[3]
            rf_temp_arr.append(self.get_rf_temp)
            # self.stop_thread = True

            # rf_temp_arr.append(temp)
            # self.send_packets()
            # time.sleep(0.5)
            print(f'val1:{val}')
            im.logger.log(logging.INFO, f"tpc is {val} in freq {freq}")
            if stop < 10:
<<<<<<< Updated upstream
                # self.bb60c.open_device()
                # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                # old_ref_level = ref_lvl
                # if abs(abs(self.result[1]) - abs(self.result[2])) < 10:
                #     ref_lvl = ref_lvl - abs(10 - abs(abs(self.result[1]) - abs(self.result[2]))) - 10
                # print(f'self.bb60c.peak_search():{self.bb60c.peak_search()}')
                self.rcvD.change_tx_state(2)
                self.rcvD.check_tx_state()
=======
                self.all_strck.PICReadWriteMsg["cmd"] = 1
                self.all_strck.PICReadWriteMsg["addr"] = 8
                self.all_strck.PICReadWriteMsg["data"] = 0
                self.get_rf_temp = self.rcvD.get_PICReadWriteMsg()[3]
                ### BENNY 18.12.23 ###
                counter_leia = 0
                while self.get_rf_temp >= 100 and counter_leia < 10:
                    get_file_debugger().debug(f"problematic measure:{self.get_rf_temp}")
                    self.get_rf_temp = self.rcvD.get_PICReadWriteMsg()[3]
                    counter_leia = counter_leia+1
                    # get_file_debugger().debug(f"counter:{counter_leia}")
                get_file_debugger().debug(f"final counter LEIA :{counter_leia}")
                print(f"self.get_rf_temp is in {self.get_rf_temp}")
                get_file_debugger().debug(f"self.get_rf_temp is in {self.get_rf_temp}")
                if self.get_rf_temp >= 100 and counter_leia < 10:
                    self.status.append(
                        f'temp from reg 8 was above the limit, temp measure is:{self.get_rf_temp} with counter times: {counter_leia}')
                ### BENNY 18.12.23 ###
                rf_temp_arr.append(self.get_rf_temp)
>>>>>>> Stashed changes
                sa_res = self.bb60c.peak_search()
                print(f'sa_res max:{sa_res[1]}')

                while abs(sa_res[1] - sa_res[3]) > 1:
                    # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                    #                             self.sweep_time)
                    # time.sleep(0.1)
                    # self.bb60c.device_initialize()
                    time.sleep(0.1)
                    self.rcvD.change_tx_state(2)
                    self.rcvD.check_tx_state()
                    sa_res = self.bb60c.peak_search()
<<<<<<< Updated upstream
                print(f'eirp_result2:{sa_res}')
                print(f'eirp_result[1]2:{sa_res[1]}')

                # while sa_res[1] < -40:
                #     sa_res = self.bb60c.peak_search()
                #     print(f'sa_res max:{sa_res[1]}')
=======
                    print(f'sa_res max2:{sa_res[1]}')
                    get_file_debugger().debug(f"sa_res max2:{sa_res[1]}")
                print(f'p1db_result2:{sa_res}')
                get_file_debugger().debug(f"p1db_result2:{sa_res}")
                print(f'p1db_result[1]2:{sa_res[1]}')
                get_file_debugger().debug(f"p1db_result[1]2:{sa_res[1]}")
>>>>>>> Stashed changes
                raw_sa_res_arr.append(sa_res[1])
                print(f'sa_res:{sa_res}')
                print(f'raw_sa_res_arr:{raw_sa_res_arr}')
                self.bb60c.plot(f'tpc is {val},freq is {freq}')
                # self.bb60c.close_device()
                # pdb.set_trace()
                if id > 0:
                    delta = abs(raw_sa_res_arr[id] - raw_sa_res_arr[id - 1])
                    if delta >= 0.4:
                        stop = stop + 1
                        if p1db_selected_tpc is None:
                            p1db_selected_tpc = val
                            print(f'p1db_selected_tpc:{p1db_selected_tpc}')
                            print(f'val:{val}')
            else:
                # pdb.set_trace()
                print(f"stop is {stop}")
                print(f"tpc_arr is {tpc_arr}")
                print(f"freq is {freq}")
                print(f"val is {val}")
                print(f"type(raw_sa_res_arr[0]) is {type(raw_sa_res_arr[0])}")
                print(f"type(raw_sa_res_arr[id-1][1]) is {type(raw_sa_res_arr[id-1])}")
                raw_sa_res_arr.append(raw_sa_res_arr[id-1] - 1)
                # pdb.set_trace()
        # pdb.set_trace()
        # self.bb60c.close_device()
        # self.stop_thread = True
        # t1.join()
        # t2.join()
        self.bb60c.close_device()

        print(f'p1db_selected_tpc:{p1db_selected_tpc}')
        print(f'raw_sa_res_arr:{raw_sa_res_arr}')
        print(f'tpc_arr:{tpc_arr}')
        print(f'freq:{freq}')
        print(f'rf_temp_arr:{rf_temp_arr}')
        return p1db_selected_tpc,raw_sa_res_arr,tpc_arr,freq, rf_temp_arr

    def create_sa_res_for_all_freqs(self,first_sa_freq_arr,second_sa_freq_arr,third_sa_freq_arr):
        first_freq_delta_at_tpc_zero = None
        third_freq_delta_at_tpc_zero = None
        for id,val in enumerate(second_sa_freq_arr):
            if id == 0:
                first_freq_delta_at_tpc_zero = val - first_sa_freq_arr[id]
                third_freq_delta_at_tpc_zero = val - third_sa_freq_arr[id]
            elif id > 0 and first_freq_delta_at_tpc_zero is not None and third_freq_delta_at_tpc_zero is not None:
                first_sa_freq_arr.append(val-first_freq_delta_at_tpc_zero)
                third_sa_freq_arr.append(val-third_freq_delta_at_tpc_zero)
        # pdb.set_trace()
        return first_sa_freq_arr,second_sa_freq_arr,third_sa_freq_arr

    def adding_calib_to_all_freqs(self,first_sa_freq_arr,second_sa_freq_arr,third_sa_freq_arr):
        first_freq_cal = find_calib(self.freq_s[0])
        second_freq_cal = find_calib(self.freq_s[1])
        third_freq_cal = find_calib(self.freq_s[2])
        first_sa_with_cal = [x + first_freq_cal for x in first_sa_freq_arr]
        second_sa_with_cal = [x + second_freq_cal for x in second_sa_freq_arr]
        third_sa_with_cal = [x + third_freq_cal for x in third_sa_freq_arr]
        return first_sa_with_cal,second_sa_with_cal,third_sa_with_cal

    def activate(self, id_general):
        self.p1dbStat.set("Execution")
        self.p1dbLabel.config(bg="gold2")

        dt = datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), self.parameters['paths']['debug_folder'])
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename)
        filename.parent.mkdir(exist_ok=True, parents=True)
        logging.basicConfig(filename=filename, level=logging.DEBUG)

        # move the engine to the working point x,y
        print(f"self.working_point: {self.working_point}")
        self.my_eng.rotate_absolute(str(self.working_point[0]))
        self.my_eng.change_engine_type()
        self.my_eng.rotate_absolute(str(self.working_point[1]))
        self.my_eng.change_engine_type()

        logging.info("configuring the excel...")
        # self.ws5.append(["X", "Y", "uut Freq(GHz)", "freq sa", "TPC value",
        #                  "Pout-sa", "Bat Temp", "digTemp", "Rf temp", "Rf Anoki pwr", "Rf Anoki temp", "Rf static dTa"])

        start_time = datetime.now()
        im.logger.log(logging.INFO, f"starts at {start_time}")
        logging.info(f"starts at {start_time}")
        print(start_time)

        try:
            self.id_p1db_pwr_results = id_general
            for freq_i in self.freq_s:
                # reboot terminal befor start
                turn_ps_on(0)
                time.sleep(2)
                turn_ps_on()
                # time.sleep(25)
                from Drivers.test import CheckSwHwPicRegs
                CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
                CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

                # reset_tester_card()

                # turn on tx
                # self.rcvD.send_receive_order()
                # time.sleep(0.1)
                # self.rcvD.poly_and_enable_status()
                # from Drivers.test import CheckSwHwPicRegs
                # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
                # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                # time.sleep(0.1)
                # self.rcvD.turn_search_mode()
                # time.sleep(0.1)
                self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
                self.all_strck.modemConfigMsg_v2["symRate"] = 22
                self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
                self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
                self.rcvD.config_modem_tx()
                # time.sleep(0.1)
                # self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
                # self.all_strck.modemConfigMsg_v2["symRate"] = 22
                # self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
                # self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
                # self.rcvD.config_modem_rx()
                # time.sleep(0.1)
                logging.info("turning Tx on...")

                self.rcvD.turn_tpc_calib(0)
                # time.sleep(0.1)
                self.rcvD.turn_lo_calib(0)
                # time.sleep(0.1)
                self.rcvD.dynamic_antenna()
                # time.sleep(0.1)
                # self.rcvD.set_TPC(30)
                # time.sleep(0.1)

                reset_tester_card()

                self.all_strck.Lmx2592FreqMsg["val"] = freq_i
                # self.rcvD.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
                self.rcvD.send_lmx2592()
                self.config_tester_card(freqFrom=freq_i, freqTo=3000)
                # time.sleep(0.1)

<<<<<<< Updated upstream
                # self.rcvD.change_tx_state(2)
                # self.rcvD.check_tx_state()
                # time.sleep(1)
                print(f'freq_i in loop is: {freq_i}')
=======
                self.rcvD.set_TPC(self.tpc_val)
                self.rcvD.change_tx_state(2)
                counter = 0
                counter_bool = True
                while (self.rcvD.check_tx_state() or not (sum_ch_i(self.tpc_val))[0]) and counter_bool:
                    self.rcvD.set_TPC(self.tpc_val)
                    self.rcvD.change_tx_state(2)
                    time.sleep(3)
                    self.rcvD.set_TPC(0)
                    counter = counter + 1
                    if counter == 10:
                        counter_bool = False
                        self.tx_check_arr.append('tx_is_off')
                self.rcvD.set_TPC(self.tpc_val)

                if len(self.tx_check_arr) == 0:
                    tpc_arr = []
                    if freq_i == self.freq_s[0]:
                        tpc_arr = [0]
                    elif freq_i == self.freq_s[1]:
                        tpc_arr = list(range(self.tpc_table_size))
                    elif freq_i == self.freq_s[2]:
                        tpc_arr = [0]

                    print(f'freq_i in loop is1: {freq_i}')
                    get_file_debugger().debug(f"freq_i in loop is1: {freq_i}")
                    print(f'tpc_arr: {tpc_arr}')
                    get_file_debugger().debug(f"tpc_arr: {tpc_arr}")
                    (p1db_selected_tpc, raw_sa_res_arr, tpc_arr, freq, rf_temp_arr) = self.get_sa_and_temp_results(
                        tpc_arr,
                        freq_i)
                    print(f'p1db_selected_tpc: {p1db_selected_tpc}')
                    get_file_debugger().debug(f"p1db_selected_tpc: {p1db_selected_tpc}")
                    print(f'raw_sa_res_arr: {raw_sa_res_arr}')
                    get_file_debugger().debug(f"raw_sa_res_arr: {raw_sa_res_arr}")
                    print(f'tpc_arr: {tpc_arr}')
                    get_file_debugger().debug(f"tpc_arr: {tpc_arr}")
                    print(f'freq: {freq}')
                    get_file_debugger().debug(f"freq: {freq}")
                    self.all_freq_sa_res.append(raw_sa_res_arr)
                    self.rf_temp_arr.append(rf_temp_arr)
                    print(f'self.all_freq_sa_res: {self.all_freq_sa_res}')
                    get_file_debugger().debug(f"self.all_freq_sa_res: {self.all_freq_sa_res}")
                    print(f'self.rf_temp_arr: {self.rf_temp_arr}')
                    get_file_debugger().debug(f"self.rf_temp_arr: {self.rf_temp_arr}")
                else:
                    self.status.append(f'tx check did not pass at test p1db, tx is off')
                    get_file_debugger().debug(f"tx check did not pass at test p1db, tx is off")

            if len(self.tx_check_arr) == 0:
                print(f'self.all_freq_sa_res1: {self.all_freq_sa_res}')
                get_file_debugger().debug(f"self.all_freq_sa_res1: {self.all_freq_sa_res}")
                print(f'self.rf_temp_arr1: {self.rf_temp_arr}')
                get_file_debugger().debug(f"self.rf_temp_arr1: {self.rf_temp_arr}")
                first_sa_freq_arr, second_sa_freq_arr, third_sa_freq_arr = self.create_sa_res_for_all_freqs(
                    self.all_freq_sa_res[0], self.all_freq_sa_res[1], self.all_freq_sa_res[2])
                print(f'first_sa_freq_arr: {first_sa_freq_arr}')
                get_file_debugger().debug(f"first_sa_freq_arr: {first_sa_freq_arr}")
                print(f'second_sa_freq_arr: {second_sa_freq_arr}')
                get_file_debugger().debug(f"second_sa_freq_arr: {second_sa_freq_arr}")
                print(f'third_sa_freq_arr: {third_sa_freq_arr}')
                get_file_debugger().debug(f"third_sa_freq_arr: {third_sa_freq_arr}")

                self.first_sa_with_cal, self.second_sa_with_cal, self.third_sa_with_cal = self.adding_calib_to_all_freqs(
                    first_sa_freq_arr,
                    second_sa_freq_arr,
                    third_sa_freq_arr)
                print(f'self.first_sa_with_cal: {self.first_sa_with_cal}')
                get_file_debugger().debug(f"self.first_sa_with_cal: {self.first_sa_with_cal}")
                print(f'self.second_sa_with_cal: {self.second_sa_with_cal}')
                get_file_debugger().debug(f"self.second_sa_with_cal: {self.second_sa_with_cal}")
                print(f'self.third_sa_with_cal: {self.third_sa_with_cal}')
                get_file_debugger().debug(f"self.third_sa_with_cal: {self.third_sa_with_cal}")
                print(f'len self.p1db_freqs:{len(self.p1db_freqs)}')
                get_file_debugger().debug(f"len self.p1db_freqs:{len(self.p1db_freqs)}")
                self.p1db_freqs = [self.freq_s[0], self.freq_s[1], self.freq_s[2]]
                print(f'self.p1db_freqs:{self.p1db_freqs}')
                get_file_debugger().debug(f"self.p1db_freqs:{self.p1db_freqs}")
                print(f'len self.p1db_freqs1:{len(self.p1db_freqs)}')
                get_file_debugger().debug(f"len self.p1db_freqs1:{len(self.p1db_freqs)}")
            else:
                self.status.append(f'tx check did not pass at test p1db, tx is off')
                get_file_debugger().debug(f"tx check did not pass at test p1db, tx is off")

            count_passes = 0
>>>>>>> Stashed changes

                # pdb.set_trace()
                tpc_arr = []
                if freq_i == self.freq_s[0]:
                    tpc_arr = [0]
                elif freq_i == self.freq_s[1]:
                    tpc_arr = list(range(self.tpc_table_size))
                elif freq_i == self.freq_s[2]:
                    tpc_arr = [0]

                print(f'freq_i in loop is1: {freq_i}')
                print(f'tpc_arr: {tpc_arr}')
                # pdb.set_trace()
                (p1db_selected_tpc,raw_sa_res_arr,tpc_arr,freq,rf_temp_arr) = self.get_sa_and_temp_results(tpc_arr, freq_i)
                print(f'p1db_selected_tpc: {p1db_selected_tpc}')
                print(f'raw_sa_res_arr: {raw_sa_res_arr}')
                print(f'tpc_arr: {tpc_arr}')
                print(f'freq: {freq}')
                self.all_freq_sa_res.append(raw_sa_res_arr)
                self.rf_temp_arr.append(rf_temp_arr)
                print(f'self.all_freq_sa_res: {self.all_freq_sa_res}')
                print(f'self.rf_temp_arr: {self.rf_temp_arr}')
                # pdb.set_trace()

            print(f'self.all_freq_sa_res1: {self.all_freq_sa_res}')
            print(f'self.rf_temp_arr1: {self.rf_temp_arr}')
            first_sa_freq_arr,second_sa_freq_arr,third_sa_freq_arr = self.create_sa_res_for_all_freqs(self.all_freq_sa_res[0], self.all_freq_sa_res[1], self.all_freq_sa_res[2])
            print(f'first_sa_freq_arr: {first_sa_freq_arr}')
            print(f'second_sa_freq_arr: {second_sa_freq_arr}')
            print(f'third_sa_freq_arr: {third_sa_freq_arr}')
            first_sa_with_cal,second_sa_with_cal,third_sa_with_cal = self.adding_calib_to_all_freqs(first_sa_freq_arr,second_sa_freq_arr,third_sa_freq_arr)
            print(f'first_sa_with_cal: {first_sa_with_cal}')
            print(f'second_sa_with_cal: {second_sa_with_cal}')
            print(f'third_sa_with_cal: {third_sa_with_cal}')

            print(f'len self.p1db_freqs:{len(self.p1db_freqs)}')
            self.p1db_freqs = [self.freq_s[0],self.freq_s[1],self.freq_s[2]]
            print(f'self.p1db_freqs:{self.p1db_freqs}')
            print(f'len self.p1db_freqs1:{len(self.p1db_freqs)}')

            def get_p1db_selected_tpc_arr(freq,sa_freq_arr):
                pout_sa_inside = []
                pout_anoki_inside = []
                p1db_selected_tpc_inside = None
                for id,val in enumerate(sa_freq_arr):
                    if id > 0:
                        delta = abs(sa_freq_arr[id] - sa_freq_arr[id - 1])
                        pout_sa_inside.append(round(delta,2))
                        pout_anoki_inside.append(0)
                        print(f'delta is:{delta}')
                        if delta >= 0.4:
                            if p1db_selected_tpc_inside is None:
                                p1db_selected_tpc_inside = id-1
                                self.p1db_selected_tpc.append(id-1)
                                print(f'p1db_selected_tpc_inside:{p1db_selected_tpc_inside}')
                                print(f'val:{val}')
                    else:
                        pout_sa_inside.append(round(val,2))
                        pout_anoki_inside.append(0)
                self.pout_sa[str(freq)] = pout_sa_inside
                self.pout_anoki[freq] = pout_anoki_inside

            get_p1db_selected_tpc_arr(self.freq_s[0],first_sa_with_cal)
            get_p1db_selected_tpc_arr(self.freq_s[1],second_sa_with_cal)
            get_p1db_selected_tpc_arr(self.freq_s[2],third_sa_with_cal)

            p1db_sat = [first_sa_with_cal[0],second_sa_with_cal[0],third_sa_with_cal[0]]
            p1db_pout_in_wp = [first_sa_with_cal[self.p1db_selected_tpc[0]],second_sa_with_cal[self.p1db_selected_tpc[1]],third_sa_with_cal[self.p1db_selected_tpc[2]]]
            self.p1db_Rftemp = [self.rf_temp_arr[1][self.p1db_selected_tpc[1]],self.rf_temp_arr[1][self.p1db_selected_tpc[1]],self.rf_temp_arr[1][self.p1db_selected_tpc[1]]]

            all_sa_with_cal = [first_sa_with_cal,second_sa_with_cal,third_sa_with_cal]
            # pdb.set_trace()
            for id,freq_i in enumerate(self.freq_s):
                self.pltC.plotChartWithP(self.tpc_values, all_sa_with_cal[id], self.p1db_selected_tpc[id])
                im.logger.log(logging.INFO, f"saving plot: P1dB_Tx_freq_{freq_i}MHz")
                self.pltC.saveTheChart(f"P1dB_Tx_freq_{freq_i}MHz")
                self.pltC.refreshPlot()

            # pdb.set_trace()

            count_passes = 0
            pout_sat_and_wp = [[p1db_sat[0],p1db_pout_in_wp[0]],[p1db_sat[1],p1db_pout_in_wp[1]],[p1db_sat[2],p1db_pout_in_wp[2]]]
            for item in pout_sat_and_wp:
                print(f"self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']:{self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']}")
                print(f"self.parameters['tests'][4]['p1db']['sat_result_limit']:{self.parameters['tests'][4]['p1db']['sat_result_limit']}")
                if item[1] >= self.parameters["tests"][4]["p1db"]['pout_in_wp_result_limit'] and \
                        item[0] >= self.parameters["tests"][4]["p1db"]['sat_result_limit']:
                    count_passes += 1
                else:
                    self.status.append(f"Pout in working point is {item[1]} but needs to be bigger equal then {self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']} and Pout in sat is {item[0]} but needs to be bigger equal then {self.parameters['tests'][4]['p1db']['sat_result_limit']}")

            print(f"count_passes: {count_passes}")
            # pdb.set_trace()
            if count_passes < 3:
                # self.ws5.append(["Expected >= 53 dBm", "Result Failed"])
                self.p1dbStat.set("Fail")
                self.p1dbLabel.config(bg="tomato")
                # pdb.set_trace()
                set_has_test_failed(True)
            else:
                # self.ws5.append(["Expected >= 53 dBm", "Result Passed"])
                # self.status.append(f"P = {self.p1db[0]} freq = {freq_i} is ok, >= 53 dBm")
                self.p1dbStat.set("Pass")
                self.p1dbLabel.config(bg="pale green")


            # self.setTpcToMB()
            # set_p1db_tpc_result(self.all_tpc)

            # print(f"self.freq_s:{self.freq_s}")
            # print(f"self.all_tpc:{self.all_tpc}")
            # print(f"self.p1db_pout:{self.p1db_pout}")
            # print(f"self.temp_p1dB:{self.temp_p1dB}")
            # pdb.set_trace()
            id = id_general
            for freq_i in self.freq_s:
                id = round(id+0.1,1)
                self.p1db_pwr_results_dict = {
                    "location": get_tester_db_name(),
                    "SN": get_serial_number(),
                    'date': datetime.now(),
                    "_id": id,
                    "start_time": start_time,
                    "end_time": datetime.now(),
                    "frequency": freq_i,
                    "tpc_values": self.tpc_values,
                    "pout_sa": self.pout_sa[str(freq_i)],
                    "pout_anoki": self.pout_anoki[freq_i],
                    "status": self.p1dbStat.get(),
                    "details": self.status
                }
                self.all_p1db_pwr_results_dict[str(freq_i)]=self.p1db_pwr_results_dict
                im.logger.log(logging.INFO, "saving to DB...")
                col_name = self.collection_names[18]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
                mycol.insert_one(self.p1db_pwr_results_dict)

            # db
            p1db_dict = {
                "_id": id_general,
                "location": get_tester_db_name(),
                "SN": get_serial_number(),
                'date': datetime.now(),
                "start_time": start_time,
                "end_time": datetime.now(),
                "p1db_freqs": self.p1db_freqs,
                "p1db_selected_tpc": self.p1db_selected_tpc,
                "p1db_sat": p1db_sat,
                "p1db_pout_in_wp": p1db_pout_in_wp,
                "p1db_Rftemp": self.p1db_Rftemp,
                "status": self.p1dbStat.get(),
                "details": self.status
            }

            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[16]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            mycol.insert_one(p1db_dict)

            # add test results to general_tester_data
            myquery = {"_id": id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            newvalues = {"$set": {
                'p1db_test_result': {'p1db_results': p1db_dict, 'p1db_pwr_results': self.all_p1db_pwr_results_dict}}}
            mycol.update_one(myquery, newvalues)

            print('Done p1db !')
            im.logger.log(logging.INFO, 'Done p1db !')

        finally:
            from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
            mtd_to_burn = "2"
            extention_type = self.parameters["paths"]["mtd2_extention"]
            db3 = MongoConn_mtd(mtd_to_burn, extention_type)
            db3.upload_mtd_file_to_mongo()
            db3.download_mtd_file_to_mongo()
            # pdb.set_trace()
            kwargs = {"total_tpc": len(self.tpc_values), "total_temps": 1, "total_freqs": len(self.p1db_freqs)
                , "tpc_num_p1db": self.p1db_selected_tpc, "temp_p1db": self.p1db_Rftemp
                , "freqs_pw_sa": self.pout_sa,
                      "freqs_pw_ad": self.pout_anoki}
            db3.change_mtd2_file(**kwargs)

            # burn mtd2 file to terminal
            from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
            file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
            file_name = str(file_name).replace('{num}', mtd_to_burn)
            download_file_path_object = pathlib.Path(base_dir, self.parameters["paths"]["mtd_download"])
            file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            try:
                self.me.saveMtdFile(file_location)
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
                print(f"rebooting terminal after mtd2 burn")
                im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
            except:
                self.status.append("burn mtd2 failed")
                print("burn mtd2 failed")
                im.logger.log(logging.ERROR, "burn mtd2 failed")
            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            # time.sleep(18)
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

            # reconnect to terminal and hub
            self.rcvD.send_receive_order()
            # time.sleep(0.5)
            # self.rcvDH.send_receive_order()
            # time.sleep(0.5)
            # self.rcvDH.send_hub_receive_order()
            # time.sleep(0.5)

            print(datetime.now())
            logging.info(f"stoped at {datetime.now()}")
            im.logger.log(logging.INFO, f"stoped at {datetime.now()}")
            im.logger.log(logging.INFO, f"during of the test: {datetime.now() - start_time}")
            # self.ws5.append(["during of the test", datetime.now() - start_time])
            # self.myAtt.set_attenuation(50.0)
            self.rcvD.change_tx_state(1)
            # self.bb60c.close_device()
            # self.mybb60csa.close_spike()
            # self.mybb60csa.close_device()

            im.logger.log(logging.INFO, "saving tpc json, params json and excel.")

            # save tpc file to mtd_burn\download:
            # save_json(self.tpc_data, self.file)

            # save tpc file to TesterResults folder for log observation
            # save_json(self.tpc_data, f'{get_unit_path(self.unitSnum)}/tpc.json')
            # with open(f'{get_unit_path(self.unitSnum)}/tpc.json', 'w') as json_file:
            #     json.dump(self.tpc_data, json_file, indent=2)

            # with open(f'{get_unit_path(self.unitSnum)}/tpc.json', 'w') as json_file:
            #     json.dump(self.tpc_data, json_file, indent=4)

            # self.me.set_product_type(self.prodType)
            # self.me.saveTheWorkBookWithtimestamp()

            # # burn mtd2 file to terminal
            # from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
            # extention_type = self.parameters["paths"]["mtd2_extention"]
            # mtd_to_burn = "2"
            # file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
            # file_name = str(file_name).replace('{num}', mtd_to_burn)
            # download_file_path_object = pathlib.Path(base_dir, self.parameters["paths"]["mtd_download"])
            # file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            # burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            # print('mtd2 was changed and burn to terminal')
            # turn_ps_on(0)
            # turn_ps_on()
            # im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
            # time.sleep(18)
            self.my_eng.close_engine()
            im.logger.log(logging.INFO, "p1db test finished")
            # pdb.set_trace()
            # print(f"self.p1dbStat.get(Fail):{self.p1dbStat.get()}")

# if __name__ == "__main__":
#     r = p1db()
#     r.activate()
