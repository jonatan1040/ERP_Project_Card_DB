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
    def __init__(self, unitSnum, stOrDy, p1dbStat, p1dbLbl, product_type, hw_version):
        self.unitSnum = unitSnum.get()
        self.stOrDy = stOrDy
        self.p1dbStat = p1dbStat
        self.p1dbLabel = p1dbLbl
        self.hwVersion = hw_version
        self.freqs_pw_sa_tpc = {}
        self.freqs_pw_ad_tpc = {}
        self.pout_sa_reversed2 = {}
        self.pout_ad_reversed2 = {}
        self.freqs_pw_sa = {}
        self.freqs_pw_ad = {}
        self.parameters = get_params_file()
        # check_if_exist(self.unitSnum)
        self.file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
        self.file_name = str(self.file_name).replace('{num}', '2')
        self.file = pathlib.Path(pathlib.Path(get_base_dir(), self.parameters["paths"]["mtd_download"]).parent,
                                 self.file_name + self.parameters['paths']['mtd2_extention'])
        # with open(self.file) as f:
        #     self.tpc_data = json.load(f)
        self.prodType = get_product_type()
        self.anokipwr = []
        self.all_p1db_pwr_results_dict = {}
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.freq_s = self.parameters["tests"][4]["p1db"]["freq_tested"]
        # self.tpc_data["pwr tx"]["static"]["total freqs"] = len(self.freq_s)

        self.p1db_sat = []
        self.angle_x = 0
        self.angle_y = 0
        self.stop_thread = False
        self.real_line = []
        self.theor_line = []
        self.p1db_freq = []
        self.temp_p1dB = []
        self.temp = 0
        self.rfDet = [0, 0]
        self.rf_det = 0
        self.rfTemp = 0
        self.result = [-100, -90]
        self.result1 = [-100, -90]
        self.all_tpc = []
        self.status = []
        self.p1db_pout = []
        # checkWifi()

        # self.mybb60csa = bb60c_scpi()
        from bb_series.examples.python.bb60c import bb60c_scpi2
        self.bb60c = bb60c_scpi2()
        self.my_eng = MyStepEngine("azimuth")
        self.working_point = get_working_point()  # [0,0]
        print(f"self.working_point p1db: {self.working_point}")
        print(f"self.working_point type p1db: {type(self.working_point)}")

        super().__init__()

    def rcv_the_packets(self):
        start = time.time()
        stop_seconds = 2
        for [data, addr] in self.rcvD.start_receiving():
            self.rcvD.updateFeildsFromInputMsg()
            # self.update_temp()
            if time.time() - start >= stop_seconds:
                self.stop_thread = True
            if self.stop_thread:
                break

    def update_temp(self):
        if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8 \
                and self.rcvD.all_strck.PICReadWriteMsg["data"] != self.rf_det \
                and self.rcvD.all_strck.PICReadWriteMsg["data"] != 2155 \
                and self.rcvD.all_strck.PICReadWriteMsg["data"] != 0:
            self.rfTemp = self.rcvD.all_strck.PICReadWriteMsg["data"]

        self.temp = [
            self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15,
            self.rcvD.all_strck.batParamRep["digTemp"],
            self.rfTemp
        ]
        # for dynamic:
        if self.stOrDy == 2 or self.stOrDy == 3:
            self.rfDet = \
                [
                    self.rcvD.all_strck.dynamicAnokiPwr["pwrAnokiAvg"],
                    self.rcvD.all_strck.dynamicAnokiTemp["tempAnoki"]
                ]
            print(f"self.rfDet:{self.rfDet}")
            print(
                f"self.rcvD.all_strck.dynamicAnokiPwr['pwrAnokiAvg']:{self.rcvD.all_strck.dynamicAnokiPwr['pwrAnokiAvg']}")
            print(
                f"self.rcvD.all_strck.dynamicAnokiTemp['tempAnoki'']:{self.rcvD.all_strck.dynamicAnokiTemp['tempAnoki']}")
        # for static only:
        # elif self.stOrDy == 1:
        #     if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 7 and self.rcvD.all_strck.PICReadWriteMsg["data"] != self.rfTemp:
        #         self.rf_det = self.rcvD.all_strck.PICReadWriteMsg["data"]

    def send_packets(self):
        time_to_wait = 0.2
        while True:
            self.rcvD.send_receive_order()
            # read rf temp
            self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
            self.all_strck.PICReadWriteMsg["addr"] = 8
            self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            time.sleep(0.1)
            # read rf detector (for static only)
            if self.stOrDy == 1:
                self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
                self.all_strck.PICReadWriteMsg["addr"] = 7
                self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
                time.sleep(0.1)

            # read rf detector (for dynamic only)
            else:
                self.all_strck.dynamicAnokiPwr["dynamicAntType"] = 4
                self.rcvD.send_the_message("dynamicAnokiPwr", self.all_strck.dynamicAnokiPwr)
                time.sleep(0.1)
                self.all_strck.dynamicAnokiTemp["dynamicAntType"] = 4
                self.rcvD.send_the_message("dynamicAnokiTemp", self.all_strck.dynamicAnokiTemp)
            time.sleep(time_to_wait)
            if self.stop_thread:
                break

    def setTpcToMB(self):
        self.temp_total = 1
        tempArr = [25, 0, 0, 0, 0, 0, 0, 0, 0]
        self.tpc_total = len(self.all_tpc)
        self.freq_total = len(self.freq_s)
        self.tpc_p1dB = []
        for n in range(9):
            if n < len(self.all_tpc):
                self.tpc_p1dB.append(self.all_tpc[n])
            else:
                self.tpc_p1dB.append(0)

        self.freqList = []
        for n in range(9):
            if n < len(self.freq_s):
                self.freqList.append(self.freq_s[n])
            else:
                self.freqList.append(0)

        self.slope = 0.3
        tpcParamsToMB = []
        tpcParamsToMB.append(self.temp_total)
        tpcParamsToMB.append(self.tpc_total)
        tpcParamsToMB.append(self.freq_total)
        tpcParamsToMB.append(self.tpc_p1dB[0])
        tpcParamsToMB.append(self.tpc_p1dB[1])
        tpcParamsToMB.append(self.tpc_p1dB[2])
        tpcParamsToMB.append(self.tpc_p1dB[3])
        tpcParamsToMB.append(self.tpc_p1dB[4])
        tpcParamsToMB.append(self.tpc_p1dB[5])
        tpcParamsToMB.append(self.tpc_p1dB[6])
        tpcParamsToMB.append(self.tpc_p1dB[7])
        tpcParamsToMB.append(self.tpc_p1dB[8])
        tpcParamsToMB.append(tempArr[0])
        tpcParamsToMB.append(tempArr[1])
        tpcParamsToMB.append(tempArr[2])
        tpcParamsToMB.append(tempArr[3])
        tpcParamsToMB.append(tempArr[4])
        tpcParamsToMB.append(tempArr[5])
        tpcParamsToMB.append(tempArr[6])
        tpcParamsToMB.append(tempArr[7])
        tpcParamsToMB.append(tempArr[8])
        tpcParamsToMB.append(self.freqList[0] / 1000)
        tpcParamsToMB.append(self.freqList[1] / 1000)
        tpcParamsToMB.append(self.freqList[2] / 1000)
        tpcParamsToMB.append(self.freqList[3] / 1000)
        tpcParamsToMB.append(self.freqList[4] / 1000)
        tpcParamsToMB.append(self.freqList[5] / 1000)
        tpcParamsToMB.append(self.freqList[6] / 1000)
        tpcParamsToMB.append(self.freqList[7] / 1000)
        tpcParamsToMB.append(self.freqList[8] / 1000)
        tpcParamsToMB.append(self.slope)
        print(f"tpcParamsToMB from p1dB is {tpcParamsToMB}")
        set_tpc_to_MB(tpcParamsToMB)

    # def setDataToTpcjson(self):
    #     print(self.tpc_data)

    def get_result_from_sa(self):
        try:
            result = self.mybb60csa.peak_search()
            while result == None:
                time.sleep(5)
                result = self.get_result_from_sa()
                time.sleep(5)
            while result[1] == 0 or result[0] == 0:
                time.sleep(5)
                result = self.get_result_from_sa()
                time.sleep(5)
            return result
        except TypeError:
            print("caught TypeError")
            time.sleep(8)
            self.mybb60csa.recover()
            self.get_result_from_sa()
        except:
            print("caught Exception")
            time.sleep(8)
            self.mybb60csa.recover()
            self.get_result_from_sa()

    def config_tester_card(self, freqFrom, freqTo):
        logging.info("configuring the tester card...")
        print("configuring the tester card...")
        im.logger.log(logging.INFO, "configuring the tester card...")
        self.mytestercard.recover_connection()
        self.mytestercard.turn_on_amp_to_sa()
        for i in range(2):
            if self.prodType == "Ka":
                self.mytestercard.config_ka_downconverter(rfFreq=freqFrom * 1e6, ifFreq=freqTo * 1e6)
            elif self.prodType == "Ku":
                self.mytestercard.config_ku_downconverter(rfFreq=freqFrom * 1e6, ifFreq=freqTo * 1e6)
            time.sleep(2)

    def activate(self, id_general):
        self.p1dbStat.set("Execution")
        self.p1dbLabel.config(bg="gold2")

        dt = datetime.now().strftime('%d-%m-%Y')
