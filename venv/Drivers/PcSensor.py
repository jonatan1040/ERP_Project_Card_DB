import os
import psutil
import time
import subprocess
import csv


class PcSensor:
    def __init__(self):
        self.temp = 0
        self.myfile = 'C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB/TEMPerX/1.csv'

    def check_pc_sensor(self):
        if not ("TEMPer.exe" in (p.name() for p in psutil.process_iter())):
            os.startfile("C:/Program Files (x86)/PCsensor/TEMPer_V26.2/TEMPer.exe")
            time.sleep(5.5)

    def print_all_proccess(self):
        for p in psutil.process_iter():
            print(p.name())

    def close_temp(self):
        # import wmi library
        import wmi

        # This variable ti would be used
        # as a parity and counter for the
        # terminating processes
        ti = 0

        # This variable stores the name
        # of the process we are terminating
        # The extension should also be
        # included in the name
        name = 'TEMPer.exe'

        # Initializing the wmi object
        f = wmi.WMI()

        # Iterating through all the
        # running processes
        for process in f.Win32_Process():

            # Checking whether the process
            # name matches our specified name
            if process.name == name:
                # If the name matches,
                # terminate the process
                process.Terminate()

                # This increment would acknowledge
                # about the termination of the
                # Processes, and would serve as
                # a counter of the number of processes
                # terminated under the same name
                ti += 1

        # True only if the value of
        # ti didn't get incremented
        # Therefore implying the
        # process under the given
        # name is not found
        if ti == 0:
            # An output to inform the
            # user about the error
            print("Process not found!!!")

    def read_temp(self):
        all_rows = []
        if os.path.exists(self.myfile):
            with open(self.myfile, 'r') as file:
                reader = csv.reader(file)
                for row in reader:
                    all_rows.append(row)
            return all_rows[-1][1][:5]
        return None

    def delete_file(self):
        if os.path.exists(self.myfile):
            os.remove(self.myfile)


if __name__ == "__main__":
    pcs = PcSensor()
    pcs.check_pc_sensor()
    time.sleep(1)
    pcs.close_temp()
    print(pcs.read_temp())
    pcs.delete_file()
    print("Done")
