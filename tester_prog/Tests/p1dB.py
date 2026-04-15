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


class p1db(allInitDefinitions):
    def __init__(self, unitSnum, stOrDy, p1dbStat, p1dbLbl, product_type, hw_version, all_strck, rcvD, is_p1db_active):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.pout_anoki = {}
        self.mtd_pout_anoki = {}
        self.p1db_selected_tpc = []
        self.p1db_freq_with_selected_tpc = {}
        self.mtd_p1db_selected_tpc = []
        self.pout_sa = {}
        self.mtd_pout_sa = {}
        self.pout_sa_for_sau_ka = {}
        self.pout_anoki_for_sau_ka = {}
        self.all_p1db_pwr_results_dict = {}
        self.all_freq_sa_res = {}
        self.id_p1db_pwr_results = None
        self.tpc_table_size = 0
        if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_KU_DYNAMIC)
        elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_is_sau() == False and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_KU_STATIC)
        elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_KA_DYNAMIC)
        elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_is_sau() == False and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_KA_STATIC)
        elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_SAU_KA_DYNAMIC)
        elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_SAU_KU_DYNAMIC)
        elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == True:
            self.tpc_table_size = len(self.iCD.TPC_VEC_16x16_KU_DYNAMIC)
        self.tpc_values = list(range(self.tpc_table_size))
        # pdb.set_trace()
        self.unitSnum = unitSnum.get()
        self.stOrDy = stOrDy
        self.p1dbStat = p1dbStat
        self.p1dbLabel = p1dbLbl
        self.hwVersion = hw_version
        self.parameters = get_params_file()
        self.file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
        self.file_name = str(self.file_name).replace('{num}', '2')
        self.file = pathlib.Path(pathlib.Path(get_base_dir(), self.parameters["paths"]["mtd_download"]).parent,
                                 self.file_name + self.parameters['paths']['mtd2_extention'])
        self.delta = self.parameters["tests"][4]["p1db"]["p1db_selected_slope"]
        self.p1db_freqs = []
        self.p1db_Rftemp = []
        self.mtd_p1db_freqs = []
        self.mtd_p1db_Rftemp = []
        self.prodType = get_product_type()
        self.antena_type = get_static_or_dynamic()
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.freq_s = self.parameters["tests"][4]["p1db"]["freq_tested"]
        priority = [13750, 14000, 14500]
        self.freq_s = priority + [f for f in self.freq_s if f not in priority]
        self.bb_device_configs = self.parameters["tests"][4]["p1db"]["bb_device_configs"][0]
        self.center = self.bb_device_configs['center']
        self.span = self.bb_device_configs['span']
        self.ref_level = self.bb_device_configs['ref_level']
        self.ref_level_delta = self.bb_device_configs['ref_level_delta']
        self.rbw = self.bb_device_configs['rbw']
        self.vbw = self.bb_device_configs['vbw']
        self.sweep_time = self.bb_device_configs['sweep_time']
        self.stop_thread = False
        self.status = []
        self.tpc_slope = self.parameters["tests"][4]["p1db"]["tpc_slope"]
        self.bb60c = bb60c_scpi2('P1db_test_')
        self.my_eng = MyStepEngine("azimuth")
        if is_p1db_active:
            self.working_point = [0,0]
        else:
            self.working_point = get_working_point() #[0,1] get_working_point()
        print(f"self.working_point p1db: {self.working_point}")
        get_file_debugger().debug(f"self.working_point p1db: {self.working_point}")
        print(f"self.working_point type p1db: {type(self.working_point)}")
        get_file_debugger().debug(f"self.working_point type p1db: {type(self.working_point)}")
        self.min_tpc = self.parameters["tests"][4]["p1db"]["min_tpc"]
        self.max_tpc = self.parameters["tests"][4]["p1db"]["max_tpc"]
        self.tpc_val = 20
        self.get_rf_temp = 0
        self.tx_check_arr = []
        self.mytestercard = get_testercard()
        self.rftemp_max = self.parameters["tests"][4]["p1db"]["rftemp_max"]
        self.rftemp_min = self.parameters["tests"][4]["p1db"]["rftemp_min"]
        self.init_time = datetime.now()
        self.init_time_from_test_start = datetime.now()
        im.logger.log(logging.INFO, f"p1db test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.p1db_sat = []
        self.p1db_pout_in_wp = []
        self.count_fails = 0
        self.p1db_counts = 0
        self.sat_result_close_to_limit = {}
        self.pout_in_wp_result_close_to_limit = {}
        self.is_p1db_active = is_p1db_active
        self.freq_calib = {}

        self.p1db_pwr_results_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "_id": 0,
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "frequency": 0,
            "tpc_values": 0,
            "pout_sa": 0,
            "pout_anoki": 0,
            "all_data": {},
            "running_cycle": self.p1db_counts,
            "mtd_p1db_freqs": 0,
            "mtd_p1db_selected_tpc": 0,
            "mtd_p1db_Rftemp": 0,
            "mtd_pout_sa": 0,
            "mtd_pout_anoki": 0,
            "status": '',
            "details": ''
        }

        self.p1db_dict = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "p1db_freqs": 0,
            "p1db_selected_tpc": 0,
            "p1db_sat": 0,
            "p1db_pout_in_wp": 0,
            "p1db_Rftemp": 0,
            "running_cycle": self.p1db_counts,
            "status": '',
            "details": ''
        }
        super().__init__()

    def reset_params(self, unitSnum, stOrDy, p1dbStat, p1dbLbl, hw_version, all_strck, rcvD, is_p1db_active):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.pout_anoki = {}
        self.mtd_pout_anoki = {}
        self.p1db_selected_tpc = []
        self.p1db_freq_with_selected_tpc = {}
        self.mtd_p1db_selected_tpc = []
        self.pout_sa = {}
        self.mtd_pout_sa = {}
        self.pout_sa_for_sau_ka = {}
        self.pout_anoki_for_sau_ka = {}
        self.all_p1db_pwr_results_dict = {}
        self.all_freq_sa_res = {}
        self.id_p1db_pwr_results = None
        self.tpc_table_size = 0
        if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_KU_DYNAMIC)
        elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' and get_is_sau() == False and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_KU_STATIC)
        elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_KA_DYNAMIC)
        elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'static' and get_is_sau() == False and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_KA_STATIC)
        elif get_product_type().lower() == 'ka' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_SAU_KA_DYNAMIC)
        elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
            self.tpc_table_size = len(self.iCD.TPC_VEC_SAU_KU_DYNAMIC)
        elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == True:
            self.tpc_table_size = len(self.iCD.TPC_VEC_16x16_KU_DYNAMIC)
        self.tpc_values = list(range(self.tpc_table_size))
        # pdb.set_trace()
        self.unitSnum = unitSnum
        self.stOrDy = stOrDy
        self.p1dbStat = p1dbStat
        self.p1dbLabel = p1dbLbl
        self.hwVersion = hw_version
        self.parameters = get_params_file()
        self.file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
        self.file_name = str(self.file_name).replace('{num}', '2')
        self.file = pathlib.Path(pathlib.Path(get_base_dir(), self.parameters["paths"]["mtd_download"]).parent,
                                 self.file_name + self.parameters['paths']['mtd2_extention'])
        self.delta = self.parameters["tests"][4]["p1db"]["p1db_selected_slope"]
        self.p1db_freqs = []
        self.p1db_Rftemp = []
        self.mtd_p1db_freqs = []
        self.mtd_p1db_Rftemp = []
        self.prodType = get_product_type()
        self.antena_type = get_static_or_dynamic()
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.freq_s = self.parameters["tests"][4]["p1db"]["freq_tested"]
        priority = [13750, 14000, 14500]
        self.freq_s = priority + [f for f in self.freq_s if f not in priority]
        self.bb_device_configs = self.parameters["tests"][4]["p1db"]["bb_device_configs"][0]
        self.center = self.bb_device_configs['center']
        self.span = self.bb_device_configs['span']
        self.ref_level = self.bb_device_configs['ref_level']
        self.ref_level_delta = self.bb_device_configs['ref_level_delta']
        self.rbw = self.bb_device_configs['rbw']
        self.vbw = self.bb_device_configs['vbw']
        self.sweep_time = self.bb_device_configs['sweep_time']
        self.stop_thread = False
        self.status = []
        self.tpc_slope = self.parameters["tests"][4]["p1db"]["tpc_slope"]
        self.bb60c = bb60c_scpi2('P1db_test_')
        self.my_eng = MyStepEngine("azimuth")
        if is_p1db_active:
            self.working_point = [0, 0]
        else:
            self.working_point = get_working_point()  # [0,1] get_working_point()
        print(f"self.working_point p1db: {self.working_point}")
        get_file_debugger().debug(f"self.working_point p1db: {self.working_point}")
        print(f"self.working_point type p1db: {type(self.working_point)}")
        get_file_debugger().debug(f"self.working_point type p1db: {type(self.working_point)}")
        self.min_tpc = self.parameters["tests"][4]["p1db"]["min_tpc"]
        self.max_tpc = self.parameters["tests"][4]["p1db"]["max_tpc"]
        self.tpc_val = 20
        self.get_rf_temp = 0
        self.tx_check_arr = []
        self.mytestercard = get_testercard()
        self.rftemp_max = self.parameters["tests"][4]["p1db"]["rftemp_max"]
        self.rftemp_min = self.parameters["tests"][4]["p1db"]["rftemp_min"]
        self.init_time = datetime.now()
        self.init_time_from_test_start = datetime.now()
        im.logger.log(logging.INFO, f"p1db test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.p1db_sat = []
        self.p1db_pout_in_wp = []
        self.count_fails = 0
        self.sat_result_close_to_limit = {}
        self.pout_in_wp_result_close_to_limit = {}
        self.is_p1db_active = is_p1db_active
        self.freq_calib = {}

        self.p1db_pwr_results_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "_id": 0,
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "frequency": 0,
            "tpc_values": 0,
            "pout_sa": 0,
            "pout_anoki": 0,
            "all_data": {},
            "running_cycle": self.p1db_counts,
            "mtd_p1db_freqs": 0,
            "mtd_p1db_selected_tpc": 0,
            "mtd_p1db_Rftemp": 0,
            "mtd_pout_sa": 0,
            "mtd_pout_anoki": 0,
            "status": '',
            "details": ''
        }

        self.p1db_dict = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "p1db_freqs": 0,
            "p1db_selected_tpc": 0,
            "p1db_sat": 0,
            "p1db_pout_in_wp": 0,
            "p1db_Rftemp": 0,
            "running_cycle": self.p1db_counts,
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

    def get_sa_and_temp_results(self, tpc_arr, freq):  # ([0,1,2,3...],13750)
        p1db_selected_tpc = None
        raw_sa_res_arr = []
        rf_temp_arr = []
        stop = 0
        print(f'tpc_arr:{tpc_arr}')
        get_file_debugger().debug(f"tpc_arr:{tpc_arr}")
        print(f'freq:{freq}')
        get_file_debugger().debug(f"freq:{freq}")

        self.bb60c.open_device()
        self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
        # pdb.set_trace()
        # sa_results = {}
        delta = 0
        for id, val in enumerate(tpc_arr):
            print(f'tpc_arr1:{tpc_arr}')
            get_file_debugger().debug(f"tpc_arr1:{tpc_arr}")

            self.rcvD.set_TPC(val)
            print(f'val1:{val}')
            get_file_debugger().debug(f"val1:{val}")
            # sa_res = []
            # for x in range(20):
            #     sa_res_ex = self.bb60c.peak_search()
            #     print(f'sa_res_ex:{sa_res_ex[1]}')
            #     get_file_debugger().debug(f"sa_res_ex:{sa_res_ex[1]}")
            #     sa_res.append(sa_res_ex[1])
            # sa_results[val] = sa_res

            im.logger.log(logging.INFO, f"tpc is {val} in freq {freq}")

            if stop < 15:
                self.all_strck.PICReadWriteMsg["cmd"] = 1
                self.all_strck.PICReadWriteMsg["addr"] = 8
                self.all_strck.PICReadWriteMsg["data"] = 0
                time.sleep(1)
                self.get_rf_temp = self.rcvD.get_PICReadWriteMsg()[3]

                counter = 0
                while self.get_rf_temp >= 100 and counter < 10:
                    get_file_debugger().debug(f"problematic measure:{self.get_rf_temp}")
                    self.get_rf_temp = self.rcvD.get_PICReadWriteMsg()[3]
                    counter = counter+1
                    # get_file_debugger().debug(f"counter:{counter}")
                get_file_debugger().debug(f"final counter LEIA :{counter}")
                print(f"self.get_rf_temp is in {self.get_rf_temp}")
                get_file_debugger().debug(f"self.get_rf_temp is in {self.get_rf_temp}")
                if self.get_rf_temp >= 100:
                    self.status.append(
                        f'for tpc {val} temp from reg 8 was above the limit, temp measure is:{self.get_rf_temp} with counter times: {counter}')
                    self.count_fails = self.count_fails + 1

                rf_temp_arr.append(self.get_rf_temp)
                sa_res = self.bb60c.peak_search()
                # if get_is_16x16() and freq == 14000:
                self.bb60c.device_configure(self.center, self.span, sa_res[1] + abs(self.ref_level_delta), self.rbw, self.vbw, self.sweep_time)
                time.sleep(0.1)
                sa_res = self.bb60c.peak_search()
                print(f'sa_res max:{sa_res[1]}')
                get_file_debugger().debug(f"sa_res max:{sa_res[1]}")
                # check_again=0
                # while abs(sa_res[1] - sa_res[3]) > 2.5 and check_again<3:
                #     sa_res = self.bb60c.peak_search()
                #     check_again = check_again + 1
                # if abs(sa_res[1] - sa_res[3]) > 2.5:
                #     self.status.append(f'for tpc {val} peak search min to max values > 2.5, sa_res[1] is:{sa_res[1]}, sa_res[3] is:{sa_res[3]} and their abs(sa_res[1] - sa_res[3]) > {abs(sa_res[1] - sa_res[3])}')
                #     self.count_fails = self.count_fails + 1
                print(f'p1db_result2:{sa_res}')
                get_file_debugger().debug(f"p1db_result2:{sa_res}")
                print(f'p1db_result[1]2:{sa_res[1]}')
                get_file_debugger().debug(f"p1db_result[1]2:{sa_res[1]}")

                raw_sa_res_arr.append(float(sa_res[1]))
                print(f'sa_res:{sa_res}')
                get_file_debugger().debug(f"sa_res:{sa_res}")
                print(f'raw_sa_res_arr:{raw_sa_res_arr}')
                get_file_debugger().debug(f"raw_sa_res_arr:{raw_sa_res_arr}")

                self.bb60c.plot(f'tpc is {val},freq is {freq},ref level is {sa_res[1] + abs(self.ref_level_delta)}')
                #get_file_debugger().debug(f"Before break point Yevgeny at {datetime.now()}!  id {id}")
                #print(f"Before break point Yevgeny at {datetime.now()}!  id {id}")
                #im.logger.log(logging.INFO, f"Before break point Yevgeny at {self.init_time}! id {id} ")
                #pdb.set_trace()
                if id > 0:
                    delta = (raw_sa_res_arr[id] - raw_sa_res_arr[id - 1])
                    print(f'delta:{delta}')
                    get_file_debugger().debug(f"delta:{delta}")
                    if delta > 0:
                        p1db_selected_tpc = None
                    if abs(delta) > 1:
                        self.count_fails = self.count_fails + 1
                        print(f'self.count_fails:{self.count_fails}')
                        get_file_debugger().debug(f"self.count_fails:{self.count_fails}")
                        self.status.append(f'{delta} is bigger then 1 between point {id} and point {id-1} with results for {id} is:{raw_sa_res_arr[id]} and for {id-1} is: {raw_sa_res_arr[id - 1]}')
                    if 0 > delta <= self.delta:
                        print(f'self.delta:{self.delta}')
                        get_file_debugger().debug(f"self.delta:{self.delta}")
                        stop = stop + 1
                        if p1db_selected_tpc is None:
                            p1db_selected_tpc = val
                            print(f'p1db_selected_tpc:{p1db_selected_tpc}')
                            get_file_debugger().debug(f"p1db_selected_tpc:{p1db_selected_tpc}")
                            print(f'val:{val}')
                            get_file_debugger().debug(f"val:{val}")
            else:
                rf_temp_arr.append(self.get_rf_temp)
                print(f"self.get_rf_temp is {self.get_rf_temp}")
                get_file_debugger().debug(f"self.get_rf_temp is {self.get_rf_temp}")
                print(f"rf_temp_arr is {rf_temp_arr}")
                get_file_debugger().debug(f"rf_temp_arr is {rf_temp_arr}")
                print(f"stop is {stop}")
                get_file_debugger().debug(f"stop is {stop}")
                print(f"tpc_arr is {tpc_arr}")
                get_file_debugger().debug(f"tpc_arr is {tpc_arr}")
                print(f"freq is {freq}")
                get_file_debugger().debug(f"freq is {freq}")
                print(f"val is {val}")
                get_file_debugger().debug(f"val is {val}")
                print(f"type(raw_sa_res_arr[0]) is {type(raw_sa_res_arr[0])}")
                get_file_debugger().debug(f"type(raw_sa_res_arr[0]) is {type(raw_sa_res_arr[0])}")
                # print(f"type(raw_sa_res_arr[id-1][1]) is {type(raw_sa_res_arr[id - 1])}")
                # get_file_debugger().debug(f"(raw_sa_res_arr[id-1][1]) is {(raw_sa_res_arr[id - 1])}")
                print(f'delta2:{delta}')
                get_file_debugger().debug(f"delta2:{delta}")
                # raw_sa_res_arr.append(raw_sa_res_arr[id - 1] + delta)
            # print(f"Before break point Yevgeny")

        # get_file_debugger().debug(f"sa_results:{sa_results}")
        self.bb60c.close_device()

        print(f'p1db_selected_tpc:{p1db_selected_tpc}')
        get_file_debugger().debug(f"p1db_selected_tpc:{p1db_selected_tpc}")
        print(f'raw_sa_res_arr before change:{raw_sa_res_arr}')
        get_file_debugger().debug(f"raw_sa_res_arr before change:{raw_sa_res_arr}")
        if freq not in [13750, 14500]:
            raw_sa_res_arr = self.linear_regression_and_extrapolation_arr(raw_sa_res_arr)
        print(f'raw_sa_res_arr after change:{raw_sa_res_arr}')
        get_file_debugger().debug(f"raw_sa_res_arr after change:{raw_sa_res_arr}")
        print(f'tpc_arr:{tpc_arr}')
        get_file_debugger().debug(f"tpc_arr:{tpc_arr}")
        print(f'freq:{freq}')
        get_file_debugger().debug(f"freq2:{freq}")
        print(f'rf_temp_arr:{rf_temp_arr}')
        get_file_debugger().debug(f"rf_temp_arr:{rf_temp_arr}")
        return p1db_selected_tpc, raw_sa_res_arr, tpc_arr, freq, rf_temp_arr

    def linear_regression_and_extrapolation_arr(self,arr):
        import numpy as np
        import matplotlib.pyplot as plt
        from scipy import stats

        # Select the last 5 points to fit the linear model
        x_last = np.arange(len(arr) - 5, len(arr))
        y_last = arr[-5:]

        # Perform linear regression on the last 5 points
        slope, intercept, r_value, p_value, std_err = stats.linregress(x_last, y_last)

        # Generate the next 15 x values
        x_extended = np.arange(len(arr), self.tpc_table_size)
        # Extrapolate the y values using the linear regression model
        y_extended = slope * x_extended + intercept

        # Combine the original and extrapolated data for plotting
        x_combined = np.concatenate((np.arange(self.tpc_table_size), x_extended))
        y_combined = np.concatenate((arr, y_extended))

        # Print the extended array
        extended_array = np.concatenate((arr, y_extended))
        print("Extended array:", extended_array)
        return [float(x) for x in extended_array]

    def create_sa_res_for_all_freqs(self):
        for freq_i in self.freq_s:
            freq_delta_at_tpc_zero = None
            print(f"len(self.all_freq_sa_res[{str(freq_i)}]['raw_sa_res_arr']):{len(self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr'])}")
            get_file_debugger().debug(f"len(self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr']:{len(self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr'])}")
            if len(self.all_freq_sa_res[str(freq_i)]["raw_sa_res_arr"]) == 1:
                for id, val in enumerate(self.all_freq_sa_res["14000"]["raw_sa_res_arr"]):
                    print(
                        f"self.all_freq_sa_res[{str(freq_i)}]['raw_sa_res_arr']222:{self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr']}")
                    get_file_debugger().debug(
                        f"self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr']222:{self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr']}")
                    if id == 0:
                        print(
                            f"freq_delta_at_tpc_zero:{freq_delta_at_tpc_zero}")
                        get_file_debugger().debug(
                            f"freq_delta_at_tpc_zero:{freq_delta_at_tpc_zero}")
                        freq_delta_at_tpc_zero = val - self.all_freq_sa_res[str(freq_i)]["raw_sa_res_arr"][id]
                        self.all_freq_sa_res[str(freq_i)]["new_sa_res_arr"].append(self.all_freq_sa_res[str(freq_i)]["raw_sa_res_arr"][id])
                    elif id > 0 and freq_delta_at_tpc_zero is not None:
                        print(
                            f"self.all_freq_sa_res[{str(freq_i)}]['raw_sa_res_arr']2:{self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr']}")
                        get_file_debugger().debug(
                            f"self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr']2:{self.all_freq_sa_res[str(freq_i)]['raw_sa_res_arr']}")
                        print(f"id:{id}")
                        get_file_debugger().debug(f"id:{id}")
                        print(f"freq_delta_at_tpc_zero2:{freq_delta_at_tpc_zero}")
                        get_file_debugger().debug(f"freq_delta_at_tpc_zero2:{freq_delta_at_tpc_zero}")
                        print(f"val:{val}")
                        get_file_debugger().debug(f"val:{val}")
                        self.all_freq_sa_res[str(freq_i)]["new_sa_res_arr"].append(val - freq_delta_at_tpc_zero)
            else:
                self.all_freq_sa_res[str(freq_i)]["new_sa_res_arr"] = self.all_freq_sa_res[str(freq_i)]["raw_sa_res_arr"]

    def adding_calib_to_all_freqs(self):
        for freq_i in self.freq_s:
            self.freq_calib[str(freq_i)] = find_calib(freq_i)
            for id,val in enumerate(self.all_freq_sa_res[str(freq_i)]["new_sa_res_arr"]):
                self.all_freq_sa_res[str(freq_i)]["sa_with_calib"].append(val + self.freq_calib[str(freq_i)])

    def modem_config(self):
        self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["modType"]
        self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["symRate"]
        self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["spreadFact"]
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["preIntrvl"]
        self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["codeRate"]

    def create_test_duration(self, init_time):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def get_p1db_selected_tpc_arr(self):
        for freq_i in self.freq_s:
            pout_sa_inside = []
            pout_anoki_inside = []
            p1db_selected_tpc_inside = None
            p1db_selected_tpc_inside2 = []
            for id, val in enumerate(self.all_freq_sa_res[str(freq_i)]["sa_with_calib"]):
                if id > 0:
                    delta = (self.all_freq_sa_res[str(freq_i)]["sa_with_calib"][id] - self.all_freq_sa_res[str(freq_i)]["sa_with_calib"][id - 1])
                    if delta > 0 and p1db_selected_tpc_inside is not None:
                        print(f"before self.all_freq_sa_res[{str(freq_i)}][p1db_selected_tpc]:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        get_file_debugger().debug(f"before self.all_freq_sa_res[{str(freq_i)}][p1db_selected_tpc]:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        print(f"before self.all_freq_sa_res[freq_i]['p1db_selected_tpc']:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        get_file_debugger().debug(f"before self.all_freq_sa_res[freq_i]['p1db_selected_tpc']:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        print(f"before self.all_freq_sa_res[freq_i]:{self.all_freq_sa_res[str(freq_i)]}")
                        get_file_debugger().debug(f"before self.all_freq_sa_res[freq_i]:{self.all_freq_sa_res[str(freq_i)]}")
                        p1db_selected_tpc_inside2.pop()
                        print(f"after self.all_freq_sa_res[{str(freq_i)}][p1db_selected_tpc]:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        get_file_debugger().debug(f"after self.all_freq_sa_res[{str(freq_i)}][p1db_selected_tpc]:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        p1db_selected_tpc_inside = None
                    pout_sa_inside.append(round(delta, 2))
                    pout_anoki_inside.append(0)
                    print(f'delta is:{delta}')
                    get_file_debugger().debug(f"delta is:{delta}")
                    get_file_debugger().debug(f"pout_sa_inside:{pout_sa_inside}")
                    if 0 > delta <= self.delta:
                        print(f'self.delta2:{self.delta}')
                        get_file_debugger().debug(f"self.delta2:{self.delta}")
                        if p1db_selected_tpc_inside is None:
                            p1db_selected_tpc_inside = id - 1
                            p1db_selected_tpc_inside2.append(id - 1)
                            # self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"] = id - 1
                            print(f"after self.all_freq_sa_res[{str(freq_i)}][p1db_selected_tpc]222:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                            get_file_debugger().debug(f"after self.all_freq_sa_res[{str(freq_i)}][p1db_selected_tpc]222:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                            print(f'val:{val}')
                            get_file_debugger().debug(f"val:{val}")
                else:
                    pout_sa_inside.append(round(val, 2))
                    pout_anoki_inside.append(0)
            self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"] = p1db_selected_tpc_inside2[0]
            self.all_freq_sa_res[str(freq_i)]["pout_sa_deltas"] = pout_sa_inside
            self.all_freq_sa_res[str(freq_i)]["pout_anoki"] = pout_anoki_inside

    def check_numpy(self,obj, path="root"):
        import numpy as np

        # numpy array → iterate inside it
        if isinstance(obj, np.ndarray):
            print(f"FOUND NUMPY ARRAY at {path}: {type(obj)} shape={obj.shape}")
            for i, v in enumerate(obj):
                self.check_numpy(v, f"{path}[{i}]")

        # dict → go over values
        elif isinstance(obj, dict):
            for k, v in obj.items():
                self.check_numpy(v, f"{path}.{k}")

        # list / tuple → iterate
        elif isinstance(obj, (list, tuple)):
            for i, v in enumerate(obj):
                self.check_numpy(v, f"{path}[{i}]")

        # numpy scalar (float32, int64, etc.)
        elif isinstance(obj, np.generic):
            print(f"FOUND NUMPY SCALAR at {path}: {type(obj)} value={obj}")

        # base case → do nothing (int, float, str, None, etc.)
        else:
            pass

    def activate(self, id_general):
        get_file_debugger().debug(f"p1db Test Started at {datetime.now()}! ")
        print(f"p1db Test Started at {datetime.now()}! ")
        # play_text('p 1 d b Test Started')

        self.p1dbStat.set("Execution")
        self.p1dbLabel.config(bg="gold2")

        print(f"self.p1db_counts: {self.p1db_counts}")
        get_file_debugger().debug(f"self.p1db_counts: {self.p1db_counts}")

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

            # pdb.set_trace()
            # tx_check_current_options(self.rcvD, 'p1db', self.iCD)
            # pdb.set_trace()

            self.id_p1db_pwr_results = id_general
            for freq_i in self.freq_s:
                print(f'freq_i in loop is: {freq_i}')
                get_file_debugger().debug(f"freq_i in loop is: {freq_i}")
                reset_tester_card()
                self.mytestercard.recover_connection()
                self.all_strck.Lmx2592FreqMsg["val"] = freq_i
                self.rcvD.send_lmx2592()
                self.config_tester_card(freqFrom=freq_i, freqTo=3000)

                self.rcvD.set_TPC(self.tpc_val)
                if get_is_sau():
                    self.rcvD.change_tx_state(0)
                self.rcvD.change_tx_state(2)
                time.sleep(3)
                counter = 0
                counter_bool = True
                while (self.rcvD.check_tx_state()[0] or not (sum_ch_i(self.tpc_val,"p1db"))[0]) and counter_bool:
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
                    if freq_i == 14000:
                        tpc_arr = list(range(self.tpc_table_size))
                    elif freq_i in [13750, 14500]:
                        tpc_arr = [0]
                    else:
                        tpc_arr = list(range(self.tpc_table_size))
                    # pdb.set_trace()

                    print(f'freq_i in loop is1: {freq_i}')
                    get_file_debugger().debug(f"freq_i in loop is1: {freq_i}")
                    print(f'tpc_arr: {tpc_arr}')
                    get_file_debugger().debug(f"tpc_arr: {tpc_arr}")
                    (p1db_selected_tpc, raw_sa_res_arr, tpc_arr, freq, rf_temp_arr) = self.get_sa_and_temp_results(
                        tpc_arr,freq_i) # p1db_selected_tpc, raw_sa_res_arr, tpc_arr, freq, rf_temp_arr
                    print(f'p1db_selected_tpc: {p1db_selected_tpc}')
                    get_file_debugger().debug(f"p1db_selected_tpc: {p1db_selected_tpc}")
                    print(f'raw_sa_res_arr: {raw_sa_res_arr}')
                    get_file_debugger().debug(f"raw_sa_res_arr: {raw_sa_res_arr}")
                    print(f'tpc_arr: {tpc_arr}')
                    get_file_debugger().debug(f"tpc_arr: {tpc_arr}")
                    print(f'freq: {freq}')
                    get_file_debugger().debug(f"freq: {freq}")
                    self.all_freq_sa_res[f"{freq_i}"] = {"p1db_selected_tpc":p1db_selected_tpc, "raw_sa_res_arr":raw_sa_res_arr, "tpc_arr":tpc_arr, "freq":freq, "rf_temp_arr":rf_temp_arr,
                    "raw_sa_res_arr":raw_sa_res_arr,"new_sa_res_arr":[],"sa_with_calib":[],"pout_sa_deltas":[],"pout_anoki":[]}
                    # self.rf_temp_arr[f"{freq_i}"] = rf_temp_arr
                    print(f'self.all_freq_sa_res444: {self.all_freq_sa_res}')
                    get_file_debugger().debug(f"self.all_freq_sa_res444: {self.all_freq_sa_res}")
                    # print(f'self.rf_temp_arr: {self.rf_temp_arr}')
                    # get_file_debugger().debug(f"self.rf_temp_arr: {self.rf_temp_arr}")
                    # pdb.set_trace()
                else:
                    self.count_fails = self.count_fails + 1
                    print(f'self.count_fails2:{self.count_fails}')
                    get_file_debugger().debug(f"self.count_fails2:{self.count_fails}")
                    self.status.append(f'tx check did not pass at test p1db, tx is off')
                    get_file_debugger().debug(f"tx check did not pass at test p1db, tx is off")
            if len(self.tx_check_arr) == 0:
                print(f'self.all_freq_sa_res333: {self.all_freq_sa_res}')
                get_file_debugger().debug(f"self.all_freq_sa_res333: {self.all_freq_sa_res}")
                # print(f'self.rf_temp_arr1: {self.rf_temp_arr}')
                # get_file_debugger().debug(f"self.rf_temp_arr1: {self.rf_temp_arr}")
                self.create_sa_res_for_all_freqs()
                print(f'self.all_freq_sa_res666: {self.all_freq_sa_res}')
                get_file_debugger().debug(f"self.all_freq_sa_res666: {self.all_freq_sa_res}")
                # print(f'second_sa_freq_arr: {second_sa_freq_arr}')
                # get_file_debugger().debug(f"second_sa_freq_arr: {second_sa_freq_arr}")
                # print(f'third_sa_freq_arr: {third_sa_freq_arr}')
                # get_file_debugger().debug(f"third_sa_freq_arr: {third_sa_freq_arr}")
                self.adding_calib_to_all_freqs()
                print(f'self.all_freq_sa_res777: {self.all_freq_sa_res}')
                get_file_debugger().debug(f"self.all_freq_sa_res777: {self.all_freq_sa_res}")
                # print(f'self.freq_calib: {self.freq_calib}')
                # get_file_debugger().debug(f"self.freq_calib: {self.freq_calib}")
                # print(f'self.all_freq_sa_res: {self.all_freq_sa_res}')
                # get_file_debugger().debug(f"self.all_freq_sa_res: {self.all_freq_sa_res}")
                # print(f'self.second_sa_with_cal: {self.second_sa_with_cal}')
                # get_file_debugger().debug(f"self.second_sa_with_cal: {self.second_sa_with_cal}")
                # print(f'self.third_sa_with_cal: {self.third_sa_with_cal}')
                # get_file_debugger().debug(f"self.third_sa_with_cal: {self.third_sa_with_cal}")
                # print(f'len self.p1db_freqs:{len(self.p1db_freqs)}')
                # get_file_debugger().debug(f"len self.p1db_freqs:{len(self.p1db_freqs)}")
                # self.p1db_freqs = [self.freq_s[0], self.freq_s[1], self.freq_s[2]]
                # print(f'self.p1db_freqs:{self.p1db_freqs}')
                # get_file_debugger().debug(f"self.p1db_freqs:{self.p1db_freqs}")
                # print(f'len self.p1db_freqs1:{len(self.p1db_freqs)}')
                # get_file_debugger().debug(f"len self.p1db_freqs1:{len(self.p1db_freqs)}")
                # pdb.set_trace()
            else:
                self.count_fails = self.count_fails + 1
                print(f'self.count_fails3:{self.count_fails}')
                get_file_debugger().debug(f"self.count_fails3:{self.count_fails}")
                self.status.append(f'1tx check did not pass at test p1db, tx is off')
                get_file_debugger().debug(f"1tx check did not pass at test p1db, tx is off")
            # pdb.set_trace()
            # pout_sat_and_wp = []
            if len(self.tx_check_arr) == 0:
                print(f'self.all_freq_sa_res888: {self.all_freq_sa_res}')
                get_file_debugger().debug(f"self.all_freq_sa_res888: {self.all_freq_sa_res}")
                self.get_p1db_selected_tpc_arr()
                print(f'self.all_freq_sa_res999: {self.all_freq_sa_res}')
                get_file_debugger().debug(f"self.all_freq_sa_res999: {self.all_freq_sa_res}")
                # if len(self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"]) > 0:
                #     self.p1db_sat = [self.first_sa_with_cal[0], self.second_sa_with_cal[0], self.third_sa_with_cal[0]]
                #     self.p1db_pout_in_wp = [self.first_sa_with_cal[self.p1db_selected_tpc[0]],
                #                             self.second_sa_with_cal[self.p1db_selected_tpc[1]],
                #                             self.third_sa_with_cal[self.p1db_selected_tpc[2]]]
                #     self.p1db_Rftemp = [self.rf_temp_arr[1][self.p1db_selected_tpc[1]],
                #                         self.rf_temp_arr[1][self.p1db_selected_tpc[1]],
                #                         self.rf_temp_arr[1][self.p1db_selected_tpc[1]]]
                    # pdb.set_trace()
                    # all_sa_with_cal = [self.first_sa_with_cal, self.second_sa_with_cal, self.third_sa_with_cal]
                for freq_i in self.freq_s:
                    self.pltC.plotChartWithP(self.all_freq_sa_res['14000']["tpc_arr"], self.all_freq_sa_res[str(freq_i)]["sa_with_calib"], self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"])
                    self.pltC.saveTheChart(f"P1dB_Tx_freq_{freq_i}MHz")
                    self.pltC.refreshPlot()

                    # pout_sat_and_wp = [[self.p1db_sat[0], self.p1db_pout_in_wp[0]],
                    #                    [self.p1db_sat[1], self.p1db_pout_in_wp[1]],
                    #                    [self.p1db_sat[2], self.p1db_pout_in_wp[2]]]
                # pdb.set_trace()
                for id,freq_i in enumerate(self.freq_s):
                # for item in self.all_freq_sa_res[str(freq_i)]["sa_with_calib"][0]:
                    print(f"self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']:{self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']}")
                    get_file_debugger().debug(f"self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']:{self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']}")
                    print(f"self.parameters['tests'][4]['p1db']['sat_result_limit']:{self.parameters['tests'][4]['p1db']['sat_result_limit']}")
                    get_file_debugger().debug(f"self.parameters['tests'][4]['p1db']['sat_result_limit']:{self.parameters['tests'][4]['p1db']['sat_result_limit']}")
                    print(f'freq_i:{freq_i}')
                    print(f'id:{id}')
                    print(f'len(self.freq_s):{len(self.freq_s)}')
                    print(f"self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                    # pdb.set_trace()
                    if self.all_freq_sa_res[str(freq_i)]["sa_with_calib"][self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"]] >= self.parameters["tests"][4]["p1db"]['pout_in_wp_result_limit'] and self.all_freq_sa_res[str(freq_i)]["sa_with_calib"][0] >= self.parameters["tests"][4]["p1db"]['sat_result_limit']:
                        get_file_debugger().debug(f"for freq {freq_i}, self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']:{self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']}")
                        # pdb.set_trace()
                    else:
                        self.count_fails = self.count_fails + 1
                        print(f'self.count_fails4:{self.count_fails}')
                        get_file_debugger().debug(f"for freq {freq_i}, self.count_fails4:{self.count_fails}")
                        self.status.append(f"for freq {freq_i}, Pout in working point is {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']]} but needs to be bigger equal then {self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']} and Pout in sat is {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][0]} but needs to be bigger equal then {self.parameters['tests'][4]['p1db']['sat_result_limit']}")
                        get_file_debugger().debug(f"for freq {freq_i}, Pout in working point is {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']]} but needs to be bigger equal then {self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit']} and Pout in sat is {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][0]} but needs to be bigger equal then {self.parameters['tests'][4]['p1db']['sat_result_limit']}")
                        # pdb.set_trace()
                        if self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']] >= self.parameters["tests"][4]["p1db"]['pout_in_wp_result_limit'] - 0.2:
                            # pdb.set_trace()
                            self.status.append(f"for freq {freq_i}, pout_in_wp_result is: {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']]} which is bigger/equal to pout_in_wp_result_limit - 0.2 which is: {self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit'] - 0.2}")
                            print(f"for freq {freq_i}, pout_in_wp_result is: {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']]} which is bigger/equal to pout_in_wp_result_limit - 0.2 which is: {self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit'] - 0.2}")
                            get_file_debugger().debug(f"for freq {freq_i}, pout_in_wp_result is: {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']]} which is bigger/equal to pout_in_wp_result_limit - 0.2 which is: {self.parameters['tests'][4]['p1db']['pout_in_wp_result_limit'] - 0.2}")
                            self.pout_in_wp_result_close_to_limit[str(freq_i)] = True
                        else:
                            self.pout_in_wp_result_close_to_limit[str(freq_i)] = False
                            # pdb.set_trace()
                        if self.all_freq_sa_res[str(freq_i)]["sa_with_calib"][0] >= self.parameters["tests"][4]["p1db"]['sat_result_limit'] - 0.2:
                            # pdb.set_trace()
                            self.status.append(f"for freq {freq_i}, sat_result is: {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][0]} which is bigger/equal to sat_result_limit - 0.2 which is: {self.parameters['tests'][4]['p1db']['sat_result_limit'] - 0.2}")
                            print(f"for freq {freq_i}, sat_result is: {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][0]} which is bigger/equal to sat_result_limit - 0.2 which is: {self.parameters['tests'][4]['p1db']['sat_result_limit'] - 0.2}")
                            get_file_debugger().debug(f"for freq {freq_i}, sat_result is: {self.all_freq_sa_res[str(freq_i)]['sa_with_calib'][0]} which is bigger/equal to sat_result_limit - 0.2 which is: {self.parameters['tests'][4]['p1db']['sat_result_limit'] - 0.2}")
                            self.sat_result_close_to_limit[str(freq_i)] = True
                        else:
                            self.sat_result_close_to_limit[str(freq_i)] = False
                            # pdb.set_trace()
                print(f'self.pout_in_wp_result_close_to_limit:{self.pout_in_wp_result_close_to_limit}')
                get_file_debugger().debug(f"self.pout_in_wp_result_close_to_limit:{self.pout_in_wp_result_close_to_limit}")
                print(f'self.sat_result_close_to_limit:{self.sat_result_close_to_limit}')
                get_file_debugger().debug(f"self.sat_result_close_to_limit:{self.sat_result_close_to_limit}")
                # pdb.set_trace()
                for id, freq_i in enumerate(self.freq_s):
                    print(f'self.freq_s2:{self.freq_s}')
                    print(f'freq_i2:{freq_i}')
                    print(f"self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']2:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                    if isinstance(self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"], (int, float, np.number)):
                        # for i, val in enumerate(self.p1db_selected_tpc):
                        if self.min_tpc <= self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"] <= self.max_tpc:
                            print(f"self.p1db_selected_tpc val:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                            get_file_debugger().debug(f"self.p1db_selected_tpc val:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        else:
                            self.count_fails = self.count_fails + 1
                            print(f'self.count_fails5:{self.count_fails}')
                            get_file_debugger().debug(f"self.count_fails5:{self.count_fails}")
                            # pdb.set_trace()
                            self.status.append(
                                f"for freq {freq_i}, selected tpc is {self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}, its not in range of minimum {self.min_tpc} or maximum {self.max_tpc} range from DB")
                            get_file_debugger().debug(
                                f"for freq {freq_i}, selected tpc is {self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}, its not in range of minimum {self.min_tpc} or maximum {self.max_tpc} range from DB")
                    else:
                        self.count_fails = self.count_fails + 1
                        print(f"for freq {freq_i}, self.p1db_selected_tpc:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        get_file_debugger().debug(f"for freq {freq_i}, self.p1db_selected_tpc:{self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']}")
                        self.status.append(
                            f"for freq {freq_i}, self.p1db_selected_tpc is empty arr: {self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']} because it did not found a tpc with {self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']} delta")
                        get_file_debugger().debug(
                            f"for freq {freq_i}, self.p1db_selected_tpc is empty arr: {self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']} because it did not found a tpc with {self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']} delta")
                    if len(self.all_freq_sa_res[str(freq_i)]['rf_temp_arr']) > 0 and self.rftemp_min <= self.all_freq_sa_res['14000']['rf_temp_arr'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']] <= self.rftemp_max:
                        get_file_debugger().debug(f"self.p1db_Rftemp[1]:{self.all_freq_sa_res['14000']['rf_temp_arr'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']]}")
                    else:
                        if len(self.all_freq_sa_res[str(freq_i)]['rf_temp_arr']) <= 0:
                            self.count_fails = self.count_fails + 1
                            print(f"for freq {freq_i}, self.p1db_Rftemp6:{self.all_freq_sa_res[str(freq_i)]['rf_temp_arr']}")
                            get_file_debugger().debug(f"for freq {freq_i}, self.p1db_Rftemp6:{self.all_freq_sa_res[str(freq_i)]['rf_temp_arr']}")
                            self.status.append(
                                f"for freq {freq_i}, rftemp is is empty arr: {self.all_freq_sa_res[str(freq_i)]['rf_temp_arr']}, propebaly because did not found selected tpc with the correct slope")
                            get_file_debugger().debug(
                                f"for freq {freq_i}, rftemp is is empty arr: {self.all_freq_sa_res[str(freq_i)]['rf_temp_arr']}, propebaly because did not found selected tpc with the correct slope")
                        else:
                            self.count_fails = self.count_fails + 1
                            print(f'for freq {freq_i}, self.count_fails6:{self.count_fails}')
                            get_file_debugger().debug(f"for freq {freq_i}, self.count_fails6:{self.count_fails}")
                            self.status.append(
                                f"for freq {freq_i}, rftemp is {self.all_freq_sa_res['14000']['rf_temp_arr'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']]}, its not in range of minimum {self.rftemp_min} or maximum {self.rftemp_max} range from DB")
                            get_file_debugger().debug(
                                f"for freq {freq_i}, rftemp is {self.all_freq_sa_res['14000']['rf_temp_arr'][self.all_freq_sa_res[str(freq_i)]['p1db_selected_tpc']]}, its not in range of minimum {self.rftemp_min} or maximum {self.rftemp_max} range from DB")
                mtd_to_burn = "2"
                extention_type = self.parameters["paths"]["mtd2_extention"]
                db3 = MongoConn_mtd(mtd_to_burn, extention_type)
                db3.upload_mtd_file_to_mongo()
                db3.download_mtd_file_to_mongo()

                for freq_i in self.freq_s:
                    self.pout_sa[str(freq_i)] = self.all_freq_sa_res[str(freq_i)]["pout_sa_deltas"]
                    print(f"self.pout_sa[str(freq_i)]:{self.pout_sa[str(freq_i)]}")
                    get_file_debugger().debug(f"self.pout_sa[str(freq_i)]:{self.pout_sa[str(freq_i)]}")
                    self.pout_anoki[str(freq_i)] = self.all_freq_sa_res[str(freq_i)]["pout_anoki"]
                    print(f"self.pout_anoki[str(freq_i)]:{self.pout_anoki[str(freq_i)]}")
                    get_file_debugger().debug(f"self.pout_anoki[str(freq_i)]:{self.pout_anoki[str(freq_i)]}")
                    self.p1db_selected_tpc.append(self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"])
                    self.p1db_freq_with_selected_tpc[self.all_freq_sa_res[str(freq_i)]["freq"]] = self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"]
                    print(f"self.p1db_selected_tpc:{self.p1db_selected_tpc}")
                    get_file_debugger().debug(f"self.p1db_selected_tpc:{self.p1db_selected_tpc}")
                    self.p1db_Rftemp.append(self.all_freq_sa_res['14000']["rf_temp_arr"][self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"]])
                    print(f"self.p1db_Rftemp:{self.p1db_Rftemp}")
                    get_file_debugger().debug(f"self.p1db_Rftemp:{self.p1db_Rftemp}")
                    self.p1db_freqs.append(self.all_freq_sa_res[str(freq_i)]["freq"])
                    print(f"self.p1db_freqs:{self.p1db_freqs}")
                    get_file_debugger().debug(f"self.p1db_freqs:{self.p1db_freqs}")
                    self.p1db_sat.append(self.all_freq_sa_res[str(freq_i)]["sa_with_calib"][0])
                    print(f"self.p1db_sat:{self.p1db_sat}")
                    get_file_debugger().debug(f"self.p1db_sat:{self.p1db_sat}")
                    self.p1db_pout_in_wp.append(self.all_freq_sa_res[str(freq_i)]["sa_with_calib"][self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"]])
                    print(f"self.p1db_pout_in_wp:{self.p1db_pout_in_wp}")
                    get_file_debugger().debug(f"self.p1db_pout_in_wp:{self.p1db_pout_in_wp}")
                    print(f"self.all_freq_sa_res[str(freq_i)]:{freq_i}:{self.all_freq_sa_res[str(freq_i)]}{freq_i}:")
                    get_file_debugger().debug(f"self.all_freq_sa_res[str(freq_i)]:{freq_i}:{self.all_freq_sa_res[str(freq_i)]}{freq_i}:")
                    print(f"type(freq_i):{type(freq_i)}")
                    get_file_debugger().debug(f"type(freq_i):{type(freq_i)}")
                    if freq_i in [13750,14000,14500]:
                        self.mtd_p1db_freqs.append(self.all_freq_sa_res[str(freq_i)]["freq"])
                        self.mtd_p1db_selected_tpc.append(self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"])
                        self.mtd_p1db_Rftemp.append(self.all_freq_sa_res['14000']["rf_temp_arr"][self.all_freq_sa_res[str(freq_i)]["p1db_selected_tpc"]])
                        self.mtd_pout_sa[str(freq_i)] = self.all_freq_sa_res[str(freq_i)]["pout_sa_deltas"]
                        self.mtd_pout_anoki[str(freq_i)] = self.all_freq_sa_res[str(freq_i)]["pout_anoki"]

                if get_is_sau() and get_product_type() == 'Ka':
                    output_dict = {}
                    self.pout_sa_for_sau_ka = self.mtd_pout_sa
                    for key, value in self.mtd_pout_sa.items():
                        new_key = "{:.1f}".format(float(key) / 1000)
                        output_dict[new_key] = value
                    self.pout_sa_for_sau_ka = output_dict
                    output_dict2 = {}
                    self.pout_anoki_for_sau_ka = self.mtd_pout_anoki
                    for key, value in self.mtd_pout_anoki.items():
                        new_key = "{:.1f}".format(float(key) / 1000)
                        output_dict2[new_key] = value
                    self.pout_anoki_for_sau_ka = output_dict2
                    kwargs = {"total_tpc": len(self.tpc_values), "total_temps": 1, "total_freqs": len(self.mtd_p1db_freqs)
                        , "tpc_num_p1db": self.mtd_p1db_selected_tpc, "temp_p1db": self.mtd_p1db_Rftemp
                        , "freqs_pw_sa": self.pout_sa_for_sau_ka,
                              "freqs_pw_ad": self.pout_anoki_for_sau_ka}
                else:
                    kwargs = {"total_tpc": len(self.tpc_values), "total_temps": 1, "total_freqs": len(self.mtd_p1db_freqs)
                        , "tpc_num_p1db": self.mtd_p1db_selected_tpc, "temp_p1db": self.mtd_p1db_Rftemp
                        , "freqs_pw_sa": self.mtd_pout_sa,
                              "freqs_pw_ad": self.mtd_pout_anoki}
                db3.change_mtd2_file(**kwargs)

                # burn mtd2 file to terminal
                from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
                file_name = self.parameters["paths"]["mtd_download"].split('\\')[-1]
                file_name = str(file_name).replace('{num}', mtd_to_burn)
                download_file_path_object = pathlib.Path(get_base_dir(), self.parameters["paths"]["mtd_download"])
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
                    self.count_fails = self.count_fails + 1
                    print(f'self.count_fails7:{self.count_fails}')
                    get_file_debugger().debug(f"self.count_fails7:{self.count_fails}")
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
                # pdb.set_trace()
                if addr and rtt == '':
                    self.count_fails = self.count_fails + 1
                    print(f'self.count_fails8:{self.count_fails}')
                    get_file_debugger().debug(f"self.count_fails8:{self.count_fails}")
                    self.status.append(f'could not ping to terminal in p1db after mtd2 burn')
            else:
                self.count_fails = self.count_fails + 1
                print(f'self.count_fails9:{self.count_fails}')
                get_file_debugger().debug(f"self.count_fails9:{self.count_fails}")
                self.status.append(f'2tx check did not pass at test p1db, tx is off')
                get_file_debugger().debug(f"2tx check did not pass at test p1db, tx is off")
        else:
            self.count_fails = self.count_fails + 1
            print(f'self.count_fails10:{self.count_fails}')
            get_file_debugger().debug(f"self.count_fails10:{self.count_fails}")
            self.status.append(f'could not ping to terminal in p1db test start')

        if get_is_sau():
            self.rcvD.change_tx_state(0)
        else:
            self.rcvD.change_tx_state(1)
        self.my_eng.close_engine()
        get_file_debugger().debug(f"self.p1db_freq_with_selected_tpc: {self.p1db_freq_with_selected_tpc}")
        print(f"self.p1db_freq_with_selected_tpc: {self.p1db_freq_with_selected_tpc}")
        set_tpc_arr_from_p1db(self.p1db_freq_with_selected_tpc)

        if self.count_fails > 0:
            self.p1db_dict['status'] = "Fail"
            self.p1db_pwr_results_dict['status'] = "Fail"
            # self.p1dbStat.set("Fail")
            # self.p1dbLabel.config(bg="tomato")
            get_file_debugger().debug(f"self.sat_result_close_to_limit {self.sat_result_close_to_limit}")
            print(f"self.sat_result_close_to_limit: {self.sat_result_close_to_limit}")
            get_file_debugger().debug(f"self.pout_in_wp_result_close_to_limit {self.pout_in_wp_result_close_to_limit}")
            print(f"self.pout_in_wp_result_close_to_limit {self.pout_in_wp_result_close_to_limit}")
            get_file_debugger().debug(f"self.p1db_counts2 {self.p1db_counts}")
            print(f"self.p1db_counts2 {self.p1db_counts}")
            if self.p1db_counts < 2:
                self.p1db_counts = self.p1db_counts + 1
                print(f"Test failed, attempting retry #{self.p1db_counts}")
                get_file_debugger().debug(f"Test failed, attempting retry #{self.p1db_counts}")
                self.reset_params(self.unitSnum, self.stOrDy, self.p1dbStat, self.p1dbLabel, self.hwVersion,
                                  self.all_strck, self.rcvD, self.is_p1db_active)
                return self.activate(id_general)
            elif self.p1db_counts == 2 and (all(self.sat_result_close_to_limit.values()) or all(self.pout_in_wp_result_close_to_limit.values())):
                print(f"The TX board is operating at a margin of 0.2 dB from the minimum allowed p1db limit. Suggested to allocate it to another terminal")
                get_file_debugger().debug(f"The TX board is operating at a margin of 0.2 dB from the minimum allowed p1db limit. Suggested to allocate it to another terminal")
                tkinter.messagebox.showwarning(title="Automation warning",
                                               message=f"The TX board is operating at a margin of 0.2 dB from the minimum allowed p1db limit. Suggested to allocate it to another terminal")
            set_has_test_failed(True)
            # play_text('p 1 d b Test fail')
        else:
            # self.p1dbStat.set("Pass")
            self.p1db_dict['status'] = "Pass"
            self.p1db_pwr_results_dict['status'] = "Pass"
            # self.p1dbLabel.config(bg="pale green")
            # play_text('p 1 d b Test pass')

        freq_id = id_general
        import copy
        for freq_i in self.freq_s:
            freq_id = round(freq_id + 0.1, 1)
            self.create_test_duration(self.init_time)
            self.p1db_pwr_results_dict['start_date'] = self.init_time
            self.p1db_pwr_results_dict['end_date'] = self.end_time
            self.p1db_pwr_results_dict['duration'] = self.test_duration
            self.p1db_pwr_results_dict['_id'] = freq_id
            self.p1db_pwr_results_dict['tpc_values'] = self.tpc_values
            # self.p1db_pwr_results_dict['status'] = self.p1dbStat.get()
            self.p1db_pwr_results_dict['running_cycle'] = self.p1db_counts
            self.p1db_pwr_results_dict['details'] = self.status
            self.p1db_pwr_results_dict['frequency'] = freq_i
            if addr and rtt != '' and len(self.tx_check_arr) == 0:
                self.p1db_pwr_results_dict['pout_sa'] = self.pout_sa[str(freq_i)]
                self.p1db_pwr_results_dict['pout_anoki'] = self.pout_anoki[str(freq_i)]
            if freq_i in [13750, 14000, 14500]:
                self.p1db_pwr_results_dict['mtd_p1db_freqs'] = self.mtd_p1db_freqs
                self.p1db_pwr_results_dict['mtd_p1db_selected_tpc'] = self.mtd_p1db_selected_tpc
                self.p1db_pwr_results_dict['mtd_p1db_Rftemp'] = self.mtd_p1db_Rftemp
                self.p1db_pwr_results_dict['mtd_pout_sa'] = self.mtd_pout_sa[str(freq_i)]
                self.p1db_pwr_results_dict['mtd_pout_anoki'] = self.mtd_pout_anoki[str(freq_i)]
            self.p1db_pwr_results_dict['all_data'] = self.all_freq_sa_res[str(freq_i)]
            self.all_p1db_pwr_results_dict[str(freq_i)] = copy.deepcopy(self.p1db_pwr_results_dict)
            col_name = self.collection_names[18]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.p1db_pwr_results_dict)

        self.create_test_duration(self.init_time_from_test_start)
        self.p1db_dict['start_date'] = self.init_time_from_test_start
        self.p1db_dict['end_date'] = self.end_time
        self.p1db_dict['duration'] = self.test_duration
        self.p1db_dict['p1db_freqs'] = self.p1db_freqs
        self.p1db_dict['p1db_selected_tpc'] = self.p1db_selected_tpc
        self.p1db_dict['p1db_sat'] = self.p1db_sat
        self.p1db_dict['p1db_pout_in_wp'] = self.p1db_pout_in_wp
        self.p1db_dict['p1db_Rftemp'] = self.p1db_Rftemp
        self.p1db_dict['running_cycle'] = self.p1db_counts
        # self.p1db_dict['status'] = self.p1dbStat.get()
        self.p1db_dict['details'] = self.status

        # save to db
        col_name = self.collection_names[16]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.p1db_dict)

        # add test results to general_tester_data
        myquery = {"_id": id_general}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {
            'p1db_test_result': {'p1db_results': self.p1db_dict,
                                 'p1db_pwr_results': self.all_p1db_pwr_results_dict}}}
        mycol.update_one(myquery, newvalues)

        get_file_debugger().debug(f"p1db ended at {self.end_time}")
        print(f"p1db test duration: {self.test_duration}")
        get_file_debugger().debug(f"p1db test duration: {self.test_duration}")
        # play_text('p 1 d b Test finished')
        print(f"p1db test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"p1db test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"p1db test duration: {self.test_duration}")
        get_file_debugger().debug(f"p1db test finished at {datetime.now()} !")

        if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.p1dbStat.set("Pass")
            self.p1dbLabel.config(bg="pale green")
            set_has_test_failed(False)
            set_real_test_status('p1dBStatus', self.p1dbStat)
        else:
            if self.count_fails > 0:
                self.p1dbStat.set("Fail")
                self.p1dbLabel.config(bg="tomato")
            else:
                self.p1dbStat.set("Pass")
                self.p1dbLabel.config(bg="pale green")


# if __name__ == "__main__":
#     my_eng = MyStepEngine("azimuth")
#     my_eng.check_communication()
#     my_eng.set_speed("10")
#     my_eng.get_to_home()
#     time.sleep(1)
#     my_eng.engineType = "elevation"
#     my_eng.get_to_home()
#     my_eng.close_engine()
#     r = p1db()
#     r.activate()
