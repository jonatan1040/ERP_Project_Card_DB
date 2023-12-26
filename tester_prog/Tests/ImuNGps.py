from Drivers.ExcelCtrl import *
from Drivers.Terminal.SendDataMsg import *
# from Drivers.Terminal.ReadEthData import *
from Tests.commFunctions import *
from Drivers.StepEngineCtrl import *
from datetime import *
import TesterGUI.init_gui as im
from Tests.all_init import *
from tkinter import messagebox
from datetime import datetime
import time
import json
import pdb


class imuNgps(allInitDefinitions):
    def __init__(self, imuGpsStatus, product_type, imuGpsLbl, hw_version,all_strck,rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.last_id_in_col = tk.IntVar()
        self.stop_thread = False
        self.ang_x = self.ang_y = 0
        self.speed = "10"
        self.imuGpsStatus = imuGpsStatus
        self.imuGpslbl = imuGpsLbl
        self.status = []
        self.imu_pitch_ang = []
        self.imu_yaw_ang = []
        self.imu_roll_ang = []
        self.yaw_data = []
        self.my_eng = MyStepEngine("azimuth")
        self.gpsTest = True
        self.is_azimuth = True
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.prodType = get_product_type()
        self.parameters = get_params_file()

        self.imuYaw_list_min = 0
        self.imuYaw_list_max = 0
        self.imuPitch_list_min = 0
        self.imuPitch_list_max = 0
        self.imuRoll_list_min = 0
        self.imuRoll_list_max = 0

        self.ang_range_x = self.parameters["tests"][1]["imuGps"]["ang_range_x"]
        self.ang_range_y = self.parameters["tests"][1]["imuGps"]["ang_range_y"]
        self.imu_Yaxs_calibration = self.parameters["imu_calibration"]["imu_Yaxs_calibration"]
        self.imu_error = self.parameters["tests"][1]["imuGps"]["imu_error"]
        self.imu_error_in_ang_0 = self.parameters["tests"][1]["imuGps"]["imu_error_in_ang_0"]

        if hw_version == "V2":
            self.ang_range_y[0] = 0
        # db
        self.imu_status_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "date": datetime.now(),
            "_id": 1,
            "start_time": 1,
            "imu_status": "",
            # "imu_pitch_status": "",
            # "imu_yaw_ang": [],
            # "imu_pitch_ang": [],
            # "imu_roll_ang": [],
            # "imu_error_set": 0,
            "imu_error_in_ang_0": self.imu_error_in_ang_0,
            "imu_yaw_min": 0,
            "imu_yaw_max": 0,
            "imu_pitch_min": 0,
            "imu_pitch_max": 0,
            "imu_roll_min": 0,
            "imu_roll_max": 0,
            "end_time": datetime.now(),
            "details": self.status
        }

        super().__init__()

    # read imu - roll, pitch, yaw
    # def rcv_the_packets(self):
    #     FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
    #     logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
    #
    #     ctime = time.time()
    #     try:
    #         for [data, addr] in self.rcvD.start_receiving():
    #             self.rcvD.updateFeildsFromInputMsg()
    #             print(
    #                 f"self.rcvD.all_strck.PointAntStruct['imuYaw'] rcv_the_packets: {self.rcvD.all_strck.PointAntStruct['imuYaw']}")
    #             # if time.time() - ctime > 0.1:
    #             self.update_batstat_excel()
    #             # ctime = time.time()
    #             if self.stop_thread:
    #                 break
    #     except ValueError:
    #         print("trying to connect to uut again...", ValueError)
    #         im.logger.log(logging.WARNING, "trying to connect to uut again1...", ValueError)
    #         # checkWifi()
    #         time.sleep(0.1)
    #         self.rcv_the_packets()
    #     except:
    #         im.logger.log(logging.WARNING, "trying to connect to uut again2...")
    #         # checkWifi()
    #         time.sleep(0.1)
    #         self.rcv_the_packets()

    # def update_batstat_excel(self):
    #     if self.ang_x is None or self.ang_y is None:
    #         print(f"type ang_x is {type(self.ang_x)} type ang_y is {type(self.ang_y)}")
    #         im.logger.log(logging.WARNING, f"type ang_x is {type(self.ang_x)} type ang_y is {type(self.ang_y)}")
    #         print(f"ang_x is {self.ang_x} ang_y is {self.ang_y}")
    #         im.logger.log(logging.WARNING, f"ang_x is {self.ang_x} ang_y is {self.ang_y}")
    #     elif self.rcvD.all_strck.PointAntStruct["imuRoll"] != 0:
    #         # if self.gpsTest:
    #         #     if self.rcvD.all_strck.gpsGgaMsg["status"] == 0:
    #         # self.status.append(f"Gps status was {self.rcvD.all_strck.gpsGgaMsg['status']} out of range")
    #         # self.gpsTest = False
    #
    #         if self.is_azimuth:
    #             self.yaw_data.append(self.rcvD.all_strck.PointAntStruct["imuYaw"])
    #         self.ws2.append([float(self.ang_x), float(self.ang_y), self.rcvD.all_strck.PointAntStruct["imuRoll"],
    #                          self.rcvD.all_strck.PointAntStruct["imuPitch"],
    #                          self.rcvD.all_strck.PointAntStruct["imuYaw"],
    #                          self.rcvD.all_strck.gpsGgaMsg["status"], self.rcvD.all_strck.gpsGgaMsg["latitude"],
    #                          self.rcvD.all_strck.gpsGgaMsg['longitude'], self.rcvD.all_strck.gpsGgaMsg["altitude"]])

    def moveEngine(self):
        self.ang_x = self.ang_y = 0
        self.my_eng.set_speed(self.speed)
        if self.my_eng.engineType == "azimuth":
            min_ang = self.ang_range_x[0]
            max_ang = self.ang_range_x[1]
            step_ang = self.ang_range_x[2]
        elif self.my_eng.engineType == "elevation":
            min_ang = self.ang_range_y[0]
            max_ang = self.ang_range_y[1]
            step_ang = self.ang_range_y[2]
        # rangeList = range(min_ang, max_ang, step_ang)
        rangeList = [min_ang, max_ang, step_ang]
        # rangeList = [0]
        lastNumber = rangeList[-1]
        self.rcvD.disconnect()
        self.rcvD.connect2device('192.168.1.5',8889)
        self.rcvD.send_receive_order()
        self.rcvD.poly_searchmode_calib()
        for ang in rangeList:
            print(f'ang: {ang}')
            self.my_eng.rotate_absolute(str(ang))
            # if ang == min_ang or ang == lastNumber:
            # wait for unit to refresh:
            # self.wait_no_con()
            print("waiting for ang to refresh...")
            im.logger.log(logging.INFO, "waiting for ang to refresh...")
            get_imu_res = self.rcvD.get_imu()
            # self.rcvD.disconnect()
            # self.rcvD.connect2device('192.168.1.5', 8889)
            # self.rcvD.send_receive_order()
            # self.rcvD.poly_searchmode_calib()
            pdb.set_trace()
            self.imu_yaw_ang.append(get_imu_res[3])
            self.imu_pitch_ang.append(get_imu_res[2])
            self.imu_roll_ang.append(get_imu_res[1])
            # time.sleep(5)
            # self.wait_unit_place_report()
            # cur_ang = self.my_eng.location
            # while abs(float(self.my_eng.location) - ang) != 0.0:
            #     time.sleep(0.01)
            #     self.my_eng.get_location()
            # cur_ang = self.my_eng.location
            # if self.my_eng.engineType == "azimuth":
            #     self.ang_x = cur_ang
            #     self.ang_y = 10
            # elif self.my_eng.engineType == "elevation":
            #     self.ang_y = cur_ang
            # time.sleep(0.5)
        self.my_eng.get_to_home()
        # pdb.set_trace()
        if self.my_eng.engineType == "azimuth":
            self.ang_x = 0
        elif self.my_eng.engineType == "elevation":
            self.ang_y = 0

    # def wait_no_con(self):
    #     imu_index = 0
    #     while self.rcvD.all_strck.PointAntStruct['imuYaw'] == 0 or self.rcvD.all_strck.PointAntStruct['imuPitch'] == 0:
    #         imu_index += 1
    #         time.sleep(0.001)
    #         if imu_index > 1500:
    #             tkinter.messagebox.showwarning(title="Automation Warning",
    #                                            message="IMU Error - yaw and pitch are 0, check unit...")

    # def wait_unit_place_report(self):
    #     '''waits while imu angle (x or y) is changing'''
    #     x = y = 0
    #     delta_x = delta_y = 10
    #     im.logger.log(logging.INFO, "waiting for imu to stop changing...")
    #     if self.my_eng.engineType == "azimuth":
    #         # x = self.rcvD.all_strck.PointAntStruct["imuYaw"]
    #         # x1 = self.rcvD.all_strck.PointAntStruct["imuPitch"]
    #         # x2 = self.rcvD.all_strck.PointAntStruct["imuRoll"]
    #         print(f"PointAntStruct['imuYaw'] x is {self.rcvD.all_strck.PointAntStruct['imuYaw']}")
    #         print(f"delta_x: {delta_x}")
    #         times = 0
    #         while abs(delta_x) > 1 or delta_x != 0 and times < 3:
    #             time.sleep(0.5)
    #             delta_x = self.rcvD.all_strck.PointAntStruct["imuYaw"] - x
    #             print(f"PointAntStruct['imuYaw'] x2 is {self.rcvD.all_strck.PointAntStruct['imuYaw']}")
    #             print(f"delta x is {delta_x}")
    #             time.sleep(0.1)
    #             x = self.rcvD.all_strck.PointAntStruct["imuYaw"]
    #             x1 = self.rcvD.all_strck.PointAntStruct["imuPitch"]
    #             x2 = self.rcvD.all_strck.PointAntStruct["imuRoll"]
    #             times += 1
    #         print(f"X: {x}")
    #         self.imu_yaw_ang.append(x)
    #         self.imu_pitch_ang.append(x1)
    #         self.imu_roll_ang.append(x2)
    #     elif self.my_eng.engineType == "elevation":
    #         y = self.rcvD.all_strck.PointAntStruct["imuPitch"]
    #         print(f"PointAntStruct['imuPitch'] y is {self.rcvD.all_strck.PointAntStruct['imuPitch']}")
    #         times = 0
    #         while abs(delta_y) < 1 or delta_y != 0 and times < 3:
    #             time.sleep(2)
    #             delta_y = self.rcvD.all_strck.PointAntStruct["imuPitch"] - y
    #             print(f"PointAntStruct['imuPitch'] y is {self.rcvD.all_strck.PointAntStruct['imuPitch']}")
    #             print(f"delta y is {delta_y}")
    #             time.sleep(0.1)
    #             y = self.rcvD.all_strck.PointAntStruct["imuPitch"]
    #             times += 1
    #         self.imu_yaw_ang.append(y)

    def check_imu(self):
        '''this function checks according to expected results if imu is working.'''
        # imu_x_min_lim = round((self.ang_range_x[1] - self.ang_range_x[0]) / 2)
        # imu_y_min_lim = round((self.ang_range_y[1] - self.ang_range_y[0]) / 2)

        print(f"self.imu_yaw_ang is {self.imu_yaw_ang}")
        print(f"self.imu_pitch_ang is {self.imu_pitch_ang}")
        print(f"self.imu_roll_ang is {self.imu_roll_ang}")
        print(f"self.ang_range_x: {self.ang_range_x}")
        # pdb.set_trace()
        if len(self.imu_yaw_ang) >= 3:
            # imu_x_delta = self.imu_yaw_ang[1] - self.imu_yaw_ang[0]
            # if len(self.yaw_data) > 0:
            #     imu_x_delta = max(self.yaw_data) - min(self.yaw_data)
            print(f'imu error:{self.imu_error}')
            print(f"self.imu_yaw_ang[1] + self.ang_range_x[0] - self.imu_error:{self.imu_yaw_ang[1] + self.ang_range_x[0] - self.imu_error}")
            print(f"self.imu_yaw_ang[0]:{self.imu_yaw_ang[0]}")
            print(f"self.imu_yaw_ang[1] + self.ang_range_x[0] + self.imu_error:{self.imu_yaw_ang[1] + self.ang_range_x[0] + self.imu_error}")
            print(f"self.imu_yaw_ang[1] + self.ang_range_x[2] - self.imu_error :{self.imu_yaw_ang[1] + self.ang_range_x[2] - self.imu_error }")
            print(f"self.imu_yaw_ang[1]:{self.imu_yaw_ang[1]}")
            print(f"self.imu_yaw_ang[2]:{self.imu_yaw_ang[2]}")
            print(f"self.imu_yaw_ang[1] + self.ang_range_x[2] + self.imu_error:{self.imu_yaw_ang[1] + self.ang_range_x[2] + self.imu_error}")
            print(f"self.imu_pitch_ang[1] - self.imu_error:{self.imu_pitch_ang[1] - self.imu_error}")
            print(f"self.imu_pitch_ang[0]:{self.imu_pitch_ang[0]}")
            print(f"self.imu_pitch_ang[1] + self.imu_error:{self.imu_pitch_ang[1] + self.imu_error}")
            print(f"self.imu_pitch_ang[1] - self.imu_error:{self.imu_pitch_ang[1] - self.imu_error}")
            print(f"self.imu_pitch_ang[2]:{self.imu_pitch_ang[2]}")
            print(f"self.imu_pitch_ang[1] + self.ang_range_x[2] + self.imu_error:{self.imu_pitch_ang[1] + self.ang_range_x[2] + self.imu_error}")
            print(f"self.imu_roll_ang[1] - self.imu_error:{self.imu_roll_ang[1] - self.imu_error}")
            print(f"self.imu_roll_ang[0]:{self.imu_roll_ang[0]}")
            print(f"self.imu_roll_ang[1] + self.imu_error:{self.imu_roll_ang[1] + self.imu_error}")
            print(f"self.imu_roll_ang[1] - self.imu_error:{self.imu_roll_ang[1] - self.imu_error}")
            print(f"self.imu_roll_ang[2]:{self.imu_roll_ang[2]}")
            print(f"self.imu_roll_ang[1] + self.ang_range_x[2] + self.imu_error:{self.imu_roll_ang[1] + self.ang_range_x[2] + self.imu_error}")
            # pdb.set_trace()
            if self.imu_yaw_ang[1] + self.ang_range_x[0] - self.imu_error <= self.imu_yaw_ang[0] <= self.imu_yaw_ang[1] + self.ang_range_x[0] + self.imu_error \
                    and self.imu_yaw_ang[1] + self.ang_range_x[2] - self.imu_error <= self.imu_yaw_ang[2] <= self.imu_yaw_ang[1] + self.ang_range_x[2] + self.imu_error \
                    and self.imu_pitch_ang[1] - self.imu_error <= self.imu_pitch_ang[0] <= self.imu_pitch_ang[1] + self.imu_error \
                    and self.imu_pitch_ang[1] - self.imu_error <= self.imu_pitch_ang[2] <= self.imu_pitch_ang[1] + self.ang_range_x[2] + self.imu_error \
                    and self.imu_roll_ang[1] - self.imu_error <= self.imu_roll_ang[0] <= self.imu_roll_ang[1] + self.imu_error \
                    and self.imu_roll_ang[1] - self.imu_error <= self.imu_roll_ang[2] <= self.imu_roll_ang[1] + self.ang_range_x[2] + self.imu_error:
                print(f"imu yaw got 3 sa results ({self.imu_yaw_ang}) which all of them in crateria range")
                im.logger.log(logging.INFO, f"imu yaw got 3 sa results ({self.imu_yaw_ang}) which all of them in crateria range")

                # self.status.append(f"imu yaw is working as expected")
                # self.imuGpsStatus.set("Pass")
                # self.imuGpslbl.config(bg="pale green")
                # self.ws2.append(["imu yaw Pass"])
                # self.imu_status_dict["imu_status"] = "Pass"
                # im.logger.log(logging.INFO, "imu yaw Pass")
            else:
                # self.imuGpsStatus.set("Fail")
                # self.imuGpslbl.config(bg="tomato")
                # self.ws2.append(["imu yaw Fail"])
                # self.imu_status_dict["imu_status"] = "Fail"
                print(f"imu yaw got 3 sa results ({self.imu_yaw_ang}) but one of them is not in range crateria")
                im.logger.log(logging.INFO, f"imu yaw got 3 sa results ({self.imu_yaw_ang}) but one of them is not in range crateria")
                self.status.append(
                    f"imu yaw got 3 sa results ({self.imu_yaw_ang}) but one of them is not in range crateria")
        else:
            print(f"imu yaw got 3 sa results ({self.imu_yaw_ang}) which all of them in crateria range")
            im.logger.log(logging.INFO,
                          f"imu yaw got 3 sa results ({self.imu_yaw_ang}) which all of them in crateria range")
            self.status.append(f"imu yaw got 3 sa results ({self.imu_yaw_ang}) which all of them in crateria range")
        # if len(self.imu_yaw_ang) > 3:
        #     imu_y_delta = self.imu_yaw_ang[3] - self.imu_yaw_ang[2]
        #     if abs(imu_y_delta) > imu_y_min_lim:
        #         print(f"imu pitch is working as excected, lim y is {imu_y_min_lim}")
        #         self.ws2.append(["imu pitch Pass"])
        #         self.imu_status_dict["imu_pitch_status"] = "pass"
        #         im.logger.log(logging.INFO, "imu pitch Pass")
        #     else:
        #         print("imu pitch is not working as excected")
        #         self.status.append("imu pitch is not working as excected")
        #         self.imuGpsStatus.set("Fail")
        #         self.imuGpslbl.config(bg="tomato")
        #         self.ws2.append(["imu pitch Fail"])
        #         self.imu_status_dict["imu_pitch_status"] = "fail"
        #         im.logger.log(logging.INFO, "imu pitch Fail")
        # else:
        #     print("no data from y axis to determine if imu pitch report from unit is correct.")

    def activate(self, id_general):
        im.logger.log(logging.INFO, f"IMU Test Started at {datetime.now()}! ")
        # pdb.set_trace()
        self.imuGpsStatus.set("Execution")
        self.imuGpslbl.config(bg="gold2")

        # self.rcvD.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_hub_receive_order()
        # time.sleep(0.5)

        # self.rcvD.poly_and_enable_status()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
