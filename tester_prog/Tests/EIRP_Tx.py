from Drivers.Spectrum_bb60c import *
from Drivers.StepEngineCtrl import *
from Drivers.Terminal.iCDs import *
from Drivers.ExcelCtrl import *
from Drivers.DigAtt64bit import *
from Drivers.Terminal.SendDataMsg import *
from Tests.commFunctions import *
from Tests.all_init import *
import TesterGUI.init_gui as im
import json
import pdb
from scipy.signal import find_peaks
import numpy as np
# import matplotlib.pyplot as plt


class eirp_tx(allInitDefinitions):
    def __init__(self, eirpTxStatus, idGeneral, eirpTxLbl, product_type, hwVer,all_strck,rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.prodType = product_type
        self.parameters = get_params_file()
        self.freq_s = self.parameters["tests"][3]["eirp_tx"]["freq_tested"]
        # self.ang_range = self.parameters["tests"][3]["eirp_tx"]["ang_range"]
        self.ang_range_x = self.parameters["tests"][3]["eirp_tx"]["ang_range_x"]
        self.ang_range_y = self.parameters["tests"][3]["eirp_tx"]["ang_range_y"]
        self.peak_delta = self.parameters["tests"][3]["eirp_tx"]["peak_delta"]
        self.bw_angle_max = self.parameters["tests"][3]["eirp_tx"]["bw_angle_max"]
        self.bw_angle_min = self.parameters["tests"][3]["eirp_tx"]["bw_angle_min"]
        self.side_lobes_delta = self.parameters["tests"][3]["eirp_tx"]["side_lobes_delta"]
        self.vershift_limit_from_zero = self.parameters["tests"][3]["eirp_tx"]["vershift_limit_from_zero"]
        self.vershift_limit_zero_to_minus_ten = self.parameters["tests"][3]["eirp_tx"]["vershift_limit_zero_to_minus_ten"]
        self.bb_device_configs = self.parameters["tests"][3]["eirp_tx"]["bb_device_configs"]
        self.vershift = 0
        for bb_config in self.bb_device_configs:
            if bb_config['vershift'] == 0:
                self.bb_device_zero_config = bb_config
            elif bb_config['vershift'] == -10:
                self.bb_device_minus_ten_config = bb_config
        # pdb.set_trace()
        print(f"self.ang_range_x:{self.ang_range_x}")
        print(f"self.ang_range_y:{self.ang_range_y}")
        self.angle_x_arr = []
        self.angle_y_arr = []
        self.angle_x = 0
        self.angle_y = 0
        self.my_eng = MyStepEngine("azimuth")
        self.set_bb_config()
        # self.mybb60csa = bb60c_scpi()
        from bb_series.examples.python.bb60c import bb60c_scpi2
        # self.bb60c = bb60c_scpi2()
        self.got_first_working_point = True
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.count = 0

        self.tpc_num = self.parameters["tests"][3]["eirp_tx"]["tpc_for_eirp"]
        self.isEirp = True
        self.eirptxStatus = eirpTxStatus
        self.eirptxLbl = eirpTxLbl
        self.id_general = idGeneral
        self.status = []
        self.eirp_dict_dynamic_without_shift = {}
        self.hw_version = hwVer  # "V1" or "V2"
        self.rcvD.turn_search_mode()
        # db
        self.eirp_dict_dynamic_shift = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "date": datetime.now(),
            "versift_tested": "0",
            "result_zero": [],
            "freq": 1,
            "shift_params": [],
            "x": [],
            "y": [],
            "pout": [],
            "boresight_x_y": [],
            "band-width": [],
            "main_to_left_lobe": [],
            "main_to_right_lobe": []
        }

        super().__init__()

    # def get_sa_result(self):
    #     try:
    #         result = self.mybb60csa.peak_search()
    #         while result == None:
    #             time.sleep(5)
    #             result = self.get_sa_result()
    #             time.sleep(5)
    #         while result[1] == 0 or result[0] == 0:
    #             time.sleep(5)
    #             result = self.get_sa_result()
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

    # def check_pointing(self):
    #     # checkWifi()
    #     self.isEirp = False
    #     freqList = self.freq_s
    #     if self.prodType == "Ka":
    #         self.freq_s = [29000]
    #     elif self.prodType == "Ku":
    #         self.freq_s = [14000]
    #     print(f"freqList: {freqList}")
    #     print(f"self.freq_s: {self.freq_s}")
    #     self.ws4.append(["antenna Pointing Test:"])
    #     self.ws4.append(["", "x_engine", "y_engine", "vertical_shift", "horezital_shift", "Pwr[dBm]"])
    #     pointsToTest = self.parameters["cells"][2]["tests"][3]["eirp_tx"]["pointing_angle"]
    #     print(f"pointsToTest :{pointsToTest}")
    #     if self.prodType == "Ka":
    #         pntFreq = 29000
    #     elif self.prodType == "Ku":
    #         pntFreq = 14000
    #     print(f"pntFreq: {pntFreq}")
    #     dynamic_antenna(rxtx=4, leftright=1, freq=pntFreq, verShift=0, horShift=0)
    #     self.my_eng.get_to_home()
    #     self.my_eng.change_engine_type()
    #     self.my_eng.get_to_home()
    #     self.my_eng.engineType = "azimuth"  # x Axis
    #
    #     # reference
    #     resultZero = self.get_sa_result()
    #     self.ws4.append(["resultZero", 0, 0, 0, 0, float(resultZero[1])])
    #     # db
    #     self.eirp_dict_dynamic_shift["result_zero"] = [0, 0, 0, 0, float(resultZero[1])]
    #     print(f"resultZero: {resultZero}")
    #     # pdb.set_trace()
    #     for pnt in pointsToTest:
    #         print(f"pnt[0]: {pnt[0]}")
    #         print(f"pnt[1]: {pnt[1]}")
    #         dynamic_antenna(rxtx=4, leftright=1, freq=pntFreq, verShift=pnt[0], horShift=-1 * pnt[1])
    #         self.angle_y = pnt[1]
    #         time.sleep(0.5)
    #         self.ws4.append(["", "x_engine", "y_engine", "vertical_shift", "horizontal_shift"])
    #         self.ws4.append(["", pnt[0], pnt[1], pnt[0], -1 * pnt[1]])
    #
    #         # db
    #         self.eirp_dict_dynamic_shift["shift_params"] = [pnt[0], pnt[1], pnt[0], -1 * pnt[1]]
    #
    #         # ----------------------------------------------------------------------------------
    #         # ---------------------------------- EIRP TEST -------------------------------------
    #         # ----------------------------------------------------------------------------------
    #         self.eirp_tx(f"angle [{pnt[0]} , {pnt[1]}]", pnt)
    #         # ----------------------------------------------------------------------------------
    #         # ----------------------------------------------------------------------------------
    #
    #         time.sleep(0.5)
    #     self.my_eng.get_to_home()
    #
    #     self.freq_s = freqList
    #     self.mybb60csa.ref_lvl(0)
    #     # dynamic_antenna()
    #     # send engine home:
    #     # self.my_eng.get_to_home()
    #     self.my_eng.change_engine_type()
    #     self.my_eng.get_to_home()

    def set_bb_config(self):
        if self.vershift == self.bb_device_zero_config['vershift']:
            self.center = self.bb_device_zero_config['center']
            self.span = self.bb_device_zero_config['span']
            self.ref_level = self.bb_device_zero_config['ref_level']
            self.rbw = self.bb_device_zero_config['rbw']
            self.vbw = self.bb_device_zero_config['vbw']
            self.sweep_time = self.bb_device_zero_config['sweep_time']
        elif self.vershift == self.bb_device_minus_ten_config['vershift']:
            self.center = self.bb_device_minus_ten_config['center']
            self.span = self.bb_device_minus_ten_config['span']
            self.ref_level = self.bb_device_minus_ten_config['ref_level']
            self.rbw = self.bb_device_minus_ten_config['rbw']
            self.vbw = self.bb_device_minus_ten_config['vbw']
            self.sweep_time = self.bb_device_minus_ten_config['sweep_time']
        # pdb.set_trace()

    def eirp_tx(self, do_x, do_y):
        # pntAng = [0, 0] if pntAng is None else pntAng
        borst_x = borst_y = 0
        # if self.prodType == "Ka":
        #     if 29000 in self.freq_s:
        #         borst_freq = 29000
        #     else:
        #         borst_freq = self.freq_s[round(len(self.freq_s) / 2)]
        # elif self.prodType == "Ku":
        #     if 14000 in self.freq_s:
        #         borst_freq = 14000
        #     else:
        #         borst_freq = self.freq_s[round(len(self.freq_s) / 2)]

        # print(f"pntAng1 {pntAng}")
        # print(f"borst_freq: {borst_freq}")
        # print(f"borst_x: {borst_x}")
        # print(f"borst_y: {borst_y}")
        # open_Tx_pic()

        pwrList = []
        pwrList.clear()
        xyAxis = range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])

        # TPC at saturation:
        print("TPC at saturation...")
        im.logger.log(logging.INFO, "TPC at saturation...")
        # self.tpc_num = 0
        self.rcvD.set_TPC(self.tpc_num)
        # self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
        # self.all_strck.modemConfigMsg_v2["symRate"] = 22
        # self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
        # self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
        # self.rcvD.config_modem_tx()
        # self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
        # self.all_strck.modemConfigMsg_v2["symRate"] = 22
        # self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
        # self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
        # self.rcvD.config_modem_rx()
        self.my_eng.get_to_home()
        self.my_eng.change_engine_type()
        self.my_eng.get_to_home()
        self.my_eng.engineType = "azimuth"  # x Axis

        # self.mybb60csa.rbw(10 * 1e6)
        # self.mybb60csa.vbw(10 * 1e6)
        # self.mybb60csa.span(50.0 * 1e6)
        # self.mybb60csa.ref_lvl(-10.0)

        # db
        # if pltType == "main":
        #     self.eirp_tx_dict_main = {
        #         "_id": self.id_general,
        #         "location": get_tester_db_name(),
        #         "SN": get_serial_number(),
        #         "date": datetime.now(),
        #         "test_id": self.id_general,
        #         "versift_tested": "0",
        #         "freq": 1,
        #         "x": [],
        #         "y": [],
        #         "pout": [],
        #         "boresight_x_y": [],
        #         "band-width": [],
        #         "main_to_left_lobe": [],
        #         "main_to_right_lobe": []
        #     }
        # else:
        #     im.logger.log(logging.INFO, "This is dynamic pointing test.")

        print("entering the freq loop...")
        im.logger.log(logging.INFO, "entering the freq loop...")
        # every freq - configure frequency
        # self.bb60c.open_device()
        for freq_i in self.freq_s:
            self.all_strck.Lmx2592FreqMsg["val"] = freq_i
            self.rcvD.send_lmx2592()
            # self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
            # time.sleep(1)
            # self.mybb60csa.freq(3000 * 1e6)

            # Read from sa
            print("config tester card ...")
            im.logger.log(logging.INFO, "config tester card ...")
            # tester card
            # pdb.set_trace()
            self.mytestercard.recover_connection()
            self.mytestercard.turn_on_amp_to_sa()

