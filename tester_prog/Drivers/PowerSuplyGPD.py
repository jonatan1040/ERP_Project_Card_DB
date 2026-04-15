import serial
import time
import tkinter.messagebox
import pdb

# ISET<X>:<NR2>             Sets the output current.                range 0～3.200A
# ISET<X>?                  Returns the output current setting.
# VSET<X>:<NR2>             Sets the output voltage.                range 0～32.000V
# VSET<X>?                  Returns the output voltage setting.
# IOUT<X>?                  Returns the actual output current.
# VOUT<X>?                  Returns the actual output voltage.
# TRACK<NR1>                Selects the operation mode.
# BEEP<BOOLEAN>             Turn on or off the beep.
# OUT<BOOLEAN>              Turn on or off the output.              1 - ON, 0 - OFF
# STATUS?                   Returns the GPD-X303S status.
# *IDN?                     Returns the GPD-X303S identification.
# RCL<NR1>                  Recalls a panel setting.
# SAV<NR1>                  Saves the panel setting.
# HELP?                     Shows the command list.
# ERR?                      Returns the instrument error messages.
# BAUD<NR1>                 Sets the baud rate.                     0: 115200bps, 1: 57600bps, 2: 9600bps
# LOCAL                     Returns the instrument to local mode.


class PowerSuplyGPD:
    def __init__(self):
        try:
            from Tests.commFunctions import get_params_file
            self.ser = serial.Serial(get_params_file()['com_ports']['power_supply_gpd'], baudrate=9600, timeout=1) # get_params_file()['com_ports']['power_supply_gpd']
            print(f"get_params_file()['com_ports']['power_supply_gpd']:{get_params_file()['com_ports']['power_supply_gpd']}")
            # self.ser = serial.Serial('COM7', baudrate=9600, timeout=1) # get_params_file()['com_ports']['power_supply_gpd']
            # self.ser = serial.Serial('COM5', baudrate=9600, timeout=1) # get_params_file()['com_ports']['power_supply_gpd']
        except serial.serialutil.SerialException as exp:
            print(exp.args[0])
            tkinter.messagebox.showwarning(title="Automation Power Supply",
                                           message="Couldn't connect to Power Supply, check the USB cable.")
        print("connected to ps...")
        self.cmd_list = [
            '*IDN?',
            'ISET1?',
            'ISET2?',
            'ISET2?',
            'VSET1?',
            'VSET2?',
            'IOUT1?',
            'IOUT2?',
            'VOUT1?',
            'VOUT2?',
            "VSET1:13.5",
            "ISET1:3.1",
        ]

    def reconnect(self):
        from Tests.commFunctions import get_params_file
        self.ser = serial.Serial(get_params_file()['com_ports']['power_supply_gpd'], baudrate=9600, timeout=1)

    def send_cmd(self, cmd='*IDN?'):
        try:
            self.ser.write((cmd + '\n').encode())
        except AttributeError as ae:
            print("The cmd couldn't be sent, error is: ", ae)
        time.sleep(0.2)

    def read_data(self):
        data_from_serial = ''
        if self.ser.in_waiting:
            data_from_serial = self.ser.readline().decode('utf-8')
        return data_from_serial.split('\r')[0]

    def close(self):
        time.sleep(0.2)
        self.ser.close()
        print("connection to ps is closed...")


def test_control():
    my_ps = PowerSuplyGPD()
    my_ps.send_cmd("VSET1?")
    ans = my_ps.read_data()
    print(ans)
    my_ps.send_cmd()
    ans = my_ps.read_data()
    print(ans)
    my_ps.send_cmd(my_ps.cmd_list[1])
    ans = my_ps.read_data()
    print(ans)
    my_ps.send_cmd('ERR?')
    ans = my_ps.read_data()
    print(ans)
    my_ps.send_cmd("VSET1:12.0")
    my_ps.send_cmd("ISET1:3.2")
    my_ps.send_cmd("OUT0")
    my_ps.close()


def check_status():
    my_ps = PowerSuplyGPD()
    # my_ps.send_cmd("OUT1")
    my_ps.send_cmd('STATUS?')
    ans = my_ps.read_data()
    print(f'check_status ans:{ans}')
    my_ps.close()
    # print(f'ans[5]:{ans[5]}')
    return ans


