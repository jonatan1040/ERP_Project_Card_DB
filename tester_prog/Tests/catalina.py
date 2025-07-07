from Tests.commFunctions import *
from Tests.all_init import *
import datetime
import TesterGUI.init_gui as im
import pdb
from datetime import datetime
from Tests.commFunctions import get_is_sau
from Tests.ptt_for_sau import transmit_fsk, configure_sdr, stop_transmit_fsk
from bb_series.examples.python.bb60c import bb60c_scpi2


class catalina(allInitDefinitions):
    def __init__(self, stOrDy, catalinaStatus, catalinaLbl, product_type, hw_version, all_strck, rcvD, rcvDH, rcvC):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        self.parameters = get_params_file()
        self.number_of_bits = self.parameters["tests"][12]["catalina"]["number_of_bits"]
        self.bit_rate = self.parameters["tests"][12]["catalina"]["bit_rate"]
        self.sample_rate = self.parameters["tests"][12]["catalina"]["sample_rate"]
        self.tone1 = self.parameters["tests"][12]["catalina"]["tone1"]
        self.tone2 = self.parameters["tests"][12]["catalina"]["tone2"]
        self.center_frequency = self.parameters["tests"][12]["catalina"]["center_frequency"]
        self.sdr_ip = self.parameters["tests"][12]["catalina"]["sdr_ip"]
        self.start_attenuation = self.parameters["tests"][12]["catalina"]["attenuation"]
        self.attenuation = self.parameters["tests"][12]["catalina"]["attenuation"]
        self.center = self.parameters["tests"][12]["catalina"]["bb_device_configs"][0]['center']
        self.span = self.parameters["tests"][12]["catalina"]["bb_device_configs"][0]['span']
        self.ref_level = self.parameters["tests"][12]["catalina"]["bb_device_configs"][0]['ref_level']
        self.rbw = self.parameters["tests"][12]["catalina"]["bb_device_configs"][0]['rbw']
        self.vbw = self.parameters["tests"][12]["catalina"]["bb_device_configs"][0]['vbw']
        self.sweep_time = self.parameters["tests"][12]["catalina"]["bb_device_configs"][0]['sweep_time']
        self.catalinaStatus = catalinaStatus
        self.catalinaLbl = catalinaLbl
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"Catalina Test Started at {self.init_time}! ")
        self.prodType = product_type
        self.bb60c = bb60c_scpi2('Catalina_test_')
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.catalina_status = []
        self.end_time = 0
        self.test_duration = 0
        self.running_packets = [True]
        self.pout = 0
        self.pout_min = self.parameters["tests"][12]["catalina"]["pout_min"]
        self.count_attenuation_cycles = 0
        self.attenuation_working_threshold = 100
        self.min_att = self.parameters["tests"][12]["catalina"]["min_att"]
        self.max_att = self.parameters["tests"][12]["catalina"]["max_att"]
        self.search_downward_att_limit_running_packets = 0
        self.search_upward_att_limit_running_packets = 0
        self.catalina_dict = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "status": "null",
            "running_packets": [],
            "pout": "",
            "attenuation":100,
            'details': []
        }

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def activate_catalina(self):
        get_file_debugger().debug(f"Catalina Test Started at {self.init_time}! ")
        # play_text('catalina Test Started')
        self.catalinaStatus.set("Execution")
        self.catalinaLbl.config(bg="gold2")
        self.rcvD.change_tx_state(2)
        time.sleep(0.5)
        self.bb60c.open_device()

        while self.running_packets[0] or self.pout < self.pout_min and self.attenuation >= 0:
            print(f'self.attenuation:{self.attenuation}')
            [sdr, signal] = configure_sdr(self.number_of_bits, self.bit_rate,self.sample_rate,self.tone1, self.tone2,self.center_frequency, self.sdr_ip,self.attenuation)
            transmit_fsk(sdr, signal, self.attenuation)
            time.sleep(0.5)
            self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
            time.sleep(0.5)
            sa_results = self.bb60c.peak_search()
            self.pout = sa_results[1]
            self.bb60c.plot(f'Catalina pout for freq {str(self.pout)}')
            self.running_packets = self.rcvD.check_tx_state()
            self.search_downward_att_limit_running_packets = self.search_downward_att_limit_running_packets + self.running_packets[1][2]
            stop_transmit_fsk(sdr)
            self.attenuation_working_threshold = self.attenuation
            self.attenuation = self.attenuation - 5

        self.attenuation = self.attenuation_working_threshold

        while not self.running_packets[0] and self.attenuation <= self.start_attenuation:
            print(f'self.attenuation:{self.attenuation}')
            [sdr, signal] = configure_sdr(self.number_of_bits, self.bit_rate,self.sample_rate,self.tone1, self.tone2,self.center_frequency, self.sdr_ip,self.attenuation)
            transmit_fsk(sdr, signal, self.attenuation)
            time.sleep(0.5)
            self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
            time.sleep(0.5)
            sa_results = self.bb60c.peak_search()
            self.pout = sa_results[1]
            self.bb60c.plot(f'Catalina pout for freq {str(self.pout)}')
            self.running_packets = self.rcvD.check_tx_state()
            self.search_upward_att_limit_running_packets = self.search_upward_att_limit_running_packets + \
                                                             self.running_packets[1][2]
            stop_transmit_fsk(sdr)
            self.attenuation_working_threshold = self.attenuation
            self.attenuation = self.attenuation + 1
        self.bb60c.close_device()

        if self.max_att < self.attenuation_working_threshold or self.min_att > self.attenuation_working_threshold:
            self.catalina_status.append(
                f'self.attenuation_working_threshold value is: {self.attenuation_working_threshold} and is not int range: {self.min_att}-{self.max_att}')
        if self.search_downward_att_limit_running_packets == 0 or self.search_upward_att_limit_running_packets == 0:
            self.running_packets = False
            self.catalina_status.append(
                f'data packets are not running, self.search_downward_att_limit_running_packets value is: {self.search_downward_att_limit_running_packets}'
                f', self.search_upward_att_limit_running_packets value is: {self.search_upward_att_limit_running_packets}')
        else:
            self.running_packets = True
        if self.pout < self.pout_min:
            self.catalina_status.append(
                f'spike measuerment is: {self.pout} but its not bigger then the db value which is: {self.pout_min}')

        if len(self.catalina_status) == 0:
            self.catalinaStatus.set("Pass")
            # play_text('catalina Test Pass')
            self.catalinaLbl.config(bg="pale green")
        else:
            self.catalinaStatus.set("Fail")
            # play_text('catalina Test Fail')
            self.catalinaLbl.config(bg="tomato")
            set_has_test_failed(True)

        self.create_test_duration()
        self.catalina_dict["attenuation"] = self.attenuation_working_threshold
        self.catalina_dict["pout"] = float(self.pout)
        self.catalina_dict["running_packets"] = self.running_packets
        self.catalina_dict["details"] = self.catalina_status
        self.catalina_dict["status"] = self.catalinaStatus.get()
        self.catalina_dict["duration"] = self.test_duration
        self.catalina_dict["end_date"] = self.end_time

        col_name = self.collection_names[40]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.catalina_dict.copy())

        # add test results to general_tester_data
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'catalina_results': self.catalina_dict}}
        mycol.update_one(myquery, newvalues)

        get_file_debugger().debug(f"catalina ended at {self.end_time}")
        print(f"catalina test duration: {self.test_duration}")
        get_file_debugger().debug(f"catalina test duration: {self.test_duration}")
        self.rcvD.disconnect()
        # play_text('catalina Test finished')
        print(f"down link test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"catalina test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"catalina test duration: {self.test_duration}")
        get_file_debugger().debug(f"catalina test finished at {datetime.now()} !")

        if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.catalinaStatus.set("Pass")
            set_has_test_failed(False)
            set_real_test_status('catalinaStatus', self.catalinaStatus)