<<<<<<< Updated upstream
            self.mytestercard.config_ku_downconverter(rfFreq=freq_i * 1e6, ifFreq=3000 * 1e6)
            self.rcvD.change_tx_state(2)
            self.rcvD.check_tx_state()
            # time.sleep(5)
=======
            if self.prodType == "Ka":
                self.mytestercard.config_ka_downconverter(rfFreq=freq_i * 1e6, ifFreq=3000 * 1e6 + (
                            self.parameters["downconverter_config"]["symbol_rate"] *
                            self.parameters["downconverter_config"]["spread_factor"] *
                            self.parameters["downconverter_config"]["constant"] * 1000))
                self.rcvD.signal_select('00508026c2061d')
            elif self.prodType == "Ku":
                self.mytestercard.config_ku_downconverter(rfFreq=freq_i * 1e6, ifFreq=3000 * 1e6 + (
                            self.parameters["downconverter_config"]["symbol_rate"] *
                            self.parameters["downconverter_config"]["spread_factor"] *
                            self.parameters["downconverter_config"]["constant"] * 1000))
                if self.antena_type == 'dynamic':
                    self.rcvD.signal_select()
                elif self.antena_type == 'static':
                    self.rcvD.signal_select('00508026c2061d')

            print("TPC at saturation...")
            get_file_debugger().debug(f"TPC at saturation...")
            self.my_eng.engineType = "azimuth"
            self.my_eng.rotate_absolute(str(0))
            # self.my_eng.get_to_home()
            self.my_eng.change_engine_type()
            # self.my_eng.get_to_home()
            self.my_eng.rotate_absolute(str(0))
            self.my_eng.engineType = "azimuth"  # x Axis




