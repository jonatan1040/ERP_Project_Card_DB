from Drivers.PowerSuplyGPD import *
from Tests.all_init import *


class VoltageSweepTest(allInitDefinitions):
    def __init__(self, voltageSweepStatus, idGeneral,voltageSweepLbl):
        self.my_ps = PowerSuplyGPD()
        self.voltages = []
        self.currents = []
        self.powers = []
        self.id_general = idGeneral
        self.voltageStatus = voltageSweepStatus
        self.voltageSweepLbl = voltageSweepLbl
        super().__init__()

    def close_connection(self):
        self.my_ps.close()

    def test_in_range(self, product_type="Ku", min_voltage=12, max_voltage=24):
        im.logger.log(logging.INFO, f"Voltage Sweep Test Started at {datetime.now()}! ")

        self.voltageStatus.set("Execution")
        self.voltageSweepLbl.config(bg="gold2")

        im.logger.log(logging.INFO, "starting voltage sweep test...")
        # self.my_ps.send_cmd(f"VSET3:0")
        # self.my_ps.send_cmd(f"VSET4:0")
        self.my_ps.send_cmd(f"VSET1:15")
        # self.my_ps.send_cmd(f"VSET2:15")
        self.my_ps.send_cmd("OUT1")
        # self.my_ps.send_cmd("TRACK2")
        time.sleep(1)
        for v in range(min_voltage, max_voltage + 1):
            self.my_ps.send_cmd(f"VSET1:{v}")
            time.sleep(3.5)
            self.my_ps.send_cmd("VOUT1?")
            ans = self.my_ps.read_data()
            self.voltages.append(float(ans[:-1]))
            time.sleep(0.5)
            self.my_ps.send_cmd("IOUT1?")
            ans1 = self.my_ps.read_data()
            self.my_ps.send_cmd("IOUT2?")
            ans2 = self.my_ps.read_data()
            try:
                current_res = float(ans1[:-1]) + float(ans2[:-1])
            except ValueError as valerr:
                tkinter.messagebox.showwarning(title="Automation power supply",
                                               message=f"Check power supply: {valerr}")
                self.currents.clear()
                time.sleep(2)
                self.test_in_range(product_type,min_voltage, max_voltage)
            self.currents.append(current_res)
            time.sleep(0.5)
        # my_ps.send_cmd("OUT0")
        self.my_ps.send_cmd(f"VSET1:15")
        self.close_connection()
        for i in range(len(self.voltages)):
            self.powers.append(self.voltages[i] * self.currents[i])
        print(f'voltages are {self.voltages}')
        print(f'currents are {self.currents}')
        self.ws1.append([])
        self.ws1.append(['v[V]', 'I[A]', 'P[W]'])
        for i in range(len(self.voltages)):
            self.ws1.append([self.voltages[i], self.currents[i], self.powers[i]])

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
        from Tests.commFunctions import  get_params_path, get_serial_number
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

        print(f'Done Voltage Sweep Test At {datetime.now()}!')
        im.logger.log(logging.INFO, f'Done Voltage Sweep Test At {datetime.now()}!')



if __name__ == "__main__":
    volt_test = VoltageSweepTest()
    volt_test.test_in_range(20, 25)
