from scipy.signal import find_peaks

from Tests.commFunctions import *
from Tests.all_init import *
import TesterGUI.init_gui as im
import logging
import pdb
from bb_series.examples.python.bb60c import bb60c_scpi2
from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
from datetime import datetime
from Tests.commFunctions import saveMtdFile,get_is_sau
import time


class Oscillation(allInitDefinitions):
    def __init__(self, unitSnum, stOrDy, oscillationStat, oscillationLbl, product_type, hw_version, all_strck, rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.product_type = product_type
        self.unitSnum = unitSnum
        self.stOrDy = stOrDy
        # self.pout_anoki = {}
        # self.pout_sa = {}
        # self.pout_sa_for_sau_ka = {}
        # self.pout_anoki_for_sau_ka = {}
        # self.oscillation_selected_tpc = []
        # self.all_oscillation_pwr_results_dict = {}
        # self.rf_temp_arr = []
        # self.all_freq_sa_res = []
        # self.id_oscillation_pwr_results = None
        # self.tpc_table_size = 0
        # if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
        #     self.tpc_table_size = len(self.iCD.TPC_VEC_KU_DYNAMIC)
        # elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_is_sau() == False and get_is_16x16() == False:
        #     self.tpc_table_size = len(self.iCD.TPC_VEC_KU_STATIC)
        # elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
        #     self.tpc_table_size = len(self.iCD.TPC_VEC_KA_DYNAMIC)
        # elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_is_sau() == False and get_is_16x16() == False:
        #     self.tpc_table_size = len(self.iCD.TPC_VEC_KA_STATIC)
        # elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
        #     self.tpc_table_size = len(self.iCD.TPC_VEC_SAU_KA_DYNAMIC)
        # elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
        #     self.tpc_table_size = len(self.iCD.TPC_VEC_SAU_KU_DYNAMIC)
        # elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == True:
        #     self.tpc_table_size = len(self.iCD.TPC_VEC_16x16_KU_DYNAMIC)
        # self.tpc_values = list(range(self.tpc_table_size))
        # # pdb.set_trace()
        self.oscillationStat = oscillationStat
        self.oscillationLabel = oscillationLbl
        self.hwVersion = hw_version
        self.parameters = get_params_file()
        # self.file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
        # self.file_name = str(self.file_name).replace('{num}', '2')
        # self.file = pathlib.Path(pathlib.Path(get_base_dir(), self.parameters["paths"]["mtd_download"]).parent,
        #                          self.file_name + self.parameters['paths']['mtd2_extention'])
        # self.delta = self.parameters["tests"][4]["oscillation"]["oscillation_selected_slope"]
        # self.oscillation_freqs = []
        # self.oscillation_Rftemp = []
        self.prodType = get_product_type()
        self.antena_type = get_static_or_dynamic()
        # self.collection_names = get_db_collection_names()
        # self.db_col = get_db_col()
        self.freq_s = self.parameters["tests"][13]["oscillation"]["freq_tested"]
        self.bb_device_configs = self.parameters["tests"][13]["oscillation"]["bb_device_configs"][0]
        self.center = self.bb_device_configs['center']
        self.span = self.bb_device_configs['span']
        self.ref_level = self.bb_device_configs['ref_level']
        self.ref_level_delta = self.bb_device_configs['ref_level_delta']
        self.rbw = self.bb_device_configs['rbw']
        self.vbw = self.bb_device_configs['vbw']
        self.sweep_time = self.bb_device_configs['sweep_time']
        # self.stop_thread = False
        # self.status = []
        # self.tpc_slope = self.parameters["tests"][4]["oscillation"]["tpc_slope"]
        self.bb60c = bb60c_scpi2()
        self.my_eng = MyStepEngine("azimuth")
        self.working_point = get_working_point()  # [0,1] get_working_point()
        print(f"self.working_point oscillation: {self.working_point}")
        get_file_debugger().debug(f"self.working_point oscillation: {self.working_point}")
        print(f"self.working_point type oscillation: {type(self.working_point)}")
        get_file_debugger().debug(f"self.working_point type oscillation: {type(self.working_point)}")
        # self.min_tpc = self.parameters["tests"][4]["oscillation"]["min_tpc"]
        # self.max_tpc = self.parameters["tests"][4]["oscillation"]["max_tpc"]
        self.ref_tpc = self.parameters["tests"][13]["oscillation"]["ref_tpc"]
        # self.get_rf_temp = 0
        # self.tx_check_arr = []
        self.mytestercard = get_testercard()
        # self.rftemp_max = self.parameters["tests"][4]["oscillation"]["rftemp_max"]
        # self.rftemp_min = self.parameters["tests"][4]["oscillation"]["rftemp_min"]
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"oscillation test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        # self.first_sa_with_cal = 0
        # self.second_sa_with_cal = 0
        # self.third_sa_with_cal = 0
        # self.oscillation_sat = 0
        # self.oscillation_pout_in_wp = 0
        # self.count_fails = 0
        #
        # self.oscillation_pwr_results_dict = {
        #     "location": get_tester_db_name(),
        #     "SN": get_serial_number(),
        #     "_id": 0,
        #     "start_date": self.init_time,
        #     "end_date": '',
        #     "duration": '',
        #     "frequency": 0,
        #     "tpc_values": 0,
        #     "pout_sa": 0,
        #     "pout_anoki": 0,
        #     "status": '',
        #     "details": ''
        # }
        #
        # self.oscillation_dict = {
        #     "_id": get_id_for_db_doc(),
        #     "location": get_tester_db_name(),
        #     "SN": get_serial_number(),
        #     "start_date": self.init_time,
        #     "end_date": '',
        #     "duration": '',
        #     "oscillation_freqs": 0,
        #     "oscillation_selected_tpc": 0,
        #     "oscillation_sat": 0,
        #     "oscillation_pout_in_wp": 0,
        #     "oscillation_Rftemp": 0,
        #     "status": '',
        #     "details": ''
        # }
        # super().__init__()

    def config_tester_card(self, freqFrom, freqTo):
        print("configuring the tester card...")
        get_file_debugger().debug(f"configuring the tester card...")
        self.mytestercard.recover_connection()
        self.mytestercard.turn_on_amp_to_sa()
        if self.prodType == "Ka":
            if get_is_sau():
                self.mytestercard.config_ka_downconverter(rfFreq=freqFrom * 1e6,
                                                          ifFreq=freqTo * 1e6)
            else:
                self.mytestercard.config_ka_downconverter(rfFreq=freqFrom * 1e6 - 6 * 1e6,
                                                          ifFreq=freqTo * 1e6
                                                          # + (
                                                          # self.parameters["downconverter_config"]["symbol_rate"] *
                                                          # self.parameters["downconverter_config"]["spread_factor"] *
                                                          # self.parameters["downconverter_config"]["constant"] * 1000)
                                                          )
            self.rcvD.signal_select('00506666662607')
        elif self.prodType == "Ku":
            self.mytestercard.config_ku_downconverter(rfFreq=freqFrom * 1e6, ifFreq=freqTo * 1e6 + (
                    self.parameters["downconverter_config"]["symbol_rate"] *
                    self.parameters["downconverter_config"]["spread_factor"] *
                    self.parameters["downconverter_config"]["constant"] * 1000))
            if self.antena_type == 'dynamic':
                self.rcvD.signal_select()
            elif self.antena_type == 'static':
                self.rcvD.signal_select('00508026c2061d')

    def modem_config(self):
        self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["terminal_modemconfig"]["modType"]
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["terminal_modemconfig"]["symRate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["terminal_modemconfig"]["spreadFact"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["terminal_modemconfig"]["preIntrvl"]
        self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["terminal_modemconfig"]["codeRate"]

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def calculate_max_points(self,bb_max_array):
        # Provided array
        data_array = np.array(bb_max_array)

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
        self.pltC.saveTheChart_for_eirp_bandwidth_only(f"Eirp_Tx_Xaxis_freq_{self.freq_s[0]}MHz_versift_0_bandwidth",
                                                       data_array, xyAxis, maxima_indices, first_min_before,
                                                       first_min_after, closest_before_index, closest_before_value,
                                                       closest_after_index, closest_after_value)
        self.pltC.refreshPlot()

        # Return the required list
        result = [first_min_before, data_array[first_min_before] if first_min_before is not None else None,
                  first_min_after, data_array[first_min_after] if first_min_after is not None else None,
                  closest_before_index, closest_before_value,
                  closest_after_index, closest_after_value, max_index, max_value]

        get_file_debugger().debug(f"bandwidth result:{result}")
        print(f'bandwidth result:{result}')

    def activate(self, id_general):
        get_file_debugger().debug(f"oscillation Test Started at {datetime.now()}! ")
        print(f"oscillation Test Started at {datetime.now()}! ")
        # play_text('oscillation Test Started')

        self.oscillationStat.set("Execution")
        self.oscillationLabel.config(bg="gold2")

        # move the engine to the working point x,y
        print(f"self.working_point: {self.working_point}")
        get_file_debugger().debug(f"self.working_point: {self.working_point}")
        self.my_eng.rotate_absolute(str(self.working_point[0]))
        self.my_eng.change_engine_type()
        self.my_eng.rotate_absolute(str(self.working_point[1]))
        self.my_eng.change_engine_type()

        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        if addr and rtt != '':
            self.modem_config()
            self.rcvD.config_modem_tx()
            self.rcvD.turn_tpc_calib(0)
            self.rcvD.turn_lo_calib(0)
            self.rcvD.dynamic_antenna()
            self.rcvD.turn_rx_off()

            self.id_oscillation_pwr_results = id_general
            for freq_i in self.freq_s:
                print(f'freq_i in loop is: {freq_i}')
                get_file_debugger().debug(f"freq_i in loop is: {freq_i}")
                reset_tester_card()
                self.mytestercard.recover_connection()
                self.all_strck.Lmx2592FreqMsg["val"] = freq_i
                self.rcvD.send_lmx2592()
                self.config_tester_card(freqFrom=freq_i, freqTo=3000)

                self.rcvD.set_TPC(self.ref_tpc)
                if get_is_sau():
                    self.rcvD.change_tx_state(0)
                self.rcvD.change_tx_state(2)
                time.sleep(3)
                counter = 0
                counter_bool = True
                while (self.rcvD.check_tx_state()[0] or not (sum_ch_i(self.ref_tpc))[0]) and counter_bool:
                    self.rcvD.set_TPC(self.ref_tpc)
                    self.rcvD.change_tx_state(2)
                    time.sleep(3)
                    self.rcvD.set_TPC(0)
                    counter = counter + 1
                    if counter == 10:
                        counter_bool = False
                        self.tx_check_arr.append('tx_is_off')
                self.rcvD.set_TPC(self.ref_tpc)

                self.bb60c.open_device()
                for freq in self.freq_s:
                    self.rcvD.set_TPC(0)
                    self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.freq_s[0], verShift=0,
                                              horShift=0)  # tx,right
                    # taking 1st measure to calibrate the ref level
                    self.bb60c.device_configure(self.center, self.span, abs(self.ref_level_delta), self.rbw,
                                                self.vbw, self.sweep_time)
                    time.sleep(0.1)
                    result = self.bb60c.peak_search()
                    # taking ref measure
                    self.bb60c.device_configure(self.center, self.span, result[1] + abs(self.ref_level_delta), self.rbw,
                                                self.vbw, self.sweep_time)
                    time.sleep(0.1)
                    result = self.bb60c.peak_search()
                    bb_max_array = result[4]
                    self.calculate_max_points(bb_max_array)

                    set_tpc([0x3417, 0x73a])

                self.bb60c.close_device()