<<<<<<< Updated upstream
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        try:
            self.start_time = datetime.now()
            print(self.start_time)
            im.logger.log(logging.INFO, f"test imu gps starts at: {self.start_time}")
            self.my_eng.check_communication()
=======
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        if addr and rtt != '':
            # self.my_eng.check_communication()
>>>>>>> Stashed changes
            self.my_eng.set_speed(self.speed)
            self.mytestercard.turn_gps()

            # self.ws2.append(["time", datetime.now()])
            im.logger.log(logging.INFO, f"imu test ...")
            print("imu test ...")
            self.my_eng.engineType = "azimuth"
<<<<<<< Updated upstream
            # self.ws2.append(["imU Test", "azimuth - X axis", ""])
            # self.ws2.append(
            #     ["X", "Y", "imuRoll", "imuPitch(y)", "imuYaw(x)", "gps Status", "latitude", "longitude", "altitude"])
=======
            # self.my_eng.get_to_home()
            self.my_eng.rotate_absolute(str(0))
>>>>>>> Stashed changes

            # self.stop_thread = False
            # t1 = threading.Thread(target=self.rcv_the_packets)
            # t1.start()

            self.my_eng.get_to_home()
            # pdb.set_trace()
            # move the engine from -90 to +90 (azimuth - X axis)
            self.my_eng.change_engine_type()
            self.my_eng.rotate_absolute(self.imu_Yaxs_calibration)
            self.my_eng.change_engine_type()

            # check in 0 ang that no changes in yaw,pitch,roll
            imuYaw_list = []
            imuPitch_list = []
            imuRoll_list = []
            self.rcvD.disconnect()
            self.rcvD.connect2device('192.168.1.5', 8889)
            self.rcvD.send_receive_order()
            self.rcvD.poly_searchmode_calib()
            for zero_ang in range(20):
                time.sleep(0.1)
                get_terminal_imu_res = self.rcvD.get_imu()
                imuYaw_list.append(get_terminal_imu_res[3])
                imuPitch_list.append(get_terminal_imu_res[2])
                imuRoll_list.append(get_terminal_imu_res[1])
            # pdb.set_trace()
            self.imuYaw_list_min = min(imuYaw_list)
            self.imuYaw_list_max = max(imuYaw_list)
            self.imuPitch_list_min = min(imuPitch_list)
            self.imuPitch_list_max = max(imuPitch_list)
            self.imuRoll_list_min = min(imuRoll_list)
            self.imuRoll_list_max = max(imuRoll_list)
            print(f"imuYaw_list:{imuYaw_list}")
            print(f"imuPitch_list:{imuPitch_list}")
            print(f"imuRoll_list:{imuRoll_list}")
            print(f"imuYaw_min:{self.imuYaw_list_min}")
            print(f"imuYaw_max:{self.imuYaw_list_max}")
            print(f"self.imuPitch_list_min:{self.imuPitch_list_min}")
            print(f"self.imuPitch_list_max:{self.imuPitch_list_max}")
            print(f"self.imuRoll_list_min:{self.imuRoll_list_min}")
            print(f"self.imuRoll_list_max:{self.imuRoll_list_max}")
            print(f"self.imu_error_in_ang_0:{self.imu_error_in_ang_0}")
            print(f"type(self.imu_error_in_ang_0):{type(self.imu_error_in_ang_0)}")
            # pdb.set_trace()
            if float(360) - self.imu_error_in_ang_0 > abs(self.imuYaw_list_max-self.imuYaw_list_min) > self.imu_error_in_ang_0:
                self.status.append(f"imu yaw max is: {self.imuYaw_list_max}, imu yaw min is: {self.imuYaw_list_min}, the delta is: {self.imuYaw_list_max - self.imuYaw_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                print(f"imu yaw max is: {self.imuYaw_list_max}, imu yaw min is: {self.imuYaw_list_min}, the delta is: {self.imuYaw_list_max - self.imuYaw_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                im.logger.log(logging.INFO,f"imu yaw max is: {self.imuYaw_list_max}, imu yaw min is: {self.imuYaw_list_min}, the delta is: {self.imuYaw_list_max - self.imuYaw_list_min} which is bigger then error {self.imu_error_in_ang_0}")
            if float(360) - self.imu_error_in_ang_0 > abs(self.imuPitch_list_max-self.imuPitch_list_min) > self.imu_error_in_ang_0:
                self.status.append(
                    f"imu pitch max is: {self.imuPitch_list_max}, imu pitch min is: {self.imuPitch_list_min}, the delta is: {self.imuPitch_list_max - self.imuPitch_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                print(
                    f"imu pitch max is: {self.imuPitch_list_max}, imu pitch min is: {self.imuPitch_list_min}, the delta is: {self.imuPitch_list_max - self.imuPitch_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                im.logger.log(logging.INFO,
                              f"imu pitch max is: {self.imuPitch_list_max}, imu pitch min is: {self.imuPitch_list_min}, the delta is: {self.imuPitch_list_max - self.imuPitch_list_min} which is bigger then error {self.imu_error_in_ang_0}")
            if float(360) - self.imu_error_in_ang_0 > abs(self.imuRoll_list_max-self.imuRoll_list_min) > self.imu_error_in_ang_0:
                self.status.append(
                    f"imu roll max is: {self.imuRoll_list_max}, imu roll min is: {self.imuRoll_list_min}, the delta is: {self.imuRoll_list_max - self.imuRoll_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                print(
                    f"imu roll max is: {self.imuRoll_list_max}, imu roll min is: {self.imuRoll_list_min}, the delta is: {self.imuRoll_list_max - self.imuRoll_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                im.logger.log(logging.INFO,
                              f"imu roll max is: {self.imuRoll_list_max}, imu roll min is: {self.imuRoll_list_min}, the delta is: {self.imuRoll_list_max - self.imuRoll_list_min} which is bigger then error {self.imu_error_in_ang_0}")

            # if get_hw_version().lower() == 'v2' and get_static_or_dynamic().lower() == 'dynamic' and get_product_type().lower() == 'ku':
            #     self.moveEngine()
            #     # self.is_azimuth = False  # stops the yaw_data
            #     # always read
            #
            #     self.ws2.append(["time", datetime.now()])
            #     self.my_eng.engineType = "elevation"
            #     self.my_eng.rotate_absolute("0")
            #     self.my_eng.get_to_home()
            #     # self.ws2.append(["imU Test", "elevation - Y axis", ""])
            #     # self.ws2.append(["X", "Y", "imuRoll", "imuPitch(y)", "imuYaw(x)", "gps Status", "latitude", "longitude", "altitude"])
            #     #
            #     # #move the engine from -90 to +90 (elevation - Y axis)
            #     # self.moveEngine()
            #     # always read
            #
            #     # self.stop_thread = True
            #     # t1.join()
            #     print('the end')
            #     self.check_imu()

            # self.stop_thread = True
            # t1.join()
            print('the end')
            # GPS - check status == 1
            '''
            self.ws2.append(["time", datetime.now()])
            print("Gps test ...")
            im.logger.log(logging.INFO, f"gps test ...")
            if self.rcvD.all_strck.dynPointParamMsg["status"]:
                self.gpsTest = True
            self.my_eng.engineType = "azimuth"
            self.ws2.append(["GPs Test", "azimuth - X axis", ""])
            self.ws2.append(["X", "Y", "imuRoll", "imuPitch(y)", "imuYaw(x)", "gps Status", "latitude", "longitude", "altitude"])
            self.stop_thread = False
            t2 = threading.Thread(target=self.rcv_the_packets)
            t2.start()
            #move the engine from -90 to +90 (azimuth - X axis)
            im.logger.log(logging.INFO, "moving engine ... ")
            self.moveEngine()
            #always read GPS - check status = 1
            self.my_eng.engineType = "elevation"
            self.ws2.append(["time", datetime.now()])
            self.ws2.append(["GPs Test", "elevation - Y axis", ""])
            self.ws2.append(["X", "Y", "imuRoll", "imuPitch(y)", "imuYaw(x)", "gps Status", "latitude", "longitude", "altitude"])
            #move the engine from -90 to +90 (elevation - Y axis)
            im.logger.log(logging.INFO, "moving engine ... ")
            self.moveEngine()
            #always read GPS - check status = 1
            self.stop_thread = True
            self.gpsTest = False
            t2.join()
            self.check_imu()
            '''

            if len(self.status) == 0:
                self.imuGpsStatus.set("Pass")
                self.imuGpslbl.config(bg="pale green")
                # self.ws2.append(["", "test status is:"])
                # self.ws2.append(["", "Pass"])
                self.imu_status_dict["imu_status"] = "Pass"
            else:
                self.imuGpsStatus.set("Fail")
                self.imuGpslbl.config(bg="tomato")
                # self.ws2.append(["", "test status is:"])
                # self.ws2.append(["", "Fail"])
                self.imu_status_dict["imu_status"] = "Fail"
                set_has_test_failed(True)

            # self.ws2.append(["time", datetime.now()])
            im.logger.log(logging.INFO, "Done imu and gps test ! ")
            print('Done imu test !')

        finally:
            # self.ws2.append(["ends of ang:"])
            # self.ws2.append(["imu_x_start", "imu_x_stop", "imu_y_start", "imu_y_stop"])
            # "gps_x_start", "gps_x_stop", "gps_y_start", "gps_y_stop"
            # self.ws2.append(self.imu_yaw_ang)
            # if len(self.yaw_data) > 0:
                # self.ws2.append(["imu_x_max", "imu_x_min"])
                # self.ws2.append([max(self.yaw_data), min(self.yaw_data)])
            set_product_type(self.prodType)
            # self.me.saveTheWorkBookWithtimestamp()
            # db
            self.imu_status_dict["_id"] = id_general
            self.imu_status_dict["start_time"] = self.start_time
            # self.imu_status_dict["imu_yaw_ang"] = self.imu_yaw_ang
            # self.imu_status_dict["imu_pitch_ang"] = self.imu_pitch_ang
            # self.imu_status_dict["imu_roll_ang"] = self.imu_roll_ang
            # self.imu_status_dict["imu_error_set"] = self.imu_error
            self.imu_status_dict["imu_error_in_ang_0"] = self.imu_error_in_ang_0
            self.imu_status_dict["end_time"] = datetime.now()
            # pdb.set_trace()
            self.imu_status_dict["imu_yaw_min"] = self.imuYaw_list_min
            self.imu_status_dict["imu_yaw_max"] = self.imuYaw_list_max
            self.imu_status_dict["imu_pitch_min"] = self.imuPitch_list_min
            self.imu_status_dict["imu_pitch_max"] = self.imuPitch_list_max
            self.imu_status_dict["imu_roll_min"] = self.imuRoll_list_min
            self.imu_status_dict["imu_roll_max"] = self.imuRoll_list_max
            self.imu_status_dict["details"] = self.status
            # im.logger.log(logging.INFO, "saving to DB...")
            # pdb.set_trace()
            col_name = self.collection_names[15]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.imu_status_dict)

            # add test results to general_tester_data
            myquery = {"_id": get_id_for_db_doc()}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            # newvalues = {"$set": {'imu_test_result': {'status':self.imu_status_dict["imu_status"],
            #                                           'yaw_ang':self.imu_status_dict["imu_yaw_ang"],
            #                                           'pitch_ang':self.imu_status_dict["imu_pitch_ang"],
            #                                           'roll_ang':self.imu_status_dict["imu_roll_ang"],
            #                                           'error_set':self.imu_status_dict["imu_error_set"],
            #                                           'details':self.imu_status_dict["details"]}}}
            newvalues = {"$set": {'imu_test_result': {'imu_result':self.imu_status_dict}}}
            mycol.update_one(myquery,newvalues)

            print(self.imu_yaw_ang)
            print(datetime.now())
            im.logger.log(logging.INFO, f"Test imu ends at {datetime.now()}")
            self.my_eng.close_engine()
            print(f'Done IMU Test At {datetime.now()}!')
            im.logger.log(logging.INFO, f'Done IMU Test At {datetime.now()}!')