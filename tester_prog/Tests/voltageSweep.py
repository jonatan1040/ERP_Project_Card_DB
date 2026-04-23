import datetime
from Drivers.PowerSuplyGPD import *
from Tests.all_init import *
import TesterGUI.init_gui as im
from Tests.commFunctions import play_text, get_db_collection_names, get_db_col, get_product_type, get_static_or_dynamic, \
    get_params_file, get_file_debugger, turn_ps_on, get_tester_db_name, get_serial_number, set_has_test_failed, \
    get_is_sau, get_is_16x16, relay_change_power_supply_to_dc, relay_change_dc_to_power_supply, \
    reset_check_ping_ext_count, check_ping_exist_only, set_real_test_status, tx_check_current_options
import pdb
from datetime import datetime

from bb_series.examples.python.bb60c import bb60c_scpi2


class VoltageSweepTest(allInitDefinitions):
    def __init__(self, voltageSweepStatus, idGeneral, voltageSweepLbl, all_strck, rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.my_ps = PowerSuplyGPD()
        self.status = []
        self.voltages = []
        self.currents = []
        self.powers = []
        self.id_general = idGeneral
        self.voltageStatus = voltageSweepStatus
        self.voltageSweepLbl = voltageSweepLbl
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.pw_limits = get_params_file()["tests"][10]["voltage_sweep"]
        self.min_voltage = get_params_file()["tests"][10]["voltage_sweep"]["min_voltage"]
        self.max_voltage = get_params_file()["tests"][10]["voltage_sweep"]["max_voltage"]
        self.product_type = get_product_type()
        self.static_or_dynamic = get_static_or_dynamic()
        self.tpc_val = 0
        self.tx_check_arr = []
        self.tx_on_voltage = 0
        self.tx_on_currents = 0
        self.tx_on_powers = 0
        self.tx_unitVer_Adr0 = 1
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"Voltage Sweep Test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.bb60c = bb60c_scpi2('Voltage_sweep_test_')
        self.voltage_sweep_dict = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "status": '',
            "tx_voltages": 0,
            "tx_currents": 0,
            "tx_powers": 0,
            "voltages": 0,
            "currents": 0,
            "powers": 0,
            'details': ''
        }
        super().__init__()

    def close_connection(self):
        self.my_ps.close()

    def test_in_range(self):
        for v in range(self.min_voltage, self.max_voltage + 1):
            current_res = 0
            try:
                im.logger.log(logging.INFO, f"Voltage currently to test is {v}")
                self.my_ps.send_cmd(f"VSET1:{v}")
                time.sleep(2)
                self.my_ps.send_cmd("VOUT1?")
                time.sleep(1)
                ans = self.my_ps.read_data()
                get_file_debugger().debug(f"ans:{ans}")
                print(f'ans:{ans}')
                self.voltages.append(float(ans[:-1]))
                time.sleep(1)
                self.my_ps.send_cmd("IOUT1?")
                time.sleep(3)
                ans1 = self.my_ps.read_data()
                time.sleep(1)
                get_file_debugger().debug(f"ans1:{ans1}")
                print(f'ans1:{ans1}')
                self.my_ps.send_cmd("IOUT2?")
                time.sleep(2)
                ans2 = self.my_ps.read_data()
                get_file_debugger().debug(f"ans2:{ans2}")
                print(f'ans2:{ans2}')
                current_res = float(ans1[:-1]) + float(ans2[:-1])
                get_file_debugger().debug(f"current_res:{current_res}")
                print(f'current_res:{current_res}')
            except ValueError as valerr:
                self.currents.clear()
                time.sleep(2)
                self.status.append(f"could not get reading from GPD-PW.valerr is: {valerr}")
                get_file_debugger().debug(f"could not get reading from GPD-PW.valerr is: {valerr}")
                print(f"could not get reading from GPD-PW.valerr is: {valerr}")
                im.logger.log(logging.ERROR, f"could not get reading from GPD-PW.valerr is: {valerr}")
            self.currents.append(current_res)
            time.sleep(0.5)
        self.close_connection()
        get_file_debugger().debug(f"self.voltages:{self.voltages}")
        print(f'self.voltages:{self.voltages}')
        get_file_debugger().debug(f"len self.voltages:{len(self.voltages)}")
        print(f'len self.voltages:{len(self.voltages)}')
        get_file_debugger().debug(f"self.currents:{self.currents}")
        print(f'self.currents:{self.currents}')
        get_file_debugger().debug(f"len self.currents:{len(self.currents)}")
        print(f'len self.currents:{len(self.currents)}')
        for i in range(len(self.voltages)):
            get_file_debugger().debug(f"self.voltages[i] * self.currents[i]:{self.voltages[i] * self.currents[i]}")
            print(f'self.voltages[i] * self.currents[i]:{self.voltages[i] * self.currents[i]}')
            self.powers.append(self.voltages[i] * self.currents[i])
        get_file_debugger().debug(f"voltages are {self.voltages}")
        print(f'voltages are {self.voltages}')
        get_file_debugger().debug(f"currents are {self.currents}")
        print(f'currents are {self.currents}')
        get_file_debugger().debug(f"powers are {self.powers}")
        print(f'powers are {self.powers}')

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def activate(self):
        get_file_debugger().debug(f"Voltage Sweep Test Started at {self.init_time}! ")
        print(f"Voltage Sweep Test Started at {self.init_time}! ")
        # play_text('Voltage Sweep Test Started')
        self.voltageStatus.set("Execution")
        self.voltageSweepLbl.config(bg="gold2")

        self.my_ps.close()
        turn_ps_on(1, 'voltage_sweep')
        self.rcvD.set_TPC(20)
        self.rcvD.change_tx_state(2)
        time.sleep(3)
        counter = 0
        counter_bool = True
        while (self.rcvD.check_tx_state()[0] or not (sum_ch_i(self.tpc_val, 'voltage_sweep'))[0]) and counter_bool:
            self.rcvD.set_TPC(20)
            self.rcvD.change_tx_state(2)
            time.sleep(3)
            self.rcvD.set_TPC(self.tpc_val)
            counter = counter + 1
            if counter == 10:
                counter_bool = False
                self.tx_check_arr.append('tx_is_off')
                self.my_ps.reconnect()
                time.sleep(3)
                self.my_ps.send_cmd("VOUT1?")
                time.sleep(1)
                self.tx_on_voltage = self.my_ps.read_data()
                self.tx_on_voltage = (float(self.tx_on_voltage[:-1]))
                get_file_debugger().debug(f"self.tx_on_voltage1:{self.tx_on_voltage}")
                print(f'self.tx_on_voltage1:{self.tx_on_voltage}')
                time.sleep(1)
                self.my_ps.close()
                self.tx_on_currents = sum_ch_i(self.tpc_val, 'voltage_sweep')[1]
                get_file_debugger().debug(f"self.tx_on_currents1:{self.tx_on_currents}")
                print(f'self.tx_on_currents1:{self.tx_on_currents}')
                self.tx_on_powers = self.tx_on_currents * self.tx_on_voltage
                get_file_debugger().debug(f"self.tx_on_powers1:{self.tx_on_powers}")
                print(f'self.tx_on_powers1:{self.tx_on_powers}')
        self.rcvD.set_TPC(self.tpc_val)

        # pdb.set_trace()
        # tx_check_current_options(self.rcvD, 'voltage_sweep', self.iCD)
        # pdb.set_trace()


        count_passes = 0
        if len(self.tx_check_arr) == 0:
            self.my_ps.reconnect()
            time.sleep(3)
            self.my_ps.send_cmd("VOUT1?")
            time.sleep(1)
            self.tx_on_voltage = self.my_ps.read_data()
            self.tx_on_voltage = (float(self.tx_on_voltage[:-1]))
            get_file_debugger().debug(f"self.tx_on_voltage:{self.tx_on_voltage}")
            print(f'self.tx_on_voltage:{self.tx_on_voltage}')
            time.sleep(1)
            self.my_ps.send_cmd("IOUT1?")
            time.sleep(3)
            ans1 = self.my_ps.read_data()
            self.my_ps.send_cmd("IOUT2?")
            time.sleep(3)
            ans2 = self.my_ps.read_data()
            self.tx_on_currents = float(ans1[:-1]) + float(ans2[:-1])
            get_file_debugger().debug(f"self.tx_on_currents:{self.tx_on_currents}")
            print(f'self.tx_on_currents:{self.tx_on_currents}')
            self.tx_on_powers = self.tx_on_currents * self.tx_on_voltage
            get_file_debugger().debug(f"self.tx_on_powers:{self.tx_on_powers}")
            print(f'self.tx_on_powers:{self.tx_on_powers}')
            if get_is_sau():
                self.rcvD.change_tx_state(0)
            else:
                self.rcvD.change_tx_state(1)
            self.test_in_range()

            for i, v in enumerate(self.powers):
                if self.pw_limits['max_pw'] > v > self.pw_limits['min_pw']:
                    count_passes += 1
                else:
                    get_file_debugger().debug(
                        f"power value:{v},power index is:{i},current is:{self.currents[i]},voltage is:{self.voltages[i]} was not in limit:{self.pw_limits['min_pw']}-{self.pw_limits['max_pw']}")
                    self.status.append(
                        f"power value:{v},power index is:{i},current is:{self.currents[i]},voltage is:{self.voltages[i]} was not in limit:{self.pw_limits['min_pw']}-{self.pw_limits['max_pw']}")
            if self.pw_limits['tx_min_pw'] < self.tx_on_powers < self.pw_limits['tx_max_pw']:
                count_passes += 1
            else:
                get_file_debugger().debug(
                    f"self.tx_on_powers:{self.tx_on_powers} is not in the range {self.pw_limits['tx_min_pw']} - {self.pw_limits['tx_max_pw']}")
                self.status.append(
                    f"self.tx_on_powers:{self.tx_on_powers} is not in the range {self.pw_limits['tx_min_pw']} - {self.pw_limits['tx_max_pw']}")
        else:
            self.status.append(f'tx check did not pass at test voltage sweep, tx is off')
            get_file_debugger().debug(f"tx check did not pass at test voltage sweep, tx is off")

        get_file_debugger().debug(f"count_passes:{count_passes}")
        print(f'count_passes:{count_passes}')

        if get_is_16x16():
            relay_change_power_supply_to_dc()

            self.parameters = get_params_file()
            [addr, rtt] = check_ping_exist_only(self.parameters['ips']['unit_ip'])

            if addr and rtt != '':
                from Tests.commFunctions import reset_tester_card
                reset_tester_card()
                self.rcvD.disconnect_reconnect()
                self.all_strck.modemConfigMsg_v2["modType"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["modType"]
                self.all_strck.modemConfigMsg_v2["symRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["symRate"]
                self.all_strck.modemConfigMsg_v2["spreadFact"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["spreadFact"]
                self.all_strck.modemConfigMsg_v2["preIntrvl"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["preIntrvl"]
                self.all_strck.modemConfigMsg_v2["codeRate"] = self.parameters["tests"][8]["down_link"]["terminal_modemconfig"]["codeRate"]

                self.rcvD.config_modem_tx()
                # self.rcvD.config_modem_rx()
                self.rcvD.set_TPC(self.tpc_val)
                self.unit_Freq = self.parameters["tests"][2]["tcxo_freq_cal"]["tx_freq"]
                from Tests.commFunctions import get_testercard
                self.prodType = get_product_type()
                self.mytestercard = get_testercard()
                self.mytestercard.turn_on_amp_to_sa()
                self.rcvD.turn_tpc_calib(0)
                self.rcvD.turn_lo_calib(0)
                self.rcvD.dynamic_antenna(rxtx=4, leftright=0, freq=self.unit_Freq)
                self.all_strck.Lmx2592FreqMsg["val"] = self.unit_Freq
                self.rcvD.send_lmx2592()
                self.rcvD.signal_select()
                self.rcvD.change_tx_state(2)

            else:
                self.status.append(f'no ping to terminal')
            [addr, rtt] = check_ping_exist_only(self.parameters['ips']['unit_ip'])
            if addr and rtt != '':
                self.rcvD.disconnect_reconnect()
                self.all_strck.PICReadWriteMsg["cmd"] = 1
                self.all_strck.PICReadWriteMsg["addr"] = 0
                self.all_strck.PICReadWriteMsg["data"] = 0
                self.tx_unitVer_Adr0 = self.rcvD.get_PICReadWriteMsg()[3]
            else:
                self.status.append(f'fail to connect to terminal, no ping to terminal')

            self.bb60c.open_device()
            self.bb_device_configs = self.parameters["tests"][10]["voltage_sweep"]["bb_device_configs"][0]
            self.center = self.bb_device_configs['center']
            self.span = self.bb_device_configs['span']
            self.ref_level = self.bb_device_configs['ref_level']
            self.rbw = self.bb_device_configs['rbw']
            self.vbw = self.bb_device_configs['vbw']
            self.sweep_time = self.bb_device_configs['sweep_time']
            self.bb60c.device_configure(self.center, self.span, self.ref_level, self.rbw, self.vbw, self.sweep_time)
            if self.prodType == "Ka".lower():
                self.mytestercard.config_ka_downconverter(rfFreq=self.unit_Freq * 1e6, ifFreq=self.center)
            elif self.prodType == "Ku".lower():
                self.mytestercard.config_ku_downconverter(rfFreq=self.unit_Freq * 1e6, ifFreq=self.center)
            sa_res = self.bb60c.peak_search()
            self.bb60c.plot(f'tx is on, ')
            self.bb60c.close_device()
            if addr and rtt != '' and self.tx_unitVer_Adr0 == self.parameters["pic_regs_info"][
                'tx_sw_ver'] and sa_res[1] >= self.parameters["tests"][10]["voltage_sweep"]["min_tx_on"]:
                count_passes += 1
            else:
                if not addr and rtt == '':
                    self.status.append('no ping was found after tx on in dc supply mode')
                elif self.tx_unitVer_Adr0 != self.parameters["pic_regs_info"]['tx_sw_ver']:
                    self.status.append(f"tx pic reg sw 0 {self.tx_unitVer_Adr0} is not match to db,db pic reg sw 0 is {self.parameters['pic_regs_info']['tx_sw_ver']} in dc supply mode")
                elif sa_res[1] < self.parameters["tests"][10]["voltage_sweep"]["min_tx_on"]:
                    self.status.append(f'sa_res is: {sa_res[1]} which is bigger then {self.parameters["tests"][10]["voltage_sweep"]["min_tx_on"]} in dc supply mode')

            relay_change_dc_to_power_supply()
            self.voltage_sweep_dict['12_volts_signal_pout'] = float(sa_res[1])
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            reset_check_ping_ext_count()
            [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        count_passes_inside = 0

        get_file_debugger().debug(f"count_passes: {count_passes}")
        print(f'count_passes: {count_passes}')
        get_file_debugger().debug(f"len(self.powers): {len(self.powers)}")
        print(f'len(self.powers): {len(self.powers)}')
        get_file_debugger().debug(f"self.powers: {self.powers}")
        print(f'self.powers: {self.powers}')

        if get_is_16x16():
            count_passes_inside = len(self.powers) + 2
        else:
            count_passes_inside = len(self.powers) + 1

        get_file_debugger().debug(f"count_passes_inside: {count_passes_inside}")
        print(f'count_passes_inside: {count_passes_inside}')

        if count_passes == count_passes_inside and len(self.status) == 0:
            # self.voltageStatus.set("Pass")
            self.voltage_sweep_dict["status"] = "Pass"
            # self.voltageSweepLbl.config(bg="pale green")
            get_file_debugger().debug(f"Voltage Sweep Test Pass'")
            print(f'Voltage Sweep Test Pass')
            # play_text('Voltage Sweep Test Pass')
        else:
            # self.voltageStatus.set("Fail")
            # self.voltageSweepLbl.config(bg="tomato")
            self.voltage_sweep_dict["status"] = "Fail"
            set_has_test_failed(True)
            get_file_debugger().debug(f"Voltage Sweep Test Fail")
            print(f'Voltage Sweep Test Fail')
            # play_text('Voltage Sweep Test Fail')

        self.create_test_duration()

        self.voltage_sweep_dict['end_date'] = self.end_time
        self.voltage_sweep_dict['duration'] = self.test_duration
        # self.voltage_sweep_dict['status'] = self.voltageStatus.get()
        self.voltage_sweep_dict['tx_voltages'] = self.tx_on_voltage
        self.voltage_sweep_dict['tx_currents'] = self.tx_on_currents
        self.voltage_sweep_dict['tx_powers'] = self.tx_on_powers
        self.voltage_sweep_dict['voltages'] = self.voltages
        self.voltage_sweep_dict['currents'] = self.currents
        self.voltage_sweep_dict['powers'] = self.powers
        self.voltage_sweep_dict['details'] = self.status

        im.logger.log(logging.INFO, "saving to DB.")
        col_name = self.collection_names[30]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.voltage_sweep_dict)

        # add test results to general_tester_data
        myquery = {"_id": self.id_general}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'voltage_sweep_test_result': self.voltage_sweep_dict}}
        mycol.update_one(myquery, newvalues)

        get_file_debugger().debug(f"voltage sweep ended at {self.end_time}")
        print(f"voltage sweep test duration: {self.test_duration}")
        get_file_debugger().debug(f"voltage sweep test duration: {self.test_duration}")
        self.rcvD.disconnect()
        # play_text('voltage sweep Test finished')
        print(f"voltage sweep test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"voltage sweep test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"voltage sweep test duration: {self.test_duration}")
        get_file_debugger().debug(f"voltage sweep test finished at {datetime.now()} !")

        if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.voltageStatus.set("Pass")
            self.voltageSweepLbl.config(bg="pale green")
            set_has_test_failed(False)
            set_real_test_status('voltageSweepStatus', self.voltageStatus)
        else:
            if count_passes == count_passes_inside and len(self.status) == 0:
                self.voltageSweepLbl.config(bg="pale green")
                self.voltageStatus.set("Pass")
            else:
                self.voltageSweepLbl.config(bg="tomato")
                self.voltageStatus.set("Fail")


if __name__ == "__main__":
    volt_test = VoltageSweepTest()
    volt_test.my_ps.send_cmd(f"VSET1:15")
    volt_test.my_ps.send_cmd("OUT1")
    for i in range(10):
        an = volt_test.my_ps.read_data()
        print(f'an: {an}')
    # volt_test.test_in_range(20, 25)
