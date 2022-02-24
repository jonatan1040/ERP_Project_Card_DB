from Drivers.ExcelCtrl import *
from Drivers.Terminal.SendDataMsg import *
# from Drivers.Terminal.ReadEthData import *
from Tests.commFunctions import *
from Drivers.StepEngineCtrl import *
from datetime import *
import TesterGUI.init_gui as im
from Tests.all_init import *
import time
import json
from datetime import datetime


class gpsfix(allInitDefinitions):
    def __init__(self, GpsfixStatus, gpsFixLbl, product_type):
        self.stop_thread = False
        self.ang_x = self.ang_y = 0
        self.speed = "10"
        self.GpsfixStatus = GpsfixStatus
        self.gpsFixLabl = gpsFixLbl
        self.status = []

        self.gpsTest = False
        self.isGpsFixed = False
        self.ctime = time.time()
        self.fixedTime = 0

        self.prodtype = product_type
        if product_type == "Ka":
            self.params_file_path = '../TesterGUI/parameters.json'
        elif product_type == "Ku":
            self.params_file_path = '../TesterGUI/ku_configs.json'

        with open(self.params_file_path) as pf:
            self.parameters = json.load(pf)

        self.ang_range_x = self.parameters["cells"][2]["tests"][1]["imuGps"]["ang_range_x"]
        self.ang_range_y = self.parameters["cells"][2]["tests"][1]["imuGps"]["ang_range_y"]

        super().__init__()

    # read imu - roll, pitch, yaw
    def rcv_the_packets(self):
        FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
        logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)

        ctime = time.time()
        try:
            for [data, addr] in self.rcvD.start_receiving():
                print(f"(self.data, addr) is {self.data} , {addr}")
                self.rcvD.updateFeildsFromInputMsg()
                if time.time() - ctime > 0.1:
                    self.update_gpsstat()
                    ctime = time.time()
                if self.stop_thread:
                    break
        except socket.timeout:
            print(f"timed out, trying again ...")
            checkWifi()
            time.sleep(0.1)
            self.rcv_the_packets()
        except ValueError:
            print("trying to connect to uut again...", ValueError)
            im.logger.log(logging.WARNING, "trying to connect to uut again...", ValueError)
            checkWifi()
            time.sleep(0.1)
            self.rcv_the_packets()
        except:
            im.logger.log(logging.WARNING, "trying to connect to uut again...")
            checkWifi()
            time.sleep(0.1)
            self.rcv_the_packets()

    def update_gpsstat(self):
        print(f"Gps status was {self.rcvD.all_strck.gpsGgaMsg['status']} out of range")
        if self.ang_x is None or self.ang_y is None:
            print(f"type ang_x is {type(self.ang_x)} type ang_y is {type(self.ang_y)}")
            # im.logger.log(logging.WARNING, f"type ang_x is {type(self.ang_x)} type ang_y is {type(self.ang_y)}")
            print(f"ang_x is {self.ang_x} ang_y is {self.ang_y}")
            # im.logger.log(logging.WARNING, f"ang_x is {self.ang_x} ang_y is {self.ang_y}")
        elif self.rcvD.all_strck.PointAntStruct["imuRoll"] != 0:

            # print(f"imuRoll is {self.rcvD.all_strck.PointAntStruct['imuRoll']}")
            if self.rcvD.all_strck.gpsGgaMsg["status"] != 0 and not self.isGpsFixed:
                self.isGpsFixed = True
                self.fixedTime = datetime.now()

            if self.gpsTest:
                # print(f"gps status is: {self.rcvD.all_strck.gpsGgaMsg['status']}")
                if self.rcvD.all_strck.gpsGgaMsg["status"] == 0:
                    print(f"Gps status was {self.rcvD.all_strck.gpsGgaMsg['status']} out of range")
                    self.status.append(f"Gps status was {self.rcvD.all_strck.gpsGgaMsg['status']} out of range")
                    self.gpsTest = False

            # print("saving to excel...")
            # print to excel every 4 seconds
            if time.time() - self.ctime > 4:
                print(f"gps status is: {self.rcvD.all_strck.gpsGgaMsg['status']}")
                self.ws2.append([float(self.ang_x), float(self.ang_y), self.rcvD.all_strck.PointAntStruct["imuRoll"],
                                 self.rcvD.all_strck.PointAntStruct["imuPitch"], self.rcvD.all_strck.PointAntStruct["imuYaw"],
                                 self.rcvD.all_strck.gpsGgaMsg["status"], self.rcvD.all_strck.gpsGgaMsg["latitude"],
                                 self.rcvD.all_strck.gpsGgaMsg['longitude'] , self.rcvD.all_strck.gpsGgaMsg["altitude"]])
                self.ctime = time.time()

    def wait_no_con(self):
        print("waiting for receiving from unit ...")
        while self.rcvD.all_strck.PointAntStruct['imuYaw'] == 0 or self.rcvD.all_strck.PointAntStruct['imuPitch'] == 0:
            time.sleep(1)
            print(f"wating - yaw {self.rcvD.all_strck.PointAntStruct['imuYaw']} pitch {self.rcvD.all_strck.PointAntStruct['imuPitch']}")
        print("finished waiting.")

    def activate(self, id_general):
        try:
            im.logger.log(logging.INFO, "Measuring time until gps is obtained.")
            print("rebooting unit...")
            send_reboot()
            print("wait for unit to wake up...")
            im.logger.log(logging.INFO, "wait for unit to wake up... ")
            time.sleep(55)  # unit is waking up...
            checkWifi()
            time.sleep(15)  # for the reading from UUT to refresh

            self.mytestercard.turn_gps()
            start_time = datetime.now()
            print(start_time)
            im.logger.log(logging.INFO, f"test gps fix starts at: {start_time}")

            im.logger.log(logging.INFO, f"gps fix test ...")
            print("gps fix test ...")

            start_fix_test = datetime.now()
            self.ctime = time.time()
            print(f"start_fix_test - {start_fix_test}")
            self.rcvD.send_receive_order()
            self.stop_thread = False
            t1 = threading.Thread(target=self.rcv_the_packets)
            t1.start()
            time.sleep(2)
            self.wait_no_con()

            print("starting...")

            im.logger.log(logging.INFO, "starting looking for gps...")

            self.ws2.append(["time", start_time])

            self.ws2.append(["gps fix Test"])
            self.ws2.append(["X", "Y", "imuRoll", "imuPitch(y)", "imuYaw(x)",
                             "gps Status", "latitude", "longitude", "altitude"])

            time.sleep(60)
            self.gpsTest = True
            time.sleep(20)
            # always read

            self.stop_thread = True
            t1.join()

            print(f"self.fixedTime - {self.fixedTime}")
            # db
            gps_status_dict = {
                "date": datetime.now(),
                "_id": id_general,
                "start_time": start_time,
                "gps_status": self.rcvD.all_strck.gpsGgaMsg["status"],
                "start_fix_test": start_fix_test,
                "time_fix": self.fixedTime,
                "final_result": "pass",
                "end_time": datetime.now(),
                "details": self.status
            }

            if len(self.status) > 0:
                self.GpsfixStatus.set("Fail")
                self.gpsFixLabl.config(bg="tomato")
                self.ws2.append(["", "test status is Fail:"])
                self.ws2.append(self.status)
                gps_status_dict["final_result"] = "fail"
            else:
                self.ws2.append(["", "test status is:"])
                self.ws2.append(["", "Pass"])
                gps_status_dict["final_result"] = "pass"

            self.ws2.append(["", "started fix test", "fixed Time"])
            self.ws2.append(["time to fix", start_fix_test, self.fixedTime])
            self.ws2.append(["time", datetime.now()])
            im.logger.log(logging.INFO, "Done gps fix test ! ")

            # db
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[21]
            mycol = self.mydb[col_name]
            mycol.insert_one(gps_status_dict)

            print('Done gps fix test !')

        finally:
            self.me.set_product_type(self.prodtype)
            self.me.saveTheWorkBookWithtimestamp()

            print(datetime.now())
            im.logger.log(logging.INFO, f"Test ends at {datetime.now()}")


if __name__ == '__main__':
    gf = gpsfix("1")
    gf.activate()
