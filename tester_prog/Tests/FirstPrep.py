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
        self.sw_version_burned = ''
        self.previous_sw_version = ''
        self.get_cpld_version = False
        self.cpld_reg_val = 0
        self.paInVolt_Adr2 = 0
        self.paOutVolt_Adr3 = 0
        self.RfTemp_Adr8 = 0
        self.ambTemp = [0]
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
        self.st_burn_status = None
        self.qspi_burn_status = None
        self.sw_burn_status = None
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
        self.init_time_from_test_start = datetime.now()
        im.logger.log(logging.INFO, f"first prep Test Started at {self.init_time}! ")
        self.end_time = 0
        self.test_duration = 0
        self.burn_status = False
        self.md5_check = True
        self.test_wifi = False
        self.previous_st_version = ''
        self.st_version_burned = ''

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
            "wifi_start_date": self.init_time,
            "wifi_end_date": '',
            "wifi_duration": '',
            "eth_start_date": self.init_time,
            "eth_end_date": '',
            "eth_duration": '',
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
            'previous_sw_version': '',
            "sw_version_burned": '',
            "status": '',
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
            'previous_st_version': '',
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
            "qspi_version_match": '',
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

    def create_test_duration(self,init_time):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))

    def activate(self, firstprepStatus, testTypeVar, testerNameVar, unitSnum, product_type,
                 stOrDy, last_id_in_col, firstPrepLbl, hw_version,isjabil):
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
            if led_state != "off" or led_state != "inconsistent or intermittent" or led_state != "always on":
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
            self.create_test_duration(self.init_time)
            self.led_read_dict['end_date'] = self.end_time
            self.led_read_dict['duration'] = self.test_duration
            self.led_read_dict['status'] = led_res
            self.led_read_dict['details'] = self.status

            col_name = self.collection_names[38]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.led_read_dict)

        # ping to terminal eth
        ping_eth_init_time = datetime.now()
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
        self.create_test_duration(ping_eth_init_time)
        ping_eth_duration = self.test_duration
        ping_eth_end_time = self.end_time
        self.init_time = datetime.now()

        # burnning qspi/st/sw
        qspi_burn_init_time = "0"
        qspi_burn_end_time = "0"
        qspi_burn_test_duration = "0"
        st_burn_init_time = "0"
        st_burn_end_time = "0"
        st_burn_test_duration = "0"
        sw_burn_init_time = "0"
        sw_burn_end_time = "0"
        sw_burn_test_duration = "0"

        from Drivers.qspi.qspi_burnning import qspi_burnning
        qspi_burnning = qspi_burnning(self.rcvD)
        from SW.main import BurnSwVersion
        burn_version = BurnSwVersion(self.rcvD)
        s3 = awsS3()
        s3.connect_to_s3()
        set_s3_connection(s3)
        sw = SwViaSsh()
        self.rcvD.disconnect_reconnect()
        self.previous_sw_version = self.rcvD.get_ver("0")  # sw

        source_version_is_fota = True
        destination_version_is_fota = True
        if self.previous_sw_version < '2.0.0':
            source_version_is_fota = False
        if get_params_file()['terminal_versions']['sw']['version'] < '2.0.0':
            destination_version_is_fota = False

        get_file_debugger().debug(f"source_version_is_fota:{source_version_is_fota}")
        print(f"source_version_is_fota:{source_version_is_fota}")
        get_file_debugger().debug(f"destination_version_is_fota:{destination_version_is_fota}")
        print(f"destination_version_is_fota:{destination_version_is_fota}")
        get_file_debugger().debug(f"self.previous_sw_version:{self.previous_sw_version}")
        print(f"self.previous_sw_version:{self.previous_sw_version}")
        get_file_debugger().debug(f"get_params_file()['terminal_versions']['sw']['version']:{get_params_file()['terminal_versions']['sw']['version']}")
        print(f"get_params_file()['terminal_versions']['sw']['version']:{get_params_file()['terminal_versions']['sw']['version']}")

        addresses = {}
        if not source_version_is_fota:
            addresses = [{'FSBL_start': 0x0, 'FSBL_finish': 0x40000},
                         {'UBOOT_start': 0x40000, 'UBOOT_finish': 0xA0000},
                         {'UBOOT_enviroment_start': 0xE0000, 'UBOOT_enviroment_finish': 0x20000},
                         {'KERNEL_start': 0x100000, 'KERNEL_finish': 0x400000},
                         {'File_System_start': 0x500000, 'File_System_finish': 0x900000},
                         {'DTB_start': 0xE00000, 'DTB_finish': 0x20000}]
        else:
            addresses = [{'FSBL_RECOVERY_start': 0x00000000, 'FSBL_RECOVERY_finish': 0x00040000},
                         {'UBOOT_RECOVERY_start': 0x00040000, 'UBOOT_RECOVERY_finish': 0x00080000},
                         {'FSBL_A_start': 0x000C0000, 'FSBL_A_finish': 0x00040000},
                         {'UBOOT_A_start': 0x00100000, 'UBOOT_A_finish': 0x00080000},
                         {'FSBL_B_start': 0x00180000, 'FSBL_B_finish': 0x00040000},
                         {'UBOOT_B_start': 0x001C0000, 'UBOOT_B_finish': 0x00080000},
                         {'RAMDISK_RECOVERY_start': 0x00240000, 'RAMDISK_RECOVERY_finish': 0x00810000},
                         {'KERNEL_RECOVERY_start': 0x00A50000, 'KERNEL_RECOVERY_finish': 0x003E0000},
                         {'DTS_RECOVERY_start': 0x00E30000, 'DTS_RECOVERY_finish': 0x00010000}]

        need_to_burn_st = False
        need_to_burn_qspi = False
        need_to_burn_sw = False
        partial_burn = False
        qspi_ver = False
        self.previous_st_version = [False,None,None,None]
        self.st_version_burned = [False,None,None,None]

        from Tests.commFunctions import get_is_sau
        if not get_is_sau():
            partition_name = ''
            if source_version_is_fota:
                sw.create_ssh_conn()
                sw.conn_to_host()
                partition_name = sw.run_ssh_command("cat /sys/hsmisc/appset")
                sw.close_ssh_conn()
            get_file_debugger().debug(f"partition_name:{partition_name}")
            print(f"partition_name:{partition_name}")

            get_file_debugger().debug(f"addresses:{addresses}")
            print(f"addresses:{addresses}")
            qspi_ver = qspi_burnning.get_qspi_version_from_compare_qspi_files(addresses)
            get_file_debugger().debug(f"qspi_ver:{qspi_ver}")
            print(f"qspi_ver:{qspi_ver}")
            if not qspi_ver:
                need_to_burn_qspi = True
            self.previous_st_version = sw.st_check()
            get_file_debugger().debug(f"self.previous_st_version:{self.previous_st_version}")
            print(f"self.previous_st_version:{self.previous_st_version}")
            if not self.previous_st_version[0]:
                need_to_burn_st = True
            get_file_debugger().debug(f"need_to_burn_st:{need_to_burn_st}")
            print(f"need_to_burn_st:{need_to_burn_st}")

            if get_params_file()['terminal_versions']['sw']['version'] != self.previous_sw_version:
                need_to_burn_sw = True

            get_file_debugger().debug(f"need_to_burn_qspi:{need_to_burn_qspi}")
            print(f"need_to_burn_qspi:{need_to_burn_qspi}")
            get_file_debugger().debug(f"need_to_burn_st:{need_to_burn_st}")
            print(f"need_to_burn_st:{need_to_burn_st}")
            get_file_debugger().debug(f"need_to_burn_sw:{need_to_burn_sw}")
            print(f"need_to_burn_sw:{need_to_burn_sw}")
            # pdb.set_trace()
            download_sw_file_folder_path, download_sw_file_name = s3.upload_download_package_to_s3()
            get_file_debugger().debug(f"download_sw_file_folder_path:{download_sw_file_folder_path}")
            print(f"download_sw_file_folder_path:{download_sw_file_folder_path}")
            get_file_debugger().debug(f"download_sw_file_name:{download_sw_file_name}")
            print(f"download_sw_file_name:{download_sw_file_name}")
            sw_zip_path = pathlib.Path(download_sw_file_folder_path, download_sw_file_name)
            get_file_debugger().debug(f"sw_zip_path:{sw_zip_path}")
            print(f"sw_zip_path:{sw_zip_path}")
            if not source_version_is_fota and not destination_version_is_fota:
                if need_to_burn_sw:
                    if check_swu_mode():
                        partial_burn = True
                    get_file_debugger().debug(f"partial_burn:{partial_burn}")
                    print(f"partial_burn:{partial_burn}")
                    get_file_debugger().debug(f"sw_zip_path.as_posix()2:{sw_zip_path.as_posix()}")
                    print(f"sw_zip_path.as_posix()2:{sw_zip_path.as_posix()}")
                    self.sw_burn_status = burn_version.burn_sw_version(partial_burn, sw_zip_path.as_posix())
                    self.create_test_duration(self.init_time)
                    sw_burn_end_time = self.end_time
                    sw_burn_test_duration = self.test_duration
                    sw_burn_init_time = self.init_time
                    self.init_time = datetime.now()
            elif not source_version_is_fota and destination_version_is_fota:
                if need_to_burn_st:
                    # self.st_burn_status = sw.burn_st(self.rcvD)
                    self.st_burn_status = sw.burn_st2()
                    self.create_test_duration(self.init_time)
                    st_burn_end_time = self.end_time
                    st_burn_test_duration = self.test_duration
                    st_burn_init_time = self.init_time
                    self.init_time = datetime.now()
                if need_to_burn_qspi:
                    if self.previous_sw_version < get_params_file()['terminal_versions']['sw']['version']:
                        # pdb.set_trace()
                        self.qspi_burn_status = qspi_burnning.burn_qspi()
                        get_file_debugger().debug(f"qspi_upgrad")
                        print(f"qspi_upgrad")
                    elif self.previous_sw_version > get_params_file()['terminal_versions']['sw']['version']:
                        self.qspi_burn_status = qspi_burnning.burn_revert_qspi()
                        get_file_debugger().debug(f"qspi_downgrade")
                        print(f"qspi_downgrad")
                    self.create_test_duration(self.init_time)
                    qspi_burn_end_time = self.end_time
                    qspi_burn_test_duration = self.test_duration
                    qspi_burn_init_time = self.init_time
                    self.init_time = datetime.now()
                    # partial_burn = True
                if check_swu_mode():
                    partial_burn = True
                get_file_debugger().debug(f"partial_burn2:{partial_burn}")
                print(f"partial_burn2:{partial_burn}")
                get_file_debugger().debug(f"need_to_burn_sw2:{need_to_burn_sw}")
                print(f"need_to_burn_sw2:{need_to_burn_sw}")
                get_file_debugger().debug(f"need_to_burn_qspi2:{need_to_burn_qspi}")
                print(f"need_to_burn_qspi2:{need_to_burn_qspi}")
                if need_to_burn_sw or need_to_burn_qspi:
                    self.sw_burn_status = burn_version.burn_sw_version(partial_burn, sw_zip_path.as_posix())
                    self.create_test_duration(self.init_time)
                    sw_burn_end_time = self.end_time
                    sw_burn_test_duration = self.test_duration
                    sw_burn_init_time = self.init_time
                    self.init_time = datetime.now()
            elif source_version_is_fota and destination_version_is_fota:
                if "recovery\n" in partition_name[1]:
                    get_file_debugger().debug(f"need_to_burn_st3:{need_to_burn_st}")
                    print(f"need_to_burn_st3:{need_to_burn_st}")
                    get_file_debugger().debug(f"need_to_burn_qspi3:{need_to_burn_qspi}")
                    print(f"need_to_burn_qspi3:{need_to_burn_qspi}")
                    if need_to_burn_st:
                        # self.st_burn_status = sw.burn_st(self.rcvD)
                        self.st_burn_status = sw.burn_st2()
                        get_file_debugger().debug(f"self.st_burn_status:{self.st_burn_status}")
                        print(f"self.st_burn_status:{self.st_burn_status}")
                        self.create_test_duration(self.init_time)
                        st_burn_end_time = self.end_time
                        st_burn_test_duration = self.test_duration
                        st_burn_init_time = self.init_time
                        self.init_time = datetime.now()
                    if need_to_burn_qspi:
                        get_file_debugger().debug(f"self.sw_version4:{self.previous_sw_version}")
                        print(f"self.previous_sw_version4:{self.previous_sw_version}")
                        get_file_debugger().debug(f"get_params_file()['terminal_versions']['sw']['version']4:{get_params_file()['terminal_versions']['sw']['version']}")
                        print(f"get_params_file()['terminal_versions']['sw']['version']4:{get_params_file()['terminal_versions']['sw']['version']}")
                        if self.previous_sw_version < get_params_file()['terminal_versions']['sw']['version']:
                            self.qspi_burn_status = qspi_burnning.burn_qspi()
                        elif self.previous_sw_version > get_params_file()['terminal_versions']['sw']['version']:
                            self.qspi_burn_status = qspi_burnning.burn_revert_qspi()
                        get_file_debugger().debug(f"self.qspi_burn_status:{self.qspi_burn_status}")
                        print(f"self.qspi_burn_status:{self.qspi_burn_status}")
                        self.create_test_duration(self.init_time)
                        qspi_burn_end_time = self.end_time
                        qspi_burn_test_duration = self.test_duration
                        qspi_burn_init_time = self.init_time
                        self.init_time = datetime.now()
                        # partial_burn = True
                    if check_swu_mode():
                        partial_burn = True
                    get_file_debugger().debug(f"partial_burn3:{partial_burn}")
                    print(f"partial_burn3:{partial_burn}")
                    if need_to_burn_sw or need_to_burn_qspi:
                        get_file_debugger().debug(f"need_to_burn_sw3:{need_to_burn_sw}")
                        print(f"need_to_burn_sw3:{need_to_burn_sw}")
                        get_file_debugger().debug(f"need_to_burn_qspi3:{need_to_burn_qspi}")
                        print(f"need_to_burn_qspi3:{need_to_burn_qspi}")
                        self.sw_burn_status = burn_version.burn_sw_version(partial_burn, sw_zip_path.as_posix())
                        get_file_debugger().debug(f"self.sw_burn_status:{self.sw_burn_status}")
                        print(f"self.sw_burn_status:{self.sw_burn_status}")
                        self.create_test_duration(self.init_time)
                        sw_burn_end_time = self.end_time
                        sw_burn_test_duration = self.test_duration
                        sw_burn_init_time = self.init_time
                        self.init_time = datetime.now()
                elif "set-a\n" in partition_name[1]:
                    get_file_debugger().debug(f"need_to_burn_st5:{need_to_burn_st}")
                    print(f"need_to_burn_st5:{need_to_burn_st}")
                    get_file_debugger().debug(f"need_to_burn_qspi5:{need_to_burn_qspi}")
                    print(f"need_to_burn_qspi5:{need_to_burn_qspi}")
                    if need_to_burn_st:
                        self.st_burn_status = sw.burn_st2()
                        # self.st_burn_status = sw.burn_st(self.rcvD)
                        get_file_debugger().debug(f"self.st_burn_status2:{self.st_burn_status}")
                        print(f"self.st_burn_status2:{self.st_burn_status}")
                        self.create_test_duration(self.init_time)
                        st_burn_end_time = self.end_time
                        st_burn_test_duration = self.test_duration
                        st_burn_init_time = self.init_time
                        self.init_time = datetime.now()
                    if need_to_burn_qspi:
                        # pdb.set_trace()
                        if self.previous_sw_version < get_params_file()['terminal_versions']['sw']['version']:
                            # pdb.set_trace()
                            self.qspi_burn_status = qspi_burnning.burn_qspi()
                            get_file_debugger().debug(f"qspi_upgrad")
                            print(f"qspi_upgrad")
                        elif self.previous_sw_version > get_params_file()['terminal_versions']['sw']['version']:
                            self.qspi_burn_status = qspi_burnning.burn_revert_qspi()
                            get_file_debugger().debug(f"qspi_downgrade")
                            print(f"qspi_downgrad")
                        get_file_debugger().debug(f"self.qspi_burn_status2:{self.qspi_burn_status}")
                        print(f"self.qspi_burn_status2:{self.qspi_burn_status}")
                        self.create_test_duration(self.init_time)
                        qspi_burn_end_time = self.end_time
                        qspi_burn_test_duration = self.test_duration
                        qspi_burn_init_time = self.init_time
                        self.init_time = datetime.now()
                    if need_to_burn_sw or need_to_burn_qspi:
                        sw.create_ssh_conn()
                        sw.conn_to_host()
                        sw.conn_via_scp_to_host()
                        sw.ssh_mount()
                        sw.run_ssh_command("rm -rf /mnt/*")
                        download_sw_file, file_name = s3.upload_download_package_to_s3()
                        get_file_debugger().debug(f"download_sw_file:{download_sw_file}")
                        print(f"download_sw_file:{download_sw_file}")
                        get_file_debugger().debug(f"file_name:{file_name}")
                        print(f"file_name:{file_name}")
                        download_sw_open_folder = Path(download_sw_file, file_name.removesuffix('.zip') + "_package")
                        # sw.ssh_transfer_files_and_subdir(download_sw_open_folder, Path("/mnt"))
                        file_names = s3.get_file_names(download_sw_open_folder)
                        for file in file_names:
                            sw.run_scp_command(Path(download_sw_open_folder,file), "/mnt")
                            time.sleep(0.5)
                        time.sleep(10)
                        sw.ssh_sync()
                        sw.ssh_umount()
                        sw.close_scp_conn()
                        sw.close_ssh_conn()
                        turn_ps_on(0)
                        time.sleep(2)
                        turn_ps_on()
                        from Drivers.test import CheckSwHwPicRegs
                        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
                        reset_check_ping_ext_count()
                        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                        print(f'self.st_burn_status8:{self.st_burn_status}')
                        get_file_debugger().debug(f'self.st_burn_status8:{self.st_burn_status}')
                        # if self.st_burn_status != 0:
                        print(f'sleep50')
                        get_file_debugger().debug(f'sleep50')
                        time.sleep(50)
                        self.create_test_duration(self.init_time)
                        sw_burn_end_time = self.end_time
                        sw_burn_test_duration = self.test_duration
                        sw_burn_init_time = self.init_time
                        self.init_time = datetime.now()
                        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
                elif "set-b\n" in partition_name[1]:
                    self.status.append(
                        "something went wrong on terminal SW boot, it means that the main version partition is not functioning. Need to be checked")
                elif partition_name[1] == "":
                    self.status.append("partition_name is ''")
        elif get_is_sau():
            print('burn sau is not yet acceptebale')
            self.status.append("burn sau is not yet acceptebale")


        qspi_status = 'fail'
        # qspi_version_burned = 'old_unknown_qspi_version'
        # if source_version_is_fota:
        print(f'check22')
        get_file_debugger().debug(f'check22')
        # [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # pdb.set_trace()
        if need_to_burn_qspi:
            qspi_ver = qspi_burnning.get_qspi_version_from_compare_qspi_files(addresses)
        if qspi_ver:
            qspi_status = 'pass'
        # else:
        #     qspi_ver = qspi_burnning.get_qspi_version_from_compare_qspi_files()
        #     if qspi_ver:
        #         qspi_status = 'pass'

        if qspi_status == 'pass':
            print(
                f"qspi version match to db,qspi_version_burned is: {qspi_ver}")
            get_file_debugger().debug(
                f"qspi version match to db,qspi_version_burned is: {qspi_ver}")
            im.logger.log(logging.INFO,
                          f"qspi version match to db,qspi_version_burned is: {qspi_ver}")
        else:
            print(
                f"qspi version not match to db,qspi_version_burned is: {qspi_ver}")
            get_file_debugger().debug(
                f"qspi version not match to db,qspi_version_burned is: {qspi_ver}")
            im.logger.log(logging.INFO,
                          f"qspi version not match to db,qspi_version_burned is: {qspi_ver}")
            self.status.append(
                f"qspi version not match to db,qspi_version_burned is: {qspi_ver}")

        # save to db
        if qspi_burn_init_time == '0':
            self.create_test_duration(self.init_time)
            qspi_burn_end_time = self.end_time
            qspi_burn_test_duration = self.test_duration
            qspi_burn_init_time = self.init_time
        # else:
        #     self.create_test_duration(qspi_burn_init_time)
        #     qspi_burn_end_time = self.end_time
        #     qspi_burn_test_duration = self.test_duration
        self.qspi_version_burned_dict["start_date"] = qspi_burn_init_time
        self.qspi_version_burned_dict['end_date'] = qspi_burn_end_time
        self.qspi_version_burned_dict['duration'] = qspi_burn_test_duration
        self.qspi_version_burned_dict['qspi_version_match'] = qspi_ver
        self.qspi_version_burned_dict['status'] = qspi_status
        self.qspi_version_burned_dict['details'] = self.status
        self.init_time = datetime.now()

        col_name = self.collection_names[44]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.qspi_version_burned_dict)

        # if need_to_burn_st:
        self.st_version_burned = sw.st_check()
        print(f"self.st_version_burned: {self.st_version_burned}")
        get_file_debugger().debug(f"self.st_version_burned: {self.st_version_burned}")
        st_status = 'fail'
        if self.st_version_burned[0]:
            print(
                f"st version match to db,terminal st main_app is: {self.st_version_burned[1]}, bootloader is: {self.st_version_burned[2]}, db st main_app is: {get_params_file()['terminal_versions']['st']['main_app_version']} and st bootloader is: {get_params_file()['terminal_versions']['st']['bootloader_version']}")
            get_file_debugger().debug(
                f"st version match to db,terminal st main_app is: {self.st_version_burned[1]}, bootloader is: {self.st_version_burned[2]}, db st main_app is: {get_params_file()['terminal_versions']['st']['main_app_version']} and st bootloader is: {get_params_file()['terminal_versions']['st']['bootloader_version']}")
            im.logger.log(logging.INFO,
                          f"st version match to db,terminal st main_app is: {self.st_version_burned[1]}, bootloader is: {self.st_version_burned[2]}, db st main_app is: {get_params_file()['terminal_versions']['st']['main_app_version']} and st bootloader is: {get_params_file()['terminal_versions']['st']['bootloader_version']}")
            st_status = 'pass'
        else:
            print(
                f"st version not match to db,terminal st main_app is: {self.st_version_burned[1]}, bootloader is: {self.st_version_burned[2]}, db st main_app is: {get_params_file()['terminal_versions']['st']['main_app_version']} and st bootloader is: {get_params_file()['terminal_versions']['st']['bootloader_version']}")
            get_file_debugger().debug(
                f"st version not match to db,terminal st main_app is: {self.st_version_burned[1]}, bootloader is: {self.st_version_burned[2]}, db st main_app is: {get_params_file()['terminal_versions']['st']['main_app_version']} and st bootloader is: {get_params_file()['terminal_versions']['st']['bootloader_version']}")
            im.logger.log(logging.INFO,
                          f"st version not match to db,terminal st main_app is: {self.st_version_burned[1]}, bootloader is: {self.st_version_burned[2]}, db st main_app is: {get_params_file()['terminal_versions']['st']['main_app_version']} and st bootloader is: {get_params_file()['terminal_versions']['st']['bootloader_version']}")
            self.status.append(
                f"st version not match to db,terminal st main_app is: {self.st_version_burned[1]}, bootloader is: {self.st_version_burned[2]}, db st main_app is: {get_params_file()['terminal_versions']['st']['main_app_version']} and st bootloader is: {get_params_file()['terminal_versions']['st']['bootloader_version']}")

        # save to db
        if st_burn_init_time == '0':
            self.create_test_duration(self.init_time)
            st_burn_end_time = self.end_time
            st_burn_test_duration = self.test_duration
            st_burn_init_time = self.init_time
        # else:
        #     self.create_test_duration(st_burn_init_time)
            # st_burn_end_time = self.end_time
            # st_burn_test_duration = self.test_duration
        self.st_version_burned_dict["start_date"] = st_burn_init_time
        self.st_version_burned_dict['end_date'] = st_burn_end_time
        self.st_version_burned_dict['duration'] = st_burn_test_duration
        self.st_version_burned_dict['previous_st_version'] = self.previous_st_version[3]
        self.st_version_burned_dict['st_version_burned'] = self.st_version_burned[3]
        self.st_version_burned_dict['status'] = st_status
        self.st_version_burned_dict['details'] = self.status
        self.init_time = datetime.now()

        col_name = self.collection_names[41]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.st_version_burned_dict)

        self.rcvD.disconnect_reconnect()
        if need_to_burn_sw:
            self.sw_version_burned = self.rcvD.get_ver("0")
        else:
            self.sw_version_burned = self.previous_sw_version
        sw_status = 'fail'
        if get_params_file()['terminal_versions']['sw']['version'] != self.sw_version_burned:
            self.status.append(
                f"sw version is not match to db,current sw version in terminal is: {self.sw_version_burned} and sw version from db is: {get_params_file()['terminal_versions']['sw']['version']}")
            print(
                f"sw version is not match to db,current sw version in terminal is: {self.sw_version_burned} and sw version from db is: {get_params_file()['terminal_versions']['sw']['version']}")
            im.logger.log(logging.INFO,
                          f"sw version is not match to db,current sw version in terminal is: {self.sw_version_burned} and sw version from db is: {get_params_file()['terminal_versions']['sw']['version']}")
            get_file_debugger().debug(
                f"sw version is not match to db,current sw version in terminal is: {self.sw_version_burned} and sw version from db is: {get_params_file()['terminal_versions']['sw']['version']}")
        else:
            print(
                f"sw version is matched to db,current sw version in terminal is: {self.sw_version_burned}")
            im.logger.log(logging.INFO,
                          f"sw version is matched to db,current sw version in terminal is: {self.sw_version_burned}")
            get_file_debugger().debug(
                f"sw version is matched to db,current sw version in terminal is: {self.sw_version_burned}")
            sw_status = 'pass'
        set_sw_version(self.sw_version_burned)

        # save to db
        if sw_burn_init_time == '0':
            self.create_test_duration(self.init_time)
            sw_burn_end_time = self.end_time
            sw_burn_test_duration = self.test_duration
            sw_burn_init_time = self.init_time
        # else:
        #     self.create_test_duration(sw_burn_init_time)
        #     sw_burn_end_time = self.end_time
        #     sw_burn_test_duration = self.test_duration
        self.sw_version_burned_dict["start_date"] = sw_burn_init_time
        self.sw_version_burned_dict['end_date'] = sw_burn_end_time
        self.sw_version_burned_dict['duration'] = sw_burn_test_duration
        self.sw_version_burned_dict['previous_sw_version'] = self.previous_sw_version
        self.sw_version_burned_dict['sw_version_burned'] = self.sw_version_burned
        self.sw_version_burned_dict['status'] = sw_status
        self.init_time = datetime.now()

        col_name = self.collection_names[32]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.sw_version_burned_dict)

        # pdb.set_trace()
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
        self.create_test_duration(self.init_time)
        print(f"mtd burn self.init_time: {self.init_time}")
        get_file_debugger().debug(f"mtd burn self.init_time: {self.init_time}")
        print(f"mtd burn self.end_time: {self.end_time}")
        get_file_debugger().debug(f"mtd burn self.end_time: {self.end_time}")
        print(f"mtd burn self.test_duration: {self.test_duration}")
        get_file_debugger().debug(f"mtd burn self.test_duration: {self.test_duration}")
        self.init_time = datetime.now()
        # pdb.set_trace()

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
            self.test_wifi = True
            if get_is_sau():
                mycol = self.db_col.change_to_another_db_and_col('assembly', 'general_data')
                doc = mycol.find_one({'Device_serial_number': str(get_serial_number())})
                # pdb.set_trace()
                if re.search(r'\bNW\b', doc['Catalog_number']):
                    self.test_wifi = False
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
            if isjabil and not get_terminal_wifi():
                self.test_wifi = False
            if self.test_wifi:
                # connect wifi and ping to wifi
                print("Try to connect to terminal wifi")
                get_file_debugger().debug(f"Try to connect to terminal wifi")
                im.logger.log(logging.INFO, f"Try to connect to terminal wifi")
                myWifi_arr = checkWifi()
                myWifi = myWifi_arr[1]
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

                if myWifi is not None:
                    # disconnect from wifi
                    myWifi.disconnect_interface()

                if ping_wifi != -1:
                    print("Terminal wifi network connected")
                    get_file_debugger().debug(f"Terminal wifi network connected")

                status = "Pass"
                if round_ping_eth == -1 or round_ping_wifi == -1:
                    status = "Fail"

            self.create_test_duration(self.init_time)
            self.ping_stat_dict["wifi_start_date"] = self.init_time
            self.ping_stat_dict['wifi_end_date'] = self.end_time
            self.ping_stat_dict['wifi_duration'] = self.test_duration
            self.ping_stat_dict["eth_start_date"] = ping_eth_init_time
            self.ping_stat_dict['eth_end_date'] = ping_eth_end_time
            self.ping_stat_dict['eth_duration'] = ping_eth_duration
            self.ping_stat_dict['status'] = status
            self.ping_stat_dict['details'] = self.status
            self.ping_stat_dict['pingEthStatus_msec'] = round_ping_eth
            self.ping_stat_dict['pingWifiStatus_msec'] = round_ping_wifi
            self.init_time = datetime.now()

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
            self.create_test_duration(self.init_time)
            self.ambient_temp_dict["start_date"] = self.init_time
            self.ambient_temp_dict['end_date'] = self.end_time
            self.ambient_temp_dict['duration'] = self.test_duration
            self.ambient_temp_dict['status'] = status
            self.ambient_temp_dict['average_ambient_temp'] = self.ambTemp[0]
            self.ambient_temp_dict['ambient_temp'] = self.ambTemp[1]
            self.init_time = datetime.now()

            col_name = self.collection_names[0]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.ambient_temp_dict)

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
                self.create_test_duration(self.init_time)
                self.awake["start_date"] = self.init_time
                self.awake['end_date'] = self.end_time
                self.awake['duration'] = self.test_duration
                self.awake['status'] = status
                self.awake['details'] = self.status
                self.awake['awake_off_current'] = [channel1_off_currents, channel2_off_currents]
                self.awake['awake_on_current'] = [channel1_on_currents, channel2_on_currents]
                self.init_time = datetime.now()

                col_name = self.collection_names[42]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
                mycol.insert_one(self.awake)
                self.rcvD.disconnect_reconnect()
                turn_awake_off()

            # getting tx pic regs 0 sw
            self.all_strck.PICReadWriteMsg["cmd"] = 1
            self.all_strck.PICReadWriteMsg["addr"] = 0
            self.all_strck.PICReadWriteMsg["data"] = 0
            msg = self.rcvD.get_PICReadWriteMsg()
            if msg == -1:
                self.tx_unitVer_Adr0 = -1
            else:
                self.tx_unitVer_Adr0 = msg[3]

            # getting tx pic regs 1 hw
            self.all_strck.PICReadWriteMsg["cmd"] = 1
            self.all_strck.PICReadWriteMsg["addr"] = 1
            self.all_strck.PICReadWriteMsg["data"] = 0
            msg = self.rcvD.get_PICReadWriteMsg()
            if msg == -1:
                self.tx_stOdy_Adr1 = -1
            else:
                self.tx_stOdy_Adr1 = msg[3]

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
                # getting rx pic regs 0 sw
                self.all_strck.PICReadWriteMsg["cmd"] = 3
                self.all_strck.PICReadWriteMsg["addr"] = 0
                self.all_strck.PICReadWriteMsg["data"] = 0
                msg = self.rcvD.get_PICReadWriteMsg()
                if msg == -1:
                    self.rx_unitVer_Adr0 = -1
                else:
                    self.rx_unitVer_Adr0 = msg[3]

                # getting rx pic regs 1 hw
                self.all_strck.PICReadWriteMsg["cmd"] = 3
                self.all_strck.PICReadWriteMsg["addr"] = 1
                self.all_strck.PICReadWriteMsg["data"] = 0
                msg = self.rcvD.get_PICReadWriteMsg()
                if msg == -1:
                    self.rx_stOdy_Adr1 = -1
                else:
                    self.rx_stOdy_Adr1 = msg[3]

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

            self.create_test_duration(self.init_time)
            self.pic_read_dict["start_date"] = self.init_time
            self.pic_read_dict['end_date'] = self.end_time
            self.pic_read_dict['duration'] = self.test_duration
            self.pic_read_dict['tx_version_sw'] = self.tx_unitVer_Adr0
            self.pic_read_dict['tx_version_hw'] = self.tx_stOdy_Adr1
            self.pic_read_dict['rx_version_sw'] = self.rx_unitVer_Adr0
            self.pic_read_dict['rx_version_hw'] = self.rx_stOdy_Adr1
            self.init_time = datetime.now()

            # saving to db
            col_name = self.collection_names[5]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.pic_read_dict)

            # check cpld version
            if get_static_or_dynamic().lower() == 'dynamic':
                msg = self.rcvD.get_cpld()
                if msg == -1:
                    self.cpld_reg_val = -1
                else:
                    self.cpld_reg_val = msg[3]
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
            self.create_test_duration(self.init_time)
            self.cpld_dict["start_date"] = self.init_time
            self.cpld_dict['end_date'] = self.end_time
            self.cpld_dict['duration'] = self.test_duration
            self.init_time = datetime.now()

            col_name = self.collection_names[36]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(self.cpld_dict)

            # check temp in terminal from pic8
            self.all_strck.PICReadWriteMsg["cmd"] = 1
            self.all_strck.PICReadWriteMsg["addr"] = 8
            self.all_strck.PICReadWriteMsg["data"] = 0
            msg = self.rcvD.get_PICReadWriteMsg()
            if msg == -1:
                self.RfTemp_Adr8 = -1
            else:
                self.RfTemp_Adr8 = msg[3]
            print(f"self.RfTemp_Adr8: {self.RfTemp_Adr8}")
            msg = self.rcvD.get_register_222()
            if msg == -1:
                self.digTemp = -1
            else:
                self.digTemp = msg[17]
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

            # from Tests.commFunctions import turn_awake_off, turn_awake_on
            # turn_awake_off()

            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            reset_check_ping_ext_count()
            [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            self.create_test_duration(self.init_time)
            print(f"mtd burn secound self.init_time: {self.init_time}")
            get_file_debugger().debug(f"mtd burn secound self.init_time: {self.init_time}")
            print(f"mtd burn secound self.end_time: {self.end_time}")
            get_file_debugger().debug(f"mtd burn secound self.end_time: {self.end_time}")
            print(f"mtd burn secound self.test_duration: {self.test_duration}")
            get_file_debugger().debug(f"mtd burn secound self.test_duration: {self.test_duration}")
            if addr and rtt == '':
                self.status.append(f'could not ping to terminal in p1db after mtd2 burn')
            else:
                if source_version_is_fota and not destination_version_is_fota:
                    self.status.append(
                        f"source_version_is_fota is: {source_version_is_fota},destination_version_is_fota is: {destination_version_is_fota},can not make downgrade")
        else:
            self.status.append(f'could not ping to terminal in firstprep test start')

        if len(self.status) > 0:
            # self.firstPrepStatus.set("Fail")
            # self.firstPrepLabl.config(bg="tomato")
            get_file_debugger().debug(f"first prep Test Fail")
            print(f'first prep Test Fail')
            # play_text('first prep Test Fail')
            self.status_dict["status"] = "Fail"
            set_has_test_failed(True)
        else:
            # self.firstPrepStatus.set("Pass")
            # self.firstPrepLabl.config(bg="pale green")
            get_file_debugger().debug(f"first prep Test pass")
            print(f'first prep Test pass')
            self.status_dict["status"] = "Pass"
            # play_text('first prep Test pass')

        self.create_test_duration(self.init_time_from_test_start)
        self.status_dict['end_date'] = self.end_time
        self.status_dict['duration'] = self.test_duration
        # self.status_dict['status'] = self.firstPrepStatus.get()
        self.status_dict['details'] = self.status

        self.init_time = datetime.now()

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

        self.create_test_duration(self.init_time_from_test_start)
        get_file_debugger().debug(f"first prep ended at {self.end_time}")
        print(f"first prep test duration: {self.test_duration}")
        get_file_debugger().debug(f"first prep test duration: {self.test_duration}")
        # play_text('first prep Test finished')
        print(f"first prep test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"first prep test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"first prep test duration: {self.test_duration}")
        get_file_debugger().debug(f"first prep test finished at {datetime.now()} !")

        if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.firstPrepStatus.set("Pass")
            self.firstPrepLabl.config(bg="pale green")
            set_has_test_failed(False)
            set_real_test_status('firstprepStatus', self.firstPrepStatus)
        else:
            if len(self.status) > 0:
                self.firstPrepLabl.config(bg="tomato")
                self.firstPrepStatus.set("Fail")
            else:
                self.firstPrepLabl.config(bg="pale green")
                self.firstPrepStatus.set("Pass")
        return self.sw_version_burned
