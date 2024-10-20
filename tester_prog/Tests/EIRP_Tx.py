from Tests.commFunctions import *
from Tests.all_init import *
import TesterGUI.init_gui as im
import pdb
from datetime import datetime
from bb_series.examples.python.bb60c import bb60c_scpi2
import numpy as np
from scipy.signal import find_peaks


class eirp_tx(allInitDefinitions):
    def __init__(self, eirpTxStatus, idGeneral, eirpTxLbl, product_type, hwVer, all_strck, rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.prodType = product_type
        self.parameters = get_params_file()
        self.antena_type = get_static_or_dynamic()
        self.freq_s = self.parameters["tests"][3]["eirp_tx"]["freq_tested"]
        self.ang_range_x = self.parameters["tests"][3]["eirp_tx"]["ang_range_x"]
        self.ang_range_y = self.parameters["tests"][3]["eirp_tx"]["ang_range_y"]
        self.peak_delta = self.parameters["tests"][3]["eirp_tx"]["peak_delta"]
        self.bw_angle_max = self.parameters["tests"][3]["eirp_tx"]["bw_angle_max"]
        self.bw_angle_min = self.parameters["tests"][3]["eirp_tx"]["bw_angle_min"]
        self.side_lobes_delta = self.parameters["tests"][3]["eirp_tx"]["side_lobes_delta"]
        self.vershift_limit_from_zero = self.parameters["tests"][3]["eirp_tx"]["vershift_limit_from_zero"]
        self.vershift_limit_zero_to_minus_ten = self.parameters["tests"][3]["eirp_tx"][
            "vershift_limit_zero_to_minus_ten"]
        self.bb_device_configs = self.parameters["tests"][3]["eirp_tx"]["bb_device_configs"]
        self.vershift = 0
        for bb_config in self.bb_device_configs:
            if bb_config['vershift'] == 0:
                self.bb_device_zero_config = bb_config
            elif bb_config['vershift'] == -10:
                self.bb_device_minus_ten_config = bb_config
        print(f"self.ang_range_x:{self.ang_range_x}")
        get_file_debugger().debug(f"self.ang_range_x:{self.ang_range_x}")
        print(f"self.ang_range_y:{self.ang_range_y}")
        get_file_debugger().debug(f"self.ang_range_y:{self.ang_range_y}")
        self.x_ang_with_max_pout = 0
        self.bw_angle = 0
        self.angle_x_arr = []
        self.angle_y_arr = []
        self.angle_x = 0
        self.angle_y = 0
        self.pw_y = ''
        self.my_eng = MyStepEngine("azimuth")
        self.set_bb_config()
        self.got_first_working_point = True
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.count = 0
        self.tx_check_arr = []
        self.tpc_val = self.parameters["tests"][3]["eirp_tx"]["tpc_for_eirp"]
        print(f'self.tpc_val:{self.tpc_val}')
        get_file_debugger().debug(f"self.tpc_val:{self.tpc_val}")
        self.isEirp = True
        self.eirptxStatus = eirpTxStatus
        self.eirptxLbl = eirpTxLbl
        self.id_general = idGeneral
        self.status = []
        self.eirp_dict_dynamic_without_shift = {}
        self.hw_version = hwVer
        self.rcvD.turn_search_mode()
        self.mytestercard = get_testercard()
        self.bb60c = bb60c_scpi2()
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"eirp Test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0

        self.eirp_dict_dynamic_shift = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "versift_tested": "0",
            "freq": 1,
            "x": [],
            "y": [],
            "pout_x": [],
            "pout_y": [],
            "boresight_x_y": [],
            "band-width": [],
            "main_to_left_lobe_pout": [],
            "main_to_right_lobe_pout": [],
            "delta_between_boresight_vershift_0": '',
            "delta_between_boresight_vershift_-10": '',
        }

        self.eirp_tx_general_dict = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "uut_freq_MHz": self.freq_s,
            "tpc_val": self.tpc_val,
            "status": self.eirptxStatus.get(),
            "details": self.status,
        }

        super().__init__()

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def set_bb_config(self):
        if self.vershift == self.bb_device_zero_config['vershift']:
            self.center = self.bb_device_zero_config['center']
            self.span = self.bb_device_zero_config['span']
            self.ref_level = self.bb_device_zero_config['ref_level']
            self.ref_level_delta = self.bb_device_zero_config['ref_level_delta']
            self.rbw = self.bb_device_zero_config['rbw']
            self.vbw = self.bb_device_zero_config['vbw']
            self.sweep_time = self.bb_device_zero_config['sweep_time']
        elif self.vershift == self.bb_device_minus_ten_config['vershift']:
            self.center = self.bb_device_minus_ten_config['center']
            self.span = self.bb_device_minus_ten_config['span']
            self.ref_level = self.bb_device_minus_ten_config['ref_level']
            self.ref_level_delta = self.bb_device_minus_ten_config['ref_level_delta']
            self.rbw = self.bb_device_minus_ten_config['rbw']
            self.vbw = self.bb_device_minus_ten_config['vbw']
            self.sweep_time = self.bb_device_minus_ten_config['sweep_time']

    def eirp_tx(self, do_x, do_y):
        borst_x = borst_y = 0
        pwrList = []
        xyAxis = range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])

        print("entering the freq loop...")
        get_file_debugger().debug(f"entering the freq loop...")
        for freq_i in self.freq_s:
            self.all_strck.Lmx2592FreqMsg["val"] = freq_i
            print(f'self.all_strck.Lmx2592FreqMsg["val"]:{self.all_strck.Lmx2592FreqMsg["val"]}')
            get_file_debugger().debug(f"self.all_strck.Lmx2592FreqMsg['val']:{self.all_strck.Lmx2592FreqMsg['val']}")
            self.rcvD.send_lmx2592()

            # Read from sa
            print("config tester card ...")
            get_file_debugger().debug(f"config tester card ...")
            im.logger.log(logging.INFO, f"freq tested is: {freq_i}")
            get_file_debugger().debug(f"freq tested is: {freq_i}")
            self.mytestercard.recover_connection()
            self.mytestercard.turn_on_amp_to_sa()
            if self.prodType == "Ka":
                if get_is_sau():
                    self.mytestercard.config_ka_downconverter(rfFreq=freq_i * 1e6,
                                                              ifFreq=3000 * 1e6)
                else:
                    self.mytestercard.config_ka_downconverter(rfFreq=freq_i * 1e6 - 6 * 1e6,
                                                              ifFreq=3000 * 1e6
                                                              # + (
                                                              # self.parameters["downconverter_config"]["symbol_rate"] *
                                                              # self.parameters["downconverter_config"]["spread_factor"] *
                                                              # self.parameters["downconverter_config"]["constant"] * 1000)
                                                              )
                self.rcvD.signal_select('00506666662607')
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
            self.my_eng.get_to_home()
            self.my_eng.change_engine_type()
            self.my_eng.get_to_home()
            self.my_eng.engineType = "azimuth"  # x Axis




            # pdb.set_trace()
            # from Tests.commFunctions import get_product_type, get_static_or_dynamic
            # self.rcvD.set_TPC(20)
            # self.rcvD.change_tx_state(2)
            # time.sleep(3)
            # a = []
            # r = 0
            # if get_product_type() == 'Ku' and get_static_or_dynamic() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
            #     r = len(self.iCD.TPC_VEC_KU_DYNAMIC)
            # elif get_product_type() == 'Ku' and get_static_or_dynamic() == 'static' and get_is_sau() == False and get_is_16x16() == False:
            #     r = len(self.iCD.TPC_VEC_KU_STATIC)
            # elif get_product_type() == 'Ka' and get_static_or_dynamic() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
            #     r = len(self.iCD.TPC_VEC_KA_DYNAMIC)
            # elif get_product_type() == 'Ka' and get_static_or_dynamic() == 'static' and get_is_sau() == False and get_is_16x16() == False:
            #     r = len(self.iCD.TPC_VEC_KA_STATIC)
            # elif get_product_type() == 'ka' and get_static_or_dynamic() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
            #     r = len(self.iCD.TPC_VEC_SAU_KA_DYNAMIC)
            # elif get_product_type() == 'ku' and get_static_or_dynamic() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
            #     r = len(self.iCD.TPC_VEC_SAU_KU_DYNAMIC)
            # elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == True:
            # r = len(self.iCD.TPC_VEC_16x16_KU_DYNAMIC)
            # for x in range(r):
            #     self.rcvD.set_TPC(x)
            #     time.sleep(3)
            #     print(f'tpc val is: {x}')
            #     a.append(sum_ch_i_original())
            # print(f'len(a) is: {len(a)}')
            # print(f'eirp a is: {a}')
            # pdb.set_trace()




            self.rcvD.set_TPC(20)
            if get_is_sau():
                self.rcvD.change_tx_state(0)
            self.rcvD.change_tx_state(2)
            time.sleep(3)
            counter = 0
            counter_bool = True
            while (self.rcvD.check_tx_state()[0] or not (sum_ch_i(self.tpc_val))[0]) and counter_bool:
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
                self.my_eng.check_communication()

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
                # self.bb60c.device_configure(self.center, 1*1e9, self.ref_level, 10*1e6, 10*1e6, self.sweep_time)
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
                        result = self.bb60c.peak_search()
                        self.bb60c.device_configure(self.center, self.span, result[1] + abs(self.ref_level_delta), self.rbw, self.vbw,self.sweep_time)
                        time.sleep(0.1)
                        result = self.bb60c.peak_search()
                        # if -10 < ang < 10:
                        #     pdb.set_trace()
                        print(f'freq tested is: {freq_i}')
                        get_file_debugger().debug(f"freq tested is: {freq_i}")
                        print(f'freq tested is: {freq_i}')
                        get_file_debugger().debug(f"freq tested is: {freq_i}")
                        # counter = 0
                        # while abs(result[1] - result[3]) > 2.5 and counter < 3:
                        #     print(f'eirp_result1111111:{result}')
                        #     get_file_debugger().debug(f"eirp_result1111111:{result}")
                        #     print(f'eirp_result[1]111111:{result[1]}')
                        #     get_file_debugger().debug(f"eirp_result[1]111111:{result[1]}")
                        #     print(f'eirp_result[3]11111:{result[3]}')
                        #     get_file_debugger().debug(f"eirp_result[3]11111:{result[3]}")
                        #     print(f'abs(eirp_result[1]111111-eirp_result[3]11111):{abs(result[1] - result[3])}')
                        #     get_file_debugger().debug(
                        #         f"abs(eirp_result[1]111111-eirp_result[3]11111):{abs(result[1] - result[3])}")
                        #     result = self.bb60c.peak_search()
                        #     counter = counter + 1
                        #     pdb.set_trace()
                        # if abs(result[1] - result[3]) > 2.5:
                        #     self.status.append(
                        #         f'peak search1 min to max values > 2.5, result[1] is:{result[1]}, result[3] is:{result[3]} and their abs(result[1] - result[3]) > {abs(result[1] - result[3])}')
                        print(f'eirp_result2 x:{result}')
                        get_file_debugger().debug(f"eirp_result2 x:{result}")
                        print(f'eirp_result[1]2 x:{result[1]}')
                        get_file_debugger().debug(f"eirp_result[1]2 x:{result[1]}")
                        self.bb60c.plot(f'freq_i is {str(freq_i)},ref_lvl is {result[1] + abs(self.ref_level_delta)},vershift is {str(self.vershift)} and ang is {str(ang)}')
                        pwrList.append(result[1])
                        self.angle_x_arr.append(result[1])
                        print(f"result1 x: {result}")
                        get_file_debugger().debug(f"result1 x: {result}")

                        self.eirp_dict_dynamic_shift["x"].append(int(ang))
                        self.eirp_dict_dynamic_shift["y"].append(int(self.angle_y))
                        self.eirp_dict_dynamic_shift["pout_x"].append(float(result[1]))
                logging.debug(f"this is pwrList xAxis for freq {freq_i}MHz: {pwrList}")
                print(f"xyAxis: {xyAxis}")
                get_file_debugger().debug(f"xyAxis: {xyAxis}")
                print(f"pwrList: {pwrList}")
                get_file_debugger().debug(f"pwrList: {pwrList}")

                # find the angle where maximum power value, xyAxis and pwrList are the same size
                borst_x = xyAxis[pwrList.index(max(pwrList))]
                self.pw_x = pwrList.index(max(pwrList))
                print(f"borst_x: {borst_x}")
                get_file_debugger().debug(f"borst_x: {borst_x}")
                print(f"size: xyAxis {len(xyAxis)} and pwrList {len(pwrList)}")
                get_file_debugger().debug(f"size: xyAxis {len(xyAxis)} and pwrList {len(pwrList)}")

                self.pltC.refreshPlot()
                self.pltC.plotChart(xyAxis, pwrList)
                self.pltC.saveTheChart(f"Eirp_Tx_Xaxis_freq_{freq_i}MHz")
                self.pltC.refreshPlot()

                print(f"{type(freq_i)}")
                get_file_debugger().debug(f"{type(freq_i)}")
                print(f"{type(self.isEirp)}")
                get_file_debugger().debug(f"{type(self.isEirp)}")

                pwrList.clear()
                time.sleep(0.5)
                self.my_eng.get_to_home()
                self.my_eng.rotate_absolute(str(borst_x))
                self.my_eng.change_engine_type()
                self.angle_x = 0
                self.angle_x = borst_x

                # only for V2 units, that are too big, make the yAxis from 0.
                if self.hw_version == "V2":
                    xyAxis = range(self.ang_range_y[0], self.ang_range_y[1], self.ang_range_y[2])

                self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                if do_y == 'y' and not get_is_16x16():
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
                        self.bb60c.device_configure(self.center, self.span, result[1] + abs(self.ref_level_delta),
                                                    self.rbw, self.vbw,
                                                    self.sweep_time)
                        time.sleep(0.1)
                        result = self.bb60c.peak_search()
                        print(f'eirp result:{result}')
                        get_file_debugger().debug(f"eirp result:{result}")
                        # counter = 0
                        # while abs(result[1] - result[3]) > 2.5 and counter < 3:
                        #     result = self.bb60c.peak_search()
                        #     counter = counter + 1
                        # if abs(result[1] - result[3]) > 2.5:
                        #     self.status.append(
                        #         f'peak search2 min to max values > 2.5, result[1] is:{result[1]}, result[3] is:{result[3]} and their abs(result[1] - result[3]) > {abs(result[1] - result[3])}')
                        print(f'eirp_result2 y:{result}')
                        get_file_debugger().debug(f"eirp_result2 y:{result}")
                        print(f'eirp_result[1]2 y:{result[1]}')
                        get_file_debugger().debug(f"eirp_result[1]2 y:{result[1]}")
                        self.bb60c.plot(
                            f'freq_i is {freq_i},ref_lvl is {result[1] + abs(self.ref_level_delta)},vershift is {self.vershift} and ang is {ang}')
                        pwrList.append(result[1])
                        self.angle_y_arr.append(result[1])
                        print(f"result3 y: {result}")
                        get_file_debugger().debug(f"result3 y: {result}")
                        self.eirp_dict_dynamic_shift["pout_y"].append(float(result[1]))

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


                self.my_eng.get_to_home()
                self.my_eng.change_engine_type()
                self.angle_y = borst_y

                if self.got_first_working_point:
                    self.save_working_point(self.angle_x, self.angle_y)

                # self.eirp_dict_dynamic_shift["boresight_x_y"] = [get_working_point()[0], get_working_point()[1]]
                self.eirp_dict_dynamic_shift["boresight_x_y"] = [borst_x, borst_y]
                # if do_y == '':
                #     self.eirp_dict_dynamic_shift["boresight_x_y"] = [borst_x, get_working_point()[1]]
            else:
                self.status.append(f'tx check did not pass at test eirp, tx is off')
                get_file_debugger().debug(f"tx check did not pass at test eirp, tx is off")

    def save_working_point(self, working_angle_x, working_angle_y):
        working_point = [working_angle_x, working_angle_y]
        set_working_point(working_point)

    def calculate_bandwidth(self):
        # Provided array
        data_array = np.array(self.angle_x_arr)

        # Find local maxima (peaks)
        maxima_indices, _ = find_peaks(data_array)
        # Find local minima (inverted peaks)
        minima_indices, _ = find_peaks(-data_array)

        # Find the maximum value and its index
        max_value = np.max(data_array)
        max_index = np.argmax(data_array)

        # Find the first local minimum before the max point
        minima_before = minima_indices[minima_indices < max_index]
        if minima_before.size > 0:
            first_min_before = minima_before[-1]  # Get the last minimum before max point
        else:
            first_min_before = None

        # Find the first local minimum after the max point
        minima_after = minima_indices[minima_indices > max_index]
        if minima_after.size > 0:
            first_min_after = minima_after[0]  # Get the first minimum after max point
        else:
            first_min_after = None

        # Define the target value (max point - 3)
        target_value = max_value - 3

        # Find the closest value to (max point - 3) in the range between first_min_before and max_index
        if first_min_before is not None:
            search_range_before = data_array[first_min_before:max_index + 1]
            closest_before_index = np.abs(search_range_before - target_value).argmin() + first_min_before
            closest_before_value = data_array[closest_before_index]
        else:
            closest_before_index = None
            closest_before_value = None

        # Find the closest value to (max point - 3) in the range between max_index and first_min_after
        if first_min_after is not None:
            search_range_after = data_array[max_index:first_min_after + 1]
            closest_after_index = np.abs(search_range_after - target_value).argmin() + max_index
            closest_after_value = data_array[closest_after_index]
        else:
            closest_after_index = None
            closest_after_value = None

        xyAxis = [*range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])]
        print(f"lobe xyAxis: {xyAxis}")
        get_file_debugger().debug(f"lobe xyAxis: {xyAxis}")

        self.pltC.refreshPlot()
        self.pltC.saveTheChart_for_eirp_bandwidth_only(f"Eirp_Tx_Xaxis_freq_{self.freq_s[0]}MHz_versift_0_bandwidth",data_array,xyAxis,maxima_indices,first_min_before,first_min_after,closest_before_index,closest_before_value,closest_after_index,closest_after_value)
        self.pltC.refreshPlot()

        # Return the required list
        result = [first_min_before, data_array[first_min_before] if first_min_before is not None else None,
                  first_min_after, data_array[first_min_after] if first_min_after is not None else None,
                  closest_before_index, closest_before_value,
                  closest_after_index, closest_after_value,max_index,max_value]

        get_file_debugger().debug(f"bandwidth result:{result}")
        print(f'bandwidth result:{result}')

        self.bw_angle = abs(abs(xyAxis[closest_before_index])-abs(xyAxis[max_index]))+abs(abs(xyAxis[max_index])+abs(xyAxis[closest_after_index])) # this is pout
        # self.bw_angle = xyAxis[closest_after_index] - xyAxis[max_index] + xyAxis[max_index] - xyAxis[closest_before_index]

        print(f"self.bw_angle:{self.bw_angle}")
        get_file_debugger().debug(f"self.bw_angle:{self.bw_angle}")

        if not self.bw_angle_max >= self.bw_angle >= self.bw_angle_min:
            self.status.append(
                f'bw angle is {self.bw_angle} but DB range is {self.bw_angle_min}-{self.bw_angle_max}')
            get_file_debugger().debug(
                f"bw angle is {self.bw_angle} but DB range is {self.bw_angle_min}-{self.bw_angle_max}")

    def closest(self, nearest, k):
        return nearest[min(range(len(nearest)), key=lambda i: abs(nearest[i] - k))]

    def lobe_width(self):
        peak = self.angle_x_arr[self.pw_x] - 3
        print(f"peak:{peak}")
        get_file_debugger().debug(f"peak:{peak}")
        peak_index = self.pw_x
        print(f"peak_index:{peak_index}")
        get_file_debugger().debug(f"peak_index:{peak_index}")
        xyAxis = [*range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])]
        print(f"lobe xyAxis: {xyAxis}")
        get_file_debugger().debug(f"lobe xyAxis: {xyAxis}")
        print(f"self.angle_x_arr797: {self.angle_x_arr}")
        get_file_debugger().debug(f"self.angle_x_arr797: {self.angle_x_arr}")
        pwrList1 = self.angle_x_arr[:peak_index]
        print(f"pwrList1:{pwrList1}")
        get_file_debugger().debug(f"pwrList1:{pwrList1}")
        pwrList2 = self.angle_x_arr[peak_index:]
        print(f"pwrList2:{pwrList2}")
        get_file_debugger().debug(f"pwrList2:{pwrList2}")
        if len(pwrList1) != 0 and len(pwrList2) != 0:
            lobe_point1 = self.closest(pwrList1, peak)
            print(f"lobe_point1:{lobe_point1}")
            get_file_debugger().debug(f"lobe_point1:{lobe_point1}")
            lobe_point2 = self.closest(pwrList2, peak)
            print(f"lobe_point2:{lobe_point2}")
            get_file_debugger().debug(f"lobe_point2:{lobe_point2}")
            lobe_point1_index = self.angle_x_arr.index(lobe_point1)
            print(f"lobe_point1_index:{lobe_point1_index}")
            get_file_debugger().debug(f"lobe_point1_index:{lobe_point1_index}")
            lobe_point2_index = self.angle_x_arr.index(lobe_point2)
            print(f"lobe_point2_index:{lobe_point2_index}")
            get_file_debugger().debug(f"lobe_point2_index:{lobe_point2_index}")
            self.bw_angle = abs(xyAxis[lobe_point1_index] - xyAxis[lobe_point2_index])
            print(f"self.bw_angle:{self.bw_angle}")
            get_file_debugger().debug(f"self.bw_angle:{self.bw_angle}")
            print(f"self.bw_angle_max: {self.bw_angle_max}")
            get_file_debugger().debug(f"self.bw_angle_max: {self.bw_angle_max}")
            print(f"self.bw_angle_min: {self.bw_angle_min}")
            get_file_debugger().debug(f"self.bw_angle_min: {self.bw_angle_min}")
            self.x_ang_with_max_pout = xyAxis[lobe_point1_index] + self.bw_angle / 2
            if not self.bw_angle_max >= self.bw_angle >= self.bw_angle_min:
                self.status.append(
                    f'bw angle is {self.bw_angle} but DB range is {self.bw_angle_min}-{self.bw_angle_max}')
                get_file_debugger().debug(
                    f"bw angle is {self.bw_angle} but DB range is {self.bw_angle_min}-{self.bw_angle_max}")
        else:
            print("can not find peaks of lobe width, please close gui and rerun tests")
            im.logger.log(logging.ERROR, "can not find peaks of lobe width, please close gui and rerun tests")
            get_file_debugger().debug(f"can not find peaks of lobe width, please close gui and rerun tests")
            pass

    def side_lobes(self):
        # Provided array
        data_array = np.array(self.angle_x_arr)

        # Find local maxima (peaks)
        maxima_indices, _ = find_peaks(data_array)
        # Find local minima (inverted peaks)
        minima_indices, _ = find_peaks(-data_array)

        # Find the maximum value and its index
        max_value = np.max(data_array)
        max_index = np.argmax(data_array)

        # Find the first local minimum before the max point
        minima_before = minima_indices[minima_indices < max_index]
        if minima_before.size > 0:
            first_min_before = minima_before[-1]  # Get the last minimum before max point
        else:
            first_min_before = None

        # Find the first local minimum after the max point
        minima_after = minima_indices[minima_indices > max_index]
        if minima_after.size > 0:
            first_min_after = minima_after[0]  # Get the first minimum after max point
        else:
            first_min_after = None

        # Find the first local maximum before the max point
        maxima_before = maxima_indices[maxima_indices < max_index]
        if maxima_before.size > 0:
            first_max_before = maxima_before[-1]  # Get the last maximum before max point
        else:
            first_max_before = None

        # Find the first local maximum after the max point
        maxima_after = maxima_indices[maxima_indices > max_index]
        if maxima_after.size > 0:
            first_max_after = maxima_after[0]  # Get the first maximum after max point
        else:
            first_max_after = None

        # Define the target value (max point - 3)
        target_value = max_value - 3

        # Find the closest value to (max point - 3) in the range between first_min_before and max_index
        if first_min_before is not None:
            search_range_before = data_array[first_min_before:max_index + 1]
            closest_before_index = np.abs(search_range_before - target_value).argmin() + first_min_before
            closest_before_value = data_array[closest_before_index]
        else:
            closest_before_index = None
            closest_before_value = None

        # Find the closest value to (max point - 3) in the range between max_index and first_min_after
        if first_min_after is not None:
            search_range_after = data_array[max_index:first_min_after + 1]
            closest_after_index = np.abs(search_range_after - target_value).argmin() + max_index
            closest_after_value = data_array[closest_after_index]
        else:
            closest_after_index = None
            closest_after_value = None

        xyAxis = [*range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])]
        print(f"lobe xyAxis: {xyAxis}")
        get_file_debugger().debug(f"lobe xyAxis: {xyAxis}")

        self.pltC.refreshPlot()
        self.pltC.saveTheChart_for_eirp_sidelobes_only(f"Eirp_Tx_Xaxis_freq_{self.freq_s[0]}MHz_versift_0_sidelobes", data_array,xyAxis,maxima_indices,first_min_before,first_min_after,first_max_before,first_max_after,
                                             closest_before_index,closest_before_value,closest_after_index,closest_after_value)
        self.pltC.refreshPlot()

        # Return the required list
        result = [first_min_before, data_array[first_min_before] if first_min_before is not None else None,
                  first_min_after, data_array[first_min_after] if first_min_after is not None else None,
                  closest_before_index, closest_before_value,
                  closest_after_index, closest_after_value,
                  first_max_before, data_array[first_max_before] if first_max_before is not None else None,
                  first_max_after, data_array[first_max_after] if first_max_after is not None else None,
                  max_index, max_value]

        print(f'side lobes result: {result}')
        get_file_debugger().debug(f"side lobes result: {result}")

        self.main_to_left_lobe = float(abs(abs(max_value) - abs(data_array[first_max_before]))) #this is the pout
        self.main_to_right_lobe = float(abs(abs(max_value) - abs(data_array[first_max_after])))

        print(f"self.main_to_left_lobe: {self.main_to_left_lobe}")
        get_file_debugger().debug(f"self.main_to_left_lobe: {self.main_to_left_lobe}")
        print(f"self.main_to_right_lobe: {self.main_to_right_lobe}")
        get_file_debugger().debug(f"self.main_to_right_lobe: {self.main_to_right_lobe}")

        if self.main_to_left_lobe < self.side_lobes_delta or self.main_to_right_lobe < self.side_lobes_delta:
            self.status.append(f'side lobes distance to main lobe is less then {self.side_lobes_delta},'
                               f'main_to_right_lobe is:{self.main_to_right_lobe},main_to_left_lobe is:{self.main_to_left_lobe}')
            get_file_debugger().debug(
                f'side lobes distance to main lobe is less then {self.side_lobes_delta},'
                f'main_to_right_lobe is:{self.main_to_right_lobe},main_to_left_lobe is:{self.main_to_left_lobe}')

    def side_lobes_old(self):
        pwrList = self.angle_x_arr
        xyAxis = [*range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])]
        print(f"lobe2 xyAxis: {xyAxis}")
        get_file_debugger().debug(f"lobe2 xyAxis: {xyAxis}")

        print(f"self.x_ang_with_max_pout: {self.x_ang_with_max_pout}")
        get_file_debugger().debug(f"self.x_ang_with_max_pout: {self.x_ang_with_max_pout}")
        print(f"self.bw_angle: {self.bw_angle}")
        get_file_debugger().debug(f"self.bw_angle: {self.bw_angle}")
        try:
            # right lobe,check the x ang range which the max point of the lobe can be
            right_lobe_left_side_range_of_x_ang = self.x_ang_with_max_pout + self.bw_angle
            print(f"right_lobe_left_side_range_of_x_ang: {right_lobe_left_side_range_of_x_ang}")
            get_file_debugger().debug(f"right_lobe_left_side_range_of_x_ang: {right_lobe_left_side_range_of_x_ang}")
            right_lobe_right_side_range_of_x_ang = right_lobe_left_side_range_of_x_ang + self.bw_angle
            print(f"right_lobe_right_side_range_of_x_ang: {right_lobe_right_side_range_of_x_ang}")
            get_file_debugger().debug(f"right_lobe_right_side_range_of_x_ang: {right_lobe_right_side_range_of_x_ang}")
            right_lobe_left_side_range_x_ang_index = xyAxis.index(
                self.closest(xyAxis, right_lobe_left_side_range_of_x_ang))
            print(f"right_lobe_left_side_range_x_ang_index: {right_lobe_left_side_range_x_ang_index}")
            get_file_debugger().debug(
                f"right_lobe_left_side_range_x_ang_index: {right_lobe_left_side_range_x_ang_index}")
            right_lobe_right_side_range_x_ang_index = xyAxis.index(
                self.closest(xyAxis, right_lobe_right_side_range_of_x_ang))
            print(f"right_lobe_right_side_range_x_ang_index: {right_lobe_right_side_range_x_ang_index}")
            get_file_debugger().debug(
                f"right_lobe_right_side_range_x_ang_index: {right_lobe_right_side_range_x_ang_index}")
            right_lobe_pout_max = max(
                pwrList[right_lobe_left_side_range_x_ang_index:right_lobe_right_side_range_x_ang_index + 1])
            print(f"right_lobe_pout_max: {right_lobe_pout_max}")
            get_file_debugger().debug(f"right_lobe_pout_max: {right_lobe_pout_max}")

            # left lobe,check the x ang range which the max point of the lobe can be
            left_lobe_left_side_range_of_x_ang = self.x_ang_with_max_pout - self.bw_angle
            print(f"left_lobe_left_side_range_of_x_ang: {left_lobe_left_side_range_of_x_ang}")
            get_file_debugger().debug(f"left_lobe_left_side_range_of_x_ang: {left_lobe_left_side_range_of_x_ang}")
            left_lobe_right_side_range_of_x_ang = left_lobe_left_side_range_of_x_ang - self.bw_angle
            print(f"left_lobe_right_side_range_of_x_ang: {left_lobe_right_side_range_of_x_ang}")
            get_file_debugger().debug(f"left_lobe_right_side_range_of_x_ang: {left_lobe_right_side_range_of_x_ang}")
            left_lobe_right_side_range_x_ang_index = xyAxis.index(
                self.closest(xyAxis, left_lobe_left_side_range_of_x_ang))
            print(f"left_lobe_right_side_range_x_ang_index: {left_lobe_right_side_range_x_ang_index}")
            get_file_debugger().debug(
                f"left_lobe_right_side_range_x_ang_index: {left_lobe_right_side_range_x_ang_index}")
            left_lobe_left_side_range_x_ang_index = xyAxis.index(
                self.closest(xyAxis, left_lobe_right_side_range_of_x_ang))
            print(f"left_lobe_left_side_range_x_ang_index: {left_lobe_left_side_range_x_ang_index}")
            get_file_debugger().debug(f"left_lobe_left_side_range_x_ang_index: {left_lobe_left_side_range_x_ang_index}")
            left_lobe_pout_max = max(
                pwrList[left_lobe_left_side_range_x_ang_index:left_lobe_right_side_range_x_ang_index + 1])
            print(f"left_lobe_pout_max: {left_lobe_pout_max}")
            get_file_debugger().debug(f"left_lobe_pout_max: {left_lobe_pout_max}")

            main_lobe_pout_max = pwrList[self.pw_x]
            print(f"main_lobe_pout_max: {main_lobe_pout_max}")
            get_file_debugger().debug(f"main_lobe_pout_max: {main_lobe_pout_max}")

            self.main_to_left_lobe = float(abs(abs(main_lobe_pout_max) - abs(left_lobe_pout_max)))
            self.main_to_right_lobe = float(abs(abs(main_lobe_pout_max) - abs(right_lobe_pout_max)))
            print(f"self.side_lobes_delta: {self.side_lobes_delta}")
            get_file_debugger().debug(f"self.side_lobes_delta: {self.side_lobes_delta}")
            if self.main_to_left_lobe < self.side_lobes_delta or self.main_to_right_lobe < self.side_lobes_delta:
                self.status.append(f'side lobes distance to main lobe is less then {self.side_lobes_delta},'
                                   f'main_to_right_lobe is:{self.main_to_right_lobe},main_to_left_lobe is:{self.main_to_left_lobe}')
                get_file_debugger().debug(
                    f'side lobes distance to main lobe is less then {self.side_lobes_delta},'
                    f'main_to_right_lobe is:{self.main_to_right_lobe},main_to_left_lobe is:{self.main_to_left_lobe}')
        except ValueError:
            print(f"can not find peaks of side lobs, please close gui and rerun tests, {ValueError}")
            get_file_debugger().debug(
                f"can not find peaks of side lobs, please close gui and rerun tests, {ValueError}")

    def modem_config_msg(self):
        self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["terminal_modemconfig"]["modType"]
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["terminal_modemconfig"]["symRate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["terminal_modemconfig"]["spreadFact"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["terminal_modemconfig"]["preIntrvl"]
        self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["terminal_modemconfig"]["codeRate"]

    def activate(self, stOrDy):
        get_file_debugger().debug(f"Eirp TX Test Started at {datetime.now()}! ")
        print(f"Eirp TX Test Started at {datetime.now()}! ")
        # play_text('e i r p Test Started')

        self.eirptxStatus.set("Execution")
        self.eirptxLbl.config(bg="gold2")

        self.modem_config_msg()
        self.rcvD.config_modem_tx()
        self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.freq_s[0])
        self.rcvD.turn_tpc_calib(0)
        self.rcvD.turn_lo_calib(0)

        self.bb60c.open_device()
        # while True:
        # pdb.set_trace()
        self.eirp_tx('x', 'y')
        # pdb.set_trace()
        if len(self.tx_check_arr) == 0:
            if get_static_or_dynamic().lower() == 'dynamic':
                # check the delta between the power i get in the working point (in this point its max power) less the max power i found before getting the working point
                self.got_first_working_point = False
                self.rcvD.dynamic_antenna(rxtx=4, leftright=1, freq=self.freq_s[0])
                self.my_eng.rotate_absolute(str(self.angle_x))
                self.my_eng.change_engine_type()
                self.my_eng.rotate_absolute(str(self.angle_y))

                self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                result = self.bb60c.peak_search()
                self.bb60c.device_configure(self.center, self.span, result[1] + abs(self.ref_level_delta), self.rbw,self.vbw,self.sweep_time)
                time.sleep(0.1)
                result = self.bb60c.peak_search()
                # counter = 0
                # while abs(result[1] - result[3]) > 2.5 and counter < 3:
                #     time.sleep(0.1)
                #     result = self.bb60c.peak_search()
                #     counter = counter + 1
                # if abs(result[1] - result[3]) > 2.5:
                #     self.status.append(
                #         f'peak search3 min to max values > 2.5, result[1] is:{result[1]}, result[3] is:{result[3]} and their abs(result[1] - result[3]) > {abs(result[1] - result[3])}')
                print(f'eirp_result2:{result}')
                get_file_debugger().debug(f"eirp_result2:{result}")
                print(f'eirp_result[1]2:{result[1]}')
                get_file_debugger().debug(f"eirp_result[1]2:{result[1]}")
                self.bb60c.plot(f'res in working point')
                print(f'eirp result:{result}')
                get_file_debugger().debug(f"eirp result:{result}")
                print(f"this is the peak at x: {self.angle_x} ,y: {self.angle_y} ,result: {result}")
                get_file_debugger().debug(f"this is the peak at x: {self.angle_x} ,y: {self.angle_y} ,result: {result}")
                print(f'self.angle_x_arr:{self.angle_x_arr}')
                get_file_debugger().debug(f"self.angle_x_arr:{self.angle_x_arr}")
                print(f'len(self.angle_x_arr):{len(self.angle_x_arr)}')
                get_file_debugger().debug(f"len(self.angle_x_arr):{len(self.angle_x_arr)}")
                if self.pw_y != '':
                    print(f'self.pw_y:{self.pw_y}')
                    get_file_debugger().debug(f"self.pw_y:{self.pw_y}")
                    print(f'self.angle_y_arr[self.pw_y]:{self.angle_y_arr[self.pw_y]}')
                    get_file_debugger().debug(f"self.angle_y_arr[self.pw_y]:{self.angle_y_arr[self.pw_y]}")
                    if abs(abs(result[1]) - abs(self.angle_y_arr[self.pw_y])) > self.peak_delta:
                        self.status.append(
                            f'the 1st sweep pout peak result is {result[1]} and the pout peak at working point '
                            f'is {self.angle_y_arr[self.pw_y]},the delta between them is bigger then {self.peak_delta}')
                        get_file_debugger().debug(f"the 1st sweep pout peak result is {result[1]} and the pout peak at "
                                                  f"working point is {self.angle_y_arr[self.pw_y]},the delta be"
                                                  f"tween them is bigger then {self.peak_delta}")
                    print(f"self.angle_y_arr: {self.angle_y_arr}")
                    get_file_debugger().debug(f"self.angle_y_arr: {self.angle_y_arr}")
                    # pdb.set_trace()
        else:
            self.status.append(f'1tx check did not pass at test eirp, tx is off')
            get_file_debugger().debug(f"1tx check did not pass at test eirp, tx is off")

        # check that the working point azimute is correct and in limit
        if len(self.tx_check_arr) == 0:
            if abs(self.angle_x) > self.vershift_limit_from_zero:
                self.status.append(
                    f'for vershift = 0,engine azimute max power point is in {self.angle_x, self.angle_y}, '
                    f'but its bigger then {self.vershift_limit_from_zero} which means the engine ang x for '
                    f'max pout is too far and not centered with tester antena')
                get_file_debugger().debug(
                    f"for vershift = 0,engine azimute max power point is in {self.angle_x, self.angle_y}, but its bigger "
                    f"then {self.vershift_limit_from_zero} which means the engine ang x for max pout is too far and not "
                    f"centered with tester antena")
        else:
            self.status.append(f'2tx check did not pass at test eirp, tx is off')
            get_file_debugger().debug(f"2tx check did not pass at test eirp, tx is off")

        if len(self.tx_check_arr) == 0:
            # self.lobe_width()
            self.calculate_bandwidth()
            self.side_lobes()

            self.eirp_dict_dynamic_shift["band-width"] = self.bw_angle
            self.eirp_dict_dynamic_shift["main_to_left_lobe_pout"] = float(self.main_to_left_lobe)
            self.eirp_dict_dynamic_shift["main_to_right_lobe_pout"] = float(self.main_to_right_lobe)
        else:
            self.status.append(f'3tx check did not pass at test eirp, tx is off')
            get_file_debugger().debug(f"3tx check did not pass at test eirp, tx is off")

        self.create_test_duration()
        self.eirp_dict_dynamic_shift["end_date"] = self.end_time
        self.eirp_dict_dynamic_shift["duration"] = self.test_duration
        self.eirp_dict_dynamic_shift["delta_between_boresight_vershift_0"] = self.angle_x

        col_name = self.collection_names[29]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.eirp_dict_dynamic_shift.copy())
        self.eirp_dict_dynamic_without_shift = self.eirp_dict_dynamic_shift.copy()

        if len(self.tx_check_arr) == 0:
            if get_static_or_dynamic().lower() == 'dynamic':
                self.vershift = -10
                self.my_eng.change_engine_type()
                self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.freq_s[0], verShift=self.vershift)
                self.max_power_vershift0 = self.angle_x_arr[self.pw_x]
                self.angle_x_vershift0 = self.angle_x
                print(f'self.max_power_vershift0:{self.max_power_vershift0}')
                get_file_debugger().debug(f"self.max_power_vershift0:{self.max_power_vershift0}")
                print(f'self.angle_x_vershift0:{self.angle_x_vershift0}')
                get_file_debugger().debug(f"self.angle_x_vershift0:{self.angle_x_vershift0}")

                self.angle_y_arr = []
                self.angle_x_arr = []
                self.eirp_dict_dynamic_shift["x"] = []
                self.eirp_dict_dynamic_shift["y"] = []
                self.eirp_dict_dynamic_shift["pout_x"] = []
                self.eirp_dict_dynamic_shift["pout_y"] = []

                self.set_bb_config()
                # pdb.set_trace()
                self.eirp_tx('x', '')
                # pdb.set_trace()
                self.create_test_duration()

                self.eirp_dict_dynamic_shift["versift_tested"] = "-10"
                self.eirp_dict_dynamic_shift["band-width"] = 0
                self.eirp_dict_dynamic_shift["main_to_left_lobe_pout"] = float(0)
                self.eirp_dict_dynamic_shift["main_to_right_lobe_pout"] = float(0)
                self.eirp_dict_dynamic_shift["_id"] = float(self.id_general + 0.1)
                self.eirp_dict_dynamic_shift["end_date"] = self.end_time
                self.eirp_dict_dynamic_shift["duration"] = self.test_duration
                self.eirp_dict_dynamic_shift["delta_between_boresight_vershift_-10"] = -10 + self.angle_x_vershift0 - self.angle_x

                col_name = self.collection_names[29]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
                mycol.insert_one(self.eirp_dict_dynamic_shift.copy())
                print(f'-10 + self.angle_x_vershift0 - self.angle_x:{-10 + self.angle_x_vershift0 - self.angle_x}')
                get_file_debugger().debug(f"-10 + self.angle_x_vershift0 - self.angle_x:{-10 + self.angle_x_vershift0 - self.angle_x}")
                print(f'self.vershift_limit_zero_to_minus_ten:{self.vershift_limit_zero_to_minus_ten}')
                get_file_debugger().debug(f"self.vershift_limit_zero_to_minus_ten:{self.vershift_limit_zero_to_minus_ten}")
                if abs(-10 + self.angle_x_vershift0 - self.angle_x) > self.vershift_limit_zero_to_minus_ten:
                    self.status.append(
                        f'for vershift = -10,engine azimute max power point is in {abs(-10 + self.angle_x_vershift0 - self.angle_x)}, but its bigger then {self.vershift_limit_zero_to_minus_ten} which means the engine ang x for max pout is too far and not centered with tester antena')
                    get_file_debugger().debug(
                        f"for vershift = -10,engine azimute max power point is in {abs(-10 + self.angle_x_vershift0 - self.angle_x)}, but its bigger then {self.vershift_limit_zero_to_minus_ten} which means the engine ang x for max pout is too far and not centered with tester antena")
        else:
            self.status.append(f'4tx check did not pass at test eirp, tx is off')
            get_file_debugger().debug(f"4tx check did not pass at test eirp, tx is off")

        self.bb60c.close_device()
        print(f"self.status:{self.status}")
        get_file_debugger().debug(f"self.status:{self.status}")

        if len(self.status) > 0:
            self.eirptxStatus.set("Fail")
            # play_text('e i r p Test Fail')
            self.eirptxLbl.config(bg="tomato")
            for index, element in enumerate(self.tx_check_arr):
                if element == 'tx_is_off':
                    self.status.append(
                        f'the tx check array is {self.tx_check_arr} and in index: {index},we got value of: {element}')
                    get_file_debugger().debug(
                        f"the tx check array is {self.tx_check_arr} and in index: {index},we got value of: {element}")
            set_has_test_failed(True)
        else:
            self.eirptxStatus.set("Pass")
            # play_text('e i r p Test Pass')
            self.eirptxLbl.config(bg="pale green")

        if len(self.tx_check_arr) == 0:
            # save to db
            self.eirp_tx_general_dict["duration"] = self.test_duration
            self.eirp_tx_general_dict["tpc_val"] = self.tpc_val
            self.eirp_tx_general_dict["status"] = self.eirptxStatus.get()
            self.eirp_tx_general_dict["details"] = self.status

        self.create_test_duration()
        self.eirp_tx_general_dict["end_date"] = self.end_time
        self.eirp_tx_general_dict["duration"] = self.test_duration

        col_name = self.collection_names[22]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.eirp_tx_general_dict)

        if get_static_or_dynamic().lower() == 'dynamic':
            # add test results to general_tester_data
            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {'eirp_tx_test_result': {'general': self.eirp_tx_general_dict,
                                                          'vershift0': self.eirp_dict_dynamic_without_shift,
                                                          'vershift-10': self.eirp_dict_dynamic_shift}}}
        else:
            # add test results to general_tester_data
            myquery = {"_id": self.id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {'eirp_tx_test_result': {'general': self.eirp_tx_general_dict,
                                                          'vershift0': self.eirp_dict_dynamic_without_shift}}}
        mycol.update_one(myquery, newvalues)

        print(f"this is the working point: {get_working_point()}")
        get_file_debugger().debug(f"e i r p  ended at {self.end_time}")
        print(f"e i r p  test duration: {self.test_duration}")
        get_file_debugger().debug(f"e i r p test duration: {self.test_duration}")
        # play_text('e i r p Test finised')
        print(f"e i r p  test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"e i r p  test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"e i r p  test duration: {self.test_duration}")
        get_file_debugger().debug(f"e i r p  test finished at {datetime.now()} !")
        self.my_eng.close_engine()
