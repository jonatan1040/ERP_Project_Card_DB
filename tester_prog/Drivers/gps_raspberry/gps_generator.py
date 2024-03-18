import os
from datetime import *
import paramiko
from paramiko import SSHClient, AutoAddPolicy
import subprocess
import time

from Tests.commFunctions import reset_gps_amulator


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
    res = ''
    raspberry = SSHClient()
    raspberry.set_missing_host_key_policy(AutoAddPolicy())
    raspberry.connect(hostname, port, username, password)
    connection_to_raspberry = True
    command = f"cd Desktop/gps/gps-sdr-sim/player && ./plutoplayer -t gpssim1 -n 192.168.2.1 -a -{attenuation}"
    stdin, stdout, stderr = raspberry.exec_command(command, get_pty=True)
    print(f'stdin:{stdin}')
    print(f'stdout:{stdout}')
    print(f'stderr:{stderr}')
    for line in stdout:
        print(f'line:{line}')
        if "* Acquiring TX device" in line:
            connection_to_pluto = True
        elif "* Transmit starts..." in line:
            transmit_success = True
            start_time = datetime.now()
            print('transmitting')
        elif 'Done.' in line:
            res = 'done'
            # break    # break from function or it waits 2.5 minutes (transmit time)
    return connection_to_raspberry, connection_to_pluto, transmit_success, start_time, res


def reboot_raspberry_pi():
    hostname = 'raspberrypi.local'
    username = 'pi'
    password = 'raspberrypi4'
    try:
        ssh_client = paramiko.SSHClient()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh_client.connect(hostname, username=username, password=password)
        stdin, stdout, stderr = ssh_client.exec_command('sudo reboot')
        output = stdout.read().decode('utf-8')
        error = stderr.read().decode('utf-8')
        print(f"output:{output}")
        print(f"error:{error}")
        if output:
            print("Reboot command executed successfully.")
        elif error:
            print(f"Error occurred while executing reboot command: {error}")
        else:
            print("No output received from the command.")
            time.sleep(1)
            wait_for_reachable()
        ssh_client.close()
    except paramiko.AuthenticationException as auth_error:
        print(f"Authentication failed: {str(auth_error)}")
    except paramiko.SSHException as ssh_error:
        print(f"SSH connection failed: {str(ssh_error)}")
    except Exception as e:
        print(f"Error occurred: {str(e)}")


def ping_with_elevated_privileges():
    # Specify the hostname to ping
    hostname = 'raspberrypi.local'
    try:
        ping_output = subprocess.check_output(['ping', '-n', '1', hostname], shell=True)
        ping_response = ping_output.decode('utf-8')
        print(f"Ping response from {hostname}:")
        print(f'ping_response:{ping_response}')
    except subprocess.CalledProcessError as e:
        print(f"Error occurred while pinging {hostname}: {str(e)}")


def wait_for_reachable():
    hostname = 'raspberrypi.local'
    start_time = datetime.now()
    while True:
        try:
            subprocess.check_output(['ping', '-n', '1', hostname])
            print(f"Raspberry Pi ({hostname}) is reachable.")
            break
        except subprocess.CalledProcessError:
            print(f"Raspberry Pi ({hostname}) is not yet reachable. Waiting...")
            time.sleep(1)
            end_time = datetime.now()
            time_diff = end_time - start_time
            seconds_in_day = 24 * 60 * 60
            time_diff_arr = divmod(time_diff.days * seconds_in_day + time_diff.seconds, 60)[1]  # (minutes, seconds)
            print(f'time_diff_arr:{time_diff_arr}')
            if time_diff_arr > 120:
                break


if __name__ == '__main__':
    import pdb
    from Tests.commFunctions import turn_gps_amulator_off,turn_gps_amulator_on
    # Call the function to reboot the Raspberry Pi and wait for ping
    # reboot_raspberry_pi()
    # pdb.set_trace()
    # reboot_raspberry_pi()
    # turn_gps_amulator_off()
    # pdb.set_trace()
    # turn_gps_amulator_on()
    reset_gps_amulator()
    wait_for_reachable()
    connection_to_raspberry, connection_to_pluto, transmit_success, start_time, res = connect_to_raspberry_and_transmit(
        hostname="raspberrypi.local", port=22, username="pi", password="raspberrypi4", attenuation=5)
    print(f'res:{res}')
    counter = 1
    while res == 'done':
        connection_to_raspberry, connection_to_pluto, transmit_success, start_time, res = connect_to_raspberry_and_transmit(
            hostname="raspberrypi.local", port=22, username="pi", password="raspberrypi4", attenuation=0)
        print(connection_to_raspberry, connection_to_pluto, transmit_success, start_time, res)
        counter += 1
        if counter == 200:
            res= ''


    # Ping the hostname with elevated privileges on Windows and capture the response
    # ping_with_elevated_privileges()

