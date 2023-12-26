<<<<<<< Updated upstream
from Drivers.ExcelCtrl import *
from Drivers.Terminal.SendDataMsg import *
# from Drivers.Terminal.ReadEthData import *
=======
import pdb

from Drivers.gps_raspberry.gps_generator import ping_with_elevated_privileges, wait_for_reachable
>>>>>>> Stashed changes
from Tests.commFunctions import *
from Drivers.StepEngineCtrl import *
from datetime import *
import TesterGUI.init_gui as im
from Tests.all_init import *
import time
import json


class gpsfix(allInitDefinitions):
    def __init__(self, GpsfixStatus, gpsFixLbl, product_type,all_strck,rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.stop_thread = False
        self.ang_x = self.ang_y = 0
        self.speed = "10"
        self.GpsfixStatus = GpsfixStatus
        self.gpsFixLabl = gpsFixLbl
        self.status = []

        self.gpsTest = False
        self.isGpsFixed = False
        self.ctime = time.time()
        # self.fixedTime = 0
        self.prodtype = product_type
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        # self.ang_range_x = get_params_file()["cells"][2]["tests"][1]["imuGps"]["ang_range_x"]
        # self.ang_range_y = get_params_file()["cells"][2]["tests"][1]["imuGps"]["ang_range_y"]

        super().__init__()

<<<<<<< Updated upstream
    # read imu - roll, pitch, yaw
    # def rcv_the_packets(self):
    #     FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
    #     logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
    #     self.fixedTime = datetime.now()
    #     ctime = time.time()
    #     try:
    #         for [data, addr] in self.rcvD.start_receiving():
    #             self.rcvD.updateFeildsFromInputMsg()
    #             if time.time() - ctime > 0.1:
    #                 self.update_gpsstat()
    #                 ctime = time.time()
    #             if self.stop_thread:
    #                 break
    #     except socket.timeout:
    #         print(f"timed out, trying again ...")
    #         # checkWifi()
    #         time.sleep(0.1)
    #         self.rcv_the_packets()
    #     except ValueError:
    #         print("trying to connect to uut again...", ValueError)
    #         im.logger.log(logging.WARNING, "trying to connect to uut again...", ValueError)
    #         # checkWifi()
    #         time.sleep(0.1)
    #         self.rcv_the_packets()
    #     except:
    #         im.logger.log(logging.WARNING, "trying to connect to uut again2...")
    #         # checkWifi()
    #         time.sleep(0.1)
    #         self.rcv_the_packets()
    #
    # def update_gpsstat(self):
    #     # if self.ang_x is None or self.ang_y is None:
    #     #     print(f"type ang_x is {type(self.ang_x)} type ang_y is {type(self.ang_y)}")
    #     #     # im.logger.log(logging.WARNING, f"type ang_x is {type(self.ang_x)} type ang_y is {type(self.ang_y)}")
    #     #     print(f"ang_x is {self.ang_x} ang_y is {self.ang_y}")
    #     #     # im.logger.log(logging.WARNING, f"ang_x is {self.ang_x} ang_y is {self.ang_y}")
    #     # elif self.rcvD.all_strck.PointAntStruct["imuRoll"] != 0:
    #     #
    #     #     # print(f"imuRoll is {self.rcvD.all_strck.PointAntStruct['imuRoll']}")
    #     #     if self.rcvD.all_strck.gpsGgaMsg["status"] != 0 and not self.isGpsFixed:
    #     #         self.isGpsFixed = True
    #     #         self.fixedTime = datetime.now()
    #     #
    #     #     if self.gpsTest:
    #     #         # print(f"gps status is: {self.rcvD.all_strck.gpsGgaMsg['status']}")
    #     #         if self.rcvD.all_strck.gpsGgaMsg["status"] == 0:
    #     #             print(f"Gps status was {self.rcvD.all_strck.gpsGgaMsg['status']} out of range")
    #     #             self.status.append(f"Gps status was {self.rcvD.all_strck.gpsGgaMsg['status']} out of range")
    #     #             self.gpsTest = False
    #     #
    #     #     # print("saving to excel...")
    #     #     # print to excel every 4 seconds
    #     #     if time.time() - self.ctime > 4:
    #     #         print(f"gps status is: {self.rcvD.all_strck.gpsGgaMsg['status']}")
    #     #         self.ws2.append([float(self.ang_x), float(self.ang_y), self.rcvD.all_strck.PointAntStruct["imuRoll"],
    #     #                          self.rcvD.all_strck.PointAntStruct["imuPitch"], self.rcvD.all_strck.PointAntStruct["imuYaw"],
    #     #                          self.rcvD.all_strck.gpsGgaMsg["status"], self.rcvD.all_strck.gpsGgaMsg["latitude"],
    #     #                          self.rcvD.all_strck.gpsGgaMsg['longitude'] , self.rcvD.all_strck.gpsGgaMsg["altitude"]])
    #     #         self.ctime = time.time()
    #
    #     if self.rcvD.all_strck.gpsGgaMsg['status'] >= 1:
    #         print(f"got gps status message {self.rcvD.all_strck.gpsGgaMsg['status']}")
    #         self.fixedTime = (datetime.now() - self.fixedTime) / 1000
    #         self.stop_thread = True
    #
    # def wait_no_con(self):
    #     # print("waiting for receiving from unit ...")
    #     # while self.rcvD.all_strck.PointAntStruct['imuYaw'] == 0 or self.rcvD.all_strck.PointAntStruct['imuPitch'] == 0:
    #     #     time.sleep(1)
    #     #     print(f"wating - yaw {self.rcvD.all_strck.PointAntStruct['imuYaw']} pitch {self.rcvD.all_strck.PointAntStruct['imuPitch']}")
    #     # print("finished waiting.")
    #     i = 0
    #     while self.rcvD.all_strck.gpsGgaMsg['status'] == 0:
    #         print(f"not getting gps status, retries left {10 - i - 1}")
    #         time.sleep(2)
    #         i = i + 1
    #         if i >= 10:
    #             print(f"finished waiting. can not get gps status message")
    #             self.status.append(f"can not find gps signal, Gps status is {self.rcvD.all_strck.gpsGgaMsg['status']}")
    #             self.stop_thread = True
    #             break
=======
    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def generate_gps_amulator(self):
        from Drivers.gps_raspberry.gps_generator import connect_to_raspberry_and_transmit
        # reset_gps_amulator()
        wait_for_reachable()
        print(f'get_gps_state():{get_gps_state()}')
        connection_to_raspberry, connection_to_pluto, transmit_success, start_time, res = connect_to_raspberry_and_transmit(
            hostname="raspberrypi.local", port=22, username="pi", password="raspberrypi4", attenuation=5)
        print(f'res:{res}')
        counter = 1
        print(f'get_gps_state()2:{get_gps_state()}')
        while res == 'done' and not get_gps_state():
            connection_to_raspberry, connection_to_pluto, transmit_success, start_time, res = connect_to_raspberry_and_transmit(
                hostname="raspberrypi.local", port=22, username="pi", password="raspberrypi4", attenuation=5)
            print(connection_to_raspberry, connection_to_pluto, transmit_success, start_time, res)
            print(f'res2:{res}')
            print(f'get_gps_state()3:{get_gps_state()}')
            counter += 1
            if counter == 2:
                res = ''
                change_gps_state()
                print(f'get_gps_state()4:{get_gps_state()}')
        turn_gps_amulator_off()

    def check_gps_signal(self):
        gps_res = self.rcvD.get_gps_173()
        if gps_res != -1:
            self.gps_status_dict['gps_status'] = gps_res[2]
            self.gps_status_dict['longitude'] = gps_res[5]
            self.gps_status_dict['latitude'] = gps_res[3]
            self.gps_status_dict['altitude'] = gps_res[7]
            print(f'gps_res[2]:{gps_res[2]}')
        else:
            self.status.append(f'could not get gps message from terminal')
>>>>>>> Stashed changes

    def activate(self, id_general):
        try:
            im.logger.log(logging.INFO, f"GPS Test Started at {datetime.now()}! ")

            self.GpsfixStatus.set("Execution")
            self.gpsFixLabl.config(bg="gold2")

            im.logger.log(logging.INFO, "Measuring time until gps is obtained.")
            # self.rcvD.poly_and_enable_status()
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

            # print("rebooting unit...")
            # send_reboot()
            # print("wait for unit to wake up...")
            # im.logger.log(logging.INFO, "wait for unit to wake up... ")
            # time.sleep(55)  # unit is waking up...
            # checkWifi()
            # time.sleep(15)  # for the reading from UUT to refresh
            self.mytestercard.turn_gps()
            self.rcvD.turn_search_mode('0')
<<<<<<< Updated upstream
            start_time = datetime.now()
            print(start_time)
            im.logger.log(logging.INFO, f"test gps fix starts at: {start_time}")

            im.logger.log(logging.INFO, f"gps fix test ...")
            print("gps fix test ...")

            start_fix_test = datetime.now()
            self.ctime = time.time()
            print(f"start_fix_test - {start_fix_test}")
            gps_res = self.rcvD.get_gps_173()
            # self.rcvD.send_receive_order()
            # self.stop_thread = False
            # t1 = threading.Thread(target=self.rcv_the_packets)
            # t1.start()
            # time.sleep(2)
            # self.wait_no_con()

            print("starting...")

            im.logger.log(logging.INFO, "starting looking for gps...")

            # self.ws2.append(["time", start_time])

            # self.ws2.append(["gps fix Test"])
            # self.ws2.append(["X", "Y", "imuRoll", "imuPitch(y)", "imuYaw(x)",
            #                  "gps Status", "latitude", "longitude", "altitude"])

            # time.sleep(60)
            # self.gpsTest = True
            # time.sleep(20)
            # always read
            # self.stop_thread = True
            # t1.join()

            # print(f"self.fixedTime - {self.fixedTime}")
            # db
            gps_status_dict = {
                "_id": id_general,
                "location": get_tester_db_name(),
                "SN": get_serial_number(),
                'date': datetime.now(),
                "start_time": start_time,
                "gps_status": gps_res[2],
                "longitude": gps_res[5],
                "latitude": gps_res[3],
                "altitude": gps_res[7],
                "start_fix_test": start_fix_test,
                # "time_fix": f'{self.fixedTime}S',
                "final_result": "pass",
                "end_time": datetime.now(),
                "details": self.status
            }

            if len(self.status) > 0:
                self.GpsfixStatus.set("Fail")
                self.gpsFixLabl.config(bg="tomato")
                # self.ws2.append(["", "test status is Fail:"])
                # self.ws2.append(self.status)
                gps_status_dict["final_result"] = "Fail"
                set_has_test_failed(True)
            else:
                self.GpsfixStatus.set("Pass")
                self.gpsFixLabl.config(bg="pale green")
                # self.ws2.append(["", "test status is:"])
                # self.ws2.append(["", "Pass"])
                gps_status_dict["final_result"] = "Pass"

            # self.ws2.append(["", "started fix test", "fixed Time"])
            # self.ws2.append(["time to fix", start_fix_test, self.fixedTime])
            # self.ws2.append(["time", datetime.now()])
            im.logger.log(logging.INFO, "Done gps fix test ! ")

            # db
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[21]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(gps_status_dict)

            # add test results to general_tester_data
            myquery = {"_id": id_general}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {'gps_test_result': gps_status_dict}}
            mycol.update_one(myquery, newvalues)
            self.rcvD.turn_search_mode()
            print('Done gps fix test !')

        finally:
            # self.me.set_product_type(self.prodtype)
            # self.me.saveTheWorkBookWithtimestamp()

            print(datetime.now())
            im.logger.log(logging.INFO, f"Test ends at {datetime.now()}")
