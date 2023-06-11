from Tests.commFunctions import *
from Drivers.Terminal.ReadEth import *
from Drivers.Terminal.ReadEthData import *
import tkinter.messagebox
from Tests.all_init import *
import pdb
from datetime import datetime


class logs_macs_and_burnning(allInitDefinitions):
    def __init__(self, stOrDy, logs_macs_and_burnning_status,logs_macs_and_burnning_lbl, id_general, product_type, hw_version,isjabil,all_strck,rcvD,rcvDH,rcvC,p1dBStatus):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        self.stOrDy = stOrDy
        self.isjabil = isjabil
        self.p1dbStat = p1dBStatus
        self.status = []
        from Tests.commFunctions import get_db_col
        self.db_col = get_db_col()
        self.collection_names = get_db_collection_names()
        self.logs_macs_and_burnning_status = logs_macs_and_burnning_status
        self.logs_macs_and_burnning_lbl = logs_macs_and_burnning_lbl
        self.id_general = id_general
        self.product_type = product_type
        self.hw_version = hw_version

        self.logs_macs_and_burnning_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            'date': datetime.now(),
            "_id": id_general,
            "start_time": datetime.now(),
            "status": '',  # pass / fail
            "details": self.status,  # reasons of fail
            "end_time": datetime.now()
        }

    def burn_mac_address_to_mtds(self,mac_address):
        # change params in mtd0 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        from Tests.commFunctions import get_params_file, base_dir, turn_ps_on
        from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        mtd_to_burn = "0"
        extention_type = get_params_file()["paths"]["mtd0_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        kwargs = {"hiskyid": "hiSkyId","macaddr": mac_address}
        db3.change_mtd0_file(**kwargs)
        # pdb.set_trace()
        # burn mtd0 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            print('mtd0 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd0 was changed and burn to terminal")
        except:
            print("burn mtd0 failed")
            im.logger.log(logging.ERROR, "burn mtd0 failed")
            self.status.append(f'burn mtd0 failed')
        print('mtd0 was changed and burn to terminal')
        im.logger.log(logging.INFO, "mtd0 was changed and burn to terminal")
        # pdb.set_trace()

        # change params in mtd2 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        from Tests.commFunctions import get_params_file, base_dir, turn_ps_on
        from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        kwargs = {"mac_address": mac_address}
        db3.change_mtd2_file(**kwargs)
        # pdb.set_trace()
        # pdb.set_trace()

        # burn mtd2 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            print('mtd2 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd2 was changed and burn to terminal")
        except:
            print("burn mtd2 failed")
            im.logger.log(logging.ERROR, "burn mtd2 failed")
            self.status.append(f'burn mtd0 and mtd2 failed')
        # reboot after mtd file burn
        # print(f"rebooting terminal after mtd0 and mtd2 burn")
        # im.logger.log(logging.INFO, "rebooting terminal after mtd0 and mtd2 burn")
        # pdb.set_trace()
        # turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        # # time.sleep(18)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # pdb.set_trace()

    def burn_defults_to_mtd(self):
        # change mtd1
        # change params in mtd1 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        from Tests.commFunctions import base_dir, turn_ps_on, get_params_file
        from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file

        mtd_to_burn = "1"
        extention_type = get_params_file()["paths"]["mtd1_extention"]
        db1 = MongoConn_mtd(mtd_to_burn, extention_type)
        db1.upload_mtd_file_to_mongo()
        db1.download_mtd_file_to_mongo()
        kwargs = {'password': 'p', 'ssid': 's', 'b': 'b', 'version': 'v', 'udp_rx': 'udprx', 'udp_tx': 'udptx'
            , 'i': 'i', 'i_val': '0', 'gps_lat': 'gpslat', 'gps_long': 'gpslong', 'gps_alt': 'gpsalt', 'fms': 'fms'
            , 'fms_gpspeed': 'fms-gpspeed'}
        db1.change_mtd1_file(**kwargs)

        # pdb.set_trace()
        # burn mtd1 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            # self.me.saveMtdFile(file_location)
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
            print('mtd1 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd1 was changed and burn to terminal")
        except:
            print("burn mtd1 failed")
            im.logger.log(logging.ERROR, "burn mtd1 failed")
            self.status.append(f'burn mtd1 failed')

        # reboot after mtd file burn
        # print(f"rebooting terminal after mtd1 burn")
        # im.logger.log(logging.INFO, "rebooting terminal after mtd1 burn")
        print(f'self.p1dbStat.get():{self.p1dbStat.get()}')
        tpc_arr_from_p1db = get_arr_tpc_from_p1db()
        # pdb.set_trace()
        if tpc_arr_from_p1db != 0 and tpc_arr_from_p1db[1] < 10:
            tpc_num_p1db = tpc_arr_from_p1db
        else:
            tpc_num_p1db = [10, 10, 10]
        # pdb.set_trace()

        # change mtd2
        # change params in mtd2 file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        db3.upload_mtd_file_to_mongo()
        db3.download_mtd_file_to_mongo()
        kwargs = {'rx_freq_offset': 0.0, "tpc_num_p1db": tpc_num_p1db}
        db3.change_mtd2_file(**kwargs)
        # pdb.set_trace()

        # burn mtd2 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
            print('mtd2 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd2 was changed and burn to terminal")
        except:
            print("burn mtd2 failed")
            im.logger.log(logging.ERROR, "burn mtd2 failed")
            self.status.append(f'burn mtd2 failed')

        # reboot after mtd file burn
        # print(f"rebooting terminal after mtd1 and mtd2 burn")
        # im.logger.log(logging.INFO, "rebooting terminal after mtd1 and mtd2 burn")

    def activate_logs_macs_and_burnning(self):
        im.logger.log(logging.INFO, f"logs macs and burnning Test Started at {datetime.now()}! ")
        print('logs_macs_and_burnning')
        # pdb.set_trace()

        self.logs_macs_and_burnning_status.set("Execution")
        self.logs_macs_and_burnning_lbl.config(bg="gold2")

        self.rcvD.disconnect()
        self.rcvDH.disconnect()
        self.rcvC.disconnect()
        # pdb.set_trace()

        # SAVING MAC ADDRESS TO DB AND TERMINAL
        from Tests.commFunctions import get_serial_number, get_params_file
        from Drivers.mac_add_assign import mac_management
        mac_obj = mac_management()
        mac_serial_exist = mac_obj.checkIfSNExist(get_serial_number())
        # pdb.set_trace()
        print(f"mac_serial_exist:{mac_serial_exist}")
        print(f"self.isjabil:{self.isjabil}")
        # print(f"self.tests_passed:{self.tests_passed}")
        # print(f"len(self.tests_passed):{len(self.tests_passed)}")
        # print(f"tests_count:{firstprep, imuGps, TcxoCal, EirpTx, p1dB, TxCal, EirpRx, RxGainNF, down_link, up_link, gps_fix_test, voltage_sweep}")
        if mac_serial_exist == '':  # and len(self.tests_passed) == get_params_file()['tests_passed_count_for_giving_mac']: and isjabil == 1:
            # pdb.set_trace()
            self.mac_address = mac_obj.add_mac(get_serial_number())
            self.burn_mac_address_to_mtds(self.mac_address)
            # pdb.set_trace()
        elif mac_serial_exist != '':  # and len(self.tests_passed) == get_params_file()['tests_passed_count_for_giving_mac']: and isjabil == 1:
            self.mac_address = mac_serial_exist
            self.burn_mac_address_to_mtds(self.mac_address)

        # add test results to general_tester_data
        # pdb.set_trace()

        from Tests.commFunctions import get_tester_db_name,get_id_for_db_doc
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {
            'mac_address': self.mac_address}}
        mycol.update_one(myquery, newvalues)
        # pdb.set_trace()

        self.burn_defults_to_mtd()
        # turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        # # time.sleep(18)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # # pdb.set_trace()
        # pdb.set_trace()

        if len(self.status) == 0:
            self.logs_macs_and_burnning_status.set("Pass")
            self.logs_macs_and_burnning_lbl.config(bg="pale green")
            # self.ws3.append(["", "Pass"])
            # self.ws3.append(["", "The status is:"])
            # self.ws3.append(["", "Pass"])
            self.logs_macs_and_burnning_dict["status"] = 'Pass'
        else:
            self.logs_macs_and_burnning_status.set("Fail")
            self.logs_macs_and_burnning_lbl.config(bg="tomato")
            # self.ws3.append(["", "Fail"])
            # self.ws3.append(["", "The status is:"])
            # self.ws3.append(self.status)
            self.logs_macs_and_burnning_dict["status"] = 'Fail'
            set_has_test_failed(True)

        self.logs_macs_and_burnning_dict["end_time"] = datetime.now()

        # set_product_type(self.prodType)
        # self.me.set_product_type(self.prodType)
        # self.me.saveTheWorkBookWithtimestamp()
        # pdb.set_trace()

        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[37]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.logs_macs_and_burnning_dict)

        # add test results to general_tester_data
        myquery = {"_id": self.id_general}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {'logs_macs_and_burnning_dict_test_result': {'logs_macs_and_burnning_dict_result': self.logs_macs_and_burnning_dict}}}
        mycol.update_one(myquery, newvalues)
        # pdb.set_trace()
