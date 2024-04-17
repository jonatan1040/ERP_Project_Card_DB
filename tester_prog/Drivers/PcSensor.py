import os
import psutil
import time
import subprocess
import csv


class PcSensor:
    def __init__(self):
        from Tests.commFunctions import get_params_file
        # print(f"get_params_file()['paths']['pcsensor_result_file']: {get_params_file()['paths']['pcsensor_result_file']}")
        self.temp = 0
        # self.myfile = get_params_file()['paths']['pcsensor_result_file']
        self.myfile = r"C:\ERP_Project_Card_DB\TEMPerX\1.csv"

    def check_pc_sensor(self):
        from Tests.commFunctions import get_params_file
        if not ("TEMPer.exe" in (p.name() for p in psutil.process_iter())):
            # os.startfile(get_params_file()['paths']['pcsensor_run_file_location'])
            os.startfile(r"C:/Program Files (x86)/PCsensor/TEMPer/TEMPer.exe")
            time.sleep(0.05)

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
        import pdb
        pdb.set_trace()
        if os.path.exists(self.myfile):
            with open(self.myfile, 'r') as file:
                reader = csv.reader(file)
                next(reader)
                for row in reader:
                    print(f'row:{row}')
                    all_rows.append(row[1][:5])
                    print(f'all_rows:{all_rows}')
                all_rows.pop(0)
        sum = 0
        print(f'all_rows2:{all_rows}')
        for temp in all_rows:
            sum += float(temp)
        avg_temp = sum/len(all_rows)
        avg_temp = "%.2f" % avg_temp
        #     return all_rows[-1][1][:5]
        time.sleep(1)
        # os.remove(self.myfile)
        return [avg_temp,all_rows]

    def delete_file(self):
        if os.path.exists(self.myfile):
            os.remove(self.myfile)


if __name__ == "__main__":
    pcs = PcSensor()
    pcs.check_pc_sensor()
    time.sleep(1)
    pcs.close_temp()
    # pcs.read_temp()
    print(pcs.read_temp())
    pcs.delete_file()
    print("Done")
