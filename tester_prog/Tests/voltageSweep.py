import time

from Drivers.PowerSuplyGPD import *
from Tests.all_init import *
import TesterGUI.init_gui as im


class VoltageSweepTest(allInitDefinitions):
    def __init__(self, voltageSweepStatus, idGeneral,voltageSweepLbl,all_strck,rcvD):
        from Tests.commFunctions import get_db_collection_names,get_db_col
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
        from Tests.commFunctions import get_params_file
        self.pw_limits = get_params_file()["tests"][10]["voltage_sweep"]
        self.min_voltage = get_params_file()["tests"][10]["voltage_sweep"]["min_voltage"]
        self.max_voltage = get_params_file()["tests"][10]["voltage_sweep"]["max_voltage"]
        super().__init__()

    def close_connection(self):
        self.my_ps.close()

    def test_in_range(self, product_type):
        im.logger.log(logging.INFO, f"Voltage Sweep Test Started at {datetime.now()}! ")

        self.voltageStatus.set("Execution")
        self.voltageSweepLbl.config(bg="gold2")

        # from Drivers.test import create_check_sw_hw_pic_regs_class
        # from Tests.commFunctions import turn_ps_on
        # turn_ps_on(0)
        # time.sleep(3)
        # create_check_sw_hw_pic_regs_class()

        im.logger.log(logging.INFO, "starting voltage sweep test...")
        # # self.my_ps.send_cmd(f"VSET3:0")
        # # self.my_ps.send_cmd(f"VSET4:0")
        # self.my_ps.send_cmd(f"VSET1:15")
        # # self.my_ps.send_cmd(f"VSET2:15")
        # self.my_ps.send_cmd("OUT1")
        # # self.my_ps.send_cmd("TRACK2")
        # time.sleep(1)
        # pdb.set_trace()
        #
        # from Tests.commFunctions import get_product_type,get_static_or_dynamic
        # if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic':
        #     # self.my_ps.send_cmd("TRACK2")
        #     # self.my_ps.send_cmd(f"VSET4:0")
        #     # self.my_ps.send_cmd(f"VSET3:0")
        #     # self.my_ps.send_cmd(f"VSET2:0")
        #     self.my_ps.send_cmd(f"VSET1:15")
        #     self.my_ps.send_cmd("OUT1")
        # elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static':
        #     # self.my_ps.send_cmd("TRACK1")
        #     # self.my_ps.send_cmd(f"VSET4:0")
        #     # self.my_ps.send_cmd(f"VSET3:0")
        #     # self.my_ps.send_cmd(f"VSET2:0")
        #     self.my_ps.send_cmd(f"VSET1:25")
        #     self.my_ps.send_cmd("OUT1")
        #
        # pdb.set_trace()
        from Tests.commFunctions import get_params_file,check_ping_exist
        for v in range(self.min_voltage, self.max_voltage + 1):
            try:
                # if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic':
                #     self.my_ps.send_cmd("TRACK2")
                # if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static':
                #     self.my_ps.send_cmd("TRACK1")
                # pdb.set_trace()
                # self.my_ps.send_cmd("OUT0")
                self.my_ps.send_cmd(f"VSET1:{v}")
                # time.sleep(0.5)
                # self.my_ps.send_cmd("OUT1")
                # pdb.set_trace()
                # self.my_ps.close()
                # check_ping_exist(get_params_file()["ips"]["unit_ip"])
                # self.my_ps = PowerSuplyGPD()
                time.sleep(2)
                self.my_ps.send_cmd("VOUT1?")
                time.sleep(1)
                # pdb.set_trace()
                ans = self.my_ps.read_data()
                print(f'ans:{ans}')
                # pdb.set_trace()
                self.voltages.append(float(ans[:-1]))
                time.sleep(1)
                self.my_ps.send_cmd("IOUT1?")
                # pdb.set_trace()
                time.sleep(3)
                ans1 = self.my_ps.read_data()
                time.sleep(1)
                print(f'ans1:{ans1}')
                self.my_ps.send_cmd("IOUT2?")
                # pdb.set_trace()
                time.sleep(2)
                ans2 = self.my_ps.read_data()
                print(f'ans2:{ans2}')
                current_res = float(ans1[:-1]) + float(ans2[:-1])
                print(f'current_res:{current_res}')
            except ValueError as valerr:
                tkinter.messagebox.showwarning(title="Automation power supply",
                                               message=f"Check power supply: {valerr}, could not read from ps device")
                self.currents.clear()
                time.sleep(2)
                # self.test_in_range(product_type,self.min_voltage, self.max_voltage)
                self.status.append(f"could not get reading from GPD-PW.ans:{ans},ans1:{ans1},ans2:{ans2}")
                print(f"could not get reading from GPD-PW.ans:{ans},ans1:{ans1},ans2:{ans2}")
                im.logger.log(logging.ERROR, f"could not get reading from GPD-PW.ans:{ans},ans1:{ans1},ans2:{ans2}")
            self.currents.append((current_res))
            time.sleep(0.5)
        # my_ps.send_cmd("OUT0")
        self.my_ps.send_cmd(f"VSET1:15")
        self.close_connection()
        # self.ws10.append([])
        # self.ws10.append(['v[V]', 'I[A]', 'P[W]'])
        print(f'self.voltages:{self.voltages}')
        print(f'len self.voltages:{len(self.voltages)}')
        print(f'self.currents:{self.currents}')
        print(f'len self.currents:{len(self.currents)}')
        for i in range(len(self.voltages)):
            # pdb.set_trace()
            print(f'self.voltages[i] * self.currents[i]:{self.voltages[i] * self.currents[i]}')
            # if self.pw_limits['max_pw'] > self.voltages[i] * self.currents[i] > self.pw_limits['min_pw']:
            self.powers.append(self.voltages[i] * self.currents[i])
            # self.ws10.append([self.voltages[i], self.currents[i], self.powers[i]])
        print(f'voltages are {self.voltages}')
        print(f'currents are {self.currents}')
        print(f'powers are {self.powers}')
