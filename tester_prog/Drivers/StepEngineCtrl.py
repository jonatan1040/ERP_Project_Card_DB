import pdb

import pymongo
import serial
import threading
import time
import datetime
import tkinter.messagebox


class MyStepEngine():
    def __init__(self, engine_type):
        from Tests.commFunctions import get_params_file
        try:
<<<<<<< Updated upstream
            self.ser = serial.Serial(get_params_file()['com_ports']['step_engine'], baudrate=115200, timeout=None) # get_params_file()['com_ports']['step_engine']
            # self.ser = serial.Serial('COM3', baudrate=115200,timeout=None)  # get_params_file()['com_ports']['step_engine']
=======
            from Tests.commFunctions import get_params_file,get_file_debugger
            self.ser = serial.Serial(get_params_file()['com_ports']['step_engine'], baudrate=9600, timeout=0) # get_params_file()['com_ports']['step_engine']
            # self.ser = serial.Serial('COM7', baudrate=115200,timeout=None)  # get_params_file()['com_ports']['step_engine']
>>>>>>> Stashed changes
            # self.ser = serial.Serial('COM3', baudrate=115200, timeout=None) # get_params_file()['com_ports']['step_engine']
            get_file_debugger().debug(f"self.ser:{self.ser}")
        except:
            print("turn engine ON ( and check if connected ) ... and press yes")
            ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                    message="turn engine ON ( and check if connected ) ... and press Retry1")
            if ans:

                self.__init__(engine_type)
            else:
                print("press yes when told...")
                tkinter.messagebox.showwarning(title="Automation warning",
                                               message="press OK when Engine is ON...")
                self.__init__(engine_type)
        print("Session serial with engine is now open.")
        self.read_from_engine = threading.Thread(target=self.thread_func)
        self.read_from_engine.start()
        self.engineType = engine_type
        self.stop_threads = False
        self.data_from_serial = ""
        self.location = 500
        self.finish_flag = False  # for all kinds of rotate
        self.home_flag = False
        self.location_flag = False

    def reconnect(self):
<<<<<<< Updated upstream
        from Tests.commFunctions import get_params_file
        try:
            self.ser = serial.Serial(get_params_file()['com_ports']['step_engine'], baudrate=115200, timeout=None)
=======
        from Tests.commFunctions import get_file_debugger
        try:
            from Tests.commFunctions import get_params_file
            self.ser = serial.Serial(get_params_file()['com_ports']['step_engine'], baudrate=9600, timeout=0)
            get_file_debugger().debug(f"self.ser reconnect:{self.ser}")
