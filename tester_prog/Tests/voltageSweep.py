from Drivers.PowerSuplyGPD import *
from Tests.all_init import *


class VoltageSweepTest(allInitDefinitions):
    def __init__(self, voltageSweepStatus, idGeneral,voltageSweepLbl):
        self.my_ps = PowerSuplyGPD()
        self.status = []
        self.voltages = []
        self.currents = []
        self.powers = []
        self.id_general = idGeneral
        self.voltageStatus = voltageSweepStatus
        self.voltageSweepLbl = voltageSweepLbl
        from Tests.commFunctions import get_params_file
        self.pw_limits = get_params_file()["cells"][2]["tests"][10]["voltage_sweep"]
        super().__init__()

    def close_connection(self):
        self.my_ps.close()

    def test_in_range(self, product_type="Ku", min_voltage=12, max_voltage=24):
        im.logger.log(logging.INFO, f"Voltage Sweep Test Started at {datetime.now()}! ")

        self.voltageStatus.set("Execution")
        self.voltageSweepLbl.config(bg="gold2")

<<<<<<< Updated upstream
        # from Drivers.test import create_check_sw_hw_pic_regs_class
        # from Tests.commFunctions import turn_ps_on
        # turn_ps_on(0)
=======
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



        # pdb.set_trace()
        # from Tests.commFunctions import get_product_type, get_static_or_dynamic
        # self.rcvD.set_TPC(20)
        # self.rcvD.change_tx_state(2)
>>>>>>> Stashed changes
        # time.sleep(3)
        # create_check_sw_hw_pic_regs_class()

        im.logger.log(logging.INFO, "starting voltage sweep test...")
        # self.my_ps.send_cmd(f"VSET3:0")
        # self.my_ps.send_cmd(f"VSET4:0")
        self.my_ps.send_cmd(f"VSET1:15")
        # self.my_ps.send_cmd(f"VSET2:15")
        self.my_ps.send_cmd("OUT1")
        # self.my_ps.send_cmd("TRACK2")
        time.sleep(1)
        for v in range(min_voltage, max_voltage + 1):
            try:
                self.my_ps.send_cmd(f"VSET1:{v}")
                time.sleep(3.5)
                self.my_ps.send_cmd("VOUT1?")
                ans = self.my_ps.read_data()
                print(f'ans:{ans}')
                self.voltages.append(float(ans[:-1]))
                time.sleep(0.5)
                self.my_ps.send_cmd("IOUT1?")
                ans1 = self.my_ps.read_data()
                self.my_ps.send_cmd("IOUT2?")
                ans2 = self.my_ps.read_data()
                current_res = float(ans1[:-1]) + float(ans2[:-1])
            except ValueError as valerr:
                tkinter.messagebox.showwarning(title="Automation power supply",
                                               message=f"Check power supply: {valerr}, could not read from ps device")
                self.currents.clear()
                time.sleep(2)
                # self.test_in_range(product_type,min_voltage, max_voltage)
                self.status.append(f"could not get reading from GPD-PW.ans:{ans},ans1:{ans1},ans2:{ans2}")
                print(f"could not get reading from GPD-PW.ans:{ans},ans1:{ans1},ans2:{ans2}")
                im.logger.log(logging.ERROR, f"could not get reading from GPD-PW.ans:{ans},ans1:{ans1},ans2:{ans2}")
            self.currents.append(current_res)
            time.sleep(0.5)
        # my_ps.send_cmd("OUT0")
        self.my_ps.send_cmd(f"VSET1:15")
        self.close_connection()
        self.ws10.append([])
        self.ws10.append(['v[V]', 'I[A]', 'P[W]'])
        print(f'self.voltages:{self.voltages}')
        print(f'len self.voltages:{len(self.voltages)}')
        print(f'self.currents:{self.currents}')
        print(f'len self.currents:{len(self.currents)}')
        for i in range(len(self.voltages)):
            print(f'self.voltages[i] * self.currents[i]:{self.voltages[i] * self.currents[i]}')
            if self.pw_limits['max_pw'] > self.voltages[i] * self.currents[i] > self.pw_limits['min_pw']:
                self.powers.append(self.voltages[i] * self.currents[i])
                self.ws10.append([self.voltages[i], self.currents[i], self.powers[i]])
        print(f'voltages are {self.voltages}')
        print(f'currents are {self.currents}')
        # self.ws10.append([])
        # self.ws10.append(['v[V]', 'I[A]', 'P[W]'])
        # for i in range(len(self.voltages)):
        #     self.ws10.append([self.voltages[i], self.currents[i], self.powers[i]])

        self.me.set_product_type(product_type)
        self.me.saveTheWorkBookWithtimestamp()

        if self.currents and self.voltages and self.powers:
            self.voltageStatus.set("Pass")
            self.voltageSweepLbl.config(bg="pale green")
        else:
            from Tests.commFunctions import set_has_test_failed
            self.voltageStatus.set("Fail")
            self.voltageSweepLbl.config(bg="tomato")
            set_has_test_failed(True)

        # db
        from Tests.commFunctions import get_params_path, get_serial_number
        voltage_sweep_dict = {
            "location": get_params_path()['location'],
            "SN": get_serial_number(),
            "date": datetime.now(),
            "status": self.voltageStatus.get(),
            "test_id": self.id_general,
            "volages": self.voltages,
            "currents": self.currents,
            "powers": self.powers
        }

        im.logger.log(logging.INFO, "saving to DB.")
        col_name = self.collection_names[30]
        mycol = self.mydb[col_name]
        mycol.insert_one(voltage_sweep_dict)

        # add test results to general_tester_data
        from Tests.commFunctions import get_id_for_db_doc
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.mydb[col_name]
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