def construct_test_string(test_name,tpc_val):
    from Tests.commFunctions import get_params_file,get_is_sau,get_is_16x16,get_static_or_dynamic,get_file_debugger,get_product_type
    result = []

    # Check conditions for prefix
    if get_is_sau():
        result.append("sau")
    elif get_is_16x16():
        result.append("16_16")

    # Add parameters to the string
    params = get_params_file()
    result.append(get_product_type().lower())
    result.append(get_static_or_dynamic().lower())
    result.append(test_name.lower())

    # Construct the string
    constructed_string = "_".join(result)
    get_file_debugger().debug(f"constructed_string:{constructed_string}")
    # Search in tx_check_current_options
    tx_check_options = params.get("tx_check_current_options", {})
    get_file_debugger().debug(f"tx_check_options:{tx_check_options}")
    key_found=False
    for key in tx_check_options.keys():
        if key.startswith(constructed_string):
            check_current = tx_check_options[key]["current_for_tpc"][tpc_val] - tx_check_options[key]["tx_check_current"]
            get_file_debugger().debug(f"check_current_inside:{check_current}")
            key_found = True
            return check_current
    if not key_found:
        # If not found
        import logging
        import TesterGUI.init_gui as im
        im.logger.log(logging.WARNING,f"did not found check_current object for this device")
        get_file_debugger().debug(f"did not found check_current object for this device")
        return 0

    # If not found
    import logging
    import TesterGUI.init_gui as im
    im.logger.log(logging.WARNING,f"did not found check_current object for this device")
    get_file_debugger().debug(f"did not found check_current object for this device")
    return 0


def sum_ch_i(tpc_val, test_name=''):
    from Tests.commFunctions import get_file_debugger
    my_ps = PowerSuplyGPD()
    my_ps.send_cmd("IOUT1?")
    ans1 = my_ps.read_data()
    my_ps.send_cmd("IOUT2?")
    ans2 = my_ps.read_data()
    my_ps.close()
    sum = float(ans1[:-1]) + float(ans2[:-1])
    get_file_debugger().debug(f"for test {test_name}: I1 - {ans1} , I2 - {ans2} , sum= {sum}")
    print(f"for test {test_name}: I1 - {ans1} , I2 - {ans2} , sum= {sum}")
    terminal_current = False
    check_current = construct_test_string(test_name,tpc_val)
    get_file_debugger().debug(f"for test {test_name} sum:{sum}")
    get_file_debugger().debug(f"for test {test_name} check_current1:{check_current}")
    print(f'for test {test_name} check_current1:{check_current}')
    get_file_debugger().debug(f"for test {test_name} tpc_val:{tpc_val}")
    print(f'for test {test_name} tpc_val:{tpc_val}')
    if sum >= check_current:
        terminal_current = True
    get_file_debugger().debug(f"for test {test_name} terminal_current:{terminal_current}")
    print(f'for test {test_name} terminal_current:{terminal_current}')
    return [terminal_current,sum]


def sum_ch_i_original():
    my_ps = PowerSuplyGPD()
    my_ps.send_cmd("IOUT1?")
    ans1 = my_ps.read_data()
    my_ps.send_cmd("IOUT2?")
    ans2 = my_ps.read_data()
    my_ps.close()
    sum = float(ans1[:-1]) + float(ans2[:-1])
    print(f"I1 - {ans1} , I2 - {ans2} , sum= {sum}")
    # terminal_current = False
    # if sum >= check_current:
    #     terminal_current = True
    return sum


def check_ps_currents():
    my_ps = PowerSuplyGPD()
    my_ps.send_cmd("IOUT1?")
    time.sleep(1)
    ans1 = float(my_ps.read_data()[:-1])
    my_ps.send_cmd("IOUT2?")
    time.sleep(1)
    ans2 = float(my_ps.read_data()[:-1])
    my_ps.close()
    # sum = float(ans1[:-1]) + float(ans2[:-1])
    print(f"I1 - {ans1} , I2 - {ans2}")
    print(f"type(ans1): {type(ans1)},type(ans2): {type(ans2)} ")
    # terminal_current = False
    # if sum >= check_current:
    #     terminal_current = True
    return [ans1,ans2]


def test_voltage():
    voltages = []
    currents = []
    my_ps = PowerSuplyGPD()
    my_ps.send_cmd(f"VSET1:25")
    # my_ps.send_cmd("OUT1")
    time.sleep(1)
    for v in range(12, 24):
        my_ps.send_cmd(f"VSET1:{v}")
        time.sleep(2.5)
        my_ps.send_cmd("VOUT1?")
        ans = my_ps.read_data()
        voltages.append(ans)
        time.sleep(0.5)
        my_ps.send_cmd("IOUT1?")
        ans = my_ps.read_data()
        currents.append(ans)
        time.sleep(0.5)
    # my_ps.send_cmd("OUT0")
    my_ps.close()
    print(f'voltages are {voltages}')
    print(f'currents are {currents}')


