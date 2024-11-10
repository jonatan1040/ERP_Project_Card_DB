from Drivers.gps_raspberry.gps_generator import ping_with_elevated_privileges, wait_for_reachable
from Tests.commFunctions import *
from datetime import  datetime
import TesterGUI.init_gui as im
from Tests.all_init import *
import time
import threading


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
        self.prodtype = product_type
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.mytestercard = get_testercard()
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"gps test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.hostname = get_params_file()["tests"][11]['gps']['arduino_ip']
        self.raspberrypi_att = get_params_file()["tests"][11]['gps']['raspberrypi_att']
        self.gps_status_dict = {
            "_id": get_id_for_db_doc(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "gps_status": 0,
            "longitude": 0,
            "latitude": 0,
            # "altitude": 0,
            "utc": 0,
            "Satellite_in_use": 0,
            "hdop": 0,
            "final_result": "pass",
            "details": ''
        }
        super().__init__()

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def generate_gps_amulator(self):
        from Drivers.gps_raspberry.gps_generator import connect_to_raspberry_and_transmit
        # reset_gps_amulator()
        count = 0
        res = ''
        reachable = wait_for_reachable(self.hostname)
        print(f'reachable:{reachable}')
        get_file_debugger().debug(f"reachable:{reachable}")
        while not reachable and count < 3:
            reset_gps_amulator()
            reachable = wait_for_reachable(self.hostname)
            print(f'reachable2:{reachable}')
            get_file_debugger().debug(f"reachable2:{reachable}")
            count += 1
        print(f'get_gps_state():{get_gps_state()}')
        get_file_debugger().debug(f"get_gps_state():{get_gps_state()}")
        print(f'count:{count}')
        get_file_debugger().debug(f"count:{count}")
        if count < 3:
            res = connect_to_raspberry_and_transmit(
                hostname=self.hostname, port=22, username="pi", password="raspberrypi4", attenuation=self.raspberrypi_att)
            print(f'res:{res}')
            get_file_debugger().debug(f"res:{res}")
        else:
            change_gps_state()
            print(f'change_gps_state')
            get_file_debugger().debug(f"change_gps_state")
        counter = 1
        print(f'get_gps_state()2:{get_gps_state()}')
        get_file_debugger().debug(f"get_gps_state()2:{get_gps_state()}")
        while res == 'done' and not get_gps_state():
            count2 = 0
            reachable = wait_for_reachable(self.hostname)
            print(f'reachable3:{reachable}')
            get_file_debugger().debug(f"reachable3:{reachable}")
            while not reachable and count2 < 3 and not get_gps_state():
                reset_gps_amulator()
                reachable = wait_for_reachable(self.hostname)
                print(f'reachable4:{reachable}')
                get_file_debugger().debug(f"reachable4:{reachable}")
                count2 += 1
            print(f'count2:{count2}')
            get_file_debugger().debug(f"count2:{count2}")
            if count2 < 3 and not get_gps_state():
                res = connect_to_raspberry_and_transmit(
                    hostname=self.hostname, port=22, username="pi", password="raspberrypi4", attenuation=self.raspberrypi_att)
                print(f'res2:{res}')
                get_file_debugger().debug(f"res2:{res}")
            else:
                res = ''
                change_gps_state()
                print(f'change_gps_state2')
                get_file_debugger().debug(f"change_gps_state2")
            print(f'get_gps_state()3:{get_gps_state()}')
            get_file_debugger().debug(f"get_gps_state()3:{get_gps_state()}")
            if counter == 3:
                res = ''
                change_gps_state()
                print(f'get_gps_state()4:{get_gps_state()}')
                get_file_debugger().debug(f"get_gps_state()4:{get_gps_state()}")
            counter += 1
            print(f'counter:{counter}')
            get_file_debugger().debug(f"counter:{counter}")
        turn_gps_amulator_off()

    def check_gps_signal(self):
        gps_res = self.rcvD.get_gps_173()
        if gps_res != -1:
            print(f'jonatan gps_res[2]:{gps_res[2]}')
            print(f'jonatan gps_res[5]:{gps_res[5]}')
            print(f'jonatan gps_res[3]:{gps_res[3]}')
            print(f'jonatan gps_res[7]:{gps_res[7]}')
            print(f'jonatan gps_res[8]:{gps_res[8]}')
            print(f'jonatan gps_res[9]:{gps_res[9]}')
            print(f"jonatan self.gps_status_dict['gps_status']:{self.gps_status_dict['gps_status']}")
            print(f"jonatan self.gps_status_dict['longitude']:{self.gps_status_dict['longitude']}")
            print(f"jonatan self.gps_status_dict['latitude']:{self.gps_status_dict['latitude']}")
            print(f"jonatan self.gps_status_dict['utc']:{self.gps_status_dict['utc']}")
            print(f"jonatan self.gps_status_dict['Satellite_in_use']:{self.gps_status_dict['Satellite_in_use']}")
            print(f"jonatan self.gps_status_dict['hdop']:{self.gps_status_dict['hdop']}")
            self.gps_status_dict['gps_status'] = gps_res[2]
            self.gps_status_dict['longitude'] = gps_res[5]
            self.gps_status_dict['latitude'] = gps_res[3]
            # self.gps_status_dict['altitude'] = gps_res[7]
            self.gps_status_dict['utc'] = gps_res[7]
            self.gps_status_dict['Satellite_in_use'] = gps_res[8]
            self.gps_status_dict['hdop'] = gps_res[9]
        else:
            self.status.append(f'could not get gps message from terminal')

    def activate(self, id_general):
        get_file_debugger().debug(f"gps Test Started at {datetime.now()}! ")
        print(f"gps Test Started at {datetime.now()}! ")
        # play_text('g p s Test Started')
        self.GpsfixStatus.set("Execution")
        self.gpsFixLabl.config(bg="gold2")

        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        if addr and rtt != '':
            # self.rcvD.turn_search_mode('0')
            if get_params_file()["tests"][11]["gps"]["run_amulator"] == 0:
                self.mytestercard.turn_gps()
                gps_res = self.rcvD.get_gps_173()
                get_file_debugger().debug(f"gps_res: {gps_res}")
                print(f"gps_res: {gps_res}")
                if gps_res != -1:
                    print(f'jonatan2 gps_res[2]:{gps_res[2]}')
                    print(f'jonatan2 gps_res[5]:{gps_res[5]}')
                    print(f'jonatan2 gps_res[3]:{gps_res[3]}')
                    print(f'jonatan2 gps_res[7]:{gps_res[7]}')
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
                thread2.start()
                thread1.start()
                thread2.join()
                # thread1.join()
        else:
            self.status.append(f'could not ping to terminal in gps test start')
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

        turn_gps_amulator_off()
        get_file_debugger().debug(f"gps ended at {self.end_time}")
        print(f"gps test duration: {self.test_duration}")
        get_file_debugger().debug(f"gps test duration: {self.test_duration}")
        # play_text('g p s Test finished')
        print(f"gps test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"gps test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"gps test duration: {self.test_duration}")
        get_file_debugger().debug(f"gps test finished at {datetime.now()} !")


if __name__ == '__main__':
    gf = gpsfix("1")
    gf.activate()