>>>>>>> Stashed changes
        except:
            print("turn engine ON... and press yes")
            ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                    message="turn engine ON ( and check if connected ) ... and press Retry2")
            if ans:
                self.reconnect()
            else:
                print("press yes when told...")
                tkinter.messagebox.showwarning(title="Automation warning",
                                               message="press OK when Engine is ON...")
                self.reconnect()

    def thread_func(self):
        from Tests.commFunctions import get_file_debugger
        err_indx = 0
        while True:
            try:
                if self.ser.in_waiting:
                    get_file_debugger().debug(f"self.ser.in_waiting thread_func:{self.ser.in_waiting}")
                    self.read_data()
                time.sleep(0.0000001)
                if self.stop_threads:
                    break
            except:
                print("check connection with Engine.")
                err_indx += 1
                if err_indx > 20:
                    tkinter.messagebox.showwarning(title="Automation",
                                                   message="Reconnect connection with Step Engine and coninue.")
                time.sleep(1)
                self.thread_func()

    def read_data(self):
        from Tests.commFunctions import get_file_debugger
        if self.ser.in_waiting:
            get_file_debugger().debug(f"self.ser.in_waiting read_data:{self.ser.in_waiting}")
            self.data_from_serial = self.ser.readline().decode('utf-8')
            get_file_debugger().debug(f"self.data_from_serial read_data:{self.data_from_serial}")
            print(self.data_from_serial)

            if self.data_from_serial == "LOCATION1\r\n":
                self.location_flag = True
                get_file_debugger().debug(f"self.location_flag read_data:{self.location_flag}")
                self.location = self.ser.readline().decode('utf-8')
                get_file_debugger().debug(f"self.location read_data:{self.location}")
                print("the location is {}".format(self.location))

            if self.data_from_serial == "LOCATION2\r\n":
                self.location_flag = True
                get_file_debugger().debug(f"self.location_flag read_data2:{self.location_flag}")
                self.location = self.ser.readline().decode('utf-8')
                get_file_debugger().debug(f"self.location read_data2:{self.location}")
                print("the location is {}".format(self.location))

            if self.data_from_serial == "FINISHED1\r\n":
                self.finish_flag = True
                get_file_debugger().debug(f"self.finish_flag read_data:{self.finish_flag}")
            if "FINISHED1" in self.data_from_serial:
                self.finish_flag = True
                get_file_debugger().debug(f"self.finish_flag2 read_data:{self.finish_flag}")

            if self.data_from_serial == "NOW HOME1\r\n":
                self.home_flag = True
                get_file_debugger().debug(f"self.home_flag read_data:{self.home_flag}")

            if self.data_from_serial == "FINISHED2\r\n":
                self.finish_flag = True
                get_file_debugger().debug(f"self.finish_flag3 read_data:{self.finish_flag}")
            if "FINISHED2" in self.data_from_serial:
                self.finish_flag = True
                get_file_debugger().debug(f"self.finish_flag4 read_data:{self.finish_flag}")

            if self.data_from_serial == "NOW HOME2\r\n":
                self.home_flag = True
                get_file_debugger().debug(f"self.home_flag2 read_data:{self.home_flag}")

    def rotate_relative_cw(self, degrees):
        from Tests.commFunctions import get_file_debugger
        if self.engineType == "azimuth":
            get_file_debugger().debug(f"self.engineType rotate_relative_cw:{self.engineType}")
            cmd = "w"
            get_file_debugger().debug(f"cmd rotate_relative_cw:{cmd}")
        elif self.engineType == "elevation":
            get_file_debugger().debug(f"self.engineType2 rotate_relative_cw:{self.engineType}")
            cmd = "w".upper()
            get_file_debugger().debug(f"cmd rotate_relative_cw:{cmd}")
        else:
            print("No Engine !")
            get_file_debugger().debug(f"No Engine !")
        try:
            self.finish_flag = False
            get_file_debugger().debug(f"self.finish_flag rotate_relative_cw:{self.finish_flag}")
            get_file_debugger().debug(f"cmd.encode() rotate_relative_cw:{cmd.encode()}")
            self.ser.write(cmd.encode())
            # get_file_debugger().debug(f"(degrees + '\n').encode() rotate_relative_cw:{(degrees + '\n').encode()}")
            self.ser.write((degrees + '\n').encode())
            get_file_debugger().debug(f"self.finish_flag2 rotate_relative_cw:{self.finish_flag}")
            while not self.finish_flag:
                time.sleep(0.0001)
        except ValueError:
            print("some error", ValueError)

    def rotate_relative_ccw(self, degrees):
        if self.engineType == "azimuth":
            cmd = "x"
        elif self.engineType == "elevation":
            cmd = "x".upper()
        else:
            print("No Engine !")
        try:
            self.finish_flag = False
            self.ser.write(cmd.encode())
            self.ser.write((degrees + '\n').encode())
            while not self.finish_flag:
                time.sleep(0.0001)
        except ValueError:
            print("some error", ValueError)

    def rotate_absolute(self, degrees):
        from Tests.commFunctions import get_file_debugger
        degrees = str(degrees)
        get_file_debugger().debug(f"degrees rotate_absolute:{degrees}")
        if self.engineType == "azimuth":
            get_file_debugger().debug(f"self.engineType rotate_absolute:{self.engineType}")
            cmd = "a"
            get_file_debugger().debug(f"cmd rotate_absolute:{cmd}")
        elif self.engineType == "elevation":
            get_file_debugger().debug(f"self.engineType2 rotate_absolute:{self.engineType}")
            cmd = "a".upper()
            get_file_debugger().debug(f"cmd2 rotate_absolute:{cmd}")
        else:
            print("No Engine !")
            get_file_debugger().debug(f"No Engine ! rotate_absolute:{degrees}")
        try:
            self.finish_flag = False
            print(f'degrees:{degrees}')
            print(f'type(degrees):{type(degrees)}')
            get_file_debugger().debug(f"degrees rotate_absolute:{degrees}")
            get_file_debugger().debug(f"cmd.encode() rotate_absolute:{cmd.encode()}")
            self.ser.write(cmd.encode())
            self.ser.write((degrees + '\n').encode())
            while not self.finish_flag:
                time.sleep(0.0001)
        except ValueError:
            print("some error", ValueError)
            get_file_debugger().debug(f"some error rotate_absolute")

    def stop(self):
        if self.engineType == "azimuth":
            cmd = "s"
        elif self.engineType == "elevation":
            cmd = "s".upper()
        else:
            print("No Engine !")
        try:
            self.ser.write(cmd.encode())
            time.sleep(1)
        except ValueError:
            print("some error", ValueError)

    def get_location(self):
        if self.engineType == "azimuth":
            cmd = "e"
        elif self.engineType == "elevation":
            cmd = "e".upper()
        else:
            print("No Engine !")
        try:
            self.location_flag = False
            self.ser.write(cmd.encode())
            while not self.location_flag:
                time.sleep(0.0001)

        except ValueError:
            print("some error", ValueError)

    def get_to_home(self):
        from Tests.commFunctions import get_file_debugger
        self.rotate_absolute("-10")
        if self.engineType == "azimuth":
            get_file_debugger().debug(f"self.engineType get_to_home:{self.engineType}")
            cmd = "h"
            get_file_debugger().debug(f"cmd get_to_home:{cmd}")
        elif self.engineType == "elevation":
            get_file_debugger().debug(f"self.engineType2 get_to_home:{self.engineType}")
            cmd = "h".upper()
            get_file_debugger().debug(f"cmd2 get_to_home:{cmd}")
        else:
            print("No Engine !")
            get_file_debugger().debug(f"No Engine ! get_to_home:{self.engineType}")
        try:
            self.home_flag = False
            get_file_debugger().debug(f"self.home_flag get_to_home:{self.home_flag}")
            get_file_debugger().debug(f"cmd.encode() get_to_home:{cmd.encode()}")
            self.ser.write(cmd.encode())
            while not self.home_flag:
                time.sleep(0.0001)
        except ValueError:
            print("some error", ValueError)
            get_file_debugger().debug(f"self.engineType set_speed:{self.engineType}")

    def set_zero(self):
        if self.engineType == "azimuth":
            cmd = "o"
        elif self.engineType == "elevation":
            cmd = "o".upper()
        else:
            print("No Engine !")
        try:
            self.ser.write(cmd.encode())
            print("Kaufman R&D", "Current Location\n   Is Set To 0.00")
            time.sleep(1)
        except ValueError:
            print("some error", ValueError)

    def set_speed(self, speed):
        from Tests.commFunctions import get_file_debugger
        get_file_debugger().debug(f"speed set_speed:{speed}")
        if self.engineType == "azimuth":
            get_file_debugger().debug(f"self.engineType set_speed:{self.engineType}")
            cmd = "d"
            get_file_debugger().debug(f"cmd set_speed:{cmd}")
        elif self.engineType == "elevation":
            get_file_debugger().debug(f"self.engineType set_speed:{self.engineType}")
            cmd = "d".upper()
            get_file_debugger().debug(f"cmd2 set_speed:{cmd}")
        else:
            print("No Engine !")
            get_file_debugger().debug(f"No Engine ! set_speed")
        if int(speed) > 10 or int(speed) < 1:
            print("speed is only between 1 to 10.")
            get_file_debugger().debug(f"speed is only between 1 to 10.")
        try:
            get_file_debugger().debug(f"cmd.encode() set_speed:{cmd.encode()}")
            self.ser.write(cmd.encode())
            # get_file_debugger().debug(f"(speed + '\n').encode() set_speed:{(speed + '\n').encode()}")
            self.ser.write((speed + '\n').encode())
            time.sleep(1)
        except ValueError:
            print("some error", ValueError)
            get_file_debugger().debug(f"some error set_speed")

    def check_communication(self):
        from Tests.commFunctions import get_file_debugger
        try:
            get_file_debugger().debug(f"check_communication")
            time.sleep(0.5)
            self.ser.write('q'.encode())
        except ValueError:
            print('some error', ValueError)
            get_file_debugger().debug(f"some error")

    def change_engine_type(self):
        from Tests.commFunctions import get_file_debugger
        if self.engineType == "azimuth":
            self.engineType = "elevation"
            get_file_debugger().debug(f"self.engineType change_engine_type:{self.engineType}")
        elif self.engineType == "elevation":
            self.engineType = "azimuth"
            get_file_debugger().debug(f"self.engineType change_engine_type:{self.engineType}")
        else:
            print("No Engine !")

    def Is_moving(self):
        self.get_location()
        a = float(self.location)
        time.sleep(1)
        self.get_location()
        b = float(self.location)
        return (a - b)

    def close_engine(self):
        from Tests.commFunctions import get_file_debugger
        get_file_debugger().debug(f"close_engine")
        time.sleep(2)
        self.stop_threads = True
        while self.read_from_engine.is_alive():
            time.sleep(0.01)
        self.read_from_engine.join()
        self.ser.close()
        print("Session with engine is now closed.")

    def get_eirp_sa_results(self,freq,span,ref,rbw,vbw,angels,angle_y):
    # def get_eirp_sa_results(self, freq, span, ref, rbw, vbw, angels, obj, angle_y, bb60c):
        from bb_series.examples.python.bb60c import bb60c_scpi2
        bb60c = bb60c_scpi2()
        # my_eng = MyStepEngine("azimuth")  # azimuth, elevation need to have 5 degrees up
        # my_eng.check_communication()
        # r = list(range(-35, 35, 1))
        bb60c.open_device()
        # bb60c.fullpreset()
        bb60c.device_configure(center=3.0 * 1e9, span=20.0 * 1e6, ref_level=-20.0, rbw=3.0 * 1e6, vbw=3.0 * 1e6,
                               sweep_time=0.001)
        # bb60c.device_initialize()
        result = []
        import pdb
        for ang in angels:
            time.sleep(1)
            self.rotate_absolute(str(ang))
            time.sleep(0.1)
            # bb60c.abort()
            # bb60c.device_initialize()
            # res = bb60c.peak_search()
            # time.sleep(10)
            bb60c.device_initialize()
            # pdb.set_trace()
            res = bb60c.peak_search()
            bb60c.plot(f'ang is {str(ang)}')
            while res[3] != res[1]:
                print(f'self.freqs:{self.freqs}')
                res = bb60c.peak_search()
                bb60c.plot(f'ang is {str(ang)}')
                pdb.set_trace()
            result.append(res[1])
            # print(f'ERROR:{bb60c.get_err()}')
            # obj["x"].append(int(ang))
            # obj["y"].append(int(angle_y))
            # obj["pout"].append(int(float(res[1])))
        bb60c.close_device()
        print('done')
        # return [result,obj]
        return result


