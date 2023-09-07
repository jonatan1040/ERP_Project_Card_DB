import struct
from time import *
# from ft_function import *
import subprocess
import datetime
from Drivers.ledScanner.ft_function import FTlib
from Tests.commFunctions import get_base_dir, get_file_debugger
import pathlib


class LedScanner:
    def __init__(self):
        # devcon_path = "C:\Windows\System32\devcon.exe"
        print(f'get_base_dir():{get_base_dir()}')
        self.path_to_LibFTdll = pathlib.Path(get_base_dir(), r'tester_prog\Drivers\ledScanner\LibFT260\LibFT260.dll').as_posix()
        # self.path_to_LibFTdll = r'C:\Users\3265883\PycharmProjects\ERP_Project_Card_DB\tester_prog\Drivers\ledScanner\LibFT260\LibFT260.dll'
        print(f'path_to_LibFTdll:{self.path_to_LibFTdll}')
        self.FT260_Vid = 0x0403
        self.FT260_Pid = 0x6030
        self.FT260_Clock_Rate = 100  # by default in khz (60-3400)
        self.slave_address = 0x29  # for LTR-303 ALS
        self.flag = 0x06
        self.register_manufacturer_id = 0x87  # expected read 0x05
        self.register_part_id = 0x86  # expected read b'\xa0'
        self.als_gain = 0
        self.als_int_time = 0
        # self.device = ''
        self.device = FTlib(self.path_to_LibFTdll)

    def open_device_with_settings(self):
        # self.device = FTlib(self.path_to_LibFTdll)
        self.device.find_device_in_paths(self.FT260_Vid, self.FT260_Pid)
        self.device.openFtAsI2c(self.FT260_Vid, self.FT260_Pid, self.FT260_Clock_Rate)
        self.device.select_gpio2_func(0)  # # /// define DIO7 as GPIO and not OUT ACTIVE LOW like its wakeup default

    def close_device(self):
        self.device.close_device()

    def restart_device(self, devcon_path):
        self.close_device()
        subprocess.run([devcon_path, 'hwids', '=usb'], capture_output=True, text=True)
        subprocess.run([devcon_path, 'disable', 'USB\VID_0403&PID_6030'])
        sleep(1)
        subprocess.run([devcon_path, 'enable', 'USB\VID_0403&PID_6030'])

    def write_and_read_register(self, register_address, bytes_to_read=1,
                                number_of_times_to_write_data=1, timeout=1):
        """
        :param device
        :param slave_address: hexadecimal int (0x50)
        :param flag: hexadecimal int representing flag type *0x02 start, 0x03 repeated start, 0x04 stop, 0x06 start and stop
        :param data_to_write: hexadecimal int (0x86)
        :param bytes_to_read: int
        :param number_of_times_to_write_data: int
        :param timeout: int, secs for read timeout resulting in fail
        """
        start_time = datetime.datetime.now()
        end_time = start_time + datetime.timedelta(seconds=timeout)
        packstr = ['>', 'B']
        for i in range(number_of_times_to_write_data):
            self.device.ftI2cWrite(self.slave_address, self.flag, struct.pack("".join(packstr), register_address))
        wait = True
        while wait:
            result = self.device.ftI2cRead(self.slave_address, self.flag, bytes_to_read)
            time_now = datetime.datetime.now()
            if result != b'':
                wait = False
                return result
            elif time_now > end_time:
                wait = False
                return "no reply"

    def read_manufacturer_id_register(self, data_to_write=0x87, bytes_to_read=1,
                                      number_of_times_to_write_data=1, timeout=5):
        result = self.write_and_read_register(data_to_write, bytes_to_read, number_of_times_to_write_data, timeout)
        result = f"{result}"  # i dont know why i didnt do str(), i think i forgot. not touching it now
        if result == r"b'\x05'":
            print("Data from register correct, connection successful")
        else:
            print("No Data")

    def write_register_command(self, register_address, command):
        packstr = ['>', 'B', 'B']  # B for 8 bits, H for 16, I for 32
        self.device.ftI2cWrite(self.slave_address, self.flag,
                               struct.pack("".join(packstr), int(register_address), int(command)))

    def activate_and_get_gain_time(self, control_command, measure_command, control_register=0x80,
                                   measure_register=0x85):
        self.als_gain = 0
        if control_command == 0x01:
            self.als_gain = 1
        elif control_command == 0x1D:
            self.als_gain = 96
        self.als_int_time = 0
        if measure_command == 0x03:
            self.als_int_time = 1
        elif measure_command == 0x12:
            self.als_int_time = 2
        elif measure_command == 0x1B:
            self.als_int_time = 4
        self.write_register_command(control_register, control_command)
        sleep(0.2)
        self.write_register_command(measure_register, measure_command)
        sleep(0.1)
        activation_status = self.write_and_read_register(control_register)
        activation_status = f"{activation_status}"
        if self.als_gain == 1 and activation_status == r"b'\x01'":
            print(f"The sensor was activated correctly with gain x1 and an integration time of {self.als_int_time}00ms")
        elif self.als_gain == 96 and activation_status == r"b'\x1d'":
            print(
                f"The sensor was activated correctly with gain x96 and an integration time of {self.als_int_time}00ms")
        else:
            print("not activated")

    def read_data_registers(self):
        data0 = self.write_and_read_register(0x88)
        get_file_debugger().debug(f"data0: {data0}")
        sleep(0.1)
        data1 = self.write_and_read_register(0x89)
        get_file_debugger().debug(f"data1: {data1}")
        sleep(0.1)
        data2 = self.write_and_read_register(0x8A)
        get_file_debugger().debug(f"data2: {data2}")
        sleep(0.1)
        data3 = self.write_and_read_register(0x8B)
        get_file_debugger().debug(f"data3: {data3}")
        print(f'data0:{data0}')
        print(f'data1:{data1}')
        print(f'data2:{data2}')
        print(f'data3:{data3}')
        try:
            channel_1_data = (data1[0] << 8) | data0[0]
            get_file_debugger().debug(f"channel_1_data: {channel_1_data}")
            channel_0_data = (data3[0] << 8) | data2[0]
            get_file_debugger().debug(f"channel_0_data: {channel_0_data}")
            truth_factor = 1
            print(f'channel_1_data:{channel_1_data}')
            print(f'channel_0_data:{channel_0_data}')
            return channel_1_data, channel_0_data, truth_factor
        except Exception as e:
            print("Couldn't get reading- trying again")
            channel_1_data = 0.1
            channel_0_data = 0.1
            print(f'channel_1_data2:{channel_1_data}')
            print(f'channel_0_data1:{channel_0_data}')
            truth_factor = 0
            return channel_1_data, channel_0_data, truth_factor

    def calculate_lux(self, channel_1_data, channel_0_data, truth_factor):
        lux1 = 0
        if truth_factor == 1:
            ratio = channel_1_data / (channel_0_data + channel_1_data)
            get_file_debugger().debug(f"ratio: {ratio}")
            if ratio < 0.45:
                lux1 = ((1.7743 * channel_0_data) + (1.1059 * channel_1_data)) / self.als_gain / self.als_int_time
                get_file_debugger().debug(f"lux1_1: {lux1}")
            elif 0.45 <= ratio < 0.64:
                lux1 = ((4.2785 * channel_0_data) - (1.9548 * channel_1_data)) / self.als_gain / self.als_int_time
                get_file_debugger().debug(f"lux1_2: {lux1}")
            elif 0.64 <= ratio < 0.85:
                lux1 = ((0.5926 * channel_0_data) + (0.1185 * channel_1_data)) / self.als_gain / self.als_int_time
                get_file_debugger().debug(f"lux1_3: {lux1}")
        print(f'lux1:{lux1}')
        return lux1

    def get_lux(self, control_command, measure_command):
        meow = True
        start_time = datetime.datetime.now()
        time_diff = 0
        channel_1_data, channel_0_data, truth_factor = self.read_data_registers()
        while meow:
            channel_1_data, channel_0_data, truth_factor = self.read_data_registers()
            time_diff = int((datetime.datetime.now() - start_time).total_seconds())
            if truth_factor == 1 or time_diff > 3:
                print(f'truth_factor:{truth_factor}')
                print(f'time_diff:{time_diff}')
                meow = False
                print(f'meow:{meow}')
        lux2 = self.calculate_lux(channel_1_data, channel_0_data, truth_factor)
        print(f'lux23:{lux2}')
        get_file_debugger().debug(f"lux23: {lux2}")
        return lux2


if __name__ == '__main__':
    ledscanner = LedScanner()
    ledscanner.open_device_with_settings()
    ledscanner.read_manufacturer_id_register()
    ledscanner.activate_and_get_gain_time(0x1D, 0x12)

    arr = []
    start_time = datetime.datetime.now()

    for i in range(5):
        lux = ledscanner.get_lux(0x1D, 0x12)
        print(f'lux111:{lux}')
        arr.append(lux)
    time_diff = int((datetime.datetime.now() - start_time).total_seconds())
    print(f'time_diff2:{time_diff}')
    print(f'arr:{arr}')
    print(f'type(arr[0]):{type(arr[0])}')
    ledscanner.close_device()
    has_non_zero = any(num != 0 for num in arr)
    if has_non_zero:
        print("The list contains numbers not equal to zero.")
        led_res = True
    else:
        print("The list contains only zeros.")
        led_res = False
    print(f'led_res: {led_res}')