>>>>>>> Stashed changes
            # pdb.set_trace()
            pwrList.clear()
            # self.ws4.append(["X", "Y", "uut Freq(GHz)", "freq sa", "Pout", "TPC-value"])
            # db
            # if pltType == "main":
            #     self.eirp_tx_dict_main["freq"] = freq_i
            # else:
            #     self.eirp_dict_dynamic_shift["freq"] = freq_i
            self.eirp_dict_dynamic_shift["freq"] = freq_i

            # every angle - save to excel
            print("entering the angle loop...")
            im.logger.log(logging.INFO, "entering the angle loop...")
            self.my_eng.check_communication()
            # configuring y axis

            # self.my_eng.change_engine_type()
            # self.my_eng.rotate_absolute(str(self.angle_y))
            # self.my_eng.change_engine_type()
            # change unit angle between -30 to +30:
            self.count += 1
            # old_ref_level = ref_lvl = -30.0
            # this for loop is for the x axis
            # self.bb60c.open_device()
            # self.bb60c.device_configure(3.0 * 1e9, 100.0 * 1e6, ref_lvl, 3 * 1e6, 3 * 1e6)
            # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
            # self.bb60c.close_device()
            print(f'self.center:{self.center}')
            print(f'self.span:{self.span}')
            print(f'self.rbw:{self.rbw}')
            print(f'self.vbw:{self.vbw}')
            # result = self.bb60c.peak_search()
            # pdb.set_trace()
            self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
            if do_x == 'x':
                if do_y == '':
                    print(f'get_working_point()[1]:{get_working_point()[1]}')
                    self.my_eng.change_engine_type()
                    self.my_eng.rotate_absolute(str(get_working_point()[1]))
                    self.my_eng.change_engine_type()
                else:
                    self.my_eng.change_engine_type()
                    self.my_eng.rotate_absolute(str(self.angle_y)) #self.angle_y=0
                    self.my_eng.change_engine_type()
                for ang in xyAxis:
                    # time.sleep(3)
                    print(f"changing angle...{ang}")
                    im.logger.log(logging.INFO, f"changing angle...{ang}")

                    self.my_eng.rotate_absolute(str(ang))

                    print("Read from sa...")
                    im.logger.log(logging.INFO, "Read from sa...")

                    # if old_ref_level != ref_lvl:
                    #     self.bb60c.device_configure(3.0 * 1e9, 100.0 * 1e6, -30.0, 3 * 1e6, 3 * 1e6)
                    # self.bb60c.open_device()
                    # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                    # time.sleep(0.1)
                    # self.bb60c.device_initialize()
                    # time.sleep(0.1)
                    # pdb.set_trace()
                    self.rcvD.change_tx_state(2)
                    self.rcvD.check_tx_state()
                    result = self.bb60c.peak_search()
                    print(f'eirp_result:{result}')
                    print(f'eirp_result[1]:{result[1]}')

                    while abs(result[1] - result[3]) > 0.5:
                        # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                        #                             self.sweep_time)
                        # time.sleep(0.1)
                        # self.bb60c.device_initialize()
                        # time.sleep(0.1)
                        self.rcvD.change_tx_state(2)
                        self.rcvD.check_tx_state()
                        result = self.bb60c.peak_search()
                    print(f'eirp_result2:{result}')
                    print(f'eirp_result[1]2:{result[1]}')

                    # pdb.set_trace()
                    # while result[1] < -45:
                    #     result = self.bb60c.peak_search()
                    #     print(f'sa_res max:{result[1]}')
                    self.bb60c.plot(f'freq_i is {str(freq_i)},ref_lvl is {str(self.ref_level)},vershift is {str(self.vershift)} and ang is {str(ang)}')
                    # self.bb60c.abort()
                    # self.bb60c.close_device()
                    # pdb.set_trace()
                    # result = self.get_sa_result()
                    # while result[1] == 0:
                        # result = self.get_sa_result()
                        # self.bb60c.open_device()
                        # self.bb60c.device_configure(3.0 * 1e9, 100.0 * 1e6, -30.0, 3 * 1e6, 3 * 1e6)
                        # time.sleep(0.1)
                        # self.bb60c.device_initialize()
                        # time.sleep(0.1)
                        # result = self.bb60c.peak_search()
                        # print(f'eirp result:{result}')
                        # self.bb60c.plot(f'freq_i is {freq_i},ref_lvl is {ref_lvl},vershift is {self.vershift} and ang is {ang}')

                        # self.bb60c.close_device()
                        # time.sleep(0.1)
                    # self.mybb60csa.ref_lvl(result[1] + 18)
                    # ref_lvl = result[1] + 18
                    # old_ref_level = ref_lvl
                    # pdb.set_trace()
                    # if abs(abs(result[1]) - abs(result[2])) < 10:
                    #     ref_lvl = ref_lvl - abs(10 - abs(abs(result[1]) - abs(result[2]))) - 10
                    # pdb.set_trace()
                    pwrList.append(result[1])
                    # self.angle_x_arr = []
                    self.angle_x_arr.append(result[1])

                    # self.ws4.append(
                    #     [int(ang), int(self.angle_y), float(freq_i * 1e6), float(result[0]),
                    #      float(result[1]), float(self.tpc_num)])
                    print(f"result1: {result}")

                    # db
                    # if pltType == "main":
                    #     self.eirp_tx_dict_main["x"].append(int(ang))
                    #     self.eirp_tx_dict_main["y"].append(int(self.angle_y))
                    #     self.eirp_tx_dict_main["pout"].append(int(float(result[1])))
                    # else:  # dynamic pointing test
                    #     self.eirp_dict_dynamic_shift["x"].append(int(ang))
                    #     self.eirp_dict_dynamic_shift["y"].append(int(self.angle_y))
                    #     self.eirp_dict_dynamic_shift["pout"].append(int(float(result[1])))

                    self.eirp_dict_dynamic_shift["x"].append(int(ang))
                    self.eirp_dict_dynamic_shift["y"].append(int(self.angle_y))
                    self.eirp_dict_dynamic_shift["pout"].append(int(result[1]))

            # self.mybb60csa.ref_lvl(0)
            # self.bb60c.close_device()
            logging.debug(f"this is pwrList xAxis for freq {freq_i}MHz: {pwrList}")
            print(f"xyAxis: {xyAxis}")
            print(f"pwrList: {pwrList}")
            # find the angle where maximum power value, xyAxis and pwrList are the same size
            borst_x = xyAxis[pwrList.index(max(pwrList))]
            self.pw_x = pwrList.index(max(pwrList))
            print(f"borst_x: {borst_x}")
            print(f"size: xyAxis {len(xyAxis)} and pwrList {len(pwrList)}")
            im.logger.log(logging.DEBUG, f"size: xyAxis {len(xyAxis)} and pwrList {len(pwrList)}")
            # pdb.set_trace()

            self.pltC.refreshPlot()
            self.pltC.plotChart(xyAxis, pwrList)
            # pdb.set_trace()
            im.logger.log(logging.INFO, f"saving plot: Eirp_Tx_Xaxis_freq_{freq_i}MHz")
            self.pltC.saveTheChart(f"Eirp_Tx_Xaxis_freq_{freq_i}MHz")
            self.pltC.refreshPlot()

            # print(f"{type(borst_freq)}")
            print(f"{type(freq_i)}")
            print(f"{type(self.isEirp)}")
            # if freq_i == borst_freq and self.isEirp:
            #     self.parameters["cells"][3]["general_results"]["boresight_tx"]["x_azimuth"] = str(borst_x)

            pwrList.clear()
            self.my_eng.get_to_home()
            self.my_eng.rotate_absolute(str(borst_x))
            self.my_eng.change_engine_type()
            self.angle_x = 0
            self.angle_x = borst_x