def main():
    # import pdb
    # from bb_series.examples.python.bb60c import bb60c_scpi2
    # bb60c = bb60c_scpi2()
    #
    # def eirp_test(my_eng):
    #     from Tests.commFunctions import set_TPC
    #     # set_TPC(0)
    #     r = list(range(-35, 35, 1))
    #     # print(r)
    #     bb60c.open_device()
    #     bb60c.device_configure(center=3.0 * 1e9, span=100.0 * 1e6, ref_level=float(-20.0), rbw=3 * 1e6, vbw=3 * 1e6,
    #                            sweep_time=0.001)
    #     # bb60c.device_initialize()
    #     for ang in r:
    #         time.sleep(1)
    #         my_eng.rotate_absolute(str(ang))
    #         time.sleep(0.1)
    #         # bb60c.abort()
    #         # bb60c.device_initialize()
    #         res = bb60c.peak_search()
    #         bb60c.plot(f'ang is {str(ang)}')
    #         # pdb.set_trace()
    #         # print(f'ERROR:{bb60c.get_err()}')
    #     bb60c.close_device()
    #     print('done')

    my_eng = MyStepEngine("azimuth")  # azimuth, elevation need to have 5 degrees up
    my_eng.check_communication()
    # my_eng.get_eirp_sa_results(3.0 * 1e9, 100 * 1e6, float(-20.0), 3 * 1e6, 3 * 1e6,range(-35, 35, 1),0)
    # bb60c.open_device()
    # bb60c.device_configure(center=3.0 * 1e9,span=100 * 1e6,ref_level=float(-80.0),rbw=3 * 1e6, vbw=3 * 1e6,sweep_time=0.001)
    # bb60c.device_initialize()
    # res = bb60c.peak_search()
    # print(f"peak_search {res}")
    # bb60c.plot(f'first ')
    # bb60c.close_device()
    # eirp_test(my_eng)
    my_eng.set_speed("10")
    # my_eng.rotate_absolute("0")
    my_eng.rotate_absolute("0")
    # pdb.set_trace()
    # my_eng.rotate_absolute("0")
    # pdb.set_trace()
    # my_eng.rotate_absolute("0")
    # pdb.set_trace()
    # # time.sleep(1)
    # # from Tests.commFunctions import Engine_GoToHome
    # # Engine_GoToHome()
    # # my_eng.rotate_absolute("50")
    # my_eng.change_engine_type()
    # my_eng.rotate_absolute("-6")
    # from Tests.terminal_communication import TerminalDevice
    # rcvD = TerminalDevice()
    # rcvD.connect2device("192.168.1.5", 8889)
    # rcvD.poly_searchmode_calib()
    # imuYaw_list = []
    # imuPitch_list = []
    # imuRoll_list = []
    # for x in range(20):
    #     get_terminal_imu_res = rcvD.get_imu()
    #     imuYaw_list.append(get_terminal_imu_res[3])
    #     imuPitch_list.append(get_terminal_imu_res[2])
    #     imuRoll_list.append(get_terminal_imu_res[1])
    # imuYaw_list_min = min(imuYaw_list)
    # imuYaw_list_max = max(imuYaw_list)
    # imuPitch_list_min = min(imuPitch_list)
    # imuPitch_list_max = max(imuPitch_list)
    # imuRoll_list_min = min(imuRoll_list)
    # imuRoll_list_max = max(imuRoll_list)
    # print(f"imuYaw_list:{imuYaw_list}")
    # print(f"imuPitch_list:{imuPitch_list}")
    # print(f"imuRoll_list:{imuRoll_list}")
    # print(f"imuYaw_min:{imuYaw_list_min}")
    # print(f"imuYaw_max:{imuYaw_list_max}")
    # print(f"imuPitch_list_min:{imuPitch_list_min}")
    # print(f"imuPitch_list_max:{imuPitch_list_max}")
    # print(f"imuRoll_list_min:{imuRoll_list_min}")
    # print(f"imuRoll_list_max:{imuRoll_list_max}")
    # pdb.set_trace()
    # my_eng.change_engine_type()
    # my_eng.rotate_absolute("-90")
    # pdb.set_trace()
    # my_eng.rotate_absolute("90")

    # for ang in range(-90, 90, 2):
    #     my_eng.rotate_absolute(str(ang))
    #     time.sleep(0.5)
    # my_eng.get_to_home()
    # my_eng.set_zero()
    # time.sleep(1)
    # my_eng.engineType = "elevation"
    # my_eng.get_to_home()
    # my_eng.set_zero()
    # print("before Engine_GoToHome")
    # pdb.set_trace()
    # my_eng.close_engine()
    # from Tests.commFunctions import Engine_GoToHome
    # Engine_GoToHome()
    print("Done")


if __name__ == "__main__":
    main()