<<<<<<< HEAD
        filename = pathlib.Path(get_base_dir(), get_params_path()['paths']['debug_folder'])
=======
        filename = pathlib.Path(get_base_dir(), self.parameters['paths']['debug_folder'])
>>>>>>> master_copy27.10withhisky3.10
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
        self.ws5.append(["X", "Y", "uut Freq(GHz)", "freq sa", "TPC value",
                         "Pout-sa", "Bat Temp", "digTemp", "Rf temp", "Rf Anoki pwr", "Rf Anoki temp", "Rf static dTa"])

        start_time = datetime.now()
        im.logger.log(logging.INFO, f"starts at {start_time}")
        logging.info(f"starts at {start_time}")
        print(start_time)

        # self.stop_thread = False
        # t4 = threading.Thread(target=self.rcv_the_packets)
        # t4.start()
        # t5 = threading.Thread(target=self.send_packets)
        # t5.start()

        all_tpc_temp = []
        pwrList = []
        pwrDalist = []
        pwrDeltalist = []
        pwrDaDeltalist = []
        freq_pw_sa = {}
        freq_pw_ad = {}

        self.bb60c.open_device()
        try:
            for freq_i in self.freq_s:
                # reboot terminal befor start
                turn_ps_on(0)
                time.sleep(1)
                turn_ps_on()
                time.sleep(25)

                reset_tester_card()

                # from Drivers.test import create_check_sw_hw_pic_regs_class
                # create_check_sw_hw_pic_regs_class()

                # turn on tx
                self.rcvD.send_receive_order()
                time.sleep(0.1)
                poly_and_enable_status(self.rcvD)
                from Drivers.test import create_check_sw_hw_pic_regs_class
                create_check_sw_hw_pic_regs_class()
                time.sleep(0.1)
                turn_search_mode()
                time.sleep(0.1)
                config_modem_tx()
                time.sleep(0.1)
                config_modem_rx()
                time.sleep(0.1)
                logging.info("turning Tx on...")

                # ref_lvl = -20.0
                # self.mybb60csa.span(50 * 1e6)
                # time.sleep(0.1)
                # self.mybb60csa.rbw(3 * 1e6)
                # time.sleep(0.1)
                # self.mybb60csa.vbw(3 * 1e4)
                # time.sleep(0.1)
                # self.mybb60csa.ref_lvl(ref_lvl)
                # time.sleep(0.1)
                # self.mybb60csa.freq(3 * 1e9)

                turn_tpc_calib(0)
                time.sleep(0.1)
                turn_lo_calib(0)
                time.sleep(0.1)
                dynamic_antenna()
                time.sleep(0.1)
                set_TPC(30)
                time.sleep(0.1)

                # self.stop_thread = False
                # t4 = threading.Thread(target=self.rcv_the_packets)
                # t4.start()
                # t5 = threading.Thread(target=self.send_packets)
                # t5.start()

                # calib to default -> off

                cal = find_calib(freq_i)

                reset_tester_card()

                self.all_strck.Lmx2592FreqMsg["val"] = freq_i
                self.rcvD.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)

                self.config_tester_card(freqFrom=freq_i, freqTo=3000)
                time.sleep(0.1)

                change_tx_state(2)
                time.sleep(1)

                self.result = self.result1 = [0, 0]
                print("waiting for freq changed ... ")
                im.logger.log(logging.INFO, "waiting for freq changed ... ")

                # self.result1 = self.get_result_from_sa()
                #
                # time.sleep(3) # for the privious freq to disapear
                #
                # self.result = self.result1.copy()
                #
                # count = 0
                # checks if freq order finished (unit takes about 5 seconds to switch freq)
                # print(f"self.result: {self.result}")
                # while self.result[1] - self.result1[1] < 5.0:
                #     self.result = self.get_result_from_sa()
                #     count += 1
                #     time.sleep(1)
                #     if count % 20 == 0:
                #         self.rcvD.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
                #         self.result1 = self.get_result_from_sa()
                #         self.result = self.result1.copy()
                #     if count > 30 and self.result[1] > -70:
                #         break
                #     if count > 300:
                #         print(f"Couldn't find freq change in freq {freq_i}")
                #         im.logger.log(logging.WARNING, f"Couldn't find freq change in freq {freq_i}")
                #         break

                all_tpc_temp.clear()
                self.real_line.clear()
                self.anokipwr = []
                # The start TPC will be from minimum Pout
                # self.tpc_table_size = 50  # len(self.iCD.TPC_VEC)
                # if self.prodType == "Ku":
                self.tpc_table_size = len(self.iCD.TPC_VEC_KU)
                # pdb.set_trace()
                # self.bb60c.open_device()
                old_ref_level = ref_lvl = -70.0
                self.bb60c.device_configure(3 * 1e9, 200 * 1e6, ref_lvl, 10 * 1e6, 10 * 1e6)
                for tpc_num in range(self.tpc_table_size - 1, -1, -1):
                    print(f"tpc is {tpc_num}")
                    im.logger.log(logging.INFO, f"tpc is {tpc_num}")
                    logging.info(f"tpc is {tpc_num}")
                    # change_tx_state(2)
                    set_TPC(tpc_num)
                    time.sleep(0.1)
                    # self.bb60c.open_device()
                    if old_ref_level != ref_lvl:
                        self.bb60c.device_configure(3 * 1e9, 200 * 1e6, ref_lvl, 10 * 1e6, 10 * 1e6)
                    time.sleep(0.1)
                    # self.bb60c.device_initialize()
                    # time.sleep(0.1)
                    self.result = self.bb60c.peak_search()
                    print(f'p1db self.result:{self.result}')
                    print(f'tpc is :{tpc_num}')
                    # self.bb60c.close_device()
                    print(f'tpc_num:{tpc_num},sa result:{self.result}')
                    # pdb.set_trace()
                    # if tpc_num == self.tpc_table_size - 1:
                    # im.logger.log(logging.INFO, "waiting for good reference level...")
                    # self.bb60c.open_device()
                    # self.bb60c.device_configure(3 * 1e9, 50 * 1e6, -50.0,3 * 1e6,3 * 1e4)
                    # time.sleep(0.1)
                    # self.bb60c.device_initialize()
                    # time.sleep(0.1)
                    # self.result = self.bb60c.peak_search()
                    # print(f'p1db self.result:{self.result}')
                    # self.bb60c.close_device()

                    # self.mybb60csa.ref_lvl(-50.0)
                    # time.sleep(0.5)
                    # self.result = self.get_result_from_sa()
                    # ref_lvl = self.result[1] + 20
                    # self.mybb60csa.ref_lvl(ref_lvl)
                    # time.sleep(1)
                    self.rfDet = [0, 0]
                    # self.rf_det = 0.222
                    # rfDet_index = 0

                    # for dynamic only !!
                    # if self.stOrDy != 1:
                    # while self.rfDet == [0, 0]:
                    #     time.sleep(0.0001)
                    #     rfDet_index += 0.0001
                    #     if rfDet_index > 1:
                    #         im.logger.log(logging.INFO,
                    #                       "dynamic - coudn't read rf anoki detector, check Terminal version...")
                    #         print("dynamic - coudn't read rf anoki detector, check Terminal version...")
                    #         # checkWifi()
                    #         break
                    # else: # for static only !!
                    #     while self.rf_det == 0.222:
                    #         time.sleep(0.0001)
                    #         rfDet_index += 0.0001
                    #         if rfDet_index > 2:
                    #             im.logger.log(logging.INFO, "static - coudn't read rf detector, check Terminal version...")
                    #             print("static - coudn't read rf detector, check Terminal version...")
                    #             # checkWifi()
                    #             break

                    # measure Pout:
                    logging.info("Read from sa...")
                    im.logger.log(logging.INFO, "Read from sa...")
                    old_ref_level = ref_lvl
                    if abs(abs(self.result[1]) - abs(self.result[2])) < 18:
                        ref_lvl = 18 - abs(abs(self.result[1]) - abs(self.result[2])) + 10
                    print(f'ref_lvl is:{ref_lvl}')
                    # self.mybb60csa.ref_lvl(round(ref_lvl))
                    # self.bb60c.open_device()
                    # self.bb60c.device_configure(3 * 1e9, 200 * 1e6, ref_lvl, 10 * 1e6, 10 * 1e6)
                    # time.sleep(0.1)
                    # self.bb60c.device_initialize()
                    # time.sleep(0.5)
                    # self.result = self.bb60c.peak_search()
                    # print(f'p1db self.result:{self.result}')
                    # self.bb60c.close_device()
                    # time.sleep(0.1)
                    # self.result = self.get_result_from_sa()

                    # send read message to rf temp
                    self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
                    self.all_strck.PICReadWriteMsg["addr"] = 8
                    self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
                    time.sleep(0.1)

                    # send read message to rf detector
                    # self.all_strck.dynamicAnokiPwr["dynamicAntType"] = 4
                    # self.rcvD.send_the_message("dynamicAnokiPwr", self.all_strck.dynamicAnokiPwr)
                    # time.sleep(0.1)
                    # self.all_strck.dynamicAnokiTemp["dynamicAntType"] = 4
                    # self.rcvD.send_the_message("dynamicAnokiTemp", self.all_strck.dynamicAnokiTemp)

                    self.stop_thread = False
                    self.rcv_the_packets()
                    self.temp = self.rcvD.all_strck.PICReadWriteMsg["data"]
                    print(f'self.temp:{self.temp}')
                    print(f'self.rcvD.all_strck.PICReadWriteMsg["data"]:{self.rcvD.all_strck.PICReadWriteMsg["data"]}')

                    # self.rfDet = \
                    #     [
                    #         self.rcvD.all_strck.dynamicAnokiPwr["pwrAnokiAvg"],
                    #         self.rcvD.all_strck.dynamicAnokiTemp["tempAnoki"]
                    #     ]
                    # print(f"self.rfDet:{self.rfDet}")
                    # print(
                    #     f"self.rcvD.all_strck.dynamicAnokiPwr['pwrAnokiAvg']:{self.rcvD.all_strck.dynamicAnokiPwr['pwrAnokiAvg']}")
                    # print(
                    #     f"self.rcvD.all_strck.dynamicAnokiTemp['tempAnoki'']:{self.rcvD.all_strck.dynamicAnokiTemp['tempAnoki']}")
                    # print(f"self.rfDet is: {self.rfDet} in tpc {tpc_num}")
                    im.logger.log(logging.INFO, f"self.rfDet is: {self.rfDet} in tpc {tpc_num}")

                    all_tpc_temp.append(self.temp)
                    # if self.stOrDy == 1:
                    #     pwrDalist.append(self.rf_det)
                    # else:
                    # pwrDalist.append(self.rfDet[0])
                    # self.anokipwr.append(self.rfDet[:-1][0])
                    pwrDalist.append(0)
                    self.anokipwr.append(0)
                    print(f'self.rfDet11:{self.rfDet}')

                    # while self.result is None:
                    #     self.result = self.get_result_from_sa()
                    # time.sleep(3)
                    # time.sleep(2) # wait for no change in rf detector
                    print(f'cal:{cal}')
                    print(f'self.result[1]21:{self.result[1]}')
                    self.ws5.append([self.angle_x, self.angle_y, float(freq_i * 1e6), float(self.result[0]),
                                     float(tpc_num), float(self.result[1] + cal), float(self.temp),
                                     float(self.rfDet[0]), float(self.rfDet[1]), self.rf_det])
                    self.real_line.append([float(self.result[1] + cal), tpc_num])
                    print(f"self.real_line:{self.real_line}")
                    print(f"self.real_line[-1][0]:{self.real_line[-1][0]}")
                    if tpc_num == 0:
                        self.p1db_sat.append(self.real_line[-1][0])
                        print(f'self.p1db_sat:{self.p1db_sat}')
                # self.bb60c.close_device()
                # self.stop_thread = True
                # t4.join()
                # t5.join()
                print(f"self.real_line1:{self.real_line}")
                # pdb.set_trace()
                im.logger.log(logging.INFO, "Calculating p1dB point...")
                # pdb.set_trace()
                self.p1db = calculate_p1db(self.real_line)
                print(f'pdb_point_is:{self.p1db}')
                # pdb.set_trace()
                self.p1db_freq.append(self.p1db)
                # pdb.set_trace()
                print(f"all_tpc_temp: {all_tpc_temp}")
                print(f"self.p1db: {self.p1db}")
                print(f"all_tpc_temp[-self.p1db[1] - 1]: {all_tpc_temp[-self.p1db[1] - 1]}")
                self.temp_p1dB.append(all_tpc_temp[-self.p1db[1] - 1])
                # pdb.set_trace()
                print(f"self.p1db[0]: {self.p1db[0]}")
                #     self.ws5.append(["Expected >= 45 dBm", "Result Failed"])
                #     self.status.append(f"P = {self.p1db[0]} freq = {freq_i} is too low, Expected >= 45 dBm")
                #     self.p1dbStat.set("Fail")
                #     self.p1dbLabel.config(bg="tomato")
                #     set_has_test_failed(True)
                # else:
                #     self.ws5.append(["Expected >= 45 dBm", "Result Passed"])
                #     self.status.append(f"P = {self.p1db[0]} freq = {freq_i} is ok, >= 45 dBm")
                #     self.p1dbStat.set("Pass")
                #     self.p1dbLabel.config(bg="pale green")
                # self.parameters["tests"][4]["p1db"]["statusF"] +=
                # f" self.p1db {self.p1db[0]} is out of range < 45.0 in freq {freq_i}MHz"
                print(f'get_has_test_failed:{get_has_test_failed()}')
                self.ws5.append(["p1db pout", self.p1db[0], "p1db tpc", self.p1db[1]])
                im.logger.log(logging.INFO, f"p1db pout {self.p1db[0]}, p1db tpc {self.p1db[1]}")
                print(f"p1db pout {self.p1db[0]}, p1db tpc {self.p1db[1]}")
                self.ws5.append([])  # add a blank raw between freq
                self.p1db_pout.append(self.p1db[0])

                xAxis = range(0, self.tpc_table_size)
                for pwrI in range(len(self.real_line)):
                    pwrList.append(self.real_line[-1 - pwrI][0])
                self.pltC.plotChartWithP(xAxis, pwrList, self.p1db[1])
                im.logger.log(logging.INFO, f"saving plot: P1dB_Tx_freq_{freq_i}MHz")
                self.pltC.saveTheChart(f"P1dB_Tx_freq_{freq_i}MHz")
                self.pltC.refreshPlot()

                # calculating data for tpc json:
                pwrDeltalist.append(round(pwrList[0], 2))
                for pwrI in range(1, len(pwrList)):
                    pwrDeltalist.append(round(pwrList[pwrI - 1] - pwrList[pwrI], 2))
                freq_pw_sa[str(freq_i / 1000)] = pwrDeltalist.copy()
                pwrDaDeltalist.append(pwrDalist[-1])
                for pwrI in range(1, len(pwrDalist)):
                    pwrDaDeltalist.append(round(pwrDalist[-1 - pwrI] - pwrDalist[-1 - pwrI + 1], 2))
                freq_pw_ad[str(freq_i / 1000)] = pwrDaDeltalist.copy()
                pwrList.clear()
                pwrDeltalist.clear()
                pwrDalist.clear()
                pwrDaDeltalist.clear()

                # db

                tpc_val = []
                pout_sa = []
                for pout, a in self.real_line:
                    tpc_val.append(a)
                    pout_sa.append(pout)

                # # for DB
                # print(f"pout_sa: {pout_sa}")
                # pout_sa_deltas = []
                # for i, v in enumerate(pout_sa):
                #     v = float("{:.2f}".format(float(v)))
                #     res = v
                #     if i >= 1:
                #         # print(i, v)
                #         res = float("{:.2f}".format(float(v - pout_sa[i - 1])))
                #     pout_sa_deltas.append(res)
                # print(f"pout_sa_deltas: {pout_sa_deltas}")
                # self.freqs_pw_sa[str("{:d}".format(freq_i))] = pout_sa_deltas

                # for tpc/mtd2 file
                print(f'freq_i:{freq_i}')
                pout_sa_reversed = pout_sa[::-1]
                print(f"pout_sa_reversed: {pout_sa_reversed}")
                pout_sa_deltas_tpc = []
                for i, v in enumerate(pout_sa_reversed):
                    v = float("{:.2f}".format(float(v)))
                    res = v
                    if i >= 1:
                        print(i, v)
                        res = float("{:.2f}".format(float(pout_sa_reversed[i - 1] - v)))
                    pout_sa_deltas_tpc.append(res)
                print(f"pout_sa_deltas_tpc: {pout_sa_deltas_tpc}")
                # if (freq_i/1000).is_integer():
                #     self.freqs_pw_sa_tpc[str("{:.1f}".format(freq_i / 1000))] = pout_sa_deltas_tpc
                # else:
                #     self.freqs_pw_sa_tpc[str("{:.2f}".format(freq_i / 1000))] = pout_sa_deltas_tpc
                self.freqs_pw_sa_tpc[str("{:.2f}".format(freq_i / 1000))] = pout_sa_deltas_tpc
                self.pout_sa_reversed2[str(freq_i / 1000)] = pout_sa_deltas_tpc

                print(f"self.freqs_pw_sa: {self.freqs_pw_sa}")
                print(f"self.freqs_pw_sa_tpc: {self.freqs_pw_sa_tpc}")
                print(f"{self.freqs_pw_sa_tpc[str('{:.2f}'.format(freq_i / 1000))]}")
                print(f"self.anokipwr: {self.anokipwr}")
                print(f"len(self.anokipwr): {len(self.anokipwr)}")
                print(
                    f"self.rcvD.all_strck.dynamicAnokiPwr['pwrAnokiAvg']:{self.rcvD.all_strck.dynamicAnokiPwr['pwrAnokiAvg']}")
                # pdb.set_trace()

                # anokipwr = self.anokipwr
                # self.anokipwr = []
                # anokipwr_avg = []
                # # for DB
                # for i, v in enumerate(anokipwr):
                #     v = float("{:.2f}".format(float(v)))
                #     res = v
                #     if i >= 1:
                #         # print(i, v)
                #         res = float("{:.2f}".format(float(v - anokipwr[i - 1])))
                #     anokipwr_avg.append(res)
                # print(f"anokipwr_avg: {anokipwr_avg}")
                # self.freqs_pw_ad[str("{:d}".format(freq_i))] = anokipwr_avg

                # for tpc/mtd2 file
                anokipwr_avg_tpc = []
                anokipwr_reversed = self.anokipwr[::-1]
                print(f"anokipwr_reversed: {anokipwr_reversed}")
                for i, v in enumerate(anokipwr_reversed):  # anokipwr
                    # v = float("{:.2f}".format(float(v)))
                    res = v
                    if i >= 1:
                        # print(i, v)
                        res = anokipwr_reversed[i - 1] - v
                    anokipwr_avg_tpc.append(res)
                print(f"anokipwr_avg_tpc: {anokipwr_avg_tpc}")
                print(f'freq_i2:{freq_i}')
                # pdb.set_trace()
                # if (freq_i/1000).is_integer():
                #     self.freqs_pw_ad_tpc[str("{:.1f}".format(freq_i / 1000))] = anokipwr_avg_tpc
                # else:
                #     self.freqs_pw_ad_tpc[str("{:.2f}".format(freq_i / 1000))] = anokipwr_avg_tpc
                self.freqs_pw_ad_tpc[str("{:.2f}".format(freq_i / 1000))] = anokipwr_avg_tpc
                self.pout_ad_reversed2[str(freq_i / 1000)] = anokipwr_avg_tpc

                # print(f"self.freqs_pw_ad: {self.freqs_pw_ad}")
                print(f"self.freqs_pw_ad_tpc: {self.freqs_pw_ad_tpc}")

                print(f"self.freqs_pw_sa2: {self.freqs_pw_sa}")
                print(f"self.freqs_pw_ad2: {self.freqs_pw_ad}")

                self.freqs_pw_sa_tpc_for_db = self.pout_sa_reversed2
                self.freqs_pw_sa_tpc_keys_list = [key for key, val in self.freqs_pw_sa_tpc_for_db.items() if '.' in key]
                self.freqs_pw_sa_tpc_keys_list = [str(int(float(element) * 1000)) for element in
                                                  self.freqs_pw_sa_tpc_keys_list]
                self.freqs_pw_sa_tpc_for_db = dict(
                    zip(self.freqs_pw_sa_tpc_keys_list, list(self.freqs_pw_sa_tpc_for_db.values())))

                self.freqs_pw_ad_tpc_for_db = self.pout_ad_reversed2
                self.freqs_pw_ad_tpc_keys_list = [key for key, val in self.freqs_pw_ad_tpc_for_db.items() if '.' in key]
                self.freqs_pw_ad_tpc_keys_list = [str(int(float(element) * 1000)) for element in
                                                  self.freqs_pw_ad_tpc_keys_list]
                self.freqs_pw_ad_tpc_for_db = dict(
                    zip(self.freqs_pw_ad_tpc_keys_list, list(self.freqs_pw_ad_tpc_for_db.values())))

                print(f"self.freqs_pw_sa_tpc_for_db:{self.freqs_pw_sa_tpc_for_db}")
                print(f"self.freqs_pw_ad_tpc2:{self.freqs_pw_ad_tpc}")

                # the id will be Mongo-DB object, find is with query
                self.p1db_pwr_results_dict = {
                    "_id": id_general,
                    "location": get_tester_db_name(),
                    "SN": get_serial_number(),
                    'date': datetime.now(),
                    "end_time": datetime.now(),
                    "frequency": freq_i,
                    "tpc_values": tpc_val[::-1],
                    "pout_sa": self.freqs_pw_sa_tpc_for_db,  # self.freqs_pw_sa,
                    "pout_anoki": self.freqs_pw_ad_tpc_for_db,  # self.freqs_pw_ad
                }
                print(f"self.p1db_pwr_results_dict for {freq_i} freq_i: {self.p1db_pwr_results_dict}")
                # pdb.set_trace()
                im.logger.log(logging.INFO, "saving to DB...")
                col_name = self.collection_names[18]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
                mycol.insert_one(self.p1db_pwr_results_dict)
                self.all_p1db_pwr_results_dict[f'{freq_i}'] = self.p1db_pwr_results_dict

            # self.stop_thread = True
            # t4.join()
            # t5.join()

            self.bb60c.close_device()
            print(f'self.all_p1db_pwr_results_dict:{self.all_p1db_pwr_results_dict}')
            print(f'self.p1db_pwr_results_dict:{self.p1db_pwr_results_dict}')
            print(f"self.pout_sa_reversed2 {self.pout_sa_reversed2}")
            print(f"p1db_freq is {self.p1db_freq}")
            im.logger.log(logging.INFO, f"p1db_freq is {self.p1db_freq}")
            logging.info(f"freq list is {self.freq_s}")
            logging.info(f"p1db_freq is {self.p1db_freq}")
            im.logger.log(logging.INFO, f"freq list is {self.freq_s}")
            # pdb.set_trace()
            print(f"self.freqs_pw_sa_tpc_for_db: {self.freqs_pw_sa_tpc_for_db}")
            print(f"self.freqs_pw_ad_tpc_for_db: {self.freqs_pw_ad_tpc_for_db}")

            # pdb.set_trace()
            # self.p1db_pout = self.p1db_freq
            count_passes = 0
            for index, p1db_res in enumerate(self.p1db_freq):
                print(f'p1db_res[0]:{p1db_res[0]}')
                print(f"self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']:{self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']}")
                print(f'self.p1db_sat[index]:{self.p1db_sat[index]}')
                print(f"self.parameters['tests'][4]['p1db']['sat_result_limit']:{self.parameters['tests'][4]['p1db']['sat_result_limit']}")
                if p1db_res[0] >= self.parameters["tests"][4]["p1db"]['pout_in_wp_result_limit'] and \
                        self.p1db_sat[index] >= self.parameters["tests"][4]["p1db"]['sat_result_limit']:
                    count_passes += 1
                else:
                    self.status.append(f"for freq {freq_i}, Pout in working point is {p1db_res[0]} but needs to be bigger equal then {self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']} and Pout in sat is {self.p1db_sat[index]} but needs to be bigger equal then {self.parameters['tests'][4]['p1db']['sat_result_limit']}")

            print(f"count_passes: {count_passes}")
            # pdb.set_trace()
            if count_passes < 3:
                self.ws5.append(["Expected >= 53 dBm", "Result Failed"])
                self.p1dbStat.set("Fail")
                self.p1dbLabel.config(bg="tomato")
                # pdb.set_trace()
                set_has_test_failed(True)
            else:
                self.ws5.append(["Expected >= 53 dBm", "Result Passed"])
                # self.status.append(f"P = {self.p1db[0]} freq = {freq_i} is ok, >= 53 dBm")
                self.p1dbStat.set("Pass")
                self.p1dbLabel.config(bg="pale green")

            for n in self.p1db_freq:
                self.all_tpc.append(n[1])