<<<<<<< Updated upstream
            # only for V2 units, that are too big, make the yAxis from 0.
            if self.hw_version == "V2":
                xyAxis = range(self.ang_range_y[0], self.ang_range_y[1], self.ang_range_y[2])

            # self.bb60c.open_device()
            # this for loop is for the y axis
            # old_ref_level = ref_lvl = 0
            # self.bb60c.device_configure(3 * 1e9, 20 * 1e6, ref_lvl, 1 * 1e6, 1 * 1e6)
            # pdb.set_trace()
            self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
            if do_y == 'y':
                for ang in xyAxis:
                    time.sleep(3)
                    print(f"changing angle...{ang}")
                    im.logger.log(logging.INFO, f"changing angle...{ang}")

                    self.my_eng.rotate_absolute(str(ang))

                    print("Read from sa...")
                    im.logger.log(logging.INFO, "Read from sa...")

                    # result = self.get_sa_result()
                    # self.bb60c.open_device()
                    # if old_ref_level != ref_lvl:
                    #     self.bb60c.device_configure(3 * 1e9, 20 * 1e6, ref_lvl, 1 * 1e6, 1 * 1e6)
                    # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                    # time.sleep(0.1)
                    # self.bb60c.device_initialize()
                    # time.sleep(0.1)
                    self.rcvD.change_tx_state(2)
                    self.rcvD.check_tx_state()
                    result = self.bb60c.peak_search()
                    print(f'eirp result:{result}')

                    while abs(result[1] - result[3]) > 0.5:
                        # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                        #                             self.sweep_time)
                        # time.sleep(0.1)
                        # self.bb60c.device_initialize()
                        # time.sleep(0.1)
                        self.rcvD.change_tx_state(2)
                        self.rcvD.check_tx_state()
=======
            self.rcvD.set_TPC(20)
            self.rcvD.change_tx_state(2)
            counter = 0
            counter_bool = True
            while (self.rcvD.check_tx_state() or not (sum_ch_i(self.tpc_val))[0]) and counter_bool:
                self.rcvD.set_TPC(20)
                self.rcvD.change_tx_state(2)
                time.sleep(3)
                self.rcvD.set_TPC(self.tpc_val)
                counter = counter + 1
                if counter == 10:
                    counter_bool = False
                    self.tx_check_arr.append('tx_is_off')
            self.rcvD.set_TPC(self.tpc_val)

            if len(self.tx_check_arr) == 0:
                pwrList.clear()
                self.eirp_dict_dynamic_shift["freq"] = freq_i

                print("entering the angle loop...")
                get_file_debugger().debug(f"entering the angle loop...")
                # self.my_eng.check_communication()

                # configuring y axis
                self.count += 1
                print(f'self.center:{self.center}')
                get_file_debugger().debug(f"self.center:{self.center}")
                print(f'self.span:{self.span}')
                get_file_debugger().debug(f"self.span:{self.span}")
                print(f'self.rbw:{self.rbw}')
                get_file_debugger().debug(f"self.rbw:{self.rbw}")
                print(f'self.vbw:{self.vbw}')
                get_file_debugger().debug(f"self.vbw:{self.vbw}")

                self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                if do_x == 'x':
                    im.logger.log(logging.INFO, f"testing in x axes for vershift: {self.vershift}")
                    get_file_debugger().debug(f"testing in x axes for vershift: {self.vershift}")
                    if do_y == '':
                        print(f'get_working_point()[1]:{get_working_point()[1]}')
                        get_file_debugger().debug(f"get_working_point()[1]:{get_working_point()[1]}")
                        self.my_eng.change_engine_type()
                        self.my_eng.rotate_absolute(str(get_working_point()[1]))
                        self.my_eng.change_engine_type()
                    else:
                        self.my_eng.change_engine_type()
                        self.my_eng.rotate_absolute(str(self.angle_y))
                        self.my_eng.change_engine_type()
                    for ang in xyAxis:
                        print(f"changing angle...{ang}")
                        get_file_debugger().debug(f"changing angle...{ang}")
                        im.logger.log(logging.INFO, f"changing angle...{ang}")
                        self.my_eng.rotate_absolute(str(ang))
                        print("Read from sa...")
                        get_file_debugger().debug(f"Read from sa...")
>>>>>>> Stashed changes
                        result = self.bb60c.peak_search()
                    print(f'eirp_result2:{result}')
                    print(f'eirp_result[1]2:{result[1]}')

                    # while result[1] < -40:
                    #     result = self.bb60c.peak_search()
                    #     print(f'sa_res max:{result[1]}')
                    self.bb60c.plot(f'freq_i is {freq_i},ref_lvl is {self.ref_level},vershift is {self.vershift} and ang is {ang}')
                    # self.bb60c.close_device()

                    # while result[1] == 0:
                    #     # result = self.get_sa_result()
                    #     # self.bb60c.open_device()
                    #     self.bb60c.device_configure(3.0 * 1e9, 20 * 1e6, ref_lvl, 1 * 1e6, 1 * 1e6)
                    #     time.sleep(0.1)
                    #     # self.bb60c.device_initialize()
                    #     # time.sleep(0.1)
                    #     result = self.bb60c.peak_search()
                    #     print(f'eirp result:{result}')
                    #     self.bb60c.plot(f'freq_i is {freq_i},ref_lvl is {ref_lvl},vershift is {self.vershift} and ang is {ang}')
                    #     # self.bb60c.close_device()
                    #     time.sleep(0.1)
                    # self.mybb60csa.ref_lvl(result[1] + 18)
                    # ref_lvl = result[1] + 18
                    # old_ref_level = ref_lvl
                    # if abs(abs(result[1]) - abs(result[2])) < 10:
                    #     ref_lvl = ref_lvl - abs(10 - abs(abs(result[1]) - abs(result[2]))) - 10
                    # if freq_i == borst_freq:
                    #     if result[1] > borst_y:
                    #         borst_y = result[1]
                    pwrList.append(result[1])
                    # self.angle_y_arr = []
                    self.angle_y_arr.append(result[1])
                    print(f"result3: {result}")
                # self.ws4.append(
                #     [int(self.angle_x), int(ang), float(freq_i * 1e6), float(result[0]),
                #      float(result[1]), float(self.tpc_num)])
            # self.bb60c.close_device()
                # db
                # if pltType == "main":
                #     self.eirp_tx_dict_main["x"].append(int(self.angle_x))
                #     self.eirp_tx_dict_main["y"].append(int(ang))
                #     self.eirp_tx_dict_main["pout"].append(int(float(result[1])))
                #
                # else:  # pointing dynamic
                #     self.eirp_dict_dynamic_shift["x"].append(int(self.angle_x))
                #     self.eirp_dict_dynamic_shift["y"].append(int(ang))
                #     self.eirp_dict_dynamic_shift["pout"].append(int(float(result[1])))
                # self.eirp_dict_dynamic_shift["x"].append(int(self.angle_x))
                # self.eirp_dict_dynamic_shift["y"].append(int(ang))
                # self.eirp_dict_dynamic_shift["pout"].append(int(float(result[1])))

            # self.mybb60csa.ref_lvl(0)
            # self.bb60c.close_device()
                logging.debug(f"this is pwrList xAxis for freq {freq_i}MHz: {borst_y}")
                # pwrList[0] = pwrList[1]-1
                borst_y = xyAxis[pwrList.index(max(pwrList))]
                print(f"xyAxis: {xyAxis}")
                print(f"pwrList: {pwrList}")
                print(f"borst_y: {borst_y}")
                print(f"size: xyAxis {len(xyAxis)} and pwrList {len(pwrList)}")
                im.logger.log(logging.DEBUG, f"size: xyAxis {len(xyAxis)} and pwrList {len(pwrList)}")
                self.pw_y = pwrList.index(max(pwrList))

                self.pltC.refreshPlot()
                self.pltC.plotChart(xyAxis, pwrList)
                # pdb.set_trace()
                im.logger.log(logging.INFO, f"saving plot: Eirp_Tx_Yaxis_freq_{freq_i}MHz")
                self.pltC.saveTheChart(f"Eirp_Tx_Yaxis_freq_{freq_i}MHz")
                self.pltC.refreshPlot()