def turn_ps_output_on():
    my_ps = PowerSuplyGPD()
    # my_ps.send_cmd("OUT0")
    # my_ps.send_cmd('STATUS?')
    # ans = my_ps.read_data()
    # print(f'turn off {ans}')
    # time.sleep(3)
    # # my_ps.send_cmd("OUT1")
    # my_ps.send_cmd("TRACK2")
    # my_ps.send_cmd("OUT1")
    # my_ps.send_cmd(f"VSET1:15")
    # my_ps.send_cmd('STATUS?')
    # ans1 = my_ps.read_data()
    # print(f'turn on {ans1}')
    from Tests.commFunctions import check_ping_exist,get_params_file
    # import pdb
    # pdb.set_trace()
    my_ps.send_cmd("OUT0")
    time.sleep(3)
    my_ps.send_cmd('STATUS?')
    ans2 = my_ps.read_data()
    print(f'turn off {ans2}')
    # pdb.set_trace()
    # check_ping_exist(get_params_file()["ips"]["unit_ip"])
    # my_ps.send_cmd("OUT1")
    my_ps.close()
    # pdb.set_trace()
    my_ps = PowerSuplyGPD()
    my_ps.send_cmd("TRACK2")
    my_ps.send_cmd("OUT1")
    my_ps.send_cmd(f"VSET1:28")
    time.sleep(3)
    my_ps.send_cmd('STATUS?')
    ans3 = my_ps.read_data()
    print(f'turn on {ans3}')
    my_ps.close()
    # check_ping_exist('192.168.1.5')


if __name__ == "__main__":
    # check_ps_currents()
    # import pdb
    # gpd=PowerSuplyGPD()
    # gpd.send_cmd("OUT1")

    # pdb.set_trace()
    # voltages = []
    # currents = []
    # powers = []
    # for v in range(12,24):
    #     # if v >15:
    #     # gpd.send_cmd("TRACK2")
    #     gpd.send_cmd("OUT1")
    #     gpd.send_cmd(f"VSET1:{v}")
    #     # else:
    #     #     gpd.send_cmd("TRACK1")
    #     #     gpd.send_cmd("OUT1")
    #     #     gpd.send_cmd(f"VSET1:{v}")
    #     time.sleep(3.5)
    #     gpd.send_cmd("VOUT1?")
    #     # pdb.set_trace()
    #     ans = gpd.read_data()
    #     print(f'ans:{ans}')
    #     voltages.append(float(ans[:-1]))
    #     time.sleep(0.5)
    #     gpd.send_cmd("IOUT1?")
    #     # pdb.set_trace()
    #     ans1 = gpd.read_data()
    #     print(f'ans1:{ans1}')
    #     gpd.send_cmd("IOUT2?")
    #     # pdb.set_trace()
    #     ans2 = gpd.read_data()
    #     print(f'ans2:{ans2}')
    #     current_res = float(ans1[:-1]) + float(ans2[:-1])
    #     print(f'current_res:{current_res}')
    #     currents.append((current_res))
    # for i in range(len(voltages)):
    #     # pdb.set_trace()
    #     powers.append(voltages[i] * currents[i])
    #     print(f'self.voltages[i] * self.currents[i]:{voltages[i] * currents[i]}')
    # print(f'powers:{powers}')
    # gpd.send_cmd("TRACK2")
    # gpd.send_cmd(f"VSET4:0")
    # gpd.send_cmd(f"VSET3:0")
    # gpd.send_cmd(f"VSET2:0")
    # gpd.send_cmd(f"VSET1:15")
    # gpd.send_cmd("OUT0")
    # pdb.set_trace()
    # gpd.send_cmd("TRACK1")
    # gpd.send_cmd(f"VSET4:0")
    # gpd.send_cmd(f"VSET3:0")
    # gpd.send_cmd(f"VSET2:0")
    # gpd.send_cmd(f"VSET1:27")
    # gpd.send_cmd("OUT0")
    # time.sleep(5)
    # pdb.set_trace()
    # gpd.send_cmd(f"VSET1:15")
    # gpd.send_cmd(f"VSET2:15")
    # gpd.send_cmd("OUT1")
    # gpd.send_cmd(f"VSET1:{12}")
    # gpd.send_cmd("VOUT1?")
    # ans = gpd.read_data()
    # print(f'ans is:{ans}')
    # time.sleep(0.5)
    # gpd.send_cmd("IOUT1?")
    # ans1 = gpd.read_data()
    # print(f'ans1:{ans1}')
    # gpd.send_cmd("IOUT2?")
    # ans2 = gpd.read_data()
    # print(f'ans2:{ans2}')
    # gpd.close()
    # test_control()
    # test_voltage()
    # check_status()
    # sum_ch_i()
    # sum_ch_i_original()
    # check_status()
    turn_ps_output_on()
    # from Tests.commFunctions import turn_ps_on
    #turn_ps_on()
    print("Done")