=======
            if get_params_file()["tests"][11]["gps"]["run_amulator"] == 0:
                self.mytestercard.turn_gps()
                gps_res = self.rcvD.get_gps_173()
                get_file_debugger().debug(f"gps_res: {gps_res}")
                print(f"gps_res: {gps_res}")
                if gps_res != -1:
                    im.logger.log(logging.INFO, f"gps status is: {gps_res[2]}")
                    self.gps_status_dict['gps_status'] = gps_res[2]
                    self.gps_status_dict['longitude'] = gps_res[5]
                    self.gps_status_dict['latitude'] = gps_res[3]
                    self.gps_status_dict['altitude'] = gps_res[7]
                else:
                    self.status.append(f'could not get gps message from terminal')
            else:
                thread1 = threading.Thread(target=self.generate_gps_amulator)
                thread2 = threading.Thread(target=self.check_gps_signal)
                thread1.start()
                thread2.start()
                thread1.join()
                thread2.join()
        else:
            self.status.append(f'could not ping to terminal in gps test start')

        # pdb.set_trace()
        if len(self.status) > 0:
            self.GpsfixStatus.set("Fail")
            self.gpsFixLabl.config(bg="tomato")
            self.gps_status_dict["final_result"] = "Fail"
            set_has_test_failed(True)
            # play_text('g p s Test fail')
        else:
            self.GpsfixStatus.set("Pass")
            self.gpsFixLabl.config(bg="pale green")
            self.gps_status_dict["final_result"] = "Pass"
            # play_text('g p s Test pass')

        # save to db
        self.create_test_duration()

        self.gps_status_dict['end_date'] = self.end_time
        self.gps_status_dict['duration'] = self.test_duration
        self.gps_status_dict['details'] = self.status

        col_name = self.collection_names[21]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.gps_status_dict)

        # add test results to general_tester_data
        myquery = {"_id": id_general}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'gps_test_result': self.gps_status_dict}}
        mycol.update_one(myquery, newvalues)
        self.rcvD.turn_search_mode()
        print('Done gps fix test !')

        get_file_debugger().debug(f"gps ended at {self.end_time}")
        print(f"gps test duration: {self.test_duration}")
        get_file_debugger().debug(f"gps test duration: {self.test_duration}")
        # play_text('g p s Test finished')
        print(f"gps test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"gps test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"gps test duration: {self.test_duration}")
        get_file_debugger().debug(f"gps test finished at {datetime.now()} !")
>>>>>>> Stashed changes


if __name__ == '__main__':
    gf = gpsfix("1")
    gf.activate()
