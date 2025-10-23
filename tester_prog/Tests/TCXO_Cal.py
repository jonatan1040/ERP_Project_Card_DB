import pdb

from scipy.signal import find_peaks

from Drivers.Spectrum_bb60c import *
from Tests.all_init import *
from Tests.commFunctions import get_params_file, saveMtdFile, get_db_collection_names, get_db_col, get_tester_db_name, \
    get_serial_number, get_id_for_db_doc, get_file_debugger, get_testercard, play_text, reset_tester_card, base_dir, \
    turn_ps_on, set_has_test_failed, set_rx_freq_offset, reset_check_ping_ext_count, get_is_sau, get_base_dir, \
    get_is_16x16, tx_check_current_options, set_real_test_status
from bb_series.examples.python.bb60c import bb60c_scpi2
from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
from datetime import datetime
from Drivers.PowerSuplyGPD import sum_ch_i, sum_ch_i_original


class tcxo_cal(allInitDefinitions):
    def __init__(self, TcxoCalStatus, tcxoCalLbl, unitSnum, product_type, hw_version, all_strck, rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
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
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.prodType = product_type
        self.rx_freq_offset = 0
        self.tx_offset_invert = 0
        self.pout = -1
        self.parameters = get_params_file()
        self.val2Dac = 0
        self.init_time = datetime.now()
        self.end_time = 0
        self.test_duration = 0
        self.unit_Freq = self.parameters["tests"][2]["tcxo_freq_cal"]["tx_freq"]
        self.rx_freq_max_limit = self.parameters["tests"][2]["tcxo_freq_cal"]["rx_freq_max_limit"]
        self.center = self.parameters["tests"][2]["bb_device_configs"][0]['center']
        self.span = self.parameters["tests"][2]["bb_device_configs"][0]['span']
        self.ref_level = self.parameters["tests"][2]["bb_device_configs"][0]['ref_level']
        self.rbw = self.parameters["tests"][2]["bb_device_configs"][0]['rbw']
        self.vbw = self.parameters["tests"][2]["bb_device_configs"][0]['vbw']
        self.sweep_time = self.parameters["tests"][2]["bb_device_configs"][0]['sweep_time']
        self.distance_between_peaks = self.parameters["tests"][13]["oscillation"]["distance_between_peaks"]
        self.diff_between_signal_to_first_side_lobs = self.parameters["tests"][2]["tcxo_freq_cal"]["diff_between_signal_to_first_side_lobs"]
        self.tx_check_arr = []
        self.start_time = 0
        self.bb60c = bb60c_scpi2('Tcxo_test_')
        self.mytestercard = get_testercard()
        im.logger.log(logging.INFO, f"TCXO Test Started at {datetime.now()}! ")
        super().__init__()

        self.tcxo_cal_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "_id": get_id_for_db_doc(),
            "clkDac val": 0,
            "tpc": 0,
            "rx_freq_offset": 0,
            "pout": 0,
            "tx_offset_invert": 0,
            "fail_spurs": [],
            "diff_between_signal_to_first_side_lobs": [],
            "status": '',
            "details": '',
        }

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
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

    def config_uut(self):
        print('enter config uut')
        get_file_debugger().debug(f"enter config uut")
        self.rcvD.disconnect_reconnect()
        self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["modType"]
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["symRate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["spreadFact"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["preIntrvl"]
        self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["codeRate"]
        self.rcvD.config_modem_tx()
        self.mytestercard.turn_on_amp_to_sa()
        if self.prodType == "Ka".lower():
            self.mytestercard.config_ka_downconverter(rfFreq=self.unit_Freq * 1e6, ifFreq=self.center)
        elif self.prodType == "Ku".lower():
            self.mytestercard.config_ku_downconverter(rfFreq=self.unit_Freq * 1e6, ifFreq=self.center)
        self.rcvD.turn_tpc_calib(0)
        self.rcvD.turn_lo_calib(0)
        self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.unit_Freq)
        self.all_strck.Lmx2592FreqMsg["val"] = self.unit_Freq
        self.rcvD.send_lmx2592()
        self.rcvD.signal_select()
        self.rcvD.set_TPC(self.tpc_val, 'tcxo')
        self.rcvD.change_tx_state(1)
        time.sleep(3)
        self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
        noise_floor_sa_results = self.bb60c.peak_search()
        noise_floor = noise_floor_sa_results[4]
        self.rcvD.set_TPC(20, 'tcxo')
        if get_is_sau():
            self.rcvD.change_tx_state(0)
        self.rcvD.change_tx_state(2)
        time.sleep(3)
        counter = 0
        counter_bool = True
        while (self.rcvD.check_tx_state()[0] or not (sum_ch_i(self.tpc_val, 'tcxo'))[0]) and counter_bool:
            self.rcvD.set_TPC(20, 'tcxo')
            self.rcvD.change_tx_state(2)
            time.sleep(3)
            self.rcvD.set_TPC(self.tpc_val, 'tcxo')
            counter = counter + 1
            if counter == 10:
                counter_bool = False
                self.tx_check_arr.append('tx_is_off')
        self.rcvD.set_TPC(self.tpc_val, 'tcxo')
        return noise_floor_sa_results

    def activate(self, id_general):
        get_file_debugger().debug(f"TCXO Test Started at {datetime.now()}! ")
        print(f"TCXO Test Started at {datetime.now()}! ")
        # play_text('T C X O Test Started')

        self.TcxoCalStatus.set("Execution")
        self.tcxocalLbl.config(bg="gold2")

        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        if addr and rtt != '':
            reset_tester_card()
            self.mytestercard.recover_connection()

            # pdb.set_trace()
            # tx_check_current_options(self.rcvD, 'tcxo', self.iCD, 'tcxo')
            # pdb.set_trace()

            self.bb60c.open_device()
            noise_floor_sa_results = self.config_uut()
            self.bb60c.plot(f'TCXO off,')
            if len(self.tx_check_arr) == 0:
                print("configure bb60c sa...")
                get_file_debugger().debug(f"configure bb60c sa...")
                time.sleep(0.5)
                self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
                time.sleep(2.5)
                print(f'self.tpc_val2:{self.tpc_val}')
                get_file_debugger().debug(f"self.tpc_val2:{self.tpc_val}")
                sa_results = self.bb60c.peak_search()
                print(f'tcxo sa_results:{sa_results}')
                get_file_debugger().debug(f"tcxo sa_results:{sa_results}")
                self.pout = sa_results[1]
                print(f'self.pout:{self.pout}')
                im.logger.log(logging.INFO, f"tcxo rx freq pout is {self.pout}")
                get_file_debugger().debug(f"self.pout:{self.pout}")
                self.bb60c.plot(f'TCXO pout for freq {str(self.unit_Freq)}')
                # self.bb60c.close_device()
                if sa_results[1] < get_params_file()["tests"][2]["tcxo_freq_cal"]["sa_min_limit"]:
                    # tkinter.messagebox.showwarning(title="Automation Warning",
                    #                                message=f"TCXO - sa result is under {get_params_file()['tests'][2]['tcxo_freq_cal']['sa_min_limit']} cretiria,sa result is:{sa_results[1]} please check system")
                    self.status.append(f'sa result is under {get_params_file()["tests"][2]["tcxo_freq_cal"]["sa_min_limit"]},sa result is:{sa_results[1]}')
                    print(f'sa result is under {get_params_file()["tests"][2]["tcxo_freq_cal"]["sa_min_limit"]},sa result is:{sa_results[1]}')
                    get_file_debugger().debug(f'sa result is under {get_params_file()["tests"][2]["tcxo_freq_cal"]["sa_min_limit"]},sa result is:{sa_results[1]}')
                print(f"sa_results[0]: {sa_results[0]}")
                get_file_debugger().debug(f"sa_results[0]: {sa_results[0]}")
                print(f"sa_results: {sa_results}")
                get_file_debugger().debug(f"sa_results: {sa_results}")
                print(f"self.center: {self.center}")
                get_file_debugger().debug(f"self.center: {self.center}")
                tcxo_res = round(float(self.center - (sa_results[0])), 2)
                print(f"tcxo_res: {tcxo_res}")
                get_file_debugger().debug(f"tcxo_res: {tcxo_res}")
                # if self.center < sa_results[0]:
                #     self.rx_freq_offset = round(float(sa_results[0] - self.center), 2)
                # elif self.center >= sa_results[0]:
                self.rx_freq_offset = round(float(self.center - (sa_results[0])), 2)

                # check for Spurious
                sa_results[4][sa_results[4] <= max(noise_floor_sa_results[4]) + 2] = min(sa_results[4])
                bb_freqs = sa_results[5]
                pout_peaks_indices2, _ = find_peaks(sa_results[4], height=max(noise_floor_sa_results[4]) + 2)
                pout_peak_values2 = sa_results[4][pout_peaks_indices2]

                start_freq = self.center - 160e3
                stop_freq = self.center + 186e3
                import copy
                bb_freqs2 = np.array(bb_freqs)
                sa_results2 = copy.deepcopy(sa_results)
                sa_results2[4] = np.array(sa_results[4])
                freq_mask = (bb_freqs2 >= start_freq) & (bb_freqs2 <= stop_freq)
                sa_results2[4][freq_mask] = np.min(sa_results2[4])

                filename = self.bb60c.get_filename()
                name = f'Spurious.png'
                plt.plot(bb_freqs2, sa_results2[4])
                name2 = pathlib.Path(filename, name).as_posix()
                print(f'name2:{name2}')
                # get_file_debugger().debug(f'name2:{name2}')
                plt.savefig(name2)
                plt.clf()

                pout_peaks_indices3, _ = find_peaks(sa_results2[4], height=np.min(sa_results2[4]))
                pout_peak_values3 = sa_results2[4][pout_peaks_indices3]

                # save only max 2 points - highest Spurious
                # do we want all Spurious valuse or just the bigest 2 (not by place _check they are the side lobs or something) just by their pout value)??????????????????
                top2_idx = np.argsort(pout_peak_values3)[-2:]
                pout_peaks_indices4 = pout_peaks_indices3[top2_idx]
                pout_peak_values4 = pout_peak_values3[top2_idx]
                print("Top 2 peak indices:", pout_peaks_indices4)
                print("Top 2 peak values:", pout_peak_values4)

                for index in pout_peaks_indices3:
                    if self.pout - sa_results2[4][index] <= self.diff_between_signal_to_first_side_lobs:
                        obj = {
                            'pout': float(sa_results2[4][index]),
                            'freq': float(bb_freqs2[index]),
                            'index': int(index),
                            'diff_pout_from_spur': float(self.pout - sa_results2[4][index])
                        }
                        self.tcxo_cal_dict['fail_spurs'].append(obj)
                    obj2 = {
                        'pout': float(sa_results2[4][index]),
                        'freq': float(bb_freqs2[index]),
                        'index': int(index),
                        'diff_pout_from_spur': float(self.pout - sa_results2[4][index])
                    }
                    self.tcxo_cal_dict['diff_between_signal_to_first_side_lobs'].append(obj2)

                # pout_peak_values3 or pout_peak_values4 ??????????????????
                if len(self.tcxo_cal_dict['fail_spurs']) > 0:
                    print(f"{len(pout_peak_values3)} Spurious found. {self.tcxo_cal_dict['fail_spurs']}")
                    get_file_debugger().debug(f"{len(pout_peak_values3)} Spurious found. {self.tcxo_cal_dict['fail_spurs']}")
                    # tkinter.messagebox.showwarning(title="Automation Warning",
                    #                                message=f"{len(pout_peak_values3)} Spurious found. {self.tcxo_cal_dict['fail_spurs']}")
                    im.logger.log(logging.INFO, f"{len(pout_peak_values3)} Spurious found. {self.tcxo_cal_dict['fail_spurs']}")
                    # self.status.append(
                    #     f"{len(pout_peak_values3)} Spurious found. {self.tcxo_cal_dict['fail_spurs']}")
                else:
                    print(f'no Spurious found')
                    get_file_debugger().debug(f"no Spurious found")
                self.bb60c.close_device()

                if get_is_sau():
                    set_rx_freq_offset(20000)
                else:
                    set_rx_freq_offset(self.rx_freq_offset)
                if abs(self.rx_freq_offset) > self.rx_freq_max_limit:
                    self.status.append(
                        f'self.rx_freq_offset is {self.rx_freq_offset},should be less then {self.rx_freq_max_limit}')
                print(f"self.rx_freq_offset: {self.rx_freq_offset}")
                im.logger.log(logging.INFO, f"tcxo rx freq offset is {self.rx_freq_offset}")
                get_file_debugger().debug(
                    f"self.rx_freq_offset1 is {self.rx_freq_offset},should be less then {self.rx_freq_max_limit}")

                # change params in mtd2 file
                mtd_to_burn = "2"
                extention_type = get_params_file()["paths"]["mtd2_extention"]
                db3 = MongoConn_mtd(mtd_to_burn, extention_type)
                if get_is_sau():
                    kwargs = {"dac_val": self.val2Dac, "rx_freq_offset": 20000,"tx_offset_invert": self.tx_offset_invert}
                else:
                    kwargs = {"dac_val": self.val2Dac, "rx_freq_offset": self.rx_freq_offset,"tx_offset_invert": self.tx_offset_invert}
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
                        burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                        print('mtd2 was changed and burn to terminal')
                        get_file_debugger().debug(f'mtd2 was changed and burn to terminal')
                except:
                    self.status.append("burn mtd2 failed")
                    print("burn mtd2 failed")
                    get_file_debugger().debug(f"burn mtd2 failed")

                turn_ps_on(0)
                time.sleep(2)
                turn_ps_on()
                from Drivers.test import CheckSwHwPicRegs
                CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
                reset_check_ping_ext_count()
                [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                if addr and rtt == '':
                    self.status.append(f'could not ping to terminal in tcxo after mtd2 burn')
                    get_file_debugger().debug(f"could not ping to terminal in tcxo after mtd2 burn")
            else:
                self.status.append(f'tx check did not pass at test tcxo, tx is off')
                get_file_debugger().debug(f"tx check did not pass at test tcxo, tx is off")
        else:
            self.status.append(f'could not ping to terminal in tcxo test start')
            get_file_debugger().debug(f"could not ping to terminal in tcxo test start")

        if get_is_sau():
            self.rcvD.change_tx_state(0)
        else:
            self.rcvD.change_tx_state(1)
        if len(self.status) == 0:
            # self.TcxoCalStatus.set("Pass")
            # self.tcxocalLbl.config(bg="pale green")
            self.tcxo_cal_dict["status"] = 'Pass'
            # play_text('t c x o Test pass')
            get_file_debugger().debug(f"tcxo Test pass")
        else:
            # self.TcxoCalStatus.set("Fail")
            # self.tcxocalLbl.config(bg="tomato")
            for index, element in enumerate(self.tx_check_arr):
                if element == 'tx_is_off':
                    self.status.append(
                        f'the tx check array is {self.tx_check_arr} and in index: {index},we got value of: {element}')
            self.tcxo_cal_dict["status"] = 'Fail'
            set_has_test_failed(True)
            # play_text('t c x o Test fail')
            get_file_debugger().debug(f"tcxo Test pass")
        self.create_test_duration()
        self.tcxo_cal_dict['end_date'] = self.end_time
        self.tcxo_cal_dict['duration'] = self.test_duration
        self.tcxo_cal_dict['clkDac val'] = float(self.val2Dac)
        self.tcxo_cal_dict['tpc'] = self.tpc_val
        self.tcxo_cal_dict['rx_freq_offset'] = self.rx_freq_offset
        self.tcxo_cal_dict['pout'] = float(self.pout)
        self.tcxo_cal_dict['tx_offset_invert'] = self.tx_offset_invert
        self.tcxo_cal_dict['details'] = self.status

        # save to db
        col_name = self.collection_names[17]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.tcxo_cal_dict)

        # add test results to general_tester_data
        myquery = {"_id": id_general}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'tcxo_test_result': {'tcxo_result': self.tcxo_cal_dict}}}
        mycol.update_one(myquery, newvalues)

        get_file_debugger().debug(f"tcxo ended at {self.end_time}")
        print(f"tcxo test duration: {self.test_duration}")
        get_file_debugger().debug(f"tcxo test duration: {self.test_duration}")
        # play_text('t c x o Test finished')
        print(f"tcxo test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"tcxo test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"tcxo test duration: {self.test_duration}")
        get_file_debugger().debug(f"tcxo test finished at {datetime.now()} !")
        if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.TcxoCalStatus.set("Pass")
            self.tcxocalLbl.config(bg="pale green")
            set_has_test_failed(False)
            set_real_test_status('TcxoCalStatus', self.TcxoCalStatus)
        else:
            if len(self.status) == 0:
                self.tcxocalLbl.config(bg="pale green")
                self.TcxoCalStatus.set("Pass")
            else:
                self.tcxocalLbl.config(bg="tomato")
                self.TcxoCalStatus.set("Fail")