import pdb

from SW.sw_burn_via_ssh import SwViaSsh
from Tests.all_init import *
from datetime import datetime
from Drivers.mac_add_assign import mac_management
from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
from Tests.commFunctions import base_dir, get_params_file, get_tester_db_name, get_id_for_db_doc, get_serial_number, \
    get_db_col, get_db_collection_names, get_arr_tpc_from_p1db, set_has_test_failed, turn_ps_on, send_mail, saveMtdFile, \
    reset_check_ping_ext_count, get_static_or_dynamic, get_product_type, get_rx_freq_offset, get_is_16x16, get_base_dir, \
    check_ping_exist, get_is_sau, get_file_debugger, set_real_test_status
from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
import TesterGUI.init_gui as im
from pymongo import MongoClient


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
        self.db_col = get_db_col()
        self.collection_names = get_db_collection_names()
        self.logs_macs_and_burnning_status = logs_macs_and_burnning_status
        self.logs_macs_and_burnning_lbl = logs_macs_and_burnning_lbl
        self.id_general = id_general
        self.product_type = product_type
        self.hw_version = hw_version
        self.mac_address = 0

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
        mtd_to_burn = "0"
        extention_type = get_params_file()["paths"]["mtd0_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        kwargs = {"macaddr": mac_address}
        db3.change_mtd0_file(**kwargs)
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
                sau.sau_burn_mtd0_macaddr(mac_address)
                sau.close_ssh_conn()
                print('mtd0 was changed and burn to terminal')
            else:
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                print('mtd0 was changed and burn to terminal')
        except:
            print("burn mtd0 failed")
            self.status.append(f'burn mtd0 failed')
        print('mtd0 was changed and burn to terminal')
        im.logger.log(logging.INFO, "mtd0 was changed and burn to terminal")

        # change params in mtd2 file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        kwargs = {"mac_address": mac_address}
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
        except:
            print("burn mtd2 failed")
            self.status.append(f'burn mtd0 and mtd2 failed')

    def burn_defults_to_mtd(self,mac_address):
        if mac_address == 0:
            # change params in mtd0 file
            mtd_to_burn = "0"
            extention_type = get_params_file()["paths"]["mtd0_extention"]
            db3 = MongoConn_mtd(mtd_to_burn, extention_type)
            kwargs = {"hiskyid": "hiSkyId", "macaddr": mac_address}
            db3.change_mtd0_file(**kwargs)
            # burn mtd0 file to terminal
            file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
            file_name = str(file_name).replace('{num}', mtd_to_burn)
            download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
            file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
            try:
                saveMtdFile(file_location)
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                print('mtd0 was changed and burn to terminal')
            except:
                print("burn mtd0 failed")
                self.status.append(f'burn mtd0 failed')
            print('mtd0 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd0 was changed and burn to terminal")

        # change mtd1
        # change params in mtd1 file
        mtd_to_burn = "1"
        extention_type = get_params_file()["paths"]["mtd1_extention"]
        db1 = MongoConn_mtd(mtd_to_burn, extention_type)
        db1.upload_mtd_file_to_mongo()
        db1.download_mtd_file_to_mongo()
        kwargs = {'password': 'p', 'ssid': 's', 'b': 'b', 'version': 'v', 'udp_rx': 'udprx', 'udp_tx': 'udptx'
            , 'i': 'i', 'i_val': '0', 'gps_lat': 'gpslat', 'gps_long': 'gpslong', 'gps_alt': 'gpsalt', 'fms': 'fms'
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
                sw.close_ssh_conn()
                print('mtd1 was changed and burn to terminal')
            else:
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                print('mtd1 was changed and burn to terminal')
        except:
            print("burn mtd1 failed")
            self.status.append(f'burn mtd1 failed')

        # reboot after mtd file burn
        print(f'self.p1dbStat.get():{self.p1dbStat.get()}')
        tpc_arr_from_p1db = get_arr_tpc_from_p1db()
        from Tests.commFunctions import get_is_sau

        if get_product_type() == 'Ku':
            if tpc_arr_from_p1db != 0 and tpc_arr_from_p1db[1] < 10:
                tpc_num_p1db = tpc_arr_from_p1db
            else:
                tpc_num_p1db = [10, 10, 10]
        else:
            tpc_num_p1db = tpc_arr_from_p1db

        # change mtd2
        # change params in mtd2 file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        db3.upload_mtd_file_to_mongo()
        db3.download_mtd_file_to_mongo()
        if get_is_sau():
            kwargs = {'rx_freq_offset': get_rx_freq_offset(), "tpc_num_p1db": tpc_num_p1db} # 'rx_freq_offset':get_rx_freq_offset() or remove statment 'rx_freq_offset': 0.0
        else:
            kwargs = {'rx_freq_offset': 0.0, "tpc_num_p1db": tpc_num_p1db} # 'rx_freq_offset':get_rx_freq_offset() or remove statment 'rx_freq_offset': 0.0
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
        except:
            print("burn mtd2 failed")
            self.status.append(f'burn mtd2 failed')

    def count_mac_left(self):
        start_time = datetime.now()
        col_name = self.collection_names[31]
        self.db_col = get_db_col()
        mycol = self.db_col.change_to_another_db_and_col(self.collection_names[35], col_name)

        # Key and value for the query
        key = 'isTaken'
        value = 'FALSE'

        # Build the query
        query = {key: value}

        # Count documents with the specific value in the key
        count = mycol.count_documents(query)
        print(f"Number of documents with the specific value: {count}")

        end_time = datetime.now()
        time_diff = end_time - start_time
        seconds_in_day = 24 * 60 * 60
        time_diff_arr = divmod(time_diff.days * seconds_in_day + time_diff.seconds, 60)[1]  # (minutes, seconds)
        print(f'time_diff_arr:{time_diff_arr}')
        return count

    def activate_logs_macs_and_burnning(self):
        im.logger.log(logging.INFO, f"logs macs and burnning Test Started at {datetime.now()}! ")
        print('logs_macs_and_burnning')

        self.logs_macs_and_burnning_status.set("Execution")
        self.logs_macs_and_burnning_lbl.config(bg="gold2")

        self.rcvD.disconnect()
        self.rcvDH.disconnect()
        self.rcvC.disconnect()

        # SAVING MAC ADDRESS TO DB AND TERMINAL
        mac_obj = mac_management()
        mac_serial_exist = mac_obj.checkIfSNExist(get_serial_number())
        print(f"mac_serial_exist:{mac_serial_exist}")
        print(f"self.isjabil:{self.isjabil}")
        count_mac_left = self.count_mac_left()
        if count_mac_left < 1000:
            send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                      receiver_address=get_params_file()["email_addresses"]["mac_address_run_out"],
                      message_subject=f"mac address in mongoDB are almost run out,there are {count_mac_left} left to use. please add more mac addresses to DB",
                      mail_content=f"mac address in mongoDB are almost run out,there are {count_mac_left} left to use. please add more mac addresses to DB"
                                   f"please contact hisky tester support\n"
                                   f"\nPlease do not reply to this message via e - mail.This address is automated, "
                                   f"unattended, and cannot help with questions or requests.")
        if mac_serial_exist == '':
            self.mac_address = mac_obj.add_mac(get_serial_number())
            if self.mac_address is not None:
                self.burn_mac_address_to_mtds(self.mac_address)
            else:
                self.mac_address = 0
                self.status.append(f'It seems there is no mac address availibale in DB please check')
        elif mac_serial_exist != '':
            self.mac_address = mac_serial_exist
            self.burn_mac_address_to_mtds(self.mac_address)

        # add test results to general_tester_data
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {
            'mac_address': self.mac_address}}
        mycol.update_one(myquery, newvalues)

        self.burn_defults_to_mtd(self.mac_address)

        # if get_is_16x16():
        #     sw = SwViaSsh()
        #     sw.create_ssh_conn()
        #     sw.conn_to_host()
        #     im.logger.log(logging.INFO,f"check zzzhiSkyIDzzz_Terminal_Configuration file exist")
        #     sw.ssh_mount()
        #     # check if the file terminal configuration exist on terminal
        #     is_file_exist = sw.check_if_file_exist('/mnt/zzzhiSkyIDzzz_Terminal_Configuration.json')
        #     if not is_file_exist:
        #         print(f"zzzhiSkyIDzzz_Terminal_Configuration.json file does not exist")
        #         get_file_debugger().debug(f"zzzhiSkyIDzzz_Terminal_Configuration.json file does not exist")
        #         im.logger.log(logging.INFO, f"zzzhiSkyIDzzz_Terminal_Configuration.json file does not exist")
        #         if not sw.check_if_file_exist(f'/mnt/{get_serial_number()}_Terminal_Configuration.json'):
        #             self.status.append(f'{get_serial_number()}_Terminal_Configuration.json file does not exist')
        #     else:
        #         print(f"zzzhiSkyIDzzz_Terminal_Configuration.json file exist")
        #         get_file_debugger().debug(f"zzzhiSkyIDzzz_Terminal_Configuration.json file exist")
        #         im.logger.log(logging.INFO, f"zzzhiSkyIDzzz_Terminal_Configuration.json file exist")
        #         # change the name of a terminal configuration file
        #         old_filename = 'zzzhiSkyIDzzz_Terminal_Configuration.json'
        #         new_filename = f'{get_serial_number()}_Terminal_Configuration.json'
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

            # # transfer polygons files and check there md5
            # print(f"transferring polygon files")
            # get_file_debugger().debug(f"transferring polygon files")
            # im.logger.log(logging.INFO,f"transferring polygon files")
            # from Drivers.polygons_files.polygons import Polygons
            # polygons = Polygons()
            # polygons.upload_files_to_mongo()
            # polygons.download_files_from_mongo()
            # sw.change_source_directory_path(pathlib.Path(get_base_dir(),get_params_file()['paths']['polygons_download']))
            # transfer_files_res=sw.ssh_transfer_files()
            # md5_res = sw.check_md5()
            # if transfer_files_res and md5_res:
            #     print(f"all polygon files were transferred")
            #     get_file_debugger().debug(f"all polygon files were transferred")
            #     im.logger.log(logging.INFO, f"all polygon files were transferred")
            # else:
            #     if not transfer_files_res:
            #         print(f"all polygon files were not transferred")
            #         get_file_debugger().debug(f"all polygon files were not transferred")
            #         im.logger.log(logging.INFO, f"all polygon files were not transferred")
            #         self.status.append(f'all polygon files were not transferred')
            #     if not md5_res:
            #         print(f"polygon files md5 is not matched")
            #         get_file_debugger().debug(f"polygon files md5 is not matched")
            #         im.logger.log(logging.INFO, f"polygon files md5 is not matched")
            #         self.status.append(f'polygon files md5 is not matched')
            # sw.change_source_directory_path(pathlib.Path(get_base_dir().as_posix() + fr'\burn_versions\downloaded_files\{pathlib.Path(get_params_file()["paths"]["swu_download"]).name}'))
            # sw.close_ssh_conn()

        if get_is_sau():
            sw = SwViaSsh()
            sw.create_ssh_conn()
            sw.conn_to_host()
            sw.create_ftp_conn()
            sw.change_remote_path("/media/SDcard/json_files/rcp_db.json")
            sw.ftp_download_file()
            sw.modify_json("rcp","","defult")
            sw.ftp_upload_file()
            sw.delete_dir_files_from_device("/media/configs/")
            sw.close_ftp_conn()
            sw.ssh_sync()
            sw.ssh_reboot_device()
            sw.close_ssh_conn()
            check_ping_exist(get_params_file()['ips']['unit_ip'])

        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        if addr and rtt == '':
            self.status.append(f'could not ping to terminal in log_macs_and_burnning after mtd2 burn')

        if len(self.status) == 0:
            self.logs_macs_and_burnning_status.set("Pass")
            self.logs_macs_and_burnning_lbl.config(bg="pale green")
            self.logs_macs_and_burnning_dict["status"] = 'Pass'
        else:
            self.logs_macs_and_burnning_status.set("Fail")
            self.logs_macs_and_burnning_lbl.config(bg="tomato")
            self.logs_macs_and_burnning_dict["status"] = 'Fail'
            set_has_test_failed(True)

        self.logs_macs_and_burnning_dict["end_time"] = datetime.now()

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

        # def kill_process(inner_sw, process_name, timeout=5, interval=2):
        #     """
        #     Kill a process by name and verify it is terminated.
        #
        #     :param sw: SSH connection object
        #     :param process_name: Name of the process to kill
        #     :param timeout: Maximum time to wait for process termination
        #     :param interval: Time interval between checks
        #     """
        #     r, output, error = inner_sw.run_ssh_command(f"ps | grep {process_name} | grep -v grep")
        #
        #     while f"/opt/zedboard/bin/{process_name}" in output:
        #         # Extract PID from the output
        #         pid = output.split()[0]  # Extract first word (PID)
        #         print(f"Killing process {process_name} with PID: {pid}")
        #
        #         # Kill the process
        #         inner_sw.run_ssh_command(f"kill {pid}")
        #
        #         # Wait before checking again
        #         time.sleep(interval)
        #
        #         # Re-run the process check
        #         r, output, error = inner_sw.run_ssh_command(f"ps | grep {process_name} | grep -v grep")
        #
        #     print(f"Process '{process_name}' is no longer running.")
        #
        # def modify_logfile_level(sw, file_path):
        #     """
        #     Modify the 'LOGFILELEVEL' value in hsmodem_log.cfg to 0.
        #
        #     :param sw: SSH connection object
        #     :param file_path: Path to the hsmodem_log.cfg file
        #     """
        #     # Read the file content
        #     r, content, error = sw.run_ssh_command(f"cat {file_path}")
        #
        #     if error:
        #         print(f"Error reading file: {error}")
        #         return
        #
        #     # Modify LOGFILELEVEL value
        #     updated_content = []
        #     for line in content.splitlines():
        #         if line.startswith("LOGFILELEVEL"):
        #             updated_content.append("LOGFILELEVEL 0")
        #         else:
        #             updated_content.append(line)
        #
        #     # Create a temporary file with modified content
        #     temp_file = "/tmp/hsmodem_log.cfg"
        #     sw.run_ssh_command(f"echo '{chr(10).join(updated_content)}' > {temp_file}")
        #
        #     # Move modified file to the original location
        #     sw.run_ssh_command(f"mv {temp_file} {file_path}")
        #
        #     print(f"Updated {file_path}: Set LOGFILELEVEL to 0")
        #
        # # from SW.sw_burn_via_ssh import SwViaSsh
        # sw = SwViaSsh()
        # sw.create_ssh_conn()
        # time.sleep(0.5)
        # sw.conn_to_host()
        # time.sleep(0.5)
        # sw.conn_via_scp_to_host()
        # time.sleep(0.5)
        #
        # r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
        # while "/opt/zedboard/bin/hsModem" in output:
        #     kill_process(sw, "hsModem", timeout=5, interval=1)
        #     time.sleep(3)
        #     sw.create_ssh_conn()
        #     time.sleep(0.5)
        #     sw.conn_to_host()
        #     time.sleep(0.5)
        #     sw.conn_via_scp_to_host()
        #     time.sleep(0.5)
        #     r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
        #     print(f'output:{output}')
        # # Modify log file configuration
        # log_file_path = "/etc/hsmodem_log.cfg"  # Update with actual path
        # modify_logfile_level(sw, log_file_path)
        # # pdb.set_trace()
        # time.sleep(3)
        # pdb.set_trace()
        # r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
        # while "/opt/zedboard/bin/hsModem" in output:
        #     time.sleep(3)
        #     sw.create_ssh_conn()
        #     time.sleep(0.5)
        #     sw.conn_to_host()
        #     time.sleep(0.5)
        #     sw.conn_via_scp_to_host()
        #     time.sleep(0.5)
        #     sw.run_ssh_command(f"/opt/zedboard/bin/hsModem")
        #     r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
        #     print(f'output2:{output}')
        # # pdb.set_trace()
        # from Tests.commFunctions import saveHsmodemFile
        # filename = saveHsmodemFile()
        # sw.download_file_from_terminal("/tmp/hsmodem.log", pathlib.Path(filename,"hsmodemlog" + datetime.now().strftime('%d-%m-%Y_%H-%M-%S')))
        # sw.close_scp_conn()
        # sw.close_ssh_conn()
        # pdb.set_trace()

        if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
            self.logs_macs_and_burnning_status.set("Pass")
            set_has_test_failed(False)
            set_real_test_status('logs_macs_and_burnning_status',self.logs_macs_and_burnning_status)