<<<<<<< Updated upstream
            # only for V2 units, that are too big, make the xyAxis from 0. than return to ang_range.
            # if self.hw_version == "V2":
            #     xyAxis = range(self.ang_range_y[0], self.ang_range_y[1], self.ang_range_y[2])

            # if freq_i == borst_freq and self.isEirp:
            #     self.parameters["cells"][3]["general_results"]["boresight_tx"]["y_elevation"] = str(borst_y)

            self.my_eng.get_to_home()
            self.my_eng.change_engine_type()
            self.angle_y = borst_y
            # self.pw_y = pwrList.index(max(pwrList))
            # pdb.set_trace()

            # dynamic_antenna()
            # if borst_x > pntAng[0] + 5 or borst_x < pntAng[0] - 5:
            #     self.status.append(f"borst_x {borst_x} is out of range when pointing is {pntAng}.")
            # if borst_y > pntAng[1] + 5 or borst_y < pntAng[1] - 5:
            #     self.status.append(f"borst_y {borst_y} is out of range when pointing is {pntAng}.")

            if self.got_first_working_point:
                self.save_working_point(self.angle_x, self.angle_y)

            # self.ws4.append(["freq", self.freq_s[0], "bor_x", borst_x, "bor_y", borst_y])

            # db
            # if pltType == "main":
            #     self.eirp_tx_dict_main["boresight_x_y"] = [borst_x, borst_y]
            # im.logger.log(logging.INFO, "saving to DB...")
            # col_name = self.collection_names[28]
            # mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            # mycol.insert_one(self.eirp_tx_dict_main)
            # else:  # dynamin pointing
            #     self.eirp_dict_dynamic_shift["boresight_x_y"] = [borst_x, borst_y]
            # im.logger.log(logging.INFO, "saving to DB...")
            # col_name = self.collection_names[29]
            # mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            # mycol.insert_one(self.eirp_dict_dynamic_shift.copy())
            self.eirp_dict_dynamic_shift["boresight_x_y"] = [borst_x, borst_y]
            if do_y == '':
                self.eirp_dict_dynamic_shift["boresight_x_y"] = [borst_x,get_working_point()[1]]
        # pdb.set_trace()
        # self.bb60c.close_device()
        # pdb.set_trace()
=======
                print(f"{type(freq_i)}")
                get_file_debugger().debug(f"{type(freq_i)}")
                print(f"{type(self.isEirp)}")
                get_file_debugger().debug(f"{type(self.isEirp)}")

                pwrList.clear()
                # self.my_eng.get_to_home()
                self.my_eng.rotate_absolute(str(0))
                self.my_eng.rotate_absolute(str(borst_x))
                self.my_eng.change_engine_type()
                self.angle_x = 0
                self.angle_x = borst_x

                # only for V2 units, that are too big, make the yAxis from 0.
                if self.hw_version == "V2":
                    xyAxis = range(self.ang_range_y[0], self.ang_range_y[1], self.ang_range_y[2])

                self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                if do_y == 'y':
                    im.logger.log(logging.INFO, f"testing in y axes for vershift: {self.vershift}")
                    get_file_debugger().debug(f"testing in y axes for vershift: {self.vershift}")
                    for ang in xyAxis:
                        time.sleep(3)
                        print(f"changing angle...{ang}")
                        get_file_debugger().debug(f"changing angle...{ang}")
                        im.logger.log(logging.INFO, f"changing angle...{ang}")
                        get_file_debugger().debug(f"changing angle...{ang}")
                        self.my_eng.rotate_absolute(str(ang))
                        print("Read from sa...")
                        get_file_debugger().debug(f"Read from sa...")
                        result = self.bb60c.peak_search()
                        print(f'eirp result:{result}')
                        get_file_debugger().debug(f"eirp result:{result}")
                        while abs(result[1] - result[3]) > 2.5:
                            result = self.bb60c.peak_search()
                        print(f'eirp_result2:{result}')
                        get_file_debugger().debug(f"eirp_result2:{result}")
                        print(f'eirp_result[1]2:{result[1]}')
                        get_file_debugger().debug(f"eirp_result[1]2:{result[1]}")
                        self.bb60c.plot(
                            f'freq_i is {freq_i},ref_lvl is {self.ref_level},vershift is {self.vershift} and ang is {ang}')
                        pwrList.append(result[1])
                        self.angle_y_arr.append(result[1])
                        print(f"result3: {result}")
                        get_file_debugger().debug(f"result3: {result}")

                    borst_y = xyAxis[pwrList.index(max(pwrList))]
                    print(f"xyAxis: {xyAxis}")
                    get_file_debugger().debug(f"xyAxis: {xyAxis}")
                    print(f"pwrList: {pwrList}")
                    get_file_debugger().debug(f"pwrList: {pwrList}")
                    print(f"borst_y: {borst_y}")
                    get_file_debugger().debug(f"borst_y: {borst_y}")
                    print(f"size: xyAxis {len(xyAxis)} and pwrList {len(pwrList)}")
                    get_file_debugger().debug(f"size: xyAxis {len(xyAxis)} and pwrList {len(pwrList)}")
                    self.pw_y = pwrList.index(max(pwrList))
                    self.pltC.refreshPlot()
                    self.pltC.plotChart(xyAxis, pwrList)
                    self.pltC.saveTheChart(f"Eirp_Tx_Yaxis_freq_{freq_i}MHz")
                    self.pltC.refreshPlot()

                # self.my_eng.get_to_home()
                self.my_eng.rotate_absolute(str(0))
                self.my_eng.change_engine_type()
                self.angle_y = borst_y

                if self.got_first_working_point:
                    self.save_working_point(self.angle_x, self.angle_y)

                self.eirp_dict_dynamic_shift["boresight_x_y"] = [borst_x, borst_y]
                if do_y == '':
                    self.eirp_dict_dynamic_shift["boresight_x_y"] = [borst_x, get_working_point()[1]]
            else:
                self.status.append(f'tx check did not pass at test eirp, tx is off')
                get_file_debugger().debug(f"tx check did not pass at test eirp, tx is off")
