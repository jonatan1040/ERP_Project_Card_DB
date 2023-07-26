import struct
from time import *
# from ft_function import *
import subprocess
import datetime
from Drivers.ledScanner.ft_function import FTlib
from Tests.commFunctions import get_base_dir
import pathlib

# devcon_path = "C:\Windows\System32\devcon.exe"
print(f'get_base_dir():{get_base_dir()}')
# path_to_LibFTdll = pathlib.Path(base_dir, r'/tester_prog/Drivers/ledScanner/LibFT260/LibFT260.dll').as_posix()
path_to_LibFTdll = r'D:\pythonProject\ERP_Project_Card_DB\tester_prog\Drivers\ledScanner\LibFT260\LibFT260.dll'
print(f'path_to_LibFTdll:{path_to_LibFTdll}')
FT260_Vid = 0x0403
FT260_Pid = 0x6030
FT260_Clock_Rate = 100  # by default in khz (60-3400)
slave_address = 0x29  # for LTR-303 ALS
flag = 0x06
register_manufacturer_id = 0x87  # expected read 0x05
register_part_id = 0x86  # expected read b'\xa0'


def open_device_with_settings(path_to_LibFTdll, FT260_Vid, FT260_Pid, FT260_Clock_Rate):
    device = FTlib(path_to_LibFTdll)
    device.find_device_in_paths(FT260_Vid, FT260_Pid)
    device.openFtAsI2c(FT260_Vid, FT260_Pid, FT260_Clock_Rate)
    device.select_gpio2_func(0)  # # /// define DIO7 as GPIO and not OUT ACTIVE LOW like its wakeup default
    return device


def close_device(device):
    device.close_device()


def restart_device(device, devcon_path):
    close_device(device)
    subprocess.run([devcon_path, 'hwids', '=usb'], capture_output=True, text=True)
    subprocess.run([devcon_path, 'disable', 'USB\VID_0403&PID_6030'])
    sleep(1)
    subprocess.run([devcon_path, 'enable', 'USB\VID_0403&PID_6030'])


