from time import sleep
from datetime import *
from paramiko import SSHClient, AutoAddPolicy


def connect_to_raspberry_and_transmit(hostname, port, username, password, attenuation):
    """
    :param hostname: type string. "raspberry.local" or ip address of raspberry. local works better
    :param port: type int. SSH port. 22 default taken from putty
    :param username: type string. raspberry pi username. default "pi"
    :param password: type string. raspberry pi password. not default- "raspberrypi3"
    :param attenuation: type int. a positive value of attenuation (dB) to be applied by the SDR to the transmission.
    based on setup, need to find the value for gps fix without saturation or deadlocking
    :return: boolean , boolean, boolean, string. only relevant boolean for oleg- transmit_success. the rest can be used
     for debug in the future. start_time is the beginning of the transmission (if transmit_success) to be used in the
     future to know when the device has stopped transmitting (after 2.5 minutes).
    """
    connection_to_raspberry = False
    connection_to_pluto = False
    transmit_success = False
    start_time = 0
    raspberry = SSHClient()
    raspberry.set_missing_host_key_policy(AutoAddPolicy())
    raspberry.connect(hostname, port, username, password)
    connection_to_raspberry = True
    command = f"cd Desktop/gps/gps-sdr-sim/player && ./plutoplayer -t gpssim1 -n 192.168.2.1 -a -{attenuation}"
    stdin, stdout, stderr = raspberry.exec_command(command, get_pty=True)
    for line in stdout:
        if "* Acquiring TX device" in line:
            connection_to_pluto = True
        elif "* Transmit starts..." in line:
            transmit_success = True
            start_time = datetime.now()
            break    # break from function or it waits 2.5 minutes (transmit time)
    return connection_to_raspberry, connection_to_pluto, transmit_success, start_time


connection_to_raspberry, connection_to_pluto, transmit_success, start_time = connect_to_raspberry_and_transmit(
    hostname="raspberrypi.local", port=22, username="pi", password="raspberrypi3", attenuation=45)
print(connection_to_raspberry, connection_to_pluto, transmit_success, start_time)
