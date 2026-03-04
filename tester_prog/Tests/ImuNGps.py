from Tests.commFunctions import *
from Drivers.StepEngineCtrl import *
from datetime import datetime
import TesterGUI.init_gui as im
from Tests.all_init import *
import time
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
        self.mytestercard = get_testercard()
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"I M U Test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.imu_status_dict = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "imu_status": "",
            "imu_error_in_ang_0": self.imu_error_in_ang_0,
            "imu_yaw_min": 0,
            "imu_yaw_max": 0,
            "imu_pitch_min": 0,
            "imu_pitch_max": 0,
            "imu_roll_min": 0,
            "imu_roll_max": 0,
            "details": ''
        }
        super().__init__()

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def activate(self, id_general):
        get_file_debugger().debug(f"imu Test Started at {datetime.now()}! ")
        print(f"imu Test Started at {datetime.now()}! ")
        # play_text('imu Test Started')

        self.imuGpsStatus.set("Execution")
        self.imuGpslbl.config(bg="gold2")

        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        if addr and rtt != '':
            self.my_eng.check_communication()
            self.my_eng.set_speed(self.speed)
            self.mytestercard.turn_gps()
            self.my_eng.engineType = "azimuth"
            self.my_eng.get_to_home()

            # move the engine from -90 to +90 (azimuth - X axis)
            self.my_eng.change_engine_type()
            self.my_eng.rotate_absolute(self.imu_Yaxs_calibration)
            self.my_eng.change_engine_type()

            # check in 0 ang that no changes in yaw,pitch,roll
            imuYaw_list = []
            imuPitch_list = []
            imuRoll_list = []
            self.rcvD.disconnect_reconnect()

            for zero_ang in range(20):
                time.sleep(0.1)
                get_terminal_imu_res = self.rcvD.get_imu()
                # if get_terminal_imu_res == -1:
                #     pdb.set_trace()
                #     break
                imuYaw_list.append(get_terminal_imu_res[3])
                imuPitch_list.append(get_terminal_imu_res[2])
                imuRoll_list.append(get_terminal_imu_res[1])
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
            get_file_debugger().debug(f"imuYaw_list:{imuYaw_list}")
            get_file_debugger().debug(f"imuPitch_list:{imuPitch_list}")
            get_file_debugger().debug(f"imuRoll_list:{imuRoll_list}")
            get_file_debugger().debug(f"imuYaw_min:{self.imuYaw_list_min}")
            get_file_debugger().debug(f"imuYaw_max:{self.imuYaw_list_max}")
            get_file_debugger().debug(f"self.imuPitch_list_min:{self.imuPitch_list_min}")
            get_file_debugger().debug(f"self.imuPitch_list_max:{self.imuPitch_list_max}")
            get_file_debugger().debug(f"self.imuRoll_list_min:{self.imuRoll_list_min}")
            get_file_debugger().debug(f"self.imuRoll_list_max:{self.imuRoll_list_max}")
            get_file_debugger().debug(f"self.imu_error_in_ang_0:{self.imu_error_in_ang_0}")
            get_file_debugger().debug(f"type(self.imu_error_in_ang_0):{type(self.imu_error_in_ang_0)}")
            if float(360) - self.imu_error_in_ang_0 > abs(self.imuYaw_list_max-self.imuYaw_list_min) > self.imu_error_in_ang_0:
                self.status.append(f"imu yaw max is: {self.imuYaw_list_max}, imu yaw min is: {self.imuYaw_list_min}, the delta is: {self.imuYaw_list_max - self.imuYaw_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                print(f"imu yaw max is: {self.imuYaw_list_max}, imu yaw min is: {self.imuYaw_list_min}, the delta is: {self.imuYaw_list_max - self.imuYaw_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                im.logger.log(logging.INFO,f"imu yaw max is: {self.imuYaw_list_max}, imu yaw min is: {self.imuYaw_list_min}, the delta is: {self.imuYaw_list_max - self.imuYaw_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                get_file_debugger().debug(f"imu yaw max is: {self.imuYaw_list_max}, imu yaw min is: {self.imuYaw_list_min}, the delta is: {self.imuYaw_list_max - self.imuYaw_list_min} which is bigger then error {self.imu_error_in_ang_0}")
            if float(360) - self.imu_error_in_ang_0 > abs(self.imuPitch_list_max-self.imuPitch_list_min) > self.imu_error_in_ang_0:
                self.status.append(
                    f"imu pitch max is: {self.imuPitch_list_max}, imu pitch min is: {self.imuPitch_list_min}, the delta is: {self.imuPitch_list_max - self.imuPitch_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                print(
                    f"imu pitch max is: {self.imuPitch_list_max}, imu pitch min is: {self.imuPitch_list_min}, the delta is: {self.imuPitch_list_max - self.imuPitch_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                im.logger.log(logging.INFO,
                              f"imu pitch max is: {self.imuPitch_list_max}, imu pitch min is: {self.imuPitch_list_min}, the delta is: {self.imuPitch_list_max - self.imuPitch_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                get_file_debugger().debug(f"imu pitch max is: {self.imuPitch_list_max}, imu pitch min is: {self.imuPitch_list_min}, the delta is: {self.imuPitch_list_max - self.imuPitch_list_min} which is bigger then error {self.imu_error_in_ang_0}")
            if float(360) - self.imu_error_in_ang_0 > abs(self.imuRoll_list_max-self.imuRoll_list_min) > self.imu_error_in_ang_0:
                self.status.append(
                    f"imu roll max is: {self.imuRoll_list_max}, imu roll min is: {self.imuRoll_list_min}, the delta is: {self.imuRoll_list_max - self.imuRoll_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                print(
                    f"imu roll max is: {self.imuRoll_list_max}, imu roll min is: {self.imuRoll_list_min}, the delta is: {self.imuRoll_list_max - self.imuRoll_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                im.logger.log(logging.INFO,
                              f"imu roll max is: {self.imuRoll_list_max}, imu roll min is: {self.imuRoll_list_min}, the delta is: {self.imuRoll_list_max - self.imuRoll_list_min} which is bigger then error {self.imu_error_in_ang_0}")
                get_file_debugger().debug(f"imu roll max is: {self.imuRoll_list_max}, imu roll min is: {self.imuRoll_list_min}, the delta is: {self.imuRoll_list_max - self.imuRoll_list_min} which is bigger then error {self.imu_error_in_ang_0}")
        else:
            self.status.append(f'could not ping to terminal in imu test start')

        if len(self.status) == 0:
            # self.imuGpsStatus.set("Pass")
            # self.imuGpslbl.config(bg="pale green")
            self.imu_status_dict["imu_status"] = "Pass"
            # play_text('i m u Test pass')
        else:
            # self.imuGpsStatus.set("Fail")
            # self.imuGpslbl.config(bg="tomato")
            self.imu_status_dict["imu_status"] = "Fail"
            set_has_test_failed(True)
            # play_text('i m u Test fail')

        self.create_test_duration()
        # save to db
        self.imu_status_dict["end_date"] = self.end_time
        self.imu_status_dict["duration"] = self.test_duration
        self.imu_status_dict["imu_yaw_min"] = self.imuYaw_list_min
        self.imu_status_dict["imu_yaw_max"] = self.imuYaw_list_max
        self.imu_status_dict["imu_pitch_min"] = self.imuPitch_list_min
        self.imu_status_dict["imu_pitch_max"] = self.imuPitch_list_max
        self.imu_status_dict["imu_roll_min"] = self.imuRoll_list_min
        self.imu_status_dict["imu_roll_max"] = self.imuRoll_list_max
        self.imu_status_dict["details"] = self.status

        col_name = self.collection_names[15]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.imu_status_dict)

        # add test results to general_tester_data
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'imu_test_result': {'imu_result':self.imu_status_dict}}}
        mycol.update_one(myquery,newvalues)

        self.my_eng.close_engine()
        get_file_debugger().debug(f"imu ended at {self.end_time}")
        print(f"imu test duration: {self.test_duration}")
        get_file_debugger().debug(f"imu test duration: {self.test_duration}")
        # play_text('i m u Test finished')
        print(f"imu test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"imu test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"imu test duration: {self.test_duration}")
        get_file_debugger().debug(f"imu test finished at {datetime.now()} !")

        if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.imuGpsStatus.set("Pass")
            self.imuGpslbl.config(bg="pale green")
            set_has_test_failed(False)
            set_real_test_status('imuGpsStatus', self.imuGpsStatus)
        else:
            if len(self.status) == 0:
                self.imuGpslbl.config(bg="pale green")
                self.imuGpsStatus.set("Pass")
            else:
                self.imuGpslbl.config(bg="tomato")
                self.imuGpsStatus.set("Fail")