>>>>>>> Stashed changes

    def save_working_point(self, working_angle_x, working_angle_y):
        working_point = [working_angle_x, working_angle_y]
        set_working_point(working_point)

    def closest(self, nearest, k):
        return nearest[min(range(len(nearest)), key=lambda i: abs(nearest[i] - k))]

    def lobe_width(self):
        peak = self.angle_x_arr[self.pw_x] - 3
        print(f"peak:{peak}")
        peak_index = self.pw_x
        print(f"peak_index:{peak_index}")
        xyAxis = [*range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])]
        print(f"lobe xyAxis: {xyAxis}")
        pwrList1 = self.angle_x_arr[:peak_index]
        print(f"pwrList1:{pwrList1}")
        pwrList2 = self.angle_x_arr[peak_index:]
        print(f"c:{pwrList2}")
        # pdb.set_trace()
        if len(pwrList1) != 0 and len(pwrList2) != 0:
            lobe_point1 = self.closest(pwrList1, peak)
            print(f"lobe_point1:{lobe_point1}")
            lobe_point2 = self.closest(pwrList2, peak)
            print(f"lobe_point2:{lobe_point2}")
            lobe_point1_index = self.angle_x_arr.index(lobe_point1)
            print(f"lobe_point1_index:{lobe_point1_index}")
            lobe_point2_index = self.angle_x_arr.index(lobe_point2)
            print(f"lobe_point2_index:{lobe_point2_index}")
            self.bw_angle = abs(xyAxis[lobe_point1_index] - xyAxis[lobe_point2_index])
            print(f"self.bw_angle:{self.bw_angle}")
            print(f"self.bw_angle_max: {self.bw_angle_max}")
            print(f"self.bw_angle_min: {self.bw_angle_min}")
            if not self.bw_angle_max >= self.bw_angle >= self.bw_angle_min:
                self.status.append(f'bw angle is {self.bw_angle} but DB range is {self.bw_angle_min}-{self.bw_angle_max}')
        else:
            print("can not find peaks of lobe width, please close gui and rerun tests")
            im.logger.log(logging.ERROR, "can not find peaks of lobe width, please close gui and rerun tests")
            # tkinter.messagebox.showerror(title="eirp test - lobe width peaks issue",
            #                              message="can not find peaks of lobe width, please close gui and rerun tests")
            pass

    def side_lobes(self):
        # peak_index = self.pw_x
        # print(f"peak_index:{peak_index}")
        # xyAxis = [*range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])]
        # print(f"lobe xyAxis: {xyAxis}")
        #
        # left_side = peak_index - 20
        # if peak_index - 20 < 0:
        #     left_side = 0
        # print(f"left_side: {left_side}")
        #
        # right_side = peak_index + 20
        # if peak_index + 20 > len(self.angle_x_arr):
        #     right_side = len(self.angle_x_arr)
        # print(f"right_side: {right_side}")
        #
        # pwrList1 = self.angle_x_arr[left_side:peak_index]
        # print(f"pwrList1:{pwrList1}")
        # pwrList2 = self.angle_x_arr[peak_index:right_side]
        # print(f"pwrList2:{pwrList2}")
        # if len(pwrList1) != 0 and len(pwrList2) != 0:
        #     left_side_min = min(pwrList1)
        #     print(f"left_side_min:{left_side_min}")
        #     right_side_min = min(pwrList2)
        #     print(f"right_side_min:{right_side_min}")
        #
        #     print(f"left_lobe_max: {float(max(self.angle_x_arr[0:self.angle_x_arr.index(left_side_min)]))}")
        #     print(f"right_lobe_max: {float(max(self.angle_x_arr[self.angle_x_arr.index(right_side_min):len(self.angle_x_arr)]))}")
        #     print(f"main_lobe_max: {self.angle_x_arr[self.pw_x]}")
        #
        #     left_lobe_max = float(max(self.angle_x_arr[0:self.angle_x_arr.index(left_side_min)]))
        #     right_lobe_max = float(max(self.angle_x_arr[self.angle_x_arr.index(right_side_min):len(self.angle_x_arr)]))
        #     main_lobe_max = self.angle_x_arr[self.pw_x]
        #
        #     print(f"left_lobe_max2: {left_lobe_max}")
        #     print(f"right_lobe_max2: {right_lobe_max}")
        #     print(f"main_lobe_max2: {main_lobe_max}")
        #
        #     self.main_to_left_lobe = float(main_lobe_max - left_lobe_max)
        #     self.main_to_right_lobe = float(main_lobe_max - right_lobe_max)
        #
        #     print(f"main_to_left_lobe: {self.main_to_left_lobe}")
        #     print(f"main_to_right_lobe: {self.main_to_right_lobe}")
        #
        #     print(f"self.side_lobes_delta: {self.side_lobes_delta}")
        #     if self.main_to_left_lobe < self.side_lobes_delta or self.main_to_right_lobe < self.side_lobes_delta:
        #         self.status.append(f'side lobes distance to main lobe should be less then {self.side_lobes_delta},'
        #                            f'main_to_right_lobe is:{self.main_to_right_lobe},main_to_left_lobe is:{self.main_to_left_lobe}')
        # else:
        #     print("can not find peaks of side lobs, please close gui and rerun tests")
        #     im.logger.log(logging.ERROR, "can not find peaks of side lobs, please close gui and rerun tests")
        #     # tkinter.messagebox.showerror(title="eirp test - side lobs peaks issue",
        #     #                              message="can not find peaks of side lobs, please close gui and rerun tests")
        #     pass
        import numpy as np
        import matplotlib.pyplot as plt
        pwrList = self.angle_x_arr
        a = np.diff(np.sign(np.diff(pwrList))).nonzero()[0] + 1 #min+max indexes
        b = (np.diff(np.sign(np.diff(pwrList))) > 0).nonzero()[0] + 1 #min indexes
        c = (np.diff(np.sign(np.diff(pwrList))) < 0).nonzero()[0] + 1 #max indexes
        print(f"a: {a}")
        print(f"b: {b}")
        print(f"c: {c}")
        print(f"pwrList: {pwrList}")
        pwrList_max = []
        for item in c:
            pwrList_max.append(pwrList[item])
        print(f"pwrList_max: {pwrList_max}")
        max_power_index = pwrList_max.index(max(pwrList_max))
        try:
            if max_power_index >= 1:
                print(f"pwrList_max[max_power_index-1]: {pwrList_max[max_power_index-1]}")
                print(f"pwrList_max[max_power_index]: {pwrList_max[max_power_index]}")
                print(f"pwrList_max[max_power_index+1]: {pwrList_max[max_power_index+1]}")

            # pdb.set_trace()
            # if len(c) == 3:
                left_lobe_max = pwrList_max[max_power_index-1]
                main_lobe_max = pwrList_max[max_power_index]
                right_lobe_max = pwrList_max[max_power_index+1]

                print(f"left_lobe_max2: {left_lobe_max}")
                print(f"right_lobe_max2: {right_lobe_max}")
                print(f"main_lobe_max2: {main_lobe_max}")
                # pdb.set_trace()
                self.main_to_left_lobe = float(main_lobe_max - left_lobe_max)
                self.main_to_right_lobe = float(main_lobe_max - right_lobe_max)
                # pdb.set_trace()

                print(f"self.side_lobes_delta: {self.side_lobes_delta}")
                if self.main_to_left_lobe < self.side_lobes_delta or self.main_to_right_lobe < self.side_lobes_delta:
                    self.status.append(f'side lobes distance to main lobe is less then {self.side_lobes_delta},'
                                       f'main_to_right_lobe is:{self.main_to_right_lobe},main_to_left_lobe is:{self.main_to_left_lobe}')
            else:
                print("can not find peaks of side lobs, please close gui and rerun tests")
                im.logger.log(logging.ERROR, "can not find peaks of side lobs, please close gui and rerun tests")
                # tkinter.messagebox.showerror(title="eirp test - side lobs peaks issue",
                #                              message="can not find peaks of side lobs, please close gui and rerun tests")
                self.status.append(f'found to many peaks values in pwrList len is {len(pwrList)} should be 3,pwrList values are {pwrList}')
        except ValueError:
            print(f"can not find peaks of side lobs, please close gui and rerun tests1, {ValueError}")

    def activate(self, stOrDy):
        im.logger.log(logging.INFO, f"Eirp TX Test Started at {datetime.now()}! ")

        print(f"self.stOrDy is {stOrDy}")
        self.eirptxStatus.set("Execution")
        self.eirptxLbl.config(bg="gold2")
        # self.bb60c.open_device()
        # pdb.set_trace()
        # self.bb60c.device_configure(3.0 * 1e9, 100.0 * 1e6, ref_lvl, 3 * 1e6, 3 * 1e6)
        # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
        # self.rcvD.closeSock()
        # pdb.set_trace()
        # turn_ps_on(0)
        # time.sleep(5)
        # turn_ps_on()
        # time.sleep(25)
        # self.rcvD.send_receive_order()
        # self.rcvD.poly_and_enable_status()
        # pdb.set_trace()
        # self.rcvD.turn_search_mode()
        # pdb.set_trace()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # self.rcvD.turn_search_mode()
        # pdb.set_trace()
        self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
        self.all_strck.modemConfigMsg_v2["symRate"] = 22
        self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
        self.rcvD.config_modem_tx()
        # self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
        # self.all_strck.modemConfigMsg_v2["symRate"] = 22
        # self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
        # self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
        # self.rcvD.config_modem_rx()
        # checkWifi()
        start_time = datetime.now()
        # self.ws4.append(["start at", start_time])
        self.bb60c.open_device()

        # if stOrDy != 1:
        self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.freq_s[0])
        # change_tx_state(2)
        self.rcvD.turn_tpc_calib(0)
        self.rcvD.turn_lo_calib(0)

        # reset_tester_card()
        # pdb.set_trace()
        # ----------------------------------------------------------------------------------
        # -----------------------------------EIRP TEST--------------------------------------
        # ----------------------------------------------------------------------------------
        self.eirp_tx('x','y')

        # dynamic_antenna(rxtx=4, leftright=1, freq=14000)
        # turn_tpc_calib(0)
        # turn_lo_calib(0)
        # self.eirp_tx()
        # if self.left_right_vershift_limit - abs(self.angle_x):

        if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic':
            # check the delta between the power i get in the working point (in this point its max power) less the max power i found before getting the working point
            self.got_first_working_point = False
            self.rcvD.dynamic_antenna(rxtx=4, leftright=1, freq=self.freq_s[0])
            self.my_eng.rotate_absolute(str(self.angle_x))
            self.my_eng.change_engine_type()
            self.my_eng.rotate_absolute(str(self.angle_y))
            # pdb.set_trace()
            # result = self.get_sa_result()
            # self.bb60c.open_device()

            self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
            time.sleep(0.1)
            # self.bb60c.device_initialize()
            # time.sleep(0.1)
            self.rcvD.change_tx_state(2)
            self.rcvD.check_tx_state()
            result = self.bb60c.peak_search()

            while abs(result[1] - result[3]) > 0.5:
                # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                #                             self.sweep_time)
                time.sleep(0.1)
                # self.bb60c.device_initialize()
                # time.sleep(0.1)
                self.rcvD.change_tx_state(2)
                self.rcvD.check_tx_state()
                result = self.bb60c.peak_search()
            print(f'eirp_result2:{result}')
            print(f'eirp_result[1]2:{result[1]}')

            self.bb60c.plot(f'res in working point')
            print(f'eirp result:{result}')
            # pdb.set_trace()
            # self.bb60c.close_device()
            print(f"this is the peak at x: {self.angle_x} ,y: {self.angle_y} ,result: {result}")
            print(f'self.angle_x_arr:{self.angle_x_arr}')
            print(f'len(self.angle_x_arr):{len(self.angle_x_arr)}')
            print(f'self.pw_x:{self.pw_x}')
            print(f'self.angle_x_arr[self.pw_x]:{self.angle_x_arr[self.pw_x]}')
            # pdb.set_trace()
            if abs(abs(result[1]) - abs(self.angle_x_arr[self.pw_x])) > self.peak_delta:
                self.status.append(f'the 1st sweep pout peak result is {result[1]} and the pout peak at working point is {self.angle_x_arr[self.pw_x]},the delta between them is bigger then {self.peak_delta}')
            print(f"self.angle_x_arr: {self.angle_x_arr}")

        # check that the working point azimute is correct and in limit
        if abs(self.angle_x) > self.vershift_limit_from_zero:
            self.status.append(f'for vershift = 0,engine azimute max power point is in {self.angle_x,self.angle_y}, but its bigger then {self.vershift_limit_from_zero} which means the engine ang x for max pout is too far and not centered with tester antena')
        # pdb.set_trace()
        # pdb.set_trace()
        self.lobe_width()
        self.side_lobes()

        # self.eirp_tx_dict_main["band-width"].append(self.bw_angle)
        self.eirp_dict_dynamic_shift["band-width"] = self.bw_angle

        # self.eirp_tx_dict_main["main_to_left_lobe"].append(self.main_to_left_lobe)
        self.eirp_dict_dynamic_shift["main_to_left_lobe"] = float(self.main_to_left_lobe)

        # self.eirp_tx_dict_main["main_to_right_lobe"].append(self.main_to_right_lobe)
        self.eirp_dict_dynamic_shift["main_to_right_lobe"] = float(self.main_to_right_lobe)
        # pdb.set_trace()

        # im.logger.log(logging.INFO, "saving to DB...")
        # col_name = self.collection_names[28]
        # mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
        # mycol.insert_one(self.eirp_tx_dict_main)
        # pdb.set_trace()
        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[29]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
        mycol.insert_one(self.eirp_dict_dynamic_shift.copy())
        self.eirp_dict_dynamic_without_shift = self.eirp_dict_dynamic_shift.copy()

        # pdb.set_trace()
        if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic':
            self.vershift = -10
            print('inside')
            # self.my_eng.get_to_home()
            self.my_eng.change_engine_type()
            # pdb.set_trace()
            # self.my_eng.get_to_home()
            self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.freq_s[0], verShift=self.vershift)
            # self.rcvD.turn_tpc_calib(0)
            # self.rcvD.turn_lo_calib(0)
            self.max_power_vershift0 = self.angle_x_arr[self.pw_x]
            self.angle_x_vershift0 = self.angle_x
            print(f'self.max_power_vershift0:{self.max_power_vershift0}')
            print(f'self.angle_x_vershift0:{self.angle_x_vershift0}')
            # self.angle_y_arr_vershift0 = self.angle_y_arr
            # self.angle_x_arr_vershift0 = self.angle_x_arr
            self.angle_y_arr = []
            self.angle_x_arr = []
            self.eirp_dict_dynamic_shift["x"] = []
            self.eirp_dict_dynamic_shift["y"] = []
            self.eirp_dict_dynamic_shift["pout"] = []

            self.set_bb_config()
            self.eirp_tx('x','')
            # self.eirp_tx_dict_main["versift_tested"] = "-10"
            self.eirp_dict_dynamic_shift["versift_tested"] = "-10"

            # self.lobe_width()
            # self.side_lobes()

            # self.eirp_tx_dict_main["band-width"].append(self.bw_angle)
            self.eirp_dict_dynamic_shift["band-width"] = 0

            # self.eirp_tx_dict_main["main_to_left_lobe"].append(self.main_to_left_lobe)
            self.eirp_dict_dynamic_shift["main_to_left_lobe"] = float(0)

            # self.eirp_tx_dict_main["main_to_right_lobe"].append(self.main_to_right_lobe)
            self.eirp_dict_dynamic_shift["main_to_right_lobe"] = float(0)

            self.eirp_dict_dynamic_shift["_id"] = float(self.id_general+0.1)
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[29]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            mycol.insert_one(self.eirp_dict_dynamic_shift.copy())
            # pdb.set_trace()

            if abs(-10 + self.angle_x_vershift0 - self.angle_x) <= self.vershift_limit_zero_to_minus_ten:
                self.status.append(f'for vershift = -10,engine azimute max power point is in {abs(-10 + self.angle_x_vershift0 - self.angle_x)}, but its bigger then {self.vershift_limit_zero_to_minus_ten} which means the engine ang x for max pout is too far and not centered with tester antena')

            # if abs(abs(self.angle_x_vershift0)-abs(self.angle_x)) > self.vershift_limit_zero_to_minus_ten:
            #     self.status.append(f'engine angle at vershift 0 is {self.angle_x_vershift0},engine angle at vershift -10 is {self.angle_x},their diff between them is {abs(abs(self.angle_x_vershift0)-abs(self.angle_x))} which is not in range {self.vershift_limit_zero_to_minus_ten}')

        # ----------------------------------------------------------------------------------
        # ----------------------------------------------------------------------------------

        # if stOrDy != 1:
        #     self.check_pointing()
        self.bb60c.close_device()
        # self.ws4.append(["", "The test result is:"])
        print(f"self.status:{self.status}")
        if len(self.status) > 0:
            self.eirptxStatus.set("Fail")
            self.eirptxLbl.config(bg="tomato")
            # self.ws4.append(["", "Fail"])
            # self.ws4.append(["", "The status is:"])
            # self.ws4.append(self.status)
            set_has_test_failed(True)
        else:
            self.eirptxStatus.set("Pass")
            self.eirptxLbl.config(bg="pale green")
            # self.ws4.append(["", "Pass"])
            # self.ws4.append(["", "The status is:"])
            # self.ws4.append(["", "Pass"])

        stop_time = datetime.now()
        # self.ws4.append(["stops at", stop_time])
        # self.ws4.append(["during", stop_time - start_time])

        # db
        eirp_tx_general_dict = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "date": datetime.now(),
            "start_time": start_time,
            "uut_freq_MHz": self.freq_s,
            "tpc_val": self.tpc_num,
            "end_time": stop_time,
            "status": self.eirptxStatus.get(),
            "details": self.status,
        }

        # if self.eirptxStatus.get() == 'Pass':
        #     eirp_tx_general_dict["details"] = 'Pass'
        # else:
        #     eirp_tx_general_dict["details"] = f'Fail, {self.status}'

        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[22]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
        mycol.insert_one(eirp_tx_general_dict)
        # pdb.set_trace()

        if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic':
            # add test results to general_tester_data
            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            newvalues = {"$set": {'eirp_tx_test_result': {'general': eirp_tx_general_dict,
                                                          'vershift0': self.eirp_dict_dynamic_without_shift,
                                                          'vershift-10': self.eirp_dict_dynamic_shift}}}
        else:
            # add test results to general_tester_data
            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {'eirp_tx_test_result': {'general': eirp_tx_general_dict,
                                                          'vershift0': self.eirp_dict_dynamic_without_shift}}}
        mycol.update_one(myquery, newvalues)

        im.logger.log(logging.INFO, "Done eirp tx test !")
        print('Done eirp tx test !')

        # change_tx_state(1)
        # self.mybb60csa.close_spike()
        # self.mybb60csa.close_device()
        print(f"this is the working point: {get_working_point()}")
<<<<<<< Updated upstream
=======
        get_file_debugger().debug(f"e i r p  ended at {self.end_time}")
        print(f"e i r p  test duration: {self.test_duration}")
        get_file_debugger().debug(f"eirp test duration: {self.test_duration}")
        # play_text('e i r p Test finised')
        print(f"e i r p  test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"e i r p  test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"e i r p  test duration: {self.test_duration}")
        get_file_debugger().debug(f"e i r p  test finished at {datetime.now()} !")
>>>>>>> Stashed changes
        self.my_eng.close_engine()
        im.logger.log(logging.INFO, "saving excel and params json.")
        self.me.set_product_type(self.prodType)
        # pdb.set_trace()
        # self.me.saveTheWorkBookWithtimestamp()
        # from Tests.commFunctions import get_serial_number
        # sn = get_serial_number()
        # with open(f'{get_unit_path(sn).as_posix()}', 'w') as json_file:
        #     json.dump(self.parameters, json_file, indent=4)
        print(f'Done Eirp TX Test At {datetime.now()}!')
        im.logger.log(logging.INFO, f'Done Eirp TX Test At {datetime.now()}!')
        # pdb.set_trace()