<<<<<<< HEAD
            # self.parameters["cells"][3]["general_results"]["p1db"]["tpc_result"] = self.all_tpc
=======
            # self.parameters["general_results"]["p1db"]["tpc_result"] = self.all_tpc
>>>>>>> master_copy27.10withhisky3.10

            self.setTpcToMB()
            set_p1db_tpc_result(self.all_tpc)

            print(f"self.freq_s:{self.freq_s}")
            print(f"self.all_tpc:{self.all_tpc}")
            print(f"self.p1db_pout:{self.p1db_pout}")
            print(f"self.temp_p1dB:{self.temp_p1dB}")

            # db
            p1db_dict = {
                "_id": id_general,
                "location": get_tester_db_name(),
                "SN": get_serial_number(),
                'date': datetime.now(),
                "start_time": start_time,
                "p1db_freqs": self.freq_s,
                "p1db_selected_tpc": self.all_tpc,
                "p1db_sat": self.p1db_sat,
                "p1db_pout_in_wp": self.p1db_pout,
                "p1db_Rftemp": self.temp_p1dB,
                "end_time": datetime.now(),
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
                'p1db_test_result': {'p1db_results': p1db_dict, 'p1db_pwr_results': self.p1db_pwr_results_dict}}}
            mycol.update_one(myquery, newvalues)

            print('Done p1db !')
            im.logger.log(logging.INFO, 'Done p1db !')

        finally:
            # self.p1db_pwr_results_dict['pout_sa'] = {}
            # self.p1db_pwr_results_dict['pout_sa'] = self.freqs_pw_sa_tpc
            # self.p1db_pwr_results_dict['pout_anoki'] = {}
            # self.p1db_pwr_results_dict['pout_anoki'] = self.freqs_pw_ad_tpc
            # self.stop_thread = True
            # t1.join()
            # t2.join()

            print(f"total tpc:{self.tpc_table_size}")
            print(f"total freqs:{len(self.freq_s)}")
            print(f"tpc num p1db:{self.all_tpc}")
            print(f"temp p1db:{self.temp_p1dB}")
            print(f"temp p1db:{self.temp_p1dB}")
            print(f"self.freqs_pw_sa:{self.freqs_pw_sa}")
            print(f"self.freqs_pw_sa_tpc:{self.freqs_pw_sa_tpc}")
            print(f"self.freqs_pw_ad:{self.freqs_pw_ad}")
            print(f"self.freqs_pw_ad_tpc:{self.freqs_pw_ad_tpc}")
            # pdb.set_trace()

            from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
            mtd_to_burn = "2"
            extention_type = self.parameters["paths"]["mtd2_extention"]
            db3 = MongoConn_mtd(mtd_to_burn, extention_type)
            db3.upload_mtd_file_to_mongo()
            db3.download_mtd_file_to_mongo()
            kwargs = {"total_tpc": self.tpc_table_size, "total_temps": 1, "total_freqs": len(self.freq_s)
                , "tpc_num_p1db": self.all_tpc, "temp_p1db": self.temp_p1dB
                , "freqs_pw_sa": self.freqs_pw_sa_tpc,
                      "freqs_pw_ad": self.freqs_pw_ad_tpc}  # "freqs_pw_ad":self.freqs_pw_ad_tpc
            db3.change_mtd2_file(**kwargs)

            # burn mtd2 file to terminal
            from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
            file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
            file_name = str(file_name).replace('{num}', mtd_to_burn)
            download_file_path_object = pathlib.Path(base_dir, self.parameters["paths"]["mtd_download"])
            file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            try:
                self.me.saveMtdFile(file_location)
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location)
                print(f"rebooting terminal after mtd2 burn")
                im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
            except:
                self.status.append("burn mtd2 failed")
                print("burn mtd2 failed")
                im.logger.log(logging.ERROR, "burn mtd2 failed")
            turn_ps_on(0)
            time.sleep(0.1)
            turn_ps_on()
            time.sleep(18)
            from Drivers.test import create_check_sw_hw_pic_regs_class
            create_check_sw_hw_pic_regs_class()

            # reconnect to terminal and hub
            self.rcvD.send_receive_order()
            time.sleep(0.5)
            self.rcvDH.send_receive_order()
            time.sleep(0.5)
            self.rcvDH.send_hub_receive_order()
            time.sleep(0.5)

            print(datetime.now())
            logging.info(f"stoped at {datetime.now()}")
            im.logger.log(logging.INFO, f"stoped at {datetime.now()}")
            im.logger.log(logging.INFO, f"during of the test: {datetime.now() - start_time}")
            self.ws5.append(["during of the test", datetime.now() - start_time])
            self.myAtt.set_attenuation(50.0)
            change_tx_state(1)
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

            self.me.set_product_type(self.prodType)
            self.me.saveTheWorkBookWithtimestamp()

            # # burn mtd2 file to terminal
            # from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
            # extention_type = self.parameters["paths"]["mtd2_extention"]
            # mtd_to_burn = "2"
            # file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
            # file_name = str(file_name).replace('{num}', mtd_to_burn)
            # download_file_path_object = pathlib.Path(base_dir, self.parameters["paths"]["mtd_download"])
            # file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            # burn_mtd_file(str(int(mtd_to_burn) + 1), file_location)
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