def write_and_read_register(device, slave_address, flag, register_address, bytes_to_read=1,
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
        device.ftI2cWrite(slave_address, flag, struct.pack("".join(packstr), register_address))
    wait = True
    while wait:
        result = device.ftI2cRead(slave_address, flag, bytes_to_read)
        time_now = datetime.datetime.now()
        if result != b'':
            wait = False
            return result
        elif time_now > end_time:
            wait = False
            return "no reply"


def read_manufacturer_id_register(device, slave_address=0x29, flag=0x06, data_to_write=0x87, bytes_to_read=1,
                                  number_of_times_to_write_data=1, timeout=5):
    result = write_and_read_register(device, slave_address, flag, data_to_write, bytes_to_read,
                                     number_of_times_to_write_data, timeout)
    result = f"{result}"  # i dont know why i didnt do str(), i think i forgot. not touching it now
    if result == r"b'\x05'":
        print("Data from register correct, connection successful")
    else:
        print("No Data")


def write_register_command(device, slave_address, flag, register_address, command):
    packstr = ['>', 'B', 'B']  # B for 8 bits, H for 16, I for 32
    device.ftI2cWrite(slave_address, flag, struct.pack("".join(packstr), int(register_address), int(command)))


def activate_and_get_gain_time(device, slave_address, flag, control_command, measure_command, control_register=0x80,
                               measure_register=0x85):
    als_gain = 0
    if control_command == 0x01:
        als_gain = 1
    elif control_command == 0x1D:
        als_gain = 96
    als_int_time = 0
    if measure_command == 0x03:
        als_int_time = 1
    elif measure_command == 0x12:
        als_int_time = 2
    elif measure_command == 0x1B:
        als_int_time = 4
    write_register_command(device, slave_address, flag, control_register, control_command)
    sleep(0.2)
    write_register_command(device, slave_address, flag, measure_register, measure_command)
    sleep(0.1)
    activation_status = write_and_read_register(device, slave_address, flag, control_register)
    activation_status = f"{activation_status}"
    if als_gain == 1 and activation_status == r"b'\x01'":
        print(f"The sensor was activated correctly with gain x1 and an integration time of {als_int_time}00ms")
    elif als_gain == 96 and activation_status == r"b'\x1d'":
        print(f"The sensor was activated correctly with gain x96 and an integration time of {als_int_time}00ms")
    else:
        print("not activated")
    return als_gain, als_int_time


def read_data_registers(device, slave_address, flag):
    data0 = write_and_read_register(device, slave_address, flag, 0x88)
    sleep(0.1)
    data1 = write_and_read_register(device, slave_address, flag, 0x89)
    sleep(0.1)
    data2 = write_and_read_register(device, slave_address, flag, 0x8A)
    sleep(0.1)
    data3 = write_and_read_register(device, slave_address, flag, 0x8B)
    print(f'data0:{data0}')
    print(f'data1:{data1}')
    print(f'data2:{data2}')
    print(f'data3:{data3}')
    try:
        channel_1_data = (data1[0] << 8) | data0[0]
        channel_0_data = (data3[0] << 8) | data2[0]
        truth_factor = 1
        print(f'channel_1_data:{channel_1_data}')
        print(f'channel_0_data:{channel_0_data}')
        return channel_1_data, channel_0_data, truth_factor
    except:
        KeyError
        # print("Couldn't get reading- trying again")
        channel_1_data = 0.1
        channel_0_data = 0.1
        print(f'channel_1_data2:{channel_1_data}')
        print(f'channel_0_data1:{channel_0_data}')
        truth_factor = 0
        return channel_1_data, channel_0_data, truth_factor


def calculate_lux(channel_1_data, channel_0_data, truth_factor, als_gain, als_int_time):
    lux1 = 0
    if truth_factor == 1:
        ratio = channel_1_data / (channel_0_data + channel_1_data)
        if ratio < 0.45:
            lux1 = ((1.7743 * channel_0_data) + (1.1059 * channel_1_data)) / als_gain / als_int_time
        elif 0.45 <= ratio < 0.64:
            lux1 = ((4.2785 * channel_0_data) - (1.9548 * channel_1_data)) / als_gain / als_int_time
        elif 0.64 <= ratio < 0.85:
            lux1 = ((0.5926 * channel_0_data) + (0.1185 * channel_1_data)) / als_gain / als_int_time
    print(f'lux1:{lux1}')
    return lux1


def get_lux(device, slave_address, flag, control_command, measure_command):
    meow = True
    start_time = datetime.datetime.now()
    time_diff = 0
    channel_1_data, channel_0_data, truth_factor = read_data_registers(device, slave_address, flag)
    while meow:
        channel_1_data, channel_0_data, truth_factor = read_data_registers(device, slave_address, flag)
        time_diff = int((datetime.datetime.now() - start_time).total_seconds())
        if truth_factor == 1 or time_diff > 3:
            print(f'truth_factor:{truth_factor}')
            print(f'time_diff:{time_diff}')
            meow = False
            print(f'meow:{meow}')
    # for i in range(10):
    #     channel_1_data, channel_0_data, truth_factor = read_data_registers(device, slave_address, flag)
    #     if truth_factor == 1:
    #         lux2 = calculate_lux(channel_1_data, channel_0_data, truth_factor, als_gain, als_int_time)
    #         print(f'lux2:{lux2}')
            # lux_readings = []
            # lux_readings.append(lux)
    lux2 = calculate_lux(channel_1_data, channel_0_data, truth_factor, als_gain, als_int_time)
    print(f'lux23:{lux2}')
    return lux2


device = open_device_with_settings(path_to_LibFTdll, FT260_Vid, FT260_Pid, FT260_Clock_Rate)
read_manufacturer_id_register(device)
als_gain, als_int_time = activate_and_get_gain_time(device, slave_address, flag, 0x1D, 0x12,
                                                    control_register=0x80, measure_register=0x85)
arr = []
for i in range(10):
    lux = get_lux(device, slave_address, flag, 0x1D, 0x12)
    # # print(lux)
    # if 24 > lux > 21:
    #     print("red")
    # elif 101 > lux > 98:
    #     # first_time = datetime.now().strftime('%M:%S.%f')
    #     sleep(0.1)
    #     print("green")
    # else:
    #     print(lux)
    print(f'lux111:{lux}')
    arr.append(lux)
print(f'arr:{arr}')
device.close_device()
