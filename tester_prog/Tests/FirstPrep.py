from pathlib import Path
import re
from Drivers.PcSensor import PcSensor
from Drivers.conSSH import *
from Drivers.ledScanner.main import LedScanner
from SW.sw_burn_via_ssh import SwViaSsh
from Tests.all_init import *
from aws.uploading_downloading_from_aws_s3 import awsS3
from ecos.create_and_compare_ecos import *
from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
from datetime import datetime
from Tests.commFunctions import saveMtdFile
import pdb


class firstPrep(allInitDefinitions):
    def __init__(self, firstprepStatus, product_type, firstPrepLbl, all_strck, rcvD):
        self.version_to_install = ''
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.digTemp = 0
        self.temp_change = []
        self.firstPrepStatus = firstprepStatus
        self.firstPrepLabl = firstPrepLbl
        self.status = []
        self.curTest = False
        self.TempTest = False
        self.tx_unitVer_Adr0 = 1
        self.tx_stOdy_Adr1 = 1
        self.rx_unitVer_Adr0 = 1
        self.rx_stOdy_Adr1 = 1
        self.sw_version = ''
        self.get_cpld_version = False
        self.cpld_reg_val = 0
        self.paInVolt_Adr2 = 0
        self.paOutVolt_Adr3 = 0
        self.RfTemp_Adr8 = 0
        self.ambTemp = 0
        self.pwrCntr = 0
        self.IsUnitStaticXL = False
        self.volt_arr = []
        self.curr_arr = []
        self.runtime2empty = []
        self.avgtime2full = []
        self.bat_precent = []
        self.bat_temp = []
        self.digital_temp = []
        self.rf_temp = []
        self.st_ver = ""
        self.cur_negative_test = "fail"
        self.temp_rais_test = "fail"
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.parameters = get_params_file()
        self.ambiant_temp_low = get_params_file()["ambaint_temp"][0]
        self.ambiant_temp_high = get_params_file()["ambaint_temp"][1]
        self.tpc_slope = self.parameters["tests"][4]["p1db"]["tpc_slope"]
        self.serial_number = get_serial_number()
        self.init_time = datetime.now()
        im.logger.log(logging.INFO, f"first prep Test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.burn_status = False
        self.md5_check = True
        self.test_wifi = False
        super().__init__()

        self.led_read_dict = {
            "location": get_tester_db_name(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "SN": get_serial_number(),
            "_id": get_id_for_db_doc(),
            "status": '',
        }

        self.pic_read_dict = {
            "location": get_tester_db_name(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "SN": get_serial_number(),
            "_id": get_id_for_db_doc(),
            "tx_version_sw": 100,
            "tx_version_hw": 101,
            "rx_version_sw": 0,
            "rx_version_hw": 0,
        }

        self.cpld_dict = {
            "location": get_tester_db_name(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "SN": get_serial_number(),
            "_id": get_id_for_db_doc(),
            "cpld_reg": 0
        }

        self.status_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "_id": get_id_for_db_doc(),
            "status": '',
            "details": ''
        }

        self.ping_stat_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "_id": get_id_for_db_doc(),
            "status": '',
            "pingWifiStatus_msec": '',
            "pingEthStatus_msec": ''
        }

        self.ambient_temp_dict = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "SN": get_serial_number(),
            "status": '',
            "average_ambient_temp": '',
            "ambient_temp": ''
        }

        self.sw_version_burned_dict = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "SN": get_serial_number(),
            "sw_version_burned": '',
        }

        self.st_version_burned_dict = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "SN": get_serial_number(),
            "status": '',
            "details": '',
            "st_version_burned": '',
        }

        self.qspi_version_burned_dict = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "SN": get_serial_number(),
            "status": '',
            "details": '',
            "qspi_burned_status": '',
        }

        self.awake = {
            "_id": get_id_for_db_doc(),
            "location": get_tester_db_name(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "SN": get_serial_number(),
            "status": '',
            "details": '',
            'awake_off_current': [],
            'awake_on_current': [],
        }

    def get_temp_sens_temp(self):
        pcs = PcSensor()
        pcs.delete_file()
        time.sleep(0.5)
        pcs.check_pc_sensor()
        pcs.close_temp()
        self.ambTemp = pcs.read_temp()
        print(f"ambTemp is {self.ambTemp}")

    def check_cpld_ver(self):
        print(f"self.rcvD.all_strck.MAX2112RegMsg['data']2:{self.rcvD.all_strck.MAX2112RegMsg['data']}")
        print(f"self.rcvD.all_strck.MAX2112RegMsg['data']3:{type(self.rcvD.all_strck.MAX2112RegMsg['data'])}")
        if self.rcvD.all_strck.MAX2112RegMsg['data'] != 255 and self.get_cpld_version:
            self.cpld_reg_val = self.rcvD.all_strck.MAX2112RegMsg['data']
            print(f"self.rcvD.all_strck.MAX2112RegMsg['data']:{self.rcvD.all_strck.MAX2112RegMsg['data']}")
            print(f"self.cpld_reg_val:{self.cpld_reg_val}")

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def activate(self, firstprepStatus, testTypeVar, testerNameVar, unitSnum, product_type,
                 stOrDy, last_id_in_col, firstPrepLbl, hw_version):
        get_file_debugger().debug(f"First Prep Test Started at {datetime.now()}! ")
        print(f"First Prep Test Started at {datetime.now()}! ")
        # play_text('first prep Test Started')

        self.firstPrepStatus.set("Execution")
        self.firstPrepLabl.config(bg="gold2")

        # led check
        if self.parameters["tests"][0]["firstPrep"]["led_scanner"] == 1:
            im.logger.log(logging.INFO, f"check led color")
            from Drivers.led_detect_with_camera.led_detect_with_camera import get_led_color
            led_state = get_led_color()
            if led_state != "off":
                led_res = 'pass'
                im.logger.log(logging.INFO, f"led is: {led_state}, test pass")
            else:
                led_res = 'fail'
                self.status.append(f'led is: {led_state}')
                im.logger.log(logging.INFO, f"led is: {led_state}, test fail")
            # ledscanner = LedScanner()
            # ledscanner.open_device_with_settings()
            # ledscanner.read_manufacturer_id_register()
            # ledscanner.activate_and_get_gain_time(0x1D, 0x12)
            # ledscanner_arr = []
            # start_time = datetime.now()
            #
            # for i in range(5):
            #     lux = ledscanner.get_lux(0x1D, 0x12)
            #     print(f'lux111:{lux}')
            #     ledscanner_arr.append(lux)
            # time_diff = int((datetime.now() - start_time).total_seconds())
            # print(f'time_diff2:{time_diff}')
            # print(f'arr:{ledscanner_arr}')
            # ledscanner.close_device()
            # has_non_zero = any(num != 0 for num in ledscanner_arr)
            # if has_non_zero:
            #     print("The list contains numbers not equal to zero.")
            #     led_res = 'pass'  # pass the test
            # else:
            #     print("The list contains only zeros.")
            #     led_res = 'fail'  # fail the test
            #     self.status.append('led scanner did not found light from terminal led')
            print(f'led_res: {led_res}')
            get_file_debugger().debug(f'led_res: {led_res}')
            print(f'led_state: {led_state}')
            get_file_debugger().debug(f'led_state: {led_state}')

            # save to db
            self.create_test_duration()

            self.led_read_dict['end_date'] = self.end_time
            self.led_read_dict['duration'] = self.test_duration
            self.led_read_dict['status'] = led_res
            self.led_read_dict['details'] = self.status

            col_name = self.collection_names[38]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.led_read_dict)

        # ping to terminal eth
        ping_eth = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)  # returns -1 if no ping
        if ping_eth != -1:
            round_ping_eth = round(ping_eth * 1000, 5)
            get_file_debugger().debug(f"ping to eth pass in: {round_ping_eth}")
            im.logger.log(logging.INFO, "ping to eth pass")
        else:
            round_ping_eth = ping_eth
            self.status.append("ping to eth failed")
            print("ping to eth failed")
            im.logger.log(logging.INFO, "ping to eth failed")
            get_file_debugger().debug(f"ping to eth failed")

        # changing mtd0 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        mtd_to_burn = "0"
        extention_type = get_params_file()["paths"]["mtd0_extention"]
        db = MongoConn_mtd(mtd_to_burn, extention_type)
        db.upload_mtd_file_to_mongo()
        db.download_mtd_file_to_mongo()

        if get_is_16x16():
            kwargs = {"hiskyid": "hiSkyId", "hwVer": get_params_file()['tests'][0]['firstPrep']['mtd0_hwver']}
        else:
            kwargs = {"hiskyid": "hiSkyId"}
        db.change_mtd0_file(**kwargs)

        # burn mtd0 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            from Tests.commFunctions import get_is_sau
            saveMtdFile(file_location)
            if get_is_sau():
                from mtd_burn.burn_mtd_file_to_terminal import SauBurnMtd
                sau = SauBurnMtd()
                sau.conn_to_host()
                sau.sau_burn_mtd0_hiskyid()
                sau.close_ssh_conn()
                print('mtd0 was changed and burn to terminal')
            else:
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                print('mtd0 was changed and burn to terminal')
                get_file_debugger().debug(f'mtd0 was changed and burn to terminal')
        except:
            self.status.append("burn mtd0 failed")
            print("burn mtd0 failed")
            get_file_debugger().debug(f"burn mtd0 failed")
        print(f"rebooting terminal after mtd0 burn")
        get_file_debugger().debug(f"rebooting terminal after mtd1 burn")

        # changing mtd1 file
        mtd_to_burn = "1"
        extention_type = get_params_file()["paths"]["mtd1_extention"]
        db1 = MongoConn_mtd(mtd_to_burn, extention_type)
        db1.upload_mtd_file_to_mongo()
        db1.download_mtd_file_to_mongo()
        kwargs = {'password': 'p', 'ssid': 's', 'b': 'b', 'version': 'v', 'udp_rx': 'udprx', 'udp_tx': 'udptx'
            , 'i': 'i', 'i_val': '1305', 'gps_lat': 'gpslat', 'gps_long': 'gpslong', 'gps_alt': 'gpsalt', 'fms': 'fms'
            , 'fms_gpspeed': 'fms-gpspeed'}
        db1.change_mtd1_file(**kwargs)

        # burn mtd1 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            from Tests.commFunctions import get_is_sau
            saveMtdFile(file_location)
            if get_is_sau():
                from mtd_burn.burn_mtd_file_to_terminal import SauBurnMtd
                sau = SauBurnMtd()
                sau.conn_to_host()
                sau.sau_burn_mtd1_ssid()
                sau.sau_burn_mtd1_wifi_pass()
                sau.close_ssh_conn()
                print('mtd1 was changed and burn to terminal')
            else:
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                print('mtd1 was changed and burn to terminal')
                get_file_debugger().debug(f'mtd1 was changed and burn to terminal')
        except:
            self.status.append("burn mtd1 failed")
            print("burn mtd1 failed")
            get_file_debugger().debug(f"burn mtd1 failed")

        print(f"rebooting terminal after mtd1 burn")
        get_file_debugger().debug(f"rebooting terminal after mtd1 burn")
        from Tests.commFunctions import get_is_sau
        if get_is_sau():
            sw = SwViaSsh()
            sw.conn_to_host()
            sw.create_ftp_conn()
            sw.change_remote_path("/media/SDcard/json_files/config_db.json")
            sw.ftp_download_file()
            sw.modify_json("ssid")
            sw.ftp_upload_file()
            sw.delete_dir_files_from_device("/media/configs/")
            sw.close_ftp_conn()
            sw.ssh_sync()
            # sw.ssh_reboot_device()
            sw.close_ssh_conn()

        # reboot after mtd file burn
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        if addr and rtt != '':
            # if get_is_16x16():
            #     sw = SwViaSsh()
            #     sw.create_ssh_conn()
            #     sw.conn_to_host()
            #     sw.ssh_mount()
            #     # check if the file terminal configuration exist on terminal
            #     is_file_exist = sw.check_if_file_exist(f'/mnt/{get_serial_number()}_Terminal_Configuration.json')
            #     if not is_file_exist:
            #         print(f"{get_serial_number()}_Terminal_Configuration.json file does not exist")
            #         get_file_debugger().debug(f"{get_serial_number()}_Terminal_Configuration.json file does not exist")
            #     else:
            #         print(f"{get_serial_number()}_Terminal_Configuration.json file exist")
            #         get_file_debugger().debug(f"{get_serial_number()}_Terminal_Configuration.json file exist")
            #         im.logger.log(logging.INFO, f"{get_serial_number()}_Terminal_Configuration.json file exist")
            #         # change the name of a terminal configuration file
            #         new_filename = 'zzzhiSkyIDzzz_Terminal_Configuration.json'
            #         old_filename = f'{get_serial_number()}_Terminal_Configuration.json'
            #         directory = '/mnt'
            #         is_file_renamed = sw.rename_file_on_device(old_filename, new_filename, directory)
            #         if is_file_renamed == 0:
            #             print(f"File Terminal_Configuration.json file renamed")
            #             get_file_debugger().debug(f"File Terminal_Configuration.json file renamed")
            #             im.logger.log(logging.INFO, f"File Terminal_Configuration.json file renamed")
            #         else:
            #             self.status.append(f'File Terminal_Configuration.json file did not renamed')
            #             print(f"File Terminal_Configuration.json file did not renamed")
            #             get_file_debugger().debug(f"File Terminal_Configuration.json file did not renamed")
            #             im.logger.log(logging.INFO, f"File Terminal_Configuration.json file did not renamed")
            #     sw.ssh_umount()
            #     sw.close_ssh_conn()

            from Tests.commFunctions import get_is_sau
            status = None
            round_ping_wifi = -1
            if get_is_sau():
                mycol = self.db_col.change_to_another_db_and_col('assembly', 'general_data')
                doc = mycol.find_one({'Device_serial_number': str(get_serial_number())})
                # pdb.set_trace()
                if re.search(r'\bNW\b', doc['Catalog_number']):
                    self.test_wifi = False
                else:
                    self.test_wifi = True
                # pdb.set_trace()
                # if 'NW' in doc['Catalog_number']:
                #     print("The string contains 'NW'")
                #     self.test_wifi = False
                # else:
                #     print("The string does not contain 'NW'")
                #     self.test_wifi = True

                # if doc['Catalog_number'] == 'HSK_ELTD_D1':
                #     self.test_wifi = True
                # elif doc['Catalog_number'] == 'HSK_ELTD_D1-NW':
                #     self.test_wifi = False
            if not get_is_sau() or (get_is_sau() and self.test_wifi):
                # connect wifi and ping to wifi
                print("Try to connect to terminal wifi")
                get_file_debugger().debug(f"Try to connect to terminal wifi")
                im.logger.log(logging.INFO, f"Try to connect to terminal wifi")
                myWifi_arr = checkWifi(self.rcvD)
                myWifi = myWifi_arr[1]
                print("Terminal wifi network connected")
                get_file_debugger().debug(f"Terminal wifi network connected")
                ping_wifi = CheckPingAllAngles(get_params_file()["ips"]["unit_wifi_ip"], 5)  # returns -1 if no ping
                print(f'ping_wifi is:{ping_wifi}')
                if ping_wifi == -1:
                    round_ping_wifi = ping_wifi
                    self.status.append("ping to wifi failed")
                    print("ping to wifi failed")
                    im.logger.log(logging.INFO, "ping to wifi failed")
                    get_file_debugger().debug(f"ping to wifi failed")
                else:
                    round_ping_wifi = round(ping_wifi * 1000, 5)
                    get_file_debugger().debug(f"ping to wifi pass in:{round_ping_wifi}")
                    im.logger.log(logging.INFO, f"ping to wifi pass in: {round_ping_wifi}")

                # disconnect from wifi
                myWifi.wifi_disconnect_from_terminal()

                status = "Pass"
                if round_ping_eth == -1 or round_ping_wifi == -1:
                    status = "Fail"

            # save to db
            self.create_test_duration()

            self.ping_stat_dict['end_date'] = self.end_time
            self.ping_stat_dict['duration'] = self.test_duration
            self.ping_stat_dict['status'] = status
            self.ping_stat_dict['details'] = self.status
            self.ping_stat_dict['pingEthStatus_msec'] = round_ping_eth
            self.ping_stat_dict['pingWifiStatus_msec'] = round_ping_wifi

            col_name = self.collection_names[6]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.ping_stat_dict)

            # get ambiant temp of tester
            self.get_temp_sens_temp()

            print(f"self.ambTemp: {self.ambTemp}")
            print(f"self.ambTemp[0]: {self.ambTemp[0]}")
            print(f"type(self.ambTemp[0]): {type(self.ambTemp[0])}")
            print(f"self.ambiant_temp_low: {self.ambiant_temp_low}")
            print(f"self.ambiant_temp_high: {self.ambiant_temp_high}")

            status = "Pass"
            if self.ambiant_temp_low > float(self.ambTemp[0]) > self.ambiant_temp_high:
                status = "Fail"
                self.status.append(
                    f"ambiant temp is not in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")
                print(f"ambiant temp is not in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")
                im.logger.log(logging.INFO,
                              f"ambiant temp is not in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")
                get_file_debugger().debug(
                    f"ambiant temp is not in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")
            else:
                print(
                    f"ambiant temp is {float(self.ambTemp[0])} in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")
                im.logger.log(logging.INFO,
                              f"ambiant temp is {float(self.ambTemp[0])} in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")
                get_file_debugger().debug(
                    f"ambiant temp is {float(self.ambTemp[0])} in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")

            # save to db
            self.create_test_duration()

            self.ambient_temp_dict['end_date'] = self.end_time
            self.ambient_temp_dict['duration'] = self.test_duration
            self.ambient_temp_dict['status'] = status
            self.ambient_temp_dict['average_ambient_temp'] = self.ambTemp[0]
            self.ambient_temp_dict['ambient_temp'] = self.ambTemp[1]

            col_name = self.collection_names[0]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.ambient_temp_dict)

            self.rcvD.disconnect_reconnect()
            self.sw_version = self.rcvD.get_ver("0")  # sw

            source_version_is_fota = True
            destination_version_is_fota = True
            if self.sw_version < '2.0.0':
                source_version_is_fota = False
            if get_params_file()['paths']['sw_version'] < '2.0.0':
                destination_version_is_fota = False

            qspi_burnning_status = [False]
            flag_out_qspi = False  # regular sw burn
            from SW.main import BurnSwVersion
            b = BurnSwVersion(self.rcvD)
            st_status = 'fail'
            sw = SwViaSsh()
            if not source_version_is_fota and destination_version_is_fota or source_version_is_fota and destination_version_is_fota and not get_is_sau():
                # qspi burnning process
                from Drivers.qspi.qspi_burnning import qspi_burnning
                qspi_burnning = qspi_burnning(self.rcvD, self.sw_version)
                qspi_burnning.upload_qspi_zip_version_to_mongo()
                qspi_burnning.download_qspi_zip_version_to_mongo()
                qspi_burnning.extract_zip()
                qspi_burnning_status = qspi_burnning.burn_qspi()
                # qspi_burnning_status = qspi_burnning.burn_revert_qspi()

                qspi_burned_status = 'fail'
                if qspi_burnning_status[0]:
                    qspi_burned_status = 'pass'
                else:
                    self.status.append(f"qspi burn failed")

                # save to db
                self.create_test_duration()
                self.qspi_version_burned_dict['end_date'] = self.end_time
                self.qspi_version_burned_dict['duration'] = self.test_duration
                self.qspi_version_burned_dict['qspi_burned_status'] = qspi_burned_status
                self.qspi_version_burned_dict['status'] = qspi_burned_status
                self.qspi_version_burned_dict['details'] = self.status

                col_name = self.collection_names[44]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
                mycol.insert_one(self.qspi_version_burned_dict)

                if qspi_burnning_status[0]:
                    # check and burn st version
                    sw.create_ssh_conn()
                    sw.conn_to_host()
                    self.st_ver = sw.st_check()
                    if not self.st_ver[0]:
                        print(f"st version is unknown")
                        get_file_debugger().debug(f"st version is unknown")
                        im.logger.log(logging.INFO, f"st version is unknown")
                        print(f"start burnning st version {get_params_file()['paths']['st_version']}")
                        get_file_debugger().debug(
                            f"start burnning st version {get_params_file()['paths']['st_version']}")
                        im.logger.log(logging.INFO,
                                      f"start burnning st version {get_params_file()['paths']['st_version']}")
                        st_status_inside = sw.burn_st()
            self.st_ver = sw.st_check()
            print(f"st version is: {self.st_ver}")
            get_file_debugger().debug(f"st version is: {self.st_ver}")
            im.logger.log(logging.INFO, f"st version is: {self.st_ver}")
            bootloader_expected_outputs = get_params_file()["tests"][0]["firstPrep"]["bootloader_version"]
            main_app_expected_outputs = get_params_file()["tests"][0]["firstPrep"]["main_app_version"]
            if self.st_ver[1]['bootloader_version'] in bootloader_expected_outputs and self.st_ver[0][
                'main_app_version'] in main_app_expected_outputs:
                print(
                    f"st version match to db,terminal st is: {self.st_ver}, db st main_app is: {main_app_expected_outputs} and st bootloader is: {bootloader_expected_outputs}")
                get_file_debugger().debug(
                    f"st version match to db,terminal st is: {self.st_ver}, db st main_app is: {main_app_expected_outputs} and st bootloader is: {bootloader_expected_outputs}")
                im.logger.log(logging.INFO,
                              f"st version match to db,terminal st is: {self.st_ver}, db st main_app is: {main_app_expected_outputs} and st bootloader is: {bootloader_expected_outputs}")
                st_status = 'pass'
            else:
                print(
                    f"st version not match to db,terminal st is: {self.st_ver}, db st main_app is: {main_app_expected_outputs} and st bootloader is: {bootloader_expected_outputs}")
                get_file_debugger().debug(
                    f"st version not match to db,terminal st is: {self.st_ver}, db st main_app is: {main_app_expected_outputs} and st bootloader is: {bootloader_expected_outputs}")
                im.logger.log(logging.INFO,
                              f"st version not match to db,terminal st is: {self.st_ver}, db st main_app is: {main_app_expected_outputs} and st bootloader is: {bootloader_expected_outputs}")
                self.status.append(
                    f"st version not match to db,terminal st is: {self.st_ver}, db st main_app is: {main_app_expected_outputs} and st bootloader is: {bootloader_expected_outputs}")

            # save to db
            self.create_test_duration()
            self.st_version_burned_dict['end_date'] = self.end_time
            self.st_version_burned_dict['duration'] = self.test_duration
            self.st_version_burned_dict['st_version_burned'] = self.st_ver
            self.st_version_burned_dict['status'] = st_status
            self.st_version_burned_dict['details'] = self.status

            col_name = self.collection_names[41]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.st_version_burned_dict)

            print("Sent grep command...")
            get_file_debugger().debug(f"Sent grep command...")
            r, output, error = sw.run_ssh_command("ps | grep swu")
            print(f"grep output is: {output}")
            get_file_debugger().debug(f"grep output is: {output}")
            swu_process_exist = False
            if "/opt/zedboard/bin/swu" in output:
                swu_process_exist = True
                print("swu process found!")
                get_file_debugger().debug(f"swu process found.")  # process exists
            else:
                print("swu process not found.")
                get_file_debugger().debug(f"swu process not found.")  # process doesn't exist
            sw.close_ssh_conn()

            if not source_version_is_fota and destination_version_is_fota:
                flag_out_qspi = True  # partial sw burn

            if not swu_process_exist:
                # burnning NMS sw version to terminal
                print(f"before burnning sw_version: {self.sw_version}")
                get_file_debugger().debug(f"before burnning sw_version: {self.sw_version}")

                if get_params_file()['paths']['sw_version'] != self.sw_version:  # self.sw_version='1.0.6'
                    from SW.burn_version_to_terminal import MongoConn
                    print('start burnning version')
                    get_file_debugger().debug(f"start burnning version")
                    im.logger.log(logging.INFO, "start burnning version")
                    s3 = awsS3()
                    s3.connect_to_s3()
                    s3.create_bucket(bucket_name="testr-files", region="eu-north-1")
                    s3.upload_tar_to_s3(r'C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\upload',
                                        'VersionControl-SAU_2_3_2_20082024.tar.gz',
                                        'bundel_versions3', 'SAU_2_3_2', 'testr-files')

                    s3.download_tar_from_s3(
                        r'C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download',
                        'SAU_2_3_1.tar.gz',
                        'bundel_versions', 'VersionControl-SAU_2_3_2_20082024.tar.gz',
                        'testr-files')

                    local_tar_location = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_1.tar.gz"
                    extract_tar_location = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0"
                    s3.extract_tar_with_7zip(local_tar_location, extract_tar_location)

                    dir_name = s3.get_dir_names(
                        r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0")
                    pdb.set_trace()
                    directories = ["Terminal", "Terminal_138", "Terminal_138SL"]
                    source_folder = fr"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0\{dir_name[0]}\Binaries"
                    dest_folder = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0"
                    items_to_copy = directories
                    s3.copy_selected_folders(source_folder, dest_folder, items_to_copy)

                    directory_to_clean = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0"
                    folders_to_keep_list = directories
                    s3.delete_all_except(directory_to_clean, folders_to_keep_list)

                    from Tests.commFunctions import get_is_sau
                    sw = SwViaSsh()
                    # pdb.set_trace()
                    if get_is_sau():
                        sw.create_ssh_conn()
                        sw.conn_to_host()
                        sw.extract_zip()
                        sw.extract_tar_with_7zip()
                        # sw.create_ftp_conn()
                        # sw.change_remote_path("/media/SDcard/json_files/rcp_db.json")
                        # sw.ftp_download_file()
                        # sw.save_downloaded_content_to_file_path(fr"{get_base_dir().as_posix()}" + fr"\burn_versions\uploaded_files\{Path(get_params_file()['paths']['swu_download']).name}" + fr"/json_files/" + "rcp_db.json")
                        # sw.change_remote_path("/media/SDcard/json_files/config_db.json")
                        # sw.ftp_download_file()
                        # sw.save_downloaded_content_to_file_path(
                        #     fr"{get_base_dir().as_posix()}" + fr"\burn_versions\uploaded_files\{Path(get_params_file()['paths']['swu_download']).name}" + fr"/json_files/" + "config_db.json")
                        # sw.change_remote_path("/media/SDcard/json_files/rf_radio_list.json")
                        # sw.ftp_download_file()
                        # sw.save_downloaded_content_to_file_path(
                        #     fr"{get_base_dir().as_posix()}" + fr"\burn_versions\uploaded_files\{Path(get_params_file()['paths']['swu_download']).name}" + fr"/json_files/" + "rf_radio_list.json")
                        # sw.close_ftp_conn()
                        sw.ssh_sync()
                        sw.close_ssh_conn()

                        # sw.ssh_mount()
                        # local_directory = Path(r'/mnt/json_files/')
                        # remote_directory = Path(get_base_dir().as_posix() + fr"\burn_versions\uploaded_files\{Path(get_params_file()['paths']['swu_download']).name}" + fr"/json_files/")
                        # sw.ssh_transfer_files_and_subdir(local_directory, remote_directory)
                        # sw.ssh_umount()
                        # sw.ssh_sync()
                        # sw.close_ssh_conn()
                        # pdb.set_trace()

                        sw.create_ssh_conn()
                        sw.conn_to_host()
                        sw.delete_file_from_device('/media/SDcard/fpga.bin')
                        sw.ssh_sync()
                        sw.close_ssh_conn()
                        turn_ps_on(0)
                        time.sleep(2)
                        turn_ps_on()
                        reset_check_ping_ext_count()
                        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                        # pdb.set_trace()
                    # try:
                    # pdb.set_trace() # change the rcp_db file and check after burnning that the file is correct data
                    self.burn_status = b.burn_sw_version(flag_out_qspi)
                    # self.burn_status = b.burn_sw_version()
                    if not self.burn_status:
                        print("sw version burnning process pass")
                        im.logger.log(logging.INFO, "sw version burnning process pass")
                        get_file_debugger().debug(f"sw version burnning process pass")
                        print(f"self.burn_status:{self.burn_status}")
                        get_file_debugger().debug(f"self.burn_status:{self.burn_status}")
                        # pdb.set_trace()
                        # if not self.burn_status and get_is_sau():
                        #     sw.create_ssh_conn()
                        #     sw.conn_to_host()
                        #     sw.create_ftp_conn()
                        #     sw.change_remote_path("/media/SDcard/json_files/rcp_db.json")
                        #     sw.ftp_download_file()
                        #     sw.modify_json("rcp")
                        #     sw.ftp_upload_file()
                        #     sw.delete_dir_files_from_device("/media/configs/")
                        #     sw.close_ftp_conn()
                        #     sw.ssh_sync()
                        #     sw.ssh_reboot_device()
                        #     sw.close_ssh_conn()
                        #     check_ping_exist(get_params_file()['ips']['unit_ip'])
                    # except:
                    else:
                        self.status.append("sw version burnning process failed!")
                        print("sw version burnning process failed")
                        im.logger.log(logging.INFO, "sw version burnning process failed")
                        get_file_debugger().debug(f"sw version burnning process failed")
                    self.rcvD.disconnect_reconnect()
                    # turn_ps_on(0)
                    # time.sleep(2)
                    # turn_ps_on()
                    # reset_check_ping_ext_count()
                    # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                    # self.sw_version = self.rcvD.get_ver("0")  # sw
                    # print(f'current version is: {self.sw_version}')
                    # print(f'self.burn_status by default is False: {self.burn_status}')  # true=did not burn
                    # self.burn_status = True
                    print(f"self.burn_status2:{self.burn_status}")
                    if self.burn_status:
                        check_ping_exist(get_params_file()['ips']['unit_ip'])
                        if get_is_sau():
                            # if not sw.check_if_file_exist():
                            #     sw.download_terminal_version_file_from_mongo()
                            sw.create_ssh_conn()
                            sw.conn_to_host()
                            # sw.extract_zip()
                            # sw.extract_tar_with_7zip()
                            sw.ssh_mount()
                            local_directory = Path(
                                get_base_dir().as_posix() + fr"\burn_versions\uploaded_files\{Path(get_params_file()['paths']['swu_download']).name}")
                            remote_directory = Path("/mnt")
                            sw.ssh_transfer_files_and_subdir(local_directory, remote_directory)
                            # local_directory=Path(get_base_dir().as_posix() + fr"\burn_versions\download\{Path(get_params_file()['paths']['swu_download']).name}")
                            # remote_directory = Path(r'/mnt')
                            # pdb.set_trace()
                            # sw.ssh_transfer_files_and_subdir(local_directory, remote_directory)

                            # sw.create_ftp_conn()
                            # sw.change_remote_path("/media/SDcard/json_files/rcp_db.json")
                            # sw.ftp_download_file()
                            # sw.modify_json("rcp")
                            # sw.ftp_upload_file()
                            # sw.delete_dir_files_from_device("/media/configs/")
                            # sw.close_ftp_conn()
                            sw.ssh_umount()
                            sw.ssh_sync()
                            sw.close_ssh_conn()
                        elif get_is_sau():
                            sw.upload_files_to_mongo()
                            sw.download_files_from_mongo()
                            sw.create_ssh_conn()
                            sw.conn_to_host()
                            sw.ssh_mount()
                            sw.ssh_transfer_files()
                            sw.ssh_sync()
                            sw.ssh_umount()
                            sw.ssh_reboot_device()
                            sw.close_ssh_conn()
                            check_ping_exist(get_params_file()['ips']['unit_ip'])
                            sw.create_ssh_conn()
                            sw.conn_to_host()
                            sw.ssh_mount()
                            self.md5_check = sw.check_md5()
                            sw.ssh_umount()
                            sw.close_ssh_conn()
                    # turn_ps_on(0)
                    # time.sleep(2)
                    # turn_ps_on()
                    #
                    # reset_check_ping_ext_count()
                    # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                    # self.rcvD.disconnect_reconnect()

                    # pdb.set_trace()
                    if get_is_sau():
                        sw.create_ssh_conn()
                        sw.conn_to_host()
                        sw.create_ftp_conn()
                        sw.change_remote_path("/media/SDcard/json_files/rcp_db.json")
                        sw.ftp_download_file()
                        sw.modify_json("rcp")
                        sw.ftp_upload_file()
                        sw.delete_dir_files_from_device("/media/configs/")
                        sw.close_ftp_conn()
                        sw.ssh_sync()
                        # sw.ssh_reboot_device()
                        sw.close_ssh_conn()
                        check_ping_exist(get_params_file()['ips']['unit_ip'])

                    turn_ps_on(0)
                    time.sleep(2)
                    turn_ps_on()

                    reset_check_ping_ext_count()
                    CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                    self.rcvD.disconnect_reconnect()
                    # pdb.set_trace()

                    self.sw_version = self.rcvD.get_ver("0")  # sw
                    print(f'current version is2: {self.sw_version}')
                    im.logger.log(logging.INFO,
                                  f'current version is: {self.sw_version}')
                    get_file_debugger().debug(f"current version is: {self.sw_version}")
                    print(f"last version install: {self.sw_version}")
                    print('finish burnning version')
                    print(f"file transfer and files on terminal with md5 check result is: {self.md5_check}")
                    get_file_debugger().debug(
                        f"file transfer and files on terminal with md5 check result is: {self.md5_check}")
                    # if self.version_to_install != self.sw_version or self.md5_check == False:  # check self.md5_check=false
                    #     self.status.append(
                    #         f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {self.version_to_install} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                    #     print(
                    #         f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {self.version_to_install} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                    #     im.logger.log(logging.INFO,
                    #                   f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {self.version_to_install} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                    #     get_file_debugger().debug(
                    #         f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {self.version_to_install} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                    if get_params_file()['paths'][
                        'sw_version'] != self.sw_version or self.md5_check == False:  # check self.md5_check=false
                        self.status.append(
                            f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {get_params_file()['paths']['sw_version']} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                        print(
                            f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {get_params_file()['paths']['sw_version']} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                        im.logger.log(logging.INFO,
                                      f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {get_params_file()['paths']['sw_version']} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                        get_file_debugger().debug(
                            f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {get_params_file()['paths']['sw_version']} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                    else:
                        print(
                            f"sw version is matched to db,current sw version in terminal is: {self.sw_version} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                        im.logger.log(logging.INFO,
                                      f"sw version is matched to db,current sw version in terminal is: {self.sw_version} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                        get_file_debugger().debug(
                            f"sw version is matched to db,current sw version in terminal is: {self.sw_version} and file transfer and files on terminal with md5 check result is: {self.md5_check}")
                set_sw_version(self.sw_version)

                # save to db
                self.create_test_duration()
                self.sw_version_burned_dict['end_date'] = self.end_time
                self.sw_version_burned_dict['duration'] = self.test_duration
                self.sw_version_burned_dict['sw_version_burned'] = self.sw_version

                col_name = self.collection_names[32]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
                mycol.insert_one(self.sw_version_burned_dict)

                if qspi_burnning_status[0]:
                    # burn mtd0 file to terminal for mvp
                    mtd_to_burn = "0"
                    extention_type = get_params_file()["paths"]["mtd0_extention"]
                    file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
                    file_name = str(file_name).replace('{num}', mtd_to_burn)
                    download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
                    file_location = pathlib.Path(download_file_path_object.parent,
                                                 file_name + extention_type).as_posix()
                    burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                    # burn mtd1 file to terminal for mvp
                    mtd_to_burn = "1"
                    extention_type = get_params_file()["paths"]["mtd1_extention"]
                    file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
                    file_name = str(file_name).replace('{num}', mtd_to_burn)
                    download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
                    file_location = pathlib.Path(download_file_path_object.parent,
                                                 file_name + extention_type).as_posix()
                    burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                    # burn mtd2 file to terminal for mvp
                    mtd_to_burn = "2"
                    extention_type = get_params_file()["paths"]["mtd2_extention"]
                    file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
                    file_name = str(file_name).replace('{num}', mtd_to_burn)
                    download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
                    file_location = pathlib.Path(download_file_path_object.parent,
                                                 file_name + extention_type).as_posix()
                    burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                    turn_ps_on(0)
                    time.sleep(2)
                    turn_ps_on()
                    from Drivers.test import CheckSwHwPicRegs
                    CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
                    reset_check_ping_ext_count()
                    CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

                # if get_is_16x16():
                #     sw = SwViaSsh()
                #     sw.create_ssh_conn()
                #     sw.conn_to_host()
                #     sw.ssh_mount()
                #     # check if the file terminal configuration exist on terminal
                #     is_file_exist, file_name = sw.check_if_file_exist('/mnt', '_Terminal_Configuration.json')
                #     if not is_file_exist:
                #         print(f"_Terminal_Configuration.json file does not exist")
                #         get_file_debugger().debug(f"_Terminal_Configuration.json file does not exist")
                #         self.status.append(f'File _Terminal_Configuration.json does not exist')
                #     else:
                #         print(f"{file_name} file exist")
                #         get_file_debugger().debug(f"{file_name} file exist")
                #         im.logger.log(logging.INFO, f"{file_name} file exist")
                #         # change the name of a terminal configuration file
                #         new_filename = f'{get_serial_number()}_Terminal_Configuration.json'
                #         old_filename = file_name
                #         directory = '/mnt'
                #         is_file_renamed = sw.rename_file_on_device(old_filename, new_filename, directory)
                #         if is_file_renamed == 0:
                #             print(f"File Terminal_Configuration.json file renamed to {file_name}")
                #             get_file_debugger().debug(f"File Terminal_Configuration.json file renamed to {file_name}")
                #             im.logger.log(logging.INFO, f"File Terminal_Configuration.json file renamed to {file_name}")
                #         else:
                #             self.status.append(f'File Terminal_Configuration.json file did not renamed')
                #             print(f"File Terminal_Configuration.json file did not renamed")
                #             get_file_debugger().debug(f"File Terminal_Configuration.json file did not renamed")
                #             im.logger.log(logging.INFO, f"File Terminal_Configuration.json file did not renamed")
                #     pdb.set_trace()
                #     sw.ssh_umount()
                #     sw.close_ssh_conn()

                # check awake mode only for 16x16
                if get_is_16x16():
                    from Tests.commFunctions import turn_awake_off, turn_awake_on
                    from Drivers.PowerSuplyGPD import check_ps_currents
                    # pdb.set_trace()
                    print(f"checking awake mode")
                    im.logger.log(logging.INFO, f"checking awake mode")
                    get_file_debugger().debug(f"checking awake mode")
                    turn_awake_on()
                    turn_awake_off()
                    [channel1_off_currents, channel2_off_currents] = check_ps_currents()
                    print(f"channel1_off_currents is: {channel1_off_currents}")
                    get_file_debugger().debug(f"channel1_off_currents is: {channel1_off_currents}")
                    print(f"channel2_off_currents is: {channel2_off_currents}")
                    get_file_debugger().debug(f"channel2_off_currents is: {channel2_off_currents}")
                    awake_off_pass = True
                    if channel1_off_currents > self.parameters["tests"][0]["firstPrep"][
                        "awake_off_max_current"] or channel2_off_currents > self.parameters["tests"][0]["firstPrep"][
                        "awake_off_max_current"]:
                        awake_off_pass = False
                        self.status.append(
                            f"awake off channel1_off_currents is: {channel1_off_currents},channel2_off_currents: {channel2_off_currents},max awake off current should be lower then {self.parameters['tests'][0]['firstPrep']['awake_off_max_current']} value from db")
                    turn_awake_on()
                    [channel1_on_currents, channel2_on_currents] = check_ps_currents()
                    print(f"channel1_on_currents is: {channel1_on_currents}")
                    get_file_debugger().debug(f"channel1_on_currents is: {channel1_on_currents}")
                    print(f"channel2_on_currents is: {channel2_on_currents}")
                    get_file_debugger().debug(f"channel2_on_currents is: {channel2_on_currents}")
                    awake_on_pass = True
                    if channel1_on_currents < self.parameters["tests"][0]["firstPrep"][
                        "awake_on_min_current"] or channel2_on_currents < self.parameters["tests"][0]["firstPrep"][
                        "awake_on_min_current"]:
                        awake_on_pass = False
                        self.status.append(
                            f"awake on channel1_on_currents is: {channel1_on_currents},channel2_on_currents: {channel2_on_currents},max awake on current should be bigger then {self.parameters['tests'][0]['firstPrep']['awake_on_min_current']} value from db")
                    check_ping_exist(get_params_file()['ips']['unit_ip'])

                    status = 'Fail'
                    if awake_off_pass and awake_on_pass:
                        status = 'Pass'

                    print(f"awake mode test result is: {status}")
                    im.logger.log(logging.INFO, f"awake mode test result is: {status}")
                    get_file_debugger().debug(f"awake mode test result is: {status}")
                    # save to db
                    self.create_test_duration()

                    self.awake['end_date'] = self.end_time
                    self.awake['duration'] = self.test_duration
                    self.awake['status'] = status
                    self.awake['details'] = self.status
                    self.awake['awake_off_current'] = [channel1_off_currents, channel2_off_currents]
                    self.awake['awake_on_current'] = [channel1_on_currents, channel2_on_currents]

                    col_name = self.collection_names[42]
                    mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
                    mycol.insert_one(self.awake)
                    self.rcvD.disconnect_reconnect()

                # getting tx pic regs 0
                self.all_strck.PICReadWriteMsg["cmd"] = 1
                self.all_strck.PICReadWriteMsg["addr"] = 0
                self.all_strck.PICReadWriteMsg["data"] = 0
                self.tx_unitVer_Adr0 = self.rcvD.get_PICReadWriteMsg()[3]

                # getting tx pic regs 1
                self.all_strck.PICReadWriteMsg["cmd"] = 1
                self.all_strck.PICReadWriteMsg["addr"] = 1
                self.all_strck.PICReadWriteMsg["data"] = 0
                self.tx_stOdy_Adr1 = self.rcvD.get_PICReadWriteMsg()[3]

                pic_regs_from_params = self.parameters["pic_regs_info"]

                # check tx sw version match
                if pic_regs_from_params['tx_sw_ver'] != self.tx_unitVer_Adr0:
                    self.status.append(
                        f"tx SW ver not match, sw version of terminal is:{self.tx_unitVer_Adr0} it should be {pic_regs_from_params['tx_sw_ver']} according to db")
                    print(
                        f"tx SW ver not match, sw version of terminal is:{self.tx_unitVer_Adr0} it should be {pic_regs_from_params['tx_sw_ver']} according to db")
                    im.logger.log(logging.INFO,
                                  f"tx SW ver not match, sw version of terminal is:{self.tx_unitVer_Adr0} it should be {pic_regs_from_params['tx_sw_ver']} according to db")
                    get_file_debugger().debug(
                        f"tx SW ver not match, sw version of terminal is:{self.tx_unitVer_Adr0} it should be {pic_regs_from_params['tx_sw_ver']} according to db")
                else:
                    print(
                        f"tx SW ver match, terminal sw ver is {self.tx_unitVer_Adr0}")
                    im.logger.log(logging.INFO,
                                  f"tx SW ver match, terminal sw ver is {self.tx_unitVer_Adr0}")
                    get_file_debugger().debug(f"tx SW ver match, terminal sw ver is {self.tx_unitVer_Adr0}")
                # check hw version match
                if pic_regs_from_params['tx_hw_ver'] != self.tx_stOdy_Adr1:
                    self.status.append(
                        f"tx HW ver not match, hw version of terminal is:{self.tx_stOdy_Adr1} it should be {pic_regs_from_params['tx_hw_ver']} according to db")
                    print(
                        f"tx HW ver not match, hw version of terminal is:{self.tx_stOdy_Adr1} it should be {pic_regs_from_params['tx_hw_ver']} according to db")
                    im.logger.log(logging.INFO,
                                  f"tx HW ver not match, hw version of terminal is:{self.tx_stOdy_Adr1} it should be {pic_regs_from_params['tx_hw_ver']} according to db")
                    get_file_debugger().debug(
                        f"tx HW ver not match, hw version of terminal is:{self.tx_stOdy_Adr1} it should be {pic_regs_from_params['tx_hw_ver']} according to db")
                else:
                    print(
                        f"tx HW ver match, terminal hw ver is {self.tx_stOdy_Adr1}")
                    im.logger.log(logging.INFO,
                                  f"tx HW ver match, terminal hw ver is {self.tx_stOdy_Adr1}")
                    get_file_debugger().debug(f"tx HW ver match, terminal hw ver is {self.tx_stOdy_Adr1}")

                print(f"self.tx_unitVer_Adr0, {self.tx_unitVer_Adr0}")
                print(f"self.tx_stOdy_Adr1, {self.tx_stOdy_Adr1}")

                if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static' or get_product_type().lower() == 'ka' and not get_is_sau() or get_is_16x16():
                    # getting rx pic regs 0
                    self.all_strck.PICReadWriteMsg["cmd"] = 3
                    self.all_strck.PICReadWriteMsg["addr"] = 0
                    self.all_strck.PICReadWriteMsg["data"] = 0
                    self.rx_unitVer_Adr0 = self.rcvD.get_PICReadWriteMsg()[3]

                    # getting rx pic regs 1
                    self.all_strck.PICReadWriteMsg["cmd"] = 3
                    self.all_strck.PICReadWriteMsg["addr"] = 1
                    self.all_strck.PICReadWriteMsg["data"] = 0
                    self.rx_stOdy_Adr1 = self.rcvD.get_PICReadWriteMsg()[3]

                    # check rx sw version match
                    if pic_regs_from_params['rx_sw_ver'] != self.rx_unitVer_Adr0:
                        self.status.append(
                            f"rx SW ver not match, sw version of terminal is:{self.rx_unitVer_Adr0} it should be {pic_regs_from_params['rx_sw_ver']} according to db")
                        print(
                            f"rx SW ver not match, sw version of terminal is:{self.rx_unitVer_Adr0} it should be {pic_regs_from_params['rx_sw_ver']} according to db")
                        im.logger.log(logging.INFO,
                                      f"rx SW ver not match, sw version of terminal is:{self.rx_unitVer_Adr0} it should be {pic_regs_from_params['rx_sw_ver']} according to db")
                        get_file_debugger().debug(
                            f"rx SW ver not match, sw version of terminal is:{self.rx_unitVer_Adr0} it should be {pic_regs_from_params['rx_sw_ver']} according to db")
                    else:
                        print(
                            f"rx SW ver match, terminal sw ver is {self.rx_unitVer_Adr0}")
                        im.logger.log(logging.INFO,
                                      f"rx SW ver match, terminal sw ver is {self.rx_unitVer_Adr0}")
                        get_file_debugger().debug(f"rx SW ver match, terminal sw ver is {self.rx_unitVer_Adr0}")

                    # check rx hw version match
                    if pic_regs_from_params['rx_hw_ver'] != self.rx_stOdy_Adr1:
                        self.status.append(
                            f"rx HW ver not match, hw version of terminal is:{self.rx_stOdy_Adr1} it should be {pic_regs_from_params['rx_hw_ver']} according to db")
                        print(
                            f"rx HW ver not match, hw version of terminal is:{self.rx_stOdy_Adr1} it should be {pic_regs_from_params['rx_hw_ver']} according to db")
                        im.logger.log(logging.INFO,
                                      f"rx HW ver not match, hw version of terminal is:{self.rx_stOdy_Adr1} it should be {pic_regs_from_params['rx_hw_ver']} according to db")
                        get_file_debugger().debug(
                            f"rx HW ver not match, hw version of terminal is:{self.rx_stOdy_Adr1} it should be {pic_regs_from_params['rx_hw_ver']} according to db")
                    else:
                        print(
                            f"rx HW ver match, terminal hw ver is {self.rx_stOdy_Adr1}")
                        im.logger.log(logging.INFO,
                                      f"rx HW ver match, terminal hw ver is {self.rx_stOdy_Adr1}")
                        get_file_debugger().debug(f"rx HW ver match, terminal hw ver is {self.rx_stOdy_Adr1}")

                print(f"self.rx_unitVer_Adr0, {self.rx_unitVer_Adr0}")
                print(f"self.rx_stOdy_Adr1, {self.rx_stOdy_Adr1}")

                print(f"self.tx_unitVer_Adr0, {self.tx_unitVer_Adr0}")
                print(f"self.tx_stOdy_Adr1, {self.tx_stOdy_Adr1}")
                print(f"self.rx_unitVer_Adr0, {self.rx_unitVer_Adr0}")
                print(f"self.rx_stOdy_Adr1, {self.rx_stOdy_Adr1}")
                print(f"len(self.status) {len(self.status)}")

                self.create_test_duration()

                self.pic_read_dict['end_time'] = self.end_time
                self.pic_read_dict['test_duration'] = self.test_duration
                self.pic_read_dict['tx_version_sw'] = self.tx_unitVer_Adr0
                self.pic_read_dict['tx_version_hw'] = self.tx_stOdy_Adr1
                self.pic_read_dict['rx_version_sw'] = self.rx_unitVer_Adr0
                self.pic_read_dict['rx_version_hw'] = self.rx_stOdy_Adr1

                # saving to db
                col_name = self.collection_names[5]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
                mycol.insert_one(self.pic_read_dict)

                # check cpld version
                if get_static_or_dynamic().lower() == 'dynamic':
                    self.cpld_reg_val = self.rcvD.get_cpld()[3]
                    print(f'self.cpld_reg_val:{self.cpld_reg_val}')
                    if self.cpld_reg_val != 128:
                        self.status.append(f"MAX2112 Register value is: {self.cpld_reg_val}, should be 80")
                        get_file_debugger().debug(f"MAX2112 Register value is: {self.cpld_reg_val}, should be 80")
                        im.logger.log(logging.INFO, f"MAX2112 Register value is: {self.cpld_reg_val}, CPLD is not OK")
                    else:
                        print(f"MAX2112 Register value is: {self.cpld_reg_val}, CPLD is OK")
                        im.logger.log(logging.INFO, f"MAX2112 Register value is: {self.cpld_reg_val}, CPLD is OK")
                        get_file_debugger().debug(f"MAX2112 Register value is: {self.cpld_reg_val}, CPLD is OK")
                    self.cpld_dict['cpld_reg'] = self.cpld_reg_val
                else:
                    del self.cpld_dict['cpld_reg']

                # save to db
                self.create_test_duration()

                self.cpld_dict['end_time'] = self.end_time
                self.cpld_dict['test_duration'] = self.test_duration

                col_name = self.collection_names[36]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
                mycol.insert_one(self.cpld_dict)

                # check temp in terminal from pic8
                self.all_strck.PICReadWriteMsg["cmd"] = 1
                self.all_strck.PICReadWriteMsg["addr"] = 8
                self.all_strck.PICReadWriteMsg["data"] = 0
                self.RfTemp_Adr8 = self.rcvD.get_PICReadWriteMsg()[3]
                print(f"self.RfTemp_Adr8: {self.RfTemp_Adr8}")
                self.digTemp = self.rcvD.get_register_222()[17]
                print(f"self.digTemp: {self.digTemp}")

                # change params in mtd2 file
                mtd_to_burn = "2"
                extention_type = get_params_file()["paths"]["mtd2_extention"]
                db3 = MongoConn_mtd(mtd_to_burn, extention_type)
                db3.upload_mtd_file_to_mongo()
                db3.download_mtd_file_to_mongo()
                kwargs = {"system_sn": get_serial_number(), "ambient": self.ambTemp[0], "slope": self.tpc_slope,
                          "RFtemp": self.RfTemp_Adr8,
                          "digital": self.digTemp}
                db3.change_mtd2_file(**kwargs)

                # burn mtd2 file to terminal
                file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
                file_name = str(file_name).replace('{num}', mtd_to_burn)
                download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
                file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
                try:
                    from Tests.commFunctions import get_is_sau
                    saveMtdFile(file_location)
                    if get_is_sau():
                        from mtd_burn.burn_mtd_file_to_terminal import SauBurnMtd
                        sau = SauBurnMtd()
                        sau.conn_to_host()
                        sau.sau_burn_mtd2()
                        sau.close_ssh_conn()
                        print('mtd2 was changed and burn to terminal')
                    else:
                        burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                        print('mtd2 was changed and burn to terminal')
                        get_file_debugger().debug(f'mtd2 was changed and burn to terminal')
                except:
                    self.status.append("burn mtd2 failed")
                    print("burn mtd2 failed")
                    get_file_debugger().debug(f"burn mtd2 failed")
                print(f"rebooting terminal after mtd2 burn")
                get_file_debugger().debug(f"rebooting terminal after mtd2 burn")
                from Tests.commFunctions import turn_awake_off, turn_awake_on
                turn_awake_off()
                turn_ps_on(0)
                time.sleep(2)
                turn_ps_on()
                from Drivers.test import CheckSwHwPicRegs
                CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
                reset_check_ping_ext_count()
                [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                if addr and rtt == '':
                    self.status.append(f'could not ping to terminal in p1db after mtd2 burn')
            else:
                if source_version_is_fota and not destination_version_is_fota:
                    self.status.append(f"source_version_is_fota is: {source_version_is_fota},destination_version_is_fota is: {destination_version_is_fota},can not make downgrade")
                elif swu_process_exist:
                    self.status.append(f"swu process is running after qspi/st processes, please check why")
        else:
            self.status.append(f'could not ping to terminal in firstprep test start')

        if len(self.status) > 0:
            self.firstPrepStatus.set("Fail")
            self.firstPrepLabl.config(bg="tomato")
            get_file_debugger().debug(f"first prep Test Fail")
            print(f'first prep Test Fail')
            # play_text('first prep Test Fail')
            set_has_test_failed(True)
        else:
            self.firstPrepStatus.set("Pass")
            self.firstPrepLabl.config(bg="pale green")
            get_file_debugger().debug(f"first prep Test pass")
            print(f'first prep Test pass')
            # play_text('first prep Test pass')

        self.create_test_duration()

        self.status_dict['end_date'] = self.end_time
        self.status_dict['duration'] = self.test_duration
        self.status_dict['status'] = self.firstPrepStatus.get()
        self.status_dict['details'] = self.status

        col_name = self.collection_names[8]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.status_dict)

        # add test results to general_tester_data
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {
            'firstprep_test_result': {'ping_result': self.ping_stat_dict, 'ambient_result': self.ambient_temp_dict,
                                      'sw_version_result': self.sw_version_burned_dict,
                                      'st_version_result': self.st_version_burned_dict,
                                      'qspi_version_result': self.qspi_version_burned_dict,
                                      'rx_communication': self.cpld_dict, 'pic_result': self.pic_read_dict,
                                      'status_result': self.status_dict}}}

        if self.parameters["tests"][0]["firstPrep"]["led_scanner"] == 1:
            newvalues["$set"]['firstprep_test_result']['led_scanner'] = self.led_read_dict

        if get_is_16x16():
            newvalues["$set"]['firstprep_test_result']['awake'] = self.awake
        mycol.update_one(myquery, newvalues)

        self.create_test_duration()
        get_file_debugger().debug(f"first prep ended at {self.end_time}")
        print(f"first prep test duration: {self.test_duration}")
        get_file_debugger().debug(f"first prep test duration: {self.test_duration}")
        # play_text('first prep Test finished')
        print(f"first prep test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"first prep test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"first prep test duration: {self.test_duration}")
        get_file_debugger().debug(f"first prep test finished at {datetime.now()} !")

        if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            set_real_test_status('firstprepStatus', self.firstPrepStatus)
            self.firstPrepStatus.set("Pass")

        return self.sw_version