<<<<<<< Updated upstream
=======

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
        turn_ps_on(1,'voltage_sweep')
        time.sleep(3)
        self.rcvD.set_TPC(20)
        self.rcvD.change_tx_state(2)
        counter = 0
        counter_bool = True
        while (self.rcvD.check_tx_state() or not (sum_ch_i(self.tpc_val,'voltage_sweep'))[0]) and counter_bool:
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



>>>>>>> Stashed changes
        # pdb.set_trace()
        # self.ws10.append([])
        # self.ws10.append(['v[V]', 'I[A]', 'P[W]'])
        # for i in range(len(self.voltages)):
        #     self.ws10.append([self.voltages[i], self.currents[i], self.powers[i]])

        self.me.set_product_type(product_type)
        self.me.saveTheWorkBookWithtimestamp()
        # pdb.set_trace()

        count_passes = 0
        for i,v in enumerate(self.powers):
            if self.pw_limits['max_pw'] > v > self.pw_limits['min_pw']:
                count_passes = count_passes + 1
            else:
                self.status.append(f"power value:{v},power index is:{i},current is:{self.currents[i]},voltage is:{self.voltages[i]} was not in limit:{self.pw_limits['min_pw']}-{self.pw_limits['max_pw']}")

        print(f'count_passes:{count_passes}')
        if count_passes == len(self.powers):
            self.voltageStatus.set("Pass")
            self.voltageSweepLbl.config(bg="pale green")
        else:
            from Tests.commFunctions import set_has_test_failed
            self.voltageStatus.set("Fail")
            self.voltageSweepLbl.config(bg="tomato")
            set_has_test_failed(True)

<<<<<<< Updated upstream
        # db
        from Tests.commFunctions import get_tester_db_name, get_serial_number
        voltage_sweep_dict = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "date": datetime.now(),
            "status": self.voltageStatus.get(),
            "volages": self.voltages,
            "currents": self.currents,
            "powers": self.powers,
            'details': self.status
        }
=======
        self.voltage_sweep_dict['end_date'] = self.end_time
        self.voltage_sweep_dict['test_duration'] = self.test_duration
        self.voltage_sweep_dict['status'] = self.voltageStatus.get()
        self.voltage_sweep_dict['tx_volages'] = self.tx_on_voltage
        self.voltage_sweep_dict['tx_currents'] = self.tx_on_currents
        self.voltage_sweep_dict['tx_powers'] = self.tx_on_powers
        self.voltage_sweep_dict['volages'] = self.voltages
        self.voltage_sweep_dict['currents'] = self.currents
        self.voltage_sweep_dict['powers'] = self.powers
        self.voltage_sweep_dict['details'] = self.status
>>>>>>> Stashed changes

        im.logger.log(logging.INFO, "saving to DB.")
        col_name = self.collection_names[30]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
        mycol.insert_one(voltage_sweep_dict)

        # add test results to general_tester_data
        from Tests.commFunctions import get_id_for_db_doc
        myquery = {"_id": self.id_general}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
        newvalues = {"$set": {'voltage_sweep_test_result': voltage_sweep_dict}}
        mycol.update_one(myquery, newvalues)

        print(f'Done Voltage Sweep Test At {datetime.now()}!')
        im.logger.log(logging.INFO, f'Done Voltage Sweep Test At {datetime.now()}!')


if __name__ == "__main__":
    volt_test = VoltageSweepTest()
    volt_test.my_ps.send_cmd(f"VSET1:15")
    volt_test.my_ps.send_cmd("OUT1")
    for i in range(10):
        an = volt_test.my_ps.read_data()
        print(f'an: {an}')
    # volt_test.test_in_range(20, 25)
