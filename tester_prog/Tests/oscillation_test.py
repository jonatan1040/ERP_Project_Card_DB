from scipy.signal import find_peaks, savgol_filter

from Tests.commFunctions import *
from Tests.all_init import *
import TesterGUI.init_gui as im
import logging
import pdb
from bb_series.examples.python.bb60c import bb60c_scpi2
from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
from datetime import datetime
from Tests.commFunctions import saveMtdFile, get_is_sau
import time


class Oscillation(allInitDefinitions):
    def __init__(self, unitSnum, stOrDy, oscillationStat, oscillationLbl, product_type, hw_version, all_strck, rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.product_type = product_type
        self.unitSnum = unitSnum
        self.stOrDy = stOrDy
        self.oscillationStat = oscillationStat
        self.oscillationLabel = oscillationLbl
        self.hwVersion = hw_version
        self.parameters = get_params_file()
        self.prodType = get_product_type()
        self.antena_type = get_static_or_dynamic()
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.freq_s = self.parameters["tests"][13]["oscillation"]["freq_tested"]
        self.bb_device_configs = self.parameters["tests"][13]["oscillation"]["bb_device_configs"][0]
        self.center = self.bb_device_configs['center']
        self.span = self.bb_device_configs['span']
        self.ref_level = self.bb_device_configs['ref_level']
        self.ref_level_delta = self.bb_device_configs['ref_level_delta']
        self.rbw = self.bb_device_configs['rbw']
        self.vbw = self.bb_device_configs['vbw']
        self.sweep_time = self.bb_device_configs['sweep_time']
        self.bb60c = bb60c_scpi2('Oscillation_test_')
        self.my_eng = MyStepEngine("azimuth")
        self.working_point = get_working_point()  # [0,1] get_working_point()
        print(f"self.working_point oscillation: {self.working_point}")
        get_file_debugger().debug(f"self.working_point oscillation: {self.working_point}")
        print(f"self.working_point type oscillation: {type(self.working_point)}")
        get_file_debugger().debug(f"self.working_point type oscillation: {type(self.working_point)}")
        self.ref_tpc = self.parameters["tests"][13]["oscillation"]["ref_tpc"]
        self.measure_tpc = self.parameters["tests"][13]["oscillation"]["measure_tpc"]
        self.ver_shift = self.parameters["tests"][13]["oscillation"]["ver_shift"]
        self.hor_shift = self.parameters["tests"][13]["oscillation"]["hor_shift"]
        self.distance_between_peaks = self.parameters["tests"][13]["oscillation"]["distance_between_peaks"]
        self.tx_check_arr = []
        self.mytestercard = get_testercard()
        self.whole_test_init_time = datetime.now()
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"oscillation test Started at {self.whole_test_init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.all_res = {}
        self.all_original_res = {}
        self.details = []

        self.oscillation = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.whole_test_init_time,
            "end_date": '',
            "duration": '',
            "_id": get_id_for_db_doc(),
            "status": '',
            "details": ''
        }

    def config_tester_card(self, freqFrom, freqTo):
        print("configuring the tester card...")
        get_file_debugger().debug(f"configuring the tester card...")
        self.mytestercard.recover_connection()
        self.mytestercard.turn_on_amp_to_sa()
        if self.prodType == "Ka".lower():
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
        elif self.prodType == "Ku".lower():
            self.mytestercard.config_ku_downconverter(rfFreq=freqFrom * 1e6, ifFreq=freqTo * 1e6 + (
                    self.parameters["tests"][8]["down_link"]["downconverter_config"]["symbol_rate"] *
                    self.parameters["tests"][8]["down_link"]["downconverter_config"]["spread_factor"] *
                    self.parameters["tests"][8]["down_link"]["downconverter_config"]["constant"] * 1000))
            if self.antena_type == 'dynamic':
                self.rcvD.signal_select()
            elif self.antena_type == 'static':
                self.rcvD.signal_select('00508026c2061d')

    def modem_config(self):
        self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["modType"]
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["symRate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["spreadFact"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["preIntrvl"]
        self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["codeRate"]

    def create_test_duration(self,init_time):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def elemenat_closer_lobs_peak(self,pout_peaks_indices,bb_freqs,pout_peak_values,bb_pout_array):
        freq_values = []
        for index, val in enumerate(pout_peaks_indices):
            freq_values.append(bb_freqs[val])
        # find if there are HZ points that are so close they are the same point+
        get_file_debugger().debug(f"freq_values:{freq_values}")
        get_file_debugger().debug(f"len(freq_values):{len(freq_values)}")
        get_file_debugger().debug(f"pout_peak_values:{pout_peak_values}")
        print(f"freq_values:{freq_values}")
        print(f"len(freq_values):{len(freq_values)}")
        print(f"pout_peak_values:{pout_peak_values}")
        result_freq_groups = []  # To store groups of closer elements
        result_group_indexes = []  # To store indexes of the closer elements
        result_pout_peak_max = []  # To store the max pout_peak value for each group
        temp_group = [freq_values[0]]  # Initialize with the first element
        temp_index_group = [0]  # Initialize with the first index

        for i in range(1, len(freq_values)):
            # Check if the difference between consecutive elements is within the threshold AND their indexes are consecutive
            if abs(freq_values[i] - freq_values[i - 1]) < self.distance_between_peaks and i == temp_index_group[-1] + 1:
                # If close enough and consecutive, add to the current group
                temp_group.append(freq_values[i])
                temp_index_group.append(i)
            else:
                # If not close, save the current group and start a new one
                result_freq_groups.append(temp_group)
                result_group_indexes.append(temp_index_group)

                # Find the maximum pout_peak value for the current group
                max_pout_peak = max([pout_peak_values[idx] for idx in temp_index_group])
                result_pout_peak_max.append(max_pout_peak)

                # Start a new group with the current element
                temp_group = [freq_values[i]]
                temp_index_group = [i]

        # Append the last group if it wasn't added
        if temp_group:
            result_freq_groups.append(temp_group)
            result_group_indexes.append(temp_index_group)

            # Find the maximum pout_peak value for the last group
            max_pout_peak = max([pout_peak_values[idx] for idx in temp_index_group])
            result_pout_peak_max.append(max_pout_peak)

        # Initialize an empty array to store the indices
        result_pout_peaks_indices = []
        result_freq_values = []

        # Loop through the grouped_max_pout_peak_values and find their indices in pout_peak_values
        for value in result_pout_peak_max:
            # Find the index of the current value in the pout_peak_values array
            index = np.where(pout_peak_values == value)[0][0]
            # Append the index to result_pout_peaks_indices
            result_pout_peaks_indices.append(index)
            result_freq_values.append(freq_values[index])

        # Print the result
        get_file_debugger().debug(f"freq_values: {freq_values}")
        get_file_debugger().debug(f"pout_peak_values: {pout_peak_values}")
        get_file_debugger().debug(f"result_pout_peaks_indices: {result_pout_peaks_indices}")
        get_file_debugger().debug(f"result_pout_peak_max: {result_pout_peak_max}")
        get_file_debugger().debug(f"result_freq_values: {result_freq_values}")
        get_file_debugger().debug(f"result_freq_groups: {result_freq_groups}")
        get_file_debugger().debug(f"result_group_indexes: {result_group_indexes}")
        print(f"freq_values: {freq_values}")
        print(f"pout_peak_values: {pout_peak_values}")
        print(f"result_pout_peaks_indices: {result_pout_peaks_indices}")
        print(f"result_pout_peak_max: {result_pout_peak_max}")
        print(f"result_freq_values: {result_freq_values}")
        print(f"result_freq_groups: {result_freq_groups}")
        print(f"result_group_indexes: {result_group_indexes}")

        return freq_values, pout_peak_values, result_pout_peaks_indices, result_pout_peak_max, result_freq_values, result_freq_groups, result_group_indexes

    def compare_all_with_first(self, all_res):
        # Get the first object's freq_values, pout_peak_values, and pout_peaks_indices
        first_key = list(all_res.keys())[0]
        first_freq_values = all_res[first_key]['freq_values']

        # Initialize compare_res and final_res as empty dictionaries
        final_res = {}
        compare_res = {}

        # Iterate over the rest of the objects in the dictionary
        for key, data in all_res.items():
            if key == first_key:
                continue  # Skip the first object

            other_freq_values = data['freq_values']
            other_pout_peak_values = data['pout_peak_values']
            other_pout_peaks_indices = data['pout_peaks_indices']
            # other_calc_median = data['calc_median']
            # other_calc_with_ref_median = data['calc_with_ref_median']

            # Initialize final_res entry for this key
            final_res[key] = {
                "freq_values": [],
                "pout_peak_values": [],
                "pout_peaks_indices": [],
                # "calc_median": None,
                # 'calc_with_ref_median': None
            }
            if len(other_freq_values) > 0:
                # Iterate through the freq_values and compare with the first element
                for i, other_freq_value in enumerate(other_freq_values):
                    if other_freq_value not in first_freq_values:
                        # Save the differing freq_value to final_res
                        final_res[key]["freq_values"].append(other_freq_value)
                        final_res[key]["pout_peak_values"].append(other_pout_peak_values[i])
                        final_res[key]["pout_peaks_indices"].append(other_pout_peaks_indices[i])

                        # Assign calc_median and calc_with_ref_median when differences are found
                        # final_res[key]["calc_median"] = other_calc_median
                        # final_res[key]["calc_with_ref_median"] = other_calc_with_ref_median

                # If there are any differences, add the whole entry to compare_res
                if final_res[key]["freq_values"]:
                    compare_res[key] = data

                # If no differences, remove the key from final_res
                if not final_res[key]["freq_values"]:
                    del final_res[key]

        return compare_res, final_res

    def calculate_pout_diff(self, final_result):
        # Initialize a new object to store the pout_diffs and other data
        pout_diff_result = {}

        # Iterate over each element in final_result
        for freq_group, sides in final_result.items():
            pout_diff_result[freq_group] = {}  # Initialize the frequency group in pout_diff_result
            for side, shifts in sides.items():
                pout_diff_result[freq_group][side] = {}  # Initialize the side in pout_diff_result
                for shift, data in shifts.items():
                    # Get the pout_peak_values for this entry
                    current_pout_peaks = data['pout_peak_values']

                    # Find the max pout_peak_value from self.all_res for the corresponding freq_group and side
                    max_pout_peak = max(self.all_res[freq_group][side]['tx,verShift=0,horShift=0']['pout_peak_values'])

                    # Calculate the difference between each pout_peak_value and the max_pout_peak
                    pout_diffs = [pout_peak - max_pout_peak for pout_peak in current_pout_peaks]

                    # Store the differences and other data in the pout_diff_result structure
                    pout_diff_result[freq_group][side][shift] = {
                        'pout_diffs': pout_diffs,
                        'freq_values': data['freq_values'],  # Add freq_values
                        'pout_peak_values': data['pout_peak_values'],  # Add pout_peak_values
                        'pout_peaks_indices': data['pout_peaks_indices'],  # Add pout_peaks_indices
                        # 'calc_median': data['calc_median'],  # Add calc_median
                        # 'calc_with_ref_median': data['calc_with_ref_median']  # Add calc_with_ref_median
                    }

        return pout_diff_result  # Return the new object containing the differences and other data

    def compare_pout_results(self,pout_diff_result, pout_diff_from_mongo):
        comparison_result = {}

        # Iterate over the main keys in pout_diff_result
        for freq_key, freq_data in pout_diff_result.items():
            if freq_key in pout_diff_from_mongo:
                comparison_result[freq_key] = {}
                # Iterate over 'right' and 'left'
                for side_key, side_data in freq_data.items():
                    if side_key in pout_diff_from_mongo[freq_key]:
                        comparison_result[freq_key][side_key] = {}
                        # Iterate over each shift condition
                        for shift_key, shift_data in side_data.items():
                            if shift_key in pout_diff_from_mongo[freq_key][side_key]:
                                comparison_result[freq_key][side_key][shift_key] = {
                                    'status': 'pass',
                                }

                                # Check if pout_diff_result contains 'pout_diffs' and pout_diff_from_mongo contains max and min diffs
                                if 'pout_diffs' in shift_data:
                                    max_pout_diffs = pout_diff_from_mongo[freq_key][side_key][shift_key]['max_pout_diffs']
                                    min_pout_diffs = pout_diff_from_mongo[freq_key][side_key][shift_key]['min_pout_diffs']

                                    for pout_diff in shift_data['pout_diffs']:
                                        if abs(pout_diff) < max_pout_diffs:
                                            self.details.append(f'for {freq_key}, {side_key}, {shift_key}, pout_diff is {pout_diff} which is not in range {min_pout_diffs}-{max_pout_diffs}')
                                            comparison_result[freq_key][side_key][shift_key]['status'] = 'fail'
        return comparison_result

    def convert_numpy_to_native(self,obj):
        if isinstance(obj, dict):
            return {k: self.convert_numpy_to_native(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self.convert_numpy_to_native(i) for i in obj]
        elif isinstance(obj, np.float32) or isinstance(obj, np.float64):
            return float(obj)
        elif isinstance(obj, np.int32) or isinstance(obj, np.int64):
            return int(obj)
        return obj

    def remove_empty_entries(self, data):
        # Loop through the primary keys and retain only non-empty entries
        filtered_data = {}

        for key, value in data.items():
            if isinstance(value, dict):
                # Recursively filter nested dictionaries
                filtered_subdata = self.remove_empty_entries(value)
                # Only add non-empty filtered data
                if filtered_subdata:
                    filtered_data[key] = filtered_subdata
            else:
                # Check if this level is the target structure with 'pout_diffs' and related fields
                if (key == 'pout_diffs' and value == []) or \
                        (key == 'freq_values' and value == []) or \
                        (key == 'pout_peak_values' and value == []) or \
                        (key == 'pout_peaks_indices' and value == []):
                    # Skip this entry if all are empty lists
                    return None
                else:
                    filtered_data[key] = value
        return filtered_data

    def activate(self, id_general):
        get_file_debugger().debug(f"oscillation Test Started at {datetime.now()}! ")
        print(f"oscillation Test Started at {datetime.now()}! ")
        # play_text('oscillation Test Started')

        self.oscillationStat.set("Execution")
        self.oscillationLabel.config(bg="gold2")

        # move the engine to the working point x,y
        print(f"self.working_point: {self.working_point}")
        get_file_debugger().debug(f"self.working_point: {self.working_point}")
        self.init_time = datetime.now()
        self.my_eng.rotate_absolute(str(self.working_point[0]))
        self.my_eng.change_engine_type()
        self.my_eng.rotate_absolute(str(self.working_point[1]))
        self.my_eng.change_engine_type()
        self.create_test_duration(self.init_time)
        get_file_debugger().debug(f"self.test_duration: {self.test_duration}")

        self.init_time = datetime.now()
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        self.create_test_duration(self.init_time)
        get_file_debugger().debug(f"self.test_duration1: {self.test_duration}")

        if addr and rtt != '':
            self.init_time = datetime.now()
            self.modem_config()
            self.create_test_duration(self.init_time)
            get_file_debugger().debug(f"self.test_duration2: {self.test_duration}")
            self.init_time = datetime.now()
            self.rcvD.config_modem_tx()
            self.create_test_duration(self.init_time)
            get_file_debugger().debug(f"self.test_duration3: {self.test_duration}")
            self.init_time = datetime.now()
            self.rcvD.turn_tpc_calib(0)
            self.create_test_duration(self.init_time)
            get_file_debugger().debug(f"self.test_duration4: {self.test_duration}")
            self.init_time = datetime.now()
            self.rcvD.turn_lo_calib(0)
            self.create_test_duration(self.init_time)
            get_file_debugger().debug(f"self.test_duration5: {self.test_duration}")
            self.init_time = datetime.now()
            self.rcvD.dynamic_antenna()
            self.create_test_duration(self.init_time)
            get_file_debugger().debug(f"self.test_duration6: {self.test_duration}")
            self.init_time = datetime.now()
            self.rcvD.turn_rx_off()
            self.create_test_duration(self.init_time)
            get_file_debugger().debug(f"self.test_duration7: {self.test_duration}")
            self.id_oscillation_pwr_results = id_general

            # pdb.set_trace()
            # tx_check_current_options(self.rcvD, 'oscillation', self.iCD)
            # pdb.set_trace()

            for freq_i in self.freq_s:
                print(f'freq_i in loop is: {freq_i}')
                get_file_debugger().debug(f"freq_i in loop is: {freq_i}")
                self.init_time = datetime.now()
                reset_tester_card()
                self.create_test_duration(self.init_time)
                get_file_debugger().debug(f"freq_i in loop is: {freq_i},self.test_duration: {self.test_duration}")
                self.init_time = datetime.now()
                self.mytestercard.recover_connection()
                self.all_strck.Lmx2592FreqMsg["val"] = freq_i
                self.rcvD.send_lmx2592()
                self.create_test_duration(self.init_time)
                get_file_debugger().debug(f"freq_i in loop is: {freq_i},self.test_duration1: {self.test_duration}")
                self.init_time = datetime.now()
                self.config_tester_card(freqFrom=freq_i, freqTo=3000)
                self.create_test_duration(self.init_time)
                get_file_debugger().debug(f"freq_i in loop is: {freq_i},self.test_duration2: {self.test_duration}")

                self.init_time = datetime.now()
                self.rcvD.set_TPC(self.ref_tpc)
                if get_is_sau():
                    self.rcvD.change_tx_state(0)
                self.rcvD.change_tx_state(2)
                time.sleep(3)
                counter = 0
                counter_bool = True
                while (self.rcvD.check_tx_state()[0] or not (sum_ch_i(self.ref_tpc,"oscillation"))[0]) and counter_bool:
                    self.rcvD.set_TPC(self.ref_tpc)
                    self.rcvD.change_tx_state(2)
                    time.sleep(3)
                    self.rcvD.set_TPC(0)
                    counter = counter + 1
                    if counter == 10:
                        counter_bool = False
                        self.tx_check_arr.append('tx_is_off')
                self.rcvD.set_TPC(self.ref_tpc)
                self.create_test_duration(self.init_time)
                get_file_debugger().debug(f"freq_i in loop is: {freq_i},self.test_duration3: {self.test_duration}")

                self.bb60c.open_device()
                self.all_original_res.setdefault(str(freq_i), {})
                self.all_res.setdefault(str(freq_i), {})

                # tx,right,ver_shift changes, hor_shift[0]
                for i,val in enumerate(self.ver_shift):
                    if i == 0:
                        self.rcvD.set_TPC(self.ref_tpc)
                    else:
                        self.rcvD.set_TPC(self.measure_tpc)
                    self.rcvD.change_tx_state(1)
                    self.init_time = datetime.now()
                    self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=freq_i, verShift=self.ver_shift[i],horShift=self.hor_shift[0])
                    self.create_test_duration(self.init_time)
                    get_file_debugger().debug(f"freq_i in loop is: {freq_i},tx,right,ver_shift is {self.ver_shift[i]}, hor_shift[0] is {self.hor_shift[0]}, self.test_duration1: {self.test_duration}")
                    # taking 1st measure to calibrate the ref level
                    self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw,self.vbw, self.sweep_time)
                    # time.sleep(3)
                    # taking ref measure
                    # result = self.bb60c.peak_search()
                    # ref_level = result[1] + abs(self.ref_level_delta)
                    # self.bb60c.device_configure(self.center, self.span, ref_level, self.rbw,
                    #                             self.vbw, self.sweep_time)
                    # time.sleep(0.1)
                    # taking real measure
                    # time.sleep(1)
                    result = self.bb60c.peak_search()
                    self.bb60c.plot(
                        f'tx off,{freq_i},right,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}')
                    self.rcvD.change_tx_state(2)
                    time.sleep(0.5)
                    # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                    #                             self.sweep_time)
                    # time.sleep(0.1)
                    # taking ref measure
                    # result2 = self.bb60c.peak_search()
                    # ref_level = result2[1] + abs(self.ref_level_delta)
                    # self.bb60c.device_configure(self.center, self.span, ref_level, self.rbw,
                    #                             self.vbw, self.sweep_time)

                    result2 = self.bb60c.peak_search()
                    self.bb60c.plot(
                        f'tx on,{freq_i},right,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}')
                    result2[4][result2[4] <= max(result[4])+2] = min(result2[4])
                    bb_freqs = result2[5]
                    pout_peaks_indices2, _ = find_peaks(result2[4], height=max(result[4])+2)
                    pout_peak_values2 = result2[4][pout_peaks_indices2]
                    self.all_original_res[str(freq_i)].setdefault('right', {})[
                        f'original,tx,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}'] = {
                        'bb_pout_array': result2[4], 'bb_freqs': bb_freqs}
                    if len(pout_peaks_indices2) > 0 and len(pout_peak_values2) > 0:
                        freq_values, pout_peak_values, result_pout_peaks_indices, result_pout_peak_max, result_freq_values, result_freq_groups, result_group_indexes = \
                            self.elemenat_closer_lobs_peak(pout_peaks_indices2, bb_freqs, pout_peak_values2, result2)
                        self.all_res[str(freq_i)].setdefault('right', {})[
                            f'tx,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}'] = {
                            'pout_peak_values': result_pout_peak_max, 'freq_values': result_freq_values,
                            'pout_peaks_indices': result_pout_peaks_indices}
                    else:
                        self.all_res[str(freq_i)].setdefault('right', {})[
                            f'tx,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}'] = {
                            'pout_peak_values': [], 'freq_values': [],
                            'pout_peaks_indices': []}
                    self.bb60c.plot(
                        f'tx,{freq_i},right,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}')



                # tx,right,hor_shift changes,ver_shift[0]
                for i, val in enumerate(self.ver_shift):
                    if i == 0:
                        self.rcvD.set_TPC(self.ref_tpc)
                    else:
                        self.rcvD.set_TPC(self.measure_tpc)
                    self.rcvD.change_tx_state(1)
                    self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=freq_i, verShift=self.ver_shift[0],
                                              horShift=self.hor_shift[i])
                    # taking 1st measure to calibrate the ref level
                    self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                                                self.sweep_time)
                    # time.sleep(3)
                    # taking ref measure
                    # result = self.bb60c.peak_search()
                    # ref_level = result[1] + abs(self.ref_level_delta)
                    # self.bb60c.device_configure(self.center, self.span, ref_level, self.rbw,
                    #                             self.vbw, self.sweep_time)
                    # time.sleep(0.1)
                    # taking real measure
                    # time.sleep(1)
                    result = self.bb60c.peak_search()
                    self.bb60c.plot(
                        f'tx off,{freq_i},right,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}')
                    self.rcvD.change_tx_state(2)
                    time.sleep(0.5)
                    # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                    #                             self.sweep_time)
                    # time.sleep(0.1)
                    # taking ref measure
                    # result2 = self.bb60c.peak_search()
                    # ref_level = result2[1] + abs(self.ref_level_delta)
                    # self.bb60c.device_configure(self.center, self.span, ref_level, self.rbw,
                    #                             self.vbw, self.sweep_time)
                    result2 = self.bb60c.peak_search()
                    self.bb60c.plot(
                        f'tx on,{freq_i},right,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}')
                    result2[4][result2[4] <= max(result[4]) + 2] = min(result2[4])  # take every result in result2[4] and if its smaller then the max(result[4]) + 2 which result is for tx off
                    bb_freqs = result2[5]
                    pout_peaks_indices2, _ = find_peaks(result2[4], height=max(result[4]) + 2)
                    pout_peak_values2 = result2[4][pout_peaks_indices2]
                    self.all_original_res[str(freq_i)].setdefault('right', {})[
                        f'original,tx,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}'] = {
                        'bb_pout_array': result2[4], 'bb_freqs': bb_freqs}
                    if len(pout_peaks_indices2) > 0 and len(pout_peak_values2) > 0:
                        freq_values, pout_peak_values, result_pout_peaks_indices, result_pout_peak_max, result_freq_values, result_freq_groups, result_group_indexes = \
                            self.elemenat_closer_lobs_peak(pout_peaks_indices2, bb_freqs, pout_peak_values2, result2)
                        self.all_res[str(freq_i)].setdefault('right', {})[
                            f'tx,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}'] = {
                            'pout_peak_values': result_pout_peak_max, 'freq_values': result_freq_values,
                            'pout_peaks_indices': result_pout_peaks_indices}
                    else:
                        self.all_res[str(freq_i)].setdefault('right', {})[
                            f'tx,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}'] = {
                            'pout_peak_values': [], 'freq_values': [],
                            'pout_peaks_indices': []}
                    self.bb60c.plot(
                        f'tx,{freq_i},right,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}')


                # tx,left,ver_shift changes, hor_shift[0]
                for i, val in enumerate(self.ver_shift):
                    if i == 0:
                        self.rcvD.set_TPC(self.ref_tpc)
                    else:
                        self.rcvD.set_TPC(self.measure_tpc)
                    self.rcvD.change_tx_state(1)
                    self.rcvD.dynamic_antenna(rxtx=4, leftright=1, freq=freq_i, verShift=self.ver_shift[i],
                                              horShift=self.hor_shift[0])
                    # taking 1st measure to calibrate the ref level
                    self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                    # time.sleep(3)
                    # taking ref measure
                    # result = self.bb60c.peak_search()
                    # ref_level = result[1] + abs(self.ref_level_delta)
                    # self.bb60c.device_configure(self.center, self.span, ref_level, self.rbw,
                    #                             self.vbw, self.sweep_time)
                    # time.sleep(0.1)
                    # taking real measure
                    # time.sleep(1)
                    result = self.bb60c.peak_search()
                    self.bb60c.plot(
                        f'tx off,{freq_i},left,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}')
                    self.rcvD.change_tx_state(2)
                    time.sleep(0.5)
                    # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                    #                             self.sweep_time)
                    # time.sleep(0.1)
                    # taking ref measure
                    # result2 = self.bb60c.peak_search()
                    # ref_level = result2[1] + abs(self.ref_level_delta)
                    # self.bb60c.device_configure(self.center, self.span, ref_level, self.rbw,
                    #                             self.vbw, self.sweep_time)
                    result2 = self.bb60c.peak_search()
                    self.bb60c.plot(
                        f'tx on,{freq_i},left,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}')
                    result2[4][result2[4] <= max(result[4]) + 2] = min(result2[4])
                    bb_freqs = result2[5]
                    pout_peaks_indices2, _ = find_peaks(result2[4], height=max(result[4]) + 2)
                    pout_peak_values2 = result2[4][pout_peaks_indices2]
                    self.all_original_res[str(freq_i)].setdefault('left', {})[
                        f'original,tx,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}'] = {
                        'bb_pout_array': result2[4], 'bb_freqs': bb_freqs}
                    if len(pout_peaks_indices2) > 0 and len(pout_peak_values2) > 0:
                        freq_values, pout_peak_values, result_pout_peaks_indices, result_pout_peak_max, result_freq_values, result_freq_groups, result_group_indexes = \
                            self.elemenat_closer_lobs_peak(pout_peaks_indices2, bb_freqs, pout_peak_values2, result2)
                        self.all_res[str(freq_i)].setdefault('left', {})[
                            f'tx,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}'] = {
                            'pout_peak_values': result_pout_peak_max, 'freq_values': result_freq_values,
                            'pout_peaks_indices': result_pout_peaks_indices}
                    else:
                        self.all_res[str(freq_i)].setdefault('left', {})[
                            f'tx,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}'] = {
                            'pout_peak_values': [], 'freq_values': [],
                            'pout_peaks_indices': []}
                    self.bb60c.plot(
                        f'tx,{freq_i},left,verShift={self.ver_shift[i]},horShift={self.hor_shift[0]}')

                # tx,left,ver_shift[0], hor_shift change
                for i, val in enumerate(self.ver_shift):
                    if i == 0:
                        self.rcvD.set_TPC(self.ref_tpc)
                    else:
                        self.rcvD.set_TPC(self.measure_tpc)
                    self.rcvD.change_tx_state(1)
                    self.rcvD.dynamic_antenna(rxtx=4, leftright=1, freq=freq_i, verShift=self.ver_shift[0],
                                              horShift=self.hor_shift[i])
                    # taking 1st measure to calibrate the ref level
                    self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                                                self.sweep_time)
                    # time.sleep(3)
                    # taking ref measure
                    # result = self.bb60c.peak_search()
                    # ref_level = result[1] + abs(self.ref_level_delta)
                    # self.bb60c.device_configure(self.center, self.span, ref_level, self.rbw,
                    #                             self.vbw, self.sweep_time)
                    # time.sleep(0.1)
                    # taking real measure
                    # time.sleep(1)
                    result = self.bb60c.peak_search()
                    self.bb60c.plot(
                        f'tx off,{freq_i},left,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}')
                    self.rcvD.change_tx_state(2)
                    time.sleep(0.5)
                    # self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw,
                    #                             self.sweep_time)
                    # time.sleep(0.1)
                    # taking ref measure
                    # result2 = self.bb60c.peak_search()
                    # ref_level = result2[1] + abs(self.ref_level_delta)
                    # self.bb60c.device_configure(self.center, self.span, ref_level, self.rbw,
                    #                             self.vbw, self.sweep_time)
                    result2 = self.bb60c.peak_search()
                    self.bb60c.plot(
                        f'tx on,{freq_i},left,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}')
                    result2[4][result2[4] <= max(result[4]) + 2] = min(result2[4])
                    bb_freqs = result2[5]
                    pout_peaks_indices2, _ = find_peaks(result2[4], height=max(result[4]) + 2)
                    pout_peak_values2 = result2[4][pout_peaks_indices2]
                    self.all_original_res[str(freq_i)].setdefault('left', {})[
                        f'original,tx,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}'] = {
                        'bb_pout_array': result2[4], 'bb_freqs': bb_freqs}
                    if len(pout_peaks_indices2) > 0 and len(pout_peak_values2) > 0:
                        freq_values, pout_peak_values, result_pout_peaks_indices, result_pout_peak_max, result_freq_values, result_freq_groups, result_group_indexes = \
                            self.elemenat_closer_lobs_peak(pout_peaks_indices2, bb_freqs, pout_peak_values2, result2)
                        self.all_res[str(freq_i)].setdefault('left', {})[
                            f'tx,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}'] = {
                            'pout_peak_values': result_pout_peak_max, 'freq_values': result_freq_values,
                            'pout_peaks_indices': result_pout_peaks_indices}
                    else:
                        self.all_res[str(freq_i)].setdefault('left', {})[
                            f'tx,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}'] = {
                            'pout_peak_values': [], 'freq_values': [],
                            'pout_peaks_indices': []}
                    self.bb60c.plot(
                        f'tx,{freq_i},left,verShift={self.ver_shift[0]},horShift={self.hor_shift[i]}')
                self.bb60c.close_device()

            compare_result = {}
            final_result = {}
            print(f'self.all_res:{self.all_res}')
            get_file_debugger().debug(f"self.all_res:{self.all_res}")
            for freq_i in self.freq_s:
                all_res = self.all_res[str(freq_i)]['right']
                final_result.setdefault(str(freq_i), {})
                compare_result.setdefault(str(freq_i), {})
                compare_res, final_res = self.compare_all_with_first(all_res)
                print(f'compare_res for {freq_i}:{compare_res}')
                get_file_debugger().debug(f"compare_res for {freq_i}:{compare_res}")
                print(f'final_res for {freq_i}:{final_res}')
                get_file_debugger().debug(f"final_res for {freq_i}:{final_res}")
                compare_result[str(freq_i)]['right'] = compare_res
                final_result[str(freq_i)]['right'] = final_res
                all_res = self.all_res[str(freq_i)]['left']
                compare_res, final_res = self.compare_all_with_first(all_res)
                print(f'compare_res2 for {freq_i}:{compare_res}')
                get_file_debugger().debug(f"compare_res2 for {freq_i}:{compare_res}")
                print(f'final_res2 for {freq_i}:{final_res}')
                get_file_debugger().debug(f"final_res2 for {freq_i}:{final_res}")
                compare_result[str(freq_i)]['left'] = compare_res
                final_result[str(freq_i)]['left'] = final_res

            self.pout_diff_result = self.calculate_pout_diff(final_result)
            print(f'self.pout_diff_result:{self.pout_diff_result}')
            get_file_debugger().debug(f"self.pout_diff_result:{self.pout_diff_result}")
            result_comparison = self.compare_pout_results(self.pout_diff_result, self.parameters["tests"][13]["oscillation"]["pout_diff_result"])
            print(f'self.details:{self.details}')
            get_file_debugger().debug(f"self.details:{self.details}")
            print(f'result_comparison:{result_comparison}')
            get_file_debugger().debug(f"result_comparison:{result_comparison}")

            self.oscillation['all_res'] = self.all_res
            self.oscillation['compare_result'] = compare_result
            self.oscillation['final_result'] = final_result
            self.oscillation['pout_diff_result'] = self.pout_diff_result
            self.oscillation['result_comparison'] = result_comparison
            cleaned_all_res = self.remove_empty_entries(self.all_res)
            cleaned_compare_result = self.remove_empty_entries(compare_result)
            cleaned_final_result = self.remove_empty_entries(final_result)
            cleaned_pout_diff_result = self.remove_empty_entries(self.pout_diff_result)
            cleaned_result_comparison = self.remove_empty_entries(result_comparison)
            print(f'cleaned_all_res:{cleaned_all_res}')
            get_file_debugger().debug(f"cleaned_all_res:{cleaned_all_res}")
            print(f'cleaned_compare_result:{cleaned_compare_result}')
            get_file_debugger().debug(f"cleaned_compare_result:{cleaned_compare_result}")
            print(f'cleaned_final_result:{cleaned_final_result}')
            get_file_debugger().debug(f"cleaned_final_result:{cleaned_final_result}")
            print(f'cleaned_pout_diff_result:{cleaned_pout_diff_result}')
            get_file_debugger().debug(f"cleaned_pout_diff_result:{cleaned_pout_diff_result}")
            print(f'cleaned_result_comparison:{cleaned_result_comparison}')
            get_file_debugger().debug(f"cleaned_result_comparison:{cleaned_result_comparison}")
            self.oscillation['cleaned_all_res'] = cleaned_all_res
            self.oscillation['cleaned_compare_result'] = cleaned_compare_result
            self.oscillation['cleaned_final_result'] = cleaned_final_result
            self.oscillation['cleaned_pout_diff_result'] =cleaned_pout_diff_result
            self.oscillation['cleaned_result_comparison'] = cleaned_result_comparison
        else:
            self.details.append(f'no ping from terminal')

        if len(self.details) > 0:
            self.oscillation['status'] = "Fail"
            # self.oscillationStat.set("Fail")
            # self.oscillationLabel.config(bg="tomato")
            get_file_debugger().debug("oscillation Test Fail")
            print(f'oscillation Test Fail')
            # play_text('oscillation Test Fail')
            set_has_test_failed(True)
        else:
            self.oscillation['status'] = "Pass"
            # self.oscillationStat.set("Pass")
            # self.oscillationLabel.config(bg="pale green")
            get_file_debugger().debug(f"oscillation Test pass")
            print(f'oscillation Test pass')
            # play_text('oscillation Test pass')

        self.create_test_duration(self.whole_test_init_time)

        self.oscillation['end_date'] = self.end_time
        self.oscillation['duration'] = self.test_duration
        # self.oscillation['status'] = self.oscillationStat.get()
        self.oscillation['details'] = self.details

        col_name = self.collection_names[43]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        native_oscillation = self.convert_numpy_to_native(self.oscillation)
        mycol.insert_one(native_oscillation)

        # add test results to general_tester_data
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {
            'oscillation_test_result': {'oscillation_result': native_oscillation}}}
        mycol.update_one(myquery, newvalues)


        get_file_debugger().debug(f"Oscillation ended at {self.end_time}")
        print(f"Oscillation test duration: {self.test_duration}")
        get_file_debugger().debug(f"Oscillation test duration: {self.test_duration}")
        # play_text('e i r p Test finised')
        print(f"Oscillation test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"Oscillation test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"Oscillation test duration: {self.test_duration}")
        get_file_debugger().debug(f"Oscillation test finished at {datetime.now()} !")
        self.my_eng.close_engine()

        if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.oscillationStat.set("Pass")
            self.oscillationLabel.config(bg="pale green")
            set_has_test_failed(False)
            set_real_test_status('oscillationStatus', self.oscillationStat)
        else:
            if len(self.details) > 0:
                self.oscillationStat.set("Fail")
                self.oscillationLabel.config(bg="tomato")
            else:
                self.oscillationStat.set("Pass")
                self.oscillationLabel.config(bg="pale green")
