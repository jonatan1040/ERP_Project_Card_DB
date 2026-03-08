import pdb
import subprocess
import time
import telnetlib
from Drivers.StepEngineCtrl import *
from Drivers.SigGenCtrl import *
from Drivers.ConnectToWifi import *
from Drivers.PowerSuplyGPD import *
from TesterGUI.init_gui import *
import tkinter.messagebox
import Drivers.RelayDriver as relD
import os
import pymongo
import datetime
import getpass
import pygame
from gtts import gTTS
import pathlib
from ecos.GetAllLinkDataAndPropertyFromSerialNumber import GetJabilXML
from email.mime.text import MIMEText
import smtplib
import shutil
from multiping import MultiPing


class PicVresionError(Exception):
    pass


class LowpwrCurr(Exception):
    pass


def poly_and_enable_status(rcvd):
    rcvd.send_the_message("polygon_update_search", rcvd.all_strck.polygon_update_search)
    time.sleep(2)
    rcvd.send_the_message("write_enable_status", rcvd.all_strck.write_enable_status)


p1db_tpc_result_for_tx_cal = []
unitSerialnum = ""
productType = ""
hwVersion = ""
params_file = dict()
stOrDyInt = 0
stOrDy = ''
params_file_paths = dict()
base_dir = ''
working_point = []
eco_results = []
eco_16x16_results = []
has_test_failed = False
id_for_db_doc = 0
tester_db_name = ''
db_col1 = ''
eco_part_number = ''
eco_rev = ''
ecos_check = ''
p1db_selected_tpc_arr = 0
debug_to_file = ''
mytestercard = ''
times_trying = 0
gps_state = False
rx_freq_offset = 0.0
tester_type = False
sn_input = False
tester_can_run = False
ext_count = 0
sw_version = 0
tester_selected_name = ''
all_params_doc = ''
mongo_pass_ = ''
mongo_uri_ = ''
mongo_crad = ''
real_test_status = {}
s3_connection = None
manufacturer_name = ''


def get_db_collection_names():
    collection_names = ["first_prep_ambient_temp", "first_prep_current_consumption", "first_prep_excel_RH_Data",  # 0-2
                        "first_prep_gui_textbx", "first_prep_led_status", "first_prep_pic_version",  # 3-5
                        "first_prep_ping_stat", "first_prep_reboot_time", "first_prep_status",  # 6-8
                        "first_prep_temp", "first_prep_temp_changes", "full_link_DL_toTerminal",  # 9-11
                        "full_link_UL_toHub", "full_link_general", "general_tester_data",  # 12-14
                        "imu_gps_status", "p1db_results", "tcxo_cal",  # 15-17
                        "p1db_pwr_results", "full_link_cross_poll", "tx_calibration",  # 18-20
                        "gps_fix_status", "eirp_tx_general", "eirp_rx_general",  # 21-23
                        "Rx_Working_point_results", "rx_gain_nf_results", "eirp_rx_results_dict_y_axis",  # 24-26
                        "eirp_rx_results_dict_x_axis", "eirp_tx_main", "eirp_tx_shift", "voltage_sweep",  # 27-30
                        "mac_addresses", "sw_version_burned", "jabil_system_tester_review", 'system_parameters',
                        # 31-34
                        'testers_config', 'rx_communication', 'logs_macs_and_burnning_dict', 'led_scanner',  # 35-38
                        'sealing_check', 'catalina_result', 'st_version_burned', 'awake', 'oscillation',  # 39-43
                        'qspi_version_burned', 'downlink_evm'  # 44-45
                        ]
    return collection_names


def reset_check_ping_ext_count():
    global ext_count
    ext_count = 0


def increment_check_ping_ext_count():
    global ext_count
    ext_count = ext_count + 1


def get_check_ping_ext_count():
    global ext_count
    return ext_count


is_sau = False
sau_changed_flag = False


def set_is_sau(issau):
    global is_sau
    if is_sau != issau:
        set_sau_changed_flag()
    is_sau = issau
    if is_sau == 1:
        is_sau = True
    elif is_sau == 0:
        is_sau = False


def set_sau_changed_flag():
    global sau_changed_flag
    sau_changed_flag = True


def get_sau_changed_flag():
    return sau_changed_flag


def get_is_sau():
    return is_sau


is_16x16 = 0
_16x16_changed_flag = False
terminal_wifi_state = True


def set_is_16x16(is16x16):
    global is_16x16
    is_16x16 = is16x16
    if is16x16 == 1:
        is_16x16 = True
    elif is16x16 == 0:
        is_16x16 = False


def set_terminal_wifi(terminal_wifistate):
    global terminal_wifi_state
    terminal_wifi_state = terminal_wifistate


def get_terminal_wifi():
    return terminal_wifi_state


def set_16x16_changed_flag():
    global _16x16_changed_flag
    _16x16_changed_flag = True


def get_16x16_changed_flag():
    return _16x16_changed_flag


def get_is_16x16():
    return is_16x16


is_manufacturer = 0
manufacturer_changed_flag = False


def set_is_manufacturer(ismanufacturer):
    global is_manufacturer
    is_manufacturer = ismanufacturer


def get_is_manufacturer():
    return is_manufacturer


def set_manufacturer_changed_flag():
    global manufacturer_changed_flag
    manufacturer_changed_flag = True


def get_manufacturer_changed_flag():
    return manufacturer_changed_flag


def set_manufacturer_name(name):
    global manufacturer_name
    manufacturer_name = name


def get_manufacturer_name():
    return manufacturer_name


def set_transmit_fsk(istransmit):
    global is_transmit
    is_transmit = istransmit
    if is_transmit == 1:
        is_transmit = True
    elif is_transmit == 0:
        is_transmit = False


def get_transmit_fsk():
    return is_transmit


def set_sw_version(sw_ver):
    global sw_version
    sw_version = sw_ver


def get_sw_version():
    return sw_version


def set_s3_connection(s3connection):
    global s3_connection
    s3_connection = s3connection


def get_s3_connection():
    return s3_connection


def set_mongo_crad(uri, password):
    global mongo_uri_, mongo_pass_, mongo_crad
    mongo_uri_ = uri
    mongo_pass_ = password
    mongo_crad = mongo_uri_, mongo_pass_


def get_mongo_crad():
    return mongo_crad


class mongo_db:
    def __init__(self, db_name, col_name):
        self.mongo_uri, self.mongo_password = get_mongo_crad()
        self.MONGO_DB_PASSWORD = self.mongo_uri
        self.con_str = f'{self.mongo_uri}/{db_name}'
        self.myclient = pymongo.MongoClient(self.con_str, tlsAllowInvalidCertificates=True)
        self.mydb = self.myclient[db_name]
        self.col_name = col_name
        self.col_db = self.mydb[self.col_name]

    def get_col_db(self):
        return self.col_db

    def switch_to_other_col(self, another_col_name):
        self.col_name = another_col_name
        self.col_db = self.mydb[self.col_name]
        return self.col_db

    def change_to_another_db(self, another_db_name):
        self.con_str = f'{self.mongo_uri}/{another_db_name}'
        self.myclient = pymongo.MongoClient(self.con_str, tlsAllowInvalidCertificates=True)
        self.mydb = self.myclient[another_db_name]
        return self.mydb

    def change_to_another_db_and_col(self, another_db_name, another_col_name):
        self.con_str = f'{self.mongo_uri}/{another_db_name}'
        self.myclient = pymongo.MongoClient(self.con_str, tlsAllowInvalidCertificates=True)
        self.mydb = self.myclient[another_db_name]
        self.col_name = another_col_name
        self.col_db = self.mydb[self.col_name]
        return self.col_db

    def get_db_list(self):
        return self.myclient.list_database_names()

    def get_collection_list_of_db(self):
        return self.mydb.list_collection_names()

    def get_myclient(self):
        return self.myclient


def set_tester_type(the_tester_type):
    global tester_type
    tester_type = the_tester_type
    # change_tester_can_run()


def set_sn_input(the_sn_input):
    global sn_input
    sn_input = the_sn_input
    # change_tester_can_run()


def change_tester_can_run():
    if sn_input == True and tester_type == True:
        tester_can_run = True
    else:
        tester_can_run = False
    return tester_can_run


def set_rx_freq_offset(the_rx_freq_offset):
    global rx_freq_offset
    rx_freq_offset = the_rx_freq_offset


def get_rx_freq_offset():
    return rx_freq_offset


def get_gps_state():
    return gps_state


def change_gps_state():
    global gps_state
    if gps_state:
        gps_state = False
    else:
        gps_state = True
    return gps_state


def set_file_debugger(file_debugger):
    global debug_to_file
    debug_to_file = file_debugger


def get_file_debugger():
    return debug_to_file


def set_db_col(db_col):
    global db_col1
    db_col1 = db_col


def get_db_col():
    return db_col1


def set_tester_db_name(tester_name):
    global tester_db_name
    tester_db_name = tester_name


def get_tester_db_name():
    return tester_db_name


def set_tpc_arr_from_p1db(tpc_val):
    global p1db_selected_tpc_arr
    p1db_selected_tpc_arr = tpc_val


def get_arr_tpc_from_p1db():
    return p1db_selected_tpc_arr


def set_id_for_db_doc(db_id):
    global id_for_db_doc
    id_for_db_doc = db_id


def get_id_for_db_doc():
    return id_for_db_doc


def set_has_test_failed(test_failed):
    global has_test_failed
    has_test_failed = test_failed


def get_has_test_failed():
    return has_test_failed


def set_ecos_results(ecos_results_obj):
    global eco_results
    eco_results = ecos_results_obj


def get_ecos_results():
    return eco_results


def set_16x16_ecos_results(ecos_16x16_results_obj):
    global eco_16x16_results
    eco_16x16_results = ecos_16x16_results_obj


def get_16x16_ecos_results():
    return eco_16x16_results


def set_serial_number(unitSN=""):
    global unitSerialnum
    unitSerialnum = str(unitSN)


def get_serial_number():
    return unitSerialnum


def set_testercard(testercard_obj):
    global mytestercard
    mytestercard = testercard_obj


def get_testercard():
    return mytestercard


def set_static_or_dynamic(static_or_dynamic):
    global stOrDyInt
    global stOrDy
    if static_or_dynamic[0].lower() == 'd':
        stOrDy = 'dynamic'
        stOrDyInt = 2  # dynamic
    else:
        stOrDy = 'static'
        stOrDyInt = 1  # static


def get_static_or_dynamic():
    return stOrDy


def get_st_or_dy_int():
    return stOrDyInt


def set_product_type(product_type):
    global productType
    product_type = product_type.lower()
    if 'ku' in product_type:
        productType = 'ku'
    else:
        productType = 'ka'
    return productType


def get_product_type():
    return productType


def set_hw_version(hw_version, isjabil=1):
    global hwVersion
    print(f"set_hw_version:{hw_version}")
    # debug_to_file.debug(f"set_hw_version:{hw_version}")
    print(f"set_hw_version1:{type(hw_version)}")
    # debug_to_file.debug(f"set_hw_version1:{type(hw_version)}")
    if isjabil:
        hwVersion = hw_version[2:]
        print(f"set_hw_version2:{hw_version[2:]}")
        # debug_to_file.debug(f"set_hw_version2:{hw_version[2:]}")
    else:
        hwVersion = hw_version.lower()
    return hwVersion


def get_hw_version():
    return hwVersion


def set_params_file(param_file):
    global params_file
    params_file = param_file


def get_params_file():
    return params_file


def set_working_point(eirp_working_point):
    global working_point
    working_point = eirp_working_point


def get_working_point():
    return working_point


def set_eco_part_number(eco_part_number_in):
    global eco_part_number
    eco_part_number = eco_part_number_in


def get_eco_part_number():
    return eco_part_number


def set_eco_rev(eco_rev_in):
    global eco_rev
    eco_rev = eco_rev_in


def get_eco_rev():
    return eco_rev


def set_tester_selected_name(tester_selected_names):
    global tester_selected_name
    tester_selected_name = tester_selected_names


def get_tester_selected_name():
    return tester_selected_name


def set_all_params_doc(all_params_doc):
    global all_params_docs
    all_params_docs = all_params_doc


def get_all_params_doc():
    return all_params_docs


def set_real_test_status(test_name, status):
    global real_test_status
    real_test_status[test_name] = status


def get_real_test_status():
    return real_test_status


class GetParamsFromTerminal:
    def __init__(self, tester_name):
        try:
            self.tester_name = tester_name
            # get from jabil xml the terminal name according to terminal serial number
            print("get terminal system name from jabil xml")
            # im.logger.log(logging.INFO, "get terminal system name from jabil xml")
            # debug_to_file.debug("get terminal system name from jabil xml")
            jabil_init = GetJabilXML(unitSerialnum)
            jabil_init.get_data_from_serial_number()
            self.terminal_name = jabil_init.get_terminal_name_from_jabil_xml()
            print(f"self.terminal_name:{self.terminal_name}")
            # debug_to_file.debug(f"self.terminal_name:{self.terminal_name}")
            print("setting system parameters")
            # debug_to_file.debug("setting system parameters")
            # im.logger.log(logging.INFO, "setting system parameters")
            self.terminal_name_arr = self.terminal_name.split('_')
            print(f"self.terminal_name_arr:{self.terminal_name_arr}")
            # debug_to_file.debug(f"self.terminal_name_arr:{self.terminal_name_arr}")
            # now that we have he terminal name from jabil lets set all the terminal global params
            set_product_type(self.terminal_name_arr[1])
            set_hw_version(self.terminal_name_arr[2])
            set_static_or_dynamic(self.terminal_name_arr[1])
            is16x16 = 0
            if '16' in self.terminal_name_arr[1]:
                is16x16 = 1
            set_is_16x16(is16x16)
            if len(self.terminal_name_arr == 4) and "nw" in self.terminal_name_arr[3].lower():
                set_terminal_wifi(False)
        except Exception as e:
            print(
                f"Error getting Jabil XML from Jabil WebService. check you get a correct XML from Jabil. exception error is: {e}")


def set_base_dir(base_dir_):
    global base_dir
    base_dir = base_dir_


def get_base_dir():
    return base_dir


def print_sn():
    print(unitSerialnum)


def saveMtdFile(path_to_copy):
    print("Saving mtd file")
    dt = datetime.datetime.now().strftime('%d-%m-%Y')
    filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['saveTheWorkBookWithtimestamp'])
    filename = str(filename).replace('{sn}', get_serial_number())
    filename = str(filename).replace('{dt}', dt)
    filename = pathlib.Path(filename, "mtd")
    filename.mkdir(exist_ok=True, parents=True)
    shutil.copy(path_to_copy, filename)


def saveHsmodemFile():
    print("Saving Hsmodem log file")
    dt = datetime.datetime.now().strftime('%d-%m-%Y')
    filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['debug_folder'])
    filename = str(filename).replace('{sn}', get_serial_number())
    filename = str(filename).replace('{dt}', dt)
    filename = pathlib.Path(filename, "HsmodemLogs")
    filename.mkdir(exist_ok=True, parents=True)
    return filename


def send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',  # Tester770
              receiver_address=['Jonatanm@hiskysat.com'],
              # ,'bennyv@hiskysat.com','volovikv@hiskysat.com','Raffaele_coviello@jabil.com','Vincenzo_ciccarelli@jabil.com','Raffaele_russo@jmail.com','Francesco_perrotta@jabil.com','Antonio_dellagatta@jabil.com'
              message_subject=None,
              mail_content=None):
    message = MIMEText(mail_content)
    message['From'] = sender_address
    message['To'] = ", ".join(receiver_address)
    message['Subject'] = message_subject  # The subject line
    session = smtplib.SMTP('smtp.gmail.com', 587)  # use gmail with port
    session.starttls()  # enable security
    session.login(sender_address, sender_pass)  # login with mail_id and password
    session.sendmail(sender_address, receiver_address, message.as_string())
    session.quit()
    print('Mail Sent')
    # debug_to_file.debug('Mail Sent')


def create_hsmodem_config_file_from_terminal(s3):
    from SW.sw_burn_via_ssh import SwViaSsh
    sw = SwViaSsh()
    time.sleep(3)
    sw.create_ssh_conn()
    time.sleep(0.5)
    sw.conn_to_host()
    time.sleep(0.5)
    sw.conn_via_scp_to_host()
    time.sleep(0.5)
    hsmodem_log_config_file_path = s3.upload_download_hsmodem_log_config_file()
    sw.run_scp_command(pathlib.Path(get_base_dir(), hsmodem_log_config_file_path, "manage_hsmodem.sh"), "/root")
    time.sleep(1)
    r, output, error = sw.run_ssh_command("chmod a+x /root/manage_hsmodem.sh; /root/manage_hsmodem.sh")
    time.sleep(1)
    filename = saveHsmodemFile()
    path = pathlib.Path(filename, "hsmodemlog" + datetime.datetime.now().strftime('%d-%m-%Y_%H-%M-%S'))
    sw.download_file_from_terminal("/tmp/hsmodem.log", path)
    sw.close_scp_conn()
    sw.close_ssh_conn()
    return path


def check_json_validity(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()
        if "MB msg: tpc json file valid" in content:
            return True
        elif "MB msg: tpc json file not valid" in content:
            return False
        else:
            print("Error: No matching message found in file!")
            return None  # No match found
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found!")
        return None  # File not found


def check_tpc_valid_from_hsmodem_config_file(s3):
    hsmodem_config_file_path = create_hsmodem_config_file_from_terminal(s3)
    result = check_json_validity(hsmodem_config_file_path)
    count = 0
    print(f"result is: {result}")
    while result is None and count < 10:
        print(f"result is: {result}")
        hsmodem_config_file_path = create_hsmodem_config_file_from_terminal(s3)
        result = check_json_validity(hsmodem_config_file_path)
        count = count + 1
        print(f"count is: {count}")
    if result:
        print("tpc json file is valid.")
    elif not result:
        print("tpc json file is not valid.")
    else:
        print("Error occurred.")
    return result


def ipus_all(rcvC, all_strck):
    # global hwVersion
    if get_is_16x16():
        reset_engine_motor()
        time.sleep(5)
        reset_engine_arduino()
        time.sleep(5)
    # im.logger.log(logging.INFO, "Doing initial tester reset...")
    print("Doing initial tester reset...")
    # debug_to_file.debug("Doing initial tester reset...")
    turn_ps_on()
    time.sleep(2)
    # im.logger.log(logging.INFO, "Turning unit ON with power supply...")
    print("Turning unit ON with power supply...")
    # debug_to_file.debug("Turning unit ON with power supply...")
    time.sleep(5)
    # DigAtt_putMax()
    # signal_off()
    # checkWifi()
    # connectToHubWifi()
    Engine_GoToHome()
    Hub_Gold_Unit_off(rcvC, all_strck)
    # self.rcvD.turn_search_mode()  # turning search off
    reset_tester_card()
    if get_params_file()["tests"][11]["gps"]["run_amulator"] == 1:
        reset_gps_amulator()
    if get_is_sau():
        from SW.sw_burn_via_ssh import SwViaSsh
        sw = SwViaSsh()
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
        sw.ssh_reboot_device()
        sw.close_ssh_conn()
        check_ping_exist(get_params_file()['ips']['unit_ip'])
    # remove hwVer from mtd0 in 16x16
    # if not get_is_16x16():
    #     from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
    #     kwargs = {"remove_hwver": True}
    #     mtd_to_burn = "0"
    #     extention_type = get_params_file()["paths"]["mtd0_extention"]
    #     db3 = MongoConn_mtd(mtd_to_burn, extention_type)
    #     db3.change_mtd0_file(**kwargs)
    #     file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
    #     file_name = str(file_name).replace('{num}', mtd_to_burn)
    #     download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
    #     file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
    #     try:
    #         saveMtdFile(file_location)
    #     except:
    #         print("burn mtd0 failed")


#     #         get_file_debugger().debug(f"burn mtd0 failed")
# reset_hub_card()


def delete_arp_entry(ip_address):
    try:
        administrator_name = get_administrator_name()
        print(f"Administrator Account Name: {administrator_name}")
        # debug_to_file.debug(f"Administrator Account Name: {administrator_name}")
        command = f'arp -d {ip_address}'
        elevated_command = f"runas /user:{administrator_name} \"{command}\""
        process = subprocess.Popen(elevated_command, shell=True)
        process.wait()
        print(f"ARP entry for {ip_address} deleted successfully.")
        # debug_to_file.debug(f"ARP entry for {ip_address} deleted successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Failed to delete ARP entry for {ip_address}. Error: {e}")
        # debug_to_file.debug(f"Failed to delete ARP entry for {ip_address}. Error: {e}")


def get_administrator_name():
    administrator_name = ''
    current_username = getpass.getuser()
    users = os.popen('net user').read()
    for line in users.splitlines():
        if "Administrator" in line:
            administrator_name = line.split()[0]
            break
    return administrator_name


def play_text(text):
    tts = gTTS(text=text, lang='en')
    pathto = pathlib.Path(get_base_dir(), "sounds")
    pathto.mkdir(exist_ok=True, parents=True)
    filename = pathlib.Path(pathto) / 'output.mp3'
    tts.save(filename)
    pygame.mixer.init()
    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(0.5)
    pygame.mixer.music.stop()
    pygame.mixer.quit()
    filename = pathlib.Path(filename)
    filename.unlink()


def turn_ps_on(onoff=1, test=''):
    my_ps = PowerSuplyGPD()
    if get_static_or_dynamic().lower() == 'dynamic':
        try:
            my_ps.send_cmd("TRACK2")
            my_ps.send_cmd(f"VSET4:0")
            my_ps.send_cmd(f"VSET3:0")
            my_ps.send_cmd(f"VSET2:0")
            if get_is_16x16():
                my_ps.send_cmd(f"VSET1:28")
            else:
                if test == 'voltage_sweep':
                    my_ps.send_cmd(f"VSET1:12")
                else:
                    my_ps.send_cmd(f"VSET1:15")
        except:
            my_ps.close()
            turn_ps_on(onoff, test)
    elif get_static_or_dynamic().lower() == 'static':
        try:
            my_ps.send_cmd("TRACK2")
            my_ps.send_cmd(f"VSET4:0")
            my_ps.send_cmd(f"VSET3:0")
            my_ps.send_cmd(f"VSET2:0")
            my_ps.send_cmd(f"VSET1:25")
        except:
            my_ps.close()
            turn_ps_on(onoff, test)
    my_ps.send_cmd(f"OUT{onoff}")
    print(f'turn_ps_on_stat:{onoff}')
    # debug_to_file.debug(f'turn_ps_on_stat:{onoff}')
    my_ps.close()


def reset_hub_card():
    print("Sending reset to hub card...")
    # debug_to_file.debug("Sending reset to hub card...")
    ctrl_relay(chNum=1, openOclose=2)
    time.sleep(0.5)
    ctrl_relay(chNum=1, openOclose=1)
    print(f'get_params_file()["ips"]["hub_ip"]:{get_params_file()["ips"]["hub_ip"]}')
    debug_to_file.debug(f'get_params_file()["ips"]["hub_ip"]:{get_params_file()["ips"]["hub_ip"]}')
    [addr, rtt] = check_ping_exist(get_params_file()["ips"]["hub_ip"], True, 'any')
    print(f'reset to hub...')
    # debug_to_file.debug(f'reset to hub...')
    return [addr, rtt]


def reset_tester_card():
    # im.logger.log(logging.INFO, "Sending reset to tester card...")
    print("Sending reset to tester card...")
    # debug_to_file.debug("Sending reset to tester card...")
    ctrl_relay(chNum=2, openOclose=2)
    time.sleep(1)
    ctrl_relay(chNum=2, openOclose=1)
    time.sleep(2)
    print(f'reset_tester_card')
    # debug_to_file.debug(f'reset_tester_card')


def reset_engine_motor():
    ctrl_relay(chNum=2, openOclose=2, ip='192.168.1.150')  # turn engine off
    ctrl_relay(chNum=2, openOclose=1, ip='192.168.1.150')  # turn engine on


def reset_engine_arduino():
    ctrl_relay(chNum=1, openOclose=2, ip='192.168.1.150')  # turn arduino off
    ctrl_relay(chNum=1, openOclose=1, ip='192.168.1.150')  # turn arduino on


def reset_gps_amulator():
    ctrl_relay(chNum=1, openOclose=1, ip='192.168.1.200')  # turn off
    time.sleep(5)
    print(f"gps amulator turn off")
    # debug_to_file.debug(f"gps amulator turn off")
    ctrl_relay(chNum=1, openOclose=2, ip='192.168.1.200')  # turn on
    time.sleep(1)
    print(f"gps amulator turn on")
    # debug_to_file.debug(f"gps amulator turn on")


def turn_gps_amulator_on():
    ctrl_relay(chNum=1, openOclose=2, ip='192.168.1.200')  # turn on
    time.sleep(1)


def turn_gps_amulator_off():
    ctrl_relay(chNum=1, openOclose=1, ip='192.168.1.200')  # turn off
    time.sleep(1)


def reset_awake():
    awake_ctrl_relay(chNum=2, openOclose=2, ip='192.168.1.200')  # ///////// SHUTS TERMINAL OFF
    print(f"awake turn off")
    # debug_to_file.debug(f"awake turn off")
    time.sleep(7)
    awake_ctrl_relay(chNum=2, openOclose=1, ip='192.168.1.200')  # /////////// TURNS TERMINAL ON
    time.sleep(1)
    print(f"awake turn on")
    # debug_to_file.debug(f"awake turn on")


def turn_awake_on():
    awake_ctrl_relay(chNum=2, openOclose=2, ip='192.168.1.200')  # /////////// TURNS TERMINAL ON
    print(f"awake turn on")
    # debug_to_file.debug(f"awake turn on")
    time.sleep(15)


def turn_awake_off():
    awake_ctrl_relay(chNum=2, openOclose=1, ip='192.168.1.200')  # ///////// SHUTS TERMINAL OFF
    print(f"awake turn off")
    # debug_to_file.debug(f"awake turn off")
    time.sleep(5)


def relay_change_dc_to_power_supply():
    ctrl_relay(chNum=1, openOclose=1, ip='192.168.1.50')  # openOclose=1=ps,openOclose=2=ac to dc ps
    time.sleep(5)
    turn_ps_on()
    print(f"Relay is on power_supply")
    # debug_to_file.debug(f"Relay is on power_supply")


def relay_change_power_supply_to_dc():
    turn_ps_on(0)
    time.sleep(5)
    ctrl_relay(chNum=1, openOclose=2, ip='192.168.1.50')  # openOclose=1=ps,openOclose=2=ac to dc ps
    print(f"Relay is on dc power_supply")
    # debug_to_file.debug(f"Relay is on dc power_supply")


def turn_all_light_indecatore_off():
    ctrl_relay(chNum=1, openOclose=2, ip='192.168.1.11')  # ///////// SHUTS LIGHT OFF GREEN
    print(f"turn_all_light_indecatore_off turn off")
    # debug_to_file.debug(f"turn_all_light_indecatore_off turn off")
    ctrl_relay(chNum=2, openOclose=2, ip='192.168.1.11')  # /////////// SHUTS LIGHT OFF RED
    print(f"turn_all_light_indecatore_off turn off")
    # debug_to_file.debug(f"turn_all_light_indecatore_off turn off")
    ctrl_relay(chNum=1, openOclose=2, ip='192.168.1.10')  # /////////// SHUTS LIGHT OFF YELLOW
    print(f"turn_all_light_indecatore_off turn off")
    # debug_to_file.debug(f"turn_all_light_indecatore_off turn off")


def turn_light_indecatore(chNum, openOclose, ip):
    ctrl_relay(chNum=chNum, openOclose=openOclose, ip=ip)
    if openOclose == 1:
        print(f"turn_light_indecatore turn on")
        # debug_to_file.debug(f"turn_light_indecatore turn on")
    elif openOclose == 2:
        print(f"turn_light_indecatore turn off")
        # debug_to_file.debug(f"turn_light_indecatore turn off")


def checkWifi():
    global unitSerialnum
    wifi_times_trying = 0
    uut_ip = get_params_file()["ips"]["unit_wifi_ip"]
    try:
        myWifi = Wifi_Connection()
        myWifi.select_interface()
        net = myWifi.connect_to_network(unitSerialnum, "admin123")
        print(f"net:{net}")
        a = CheckPingAllAngles(uut_ip, 10)
        if a == -1:
            print("Could not ping to terminal wifi")
            debug_to_file.debug("Could not ping to terminal wifi136")
            # im.logger.log(logging.INFO, "Could not ping to terminal wifi")
            # get_file_debugger().debug(f"net:{net}")
            debug_to_file.debug(f"net:{net}")
            debug_to_file.debug(f"wifi_times_trying:{wifi_times_trying}")
            while net is None or a == -1 and wifi_times_trying < 5:
                net = myWifi.connect_to_network(unitSerialnum, "admin123")
                print(f"net_inside:{net}")
                debug_to_file.debug(f"net_inside:{net}")
                a = CheckPingAllAngles(uut_ip, 10)
                print(f"ping to wifi is222: {a}")
                debug_to_file.debug(f"ping to wifi is222: {a}")
                wifi_times_trying = wifi_times_trying + 1
                debug_to_file.debug(f"wifi_times_trying2:{wifi_times_trying}")
            if net is not None:
                return [1, myWifi]
            else:
                return [0, None]
        else:
            print("Ping to terminal wifi is ok")
            debug_to_file.debug("Ping to terminal wifi is ok")
            return [1, myWifi]
            # im.logger.log(logging.INFO, "Ping to terminal wifi is ok")
    except OSError:
        print(f"OSError: [WinError 10055] ping was error, trying ping again ...")
        # debug_to_file.debug(f"OSError: [WinError 10055] ping was error, trying ping again ...")
        return [0, None]


# def DigAtt_putMax():
#     myAtt = DigAtt64()
#     myAtt.set_attenuation(58.0)


def Engine_GoToHome():
    my_eng = MyStepEngine("azimuth")
    my_eng.check_communication()
    my_eng.set_speed("10")
    my_eng.get_to_home()
    time.sleep(1)
    my_eng.engineType = "elevation"
    my_eng.get_to_home()
    my_eng.close_engine()


def Hub_Gold_Unit_off(rcvC, all_strck):
    ConfigHubTxAtt(rcvC, all_strck, 80.0)


def CheckPingAllAngles(host, n=0):
    if n > 0:
        avg = 0
        for i in range(n):
            avg += CheckPingAllAngles(host)
        avg = avg / n
    # Create a MultiPing object to test hosts / addresses
    mp = MultiPing([host])

    # Send the pings to those addresses
    mp.send()

    # With a 1 second timout, wait for responses (may return sooner if all
    # results are received).
    responses, no_responses = mp.receive(1)
    print(f'responses:{responses}')
    print(f'no_responses:{no_responses}')
    for addr, rtt in responses.items():
        RTT = rtt

    if no_responses:
        # Sending pings once more, but just to those addresses that have not
        # responded, yet.
        mp.send()
        responses, no_responses = mp.receive(1)
        RTT = -1

    return RTT


def check_process_exists(host, process_name, type):
    if type == 'terminal':
        password = "qwerty"
    else:
        password = "root"
    print(f'type:{type}')
    print(f'password:{password}')
    print(f'host:{host}')

    from SW.sw_burn_via_ssh import SwViaSsh
    sw = SwViaSsh()

    previous_host = sw.get_host()
    previous_password = sw.get_password()
    sw.change_host(host)
    sw.change_password(password)

    sw.create_ssh_conn()
    time.sleep(0.5)
    sw.conn_to_host()
    grep_command = f"ps | grep {process_name} \n"
    print(f"grep_command: {grep_command}")
    # debug_to_file.debug(f'grep_command: {grep_command}')
    message = sw.run_ssh_command(grep_command)[1]
    print(f"message: {message}")
    # debug_to_file.debug(f'message: {message}')
    sw.ssh_sync()
    sw.ssh_umount()
    sw.close_ssh_conn()
    sw.change_host(previous_host)
    sw.change_password(previous_password)
    result = [line for line in message.splitlines() if 'grep' not in line]
    print(f"result: {result}")
    # debug_to_file.debug(f'result: {result}')
    if result:
        print(f"process_name found: {process_name}")
        # debug_to_file.debug(f'process_name found: {process_name}')
        return True
    else:
        print(f"process_name not found: {process_name}")
        # debug_to_file.debug(f'process_name not found: {process_name}')
        return False


def get_terminal_process_list():
    host = get_params_file()["ips"]["unit_ip"]
    password = 'qwerty'
    if get_is_sau():
        password = 'root'
    print(f'type:{type}')
    print(f'password:{password}')
    print(f'host:{host}')

    from SW.sw_burn_via_ssh import SwViaSsh
    sw = SwViaSsh()

    previous_host = sw.get_host()
    previous_password = sw.get_password()
    sw.change_host(host)
    sw.change_password(password)

    sw.create_ssh_conn()
    time.sleep(0.5)
    sw.conn_to_host()
    grep_command = f"ps \n"
    print(f"grep_command: {grep_command}")
    # debug_to_file.debug(f'grep_command: {grep_command}')
    message = sw.run_ssh_command(grep_command)[1]
    print(f"message: {message}")
    debug_to_file.debug(f'message: {message}')
    sw.ssh_sync()
    sw.ssh_umount()
    sw.close_ssh_conn()
    sw.change_host(previous_host)
    sw.change_password(previous_password)


def read_mtd_from_terminal():
    host = get_params_file()["ips"]["unit_ip"]
    password = 'qwerty'
    if get_is_sau():
        password = 'root'
    print(f'type:{type}')
    print(f'password:{password}')
    print(f'host:{host}')

    from SW.sw_burn_via_ssh import SwViaSsh
    sw = SwViaSsh()

    previous_host = sw.get_host()
    previous_password = sw.get_password()
    sw.change_host(host)
    sw.change_password(password)

    sw.create_ssh_conn()
    time.sleep(0.5)
    sw.conn_to_host()
    for num in range(3):
        grep_command = f"strings /dev/mtd{num} \n"
        print(f"grep_command: {grep_command}")
        debug_to_file.debug(f'grep_command: {grep_command}')
        message = sw.run_ssh_command(grep_command)[1]
        print(f"message: {message}")
        debug_to_file.debug(f'message: {message}')
    sw.ssh_sync()
    sw.ssh_umount()
    sw.close_ssh_conn()
    sw.change_host(previous_host)
    sw.change_password(previous_password)


def ping_once(source_ip, target_ip):
    """
    Sends a single ping from source_ip to target_ip and returns True if the ping is successful, otherwise False.
    Also returns the response time and the IP from the ping output.
    """
    import re
    try:
        # Run a single ping command with the specified parameters
        start_time = time.time()
        ping_process = subprocess.Popen(['ping', '-S', source_ip, target_ip, '-n', '1'], stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE, text=True)

        # Wait for the ping to complete and get the return code
        stdout, stderr = ping_process.communicate()
        end_time = time.time()

        # Calculate response time
        response_time = end_time - start_time
        print(f"stderr333: {stderr}")
        print(f"stdout333: {stdout}")

        # Check return code to determine success
        if "Reply from" in stdout and "bytes" in stdout and "time" in stdout and "TTL" in stdout:
            # Extract the target IP from the ping output
            match = re.search(r'Reply from (\d+\.\d+\.\d+\.\d+):', stdout)
            print(f"match333: {match}")
            if match:
                ip = match.group(1)
            else:
                ip = "Unknown"
            return True, stdout, response_time, ip
        else:
            return False, stdout + stderr, response_time, "Unknown"

    except subprocess.CalledProcessError as e:
        print(f'error')
        return False, str(e), None, "Unknown"


def send_pings(source_ip, target_ip, count, interval):
    """
    Sends 'count' pings every 'interval' seconds from source_ip to target_ip and prints their results.
    Returns True if more than 80% of pings are successful, otherwise False, and also returns average response time.
    """
    successful_pings = 0
    total_response_time = 0
    ip = ''
    output = ''
    count2 = 0

    while count > count2:
        success, output, response_time, ip = ping_once(source_ip, target_ip)
        print(f"success: {success}")
        # debug_to_file.debug(f'success:{success}')
        print(f"output: {output}")
        # debug_to_file.debug(f'output:{output}')
        print(f"response_time: {response_time}")
        # debug_to_file.debug(f'response_time:{response_time}')
        print(f"ip: {ip}")
        # debug_to_file.debug(f'ip:{ip}')
        total_response_time = total_response_time + response_time
        print(f"total_response_time: {total_response_time}")
        # debug_to_file.debug(f'total_response_time:{total_response_time}')
        if success:
            successful_pings = successful_pings + 1
        time.sleep(0.05)
        count2 = count2 + 1

    if successful_pings == count:
        success = True
        ip = ip
    else:
        success = False
        ip = "Unknown"
    return [success, output, total_response_time, ip]


def check_ping_exist_old(host, check_process_running=True, type='terminal'):
    print(f'check_ping_exist')
    # debug_to_file.debug(f'check_ping_exist')
    print(f'list(check_status())[5]:{list(check_status())[5]}')
    # debug_to_file.debug(f'list(check_status())[5]:{list(check_status())[5]}')
    print(f'list(check_status()):{list(check_status())}')
    # debug_to_file.debug(f'list(check_status()):{list(check_status())}')
    # if type == 'terminal':
    delete_arp_entry(host)
    # else:
    #     delete_arp_entry(get_params_file()['ips']['hub_ip'])
    no_ping = True
    mp = MultiPing([host])

    # Send the pings to those addresses
    mp.send()

    # With a 1 second timout, wait for responses (may return sooner if all
    # results are received).
    responses, no_responses = mp.receive(1)
    addr = ''
    rtt = ''
    count = 0
    start_time = datetime.datetime.now()
    while len(no_responses) != 0 and count < 3:
        print(f'len(no_responses):{len(no_responses)}')
        # debug_to_file.debug(f'len(no_responses):{len(no_responses)}')
        print(f'list(check_status()):{list(check_status())}')
        # debug_to_file.debug(f'list(check_status()):{list(check_status())}')
        print(f'type:{type}')
        # debug_to_file.debug(f'type:{type}')
        end_time = datetime.datetime.now()
        time_diff = end_time - start_time
        seconds_in_day = 24 * 60 * 60
        time_diff_arr = divmod(time_diff.days * seconds_in_day + time_diff.seconds, 60)[0]  # (minutes, seconds)
        print(f'time_diff_arr:{time_diff_arr}')
        # debug_to_file.debug(f'time_diff_arr:{time_diff_arr}')
        if type == 'terminal':
            print(f'pinging terminal to check if live')
            # debug_to_file.debug(f'pinging terminal to check if live')
            print(f'list(check_status())[51]:{list(check_status())[5]}')
            # debug_to_file.debug(f'list(check_status())[51]:{list(check_status())[5]}')
            status = int(list(check_status())[5])
            print(f'status:{status}')
            # debug_to_file.debug(f'status:{status}')
            if status == 0 or time_diff_arr > 2:
                turn_ps_on(0)
                time.sleep(2)
                turn_ps_on()
                print(f'inside list(check_status()):{list(check_status())}')
                # debug_to_file.debug(f'inside list(check_status()):{list(check_status())}')
                count += 1
                print(f'count9999:{count}')
                # debug_to_file.debug(f'count:{count}')
                start_time = datetime.datetime.now()
        else:
            print(f'pinging hub to check if live')
            # debug_to_file.debug(f'pinging hub to check if live')
            if time_diff_arr > 3:
                reset_hub_card()
                count += 1
                start_time = datetime.datetime.now()

        # Create a MultiPing object to test hosts / addresses
        mp = MultiPing([host])

        # Send the pings to those addresses
        mp.send()

        # With a 1 second timout, wait for responses (may return sooner if all
        # results are received).
        responses, no_responses = mp.receive(1)
        time.sleep(1)

    my_ps = PowerSuplyGPD()
    if type == 'terminal':
        my_ps.send_cmd("IOUT1?")
        ans1 = my_ps.read_data()
        my_ps.send_cmd("IOUT2?")
        ans2 = my_ps.read_data()
        if float(ans1[:-1]) < 0.1 or float(ans2[:-1]) < 0.1:
            my_ps.send_cmd("OUT0")
            time.sleep(3)
            my_ps.send_cmd("OUT1")
            my_ps.close()
            if get_check_ping_ext_count() < 3:
                increment_check_ping_ext_count()
                check_ping_exist_old(get_params_file()['ips']['unit_ip'], check_process_running, type)
    my_ps.close()

    if not no_responses:  # got ping
        for addr, rtt in responses.items():
            print(f'responses{addr} got replay in {rtt}')
            # debug_to_file.debug(f'responses{addr} got replay in {rtt}')
    print(f'after list(check_status())[5]:{list(check_status())[5]}')
    # debug_to_file.debug(f'after list(check_status())[5]:{list(check_status())[5]}')
    print(f'after list(check_status()):{list(check_status())}')
    # debug_to_file.debug(f'after list(check_status()):{list(check_status())}')
    if check_process_running:
        if type == 'terminal':
            while not check_process_exists(host, '/opt/zedboard/bin/hsModem', type):
                time.sleep(5)
                check_ping_exist_old(host, check_process_running, type)
    if type != 'terminal':
        while not check_process_exists(host, '/media/SDcard/mobileTerminal.elf',
                                       type) and \
                not check_process_exists(host, '/media/SDcard/catalina.elf', type):
            time.sleep(5)
            check_ping_exist_old(host, check_process_running, type)
    return [addr, rtt]


def check_ping_exist(host, check_process_running=True, type='terminal'):
    print(f'check_ping_exist')
    print(f'list(check_status())[5]:{list(check_status())[5]}')
    print(f'list(check_status()):{list(check_status())}')

    source_ip = get_params_file()['ips']['computer_ip']  # The source IP address
    # source_ip = '192.168.1.66'  # The source IP address

    target_ip = host  # The target IP address

    delete_arp_entry2(host)

    count2 = 5  # Number of pings to send each interval
    interval = 1  # Interval in seconds

    ping_result = send_pings(source_ip, target_ip, count2, interval)
    print(f'ping_result:{ping_result}')

    addr = ''
    rtt = ''
    count = 0
    start_time_full = datetime.datetime.now()
    start_time = datetime.datetime.now()
    while not ping_result[0] and count < 3:
        # print(f'len(no_responses):{len(no_responses)}')
        print(f'list(check_status()):{list(check_status())}')
        end_time = datetime.datetime.now()
        time_diff = end_time - start_time
        seconds_in_day = 24 * 60 * 60
        time_diff_arr = divmod(time_diff.days * seconds_in_day + time_diff.seconds, 60)[0]  # (minutes, seconds)
        print(f'time_diff_arr:{time_diff_arr}')
        if type == 'terminal':
            print(f'pinging terminal to check if live')
            print(f'list(check_status())[51]:{list(check_status())[5]}')
            status = int(list(check_status())[5])
            print(f'status:{status}')
            if status == 0 or time_diff_arr > 2:
                turn_ps_on(0)
                time.sleep(2)
                turn_ps_on()
                print(f'inside list(check_status()):{list(check_status())}')
                count += 1
                print(f'count:{count}')
                start_time = datetime.datetime.now()
        else:
            print(f'pinging hub to check if live')
            if time_diff_arr > 3:
                reset_hub_card()
                count += 1
                start_time = datetime.datetime.now()
        ping_result = send_pings(source_ip, target_ip, count2, interval)

    my_ps = PowerSuplyGPD()
    if type == 'terminal':
        my_ps.send_cmd("IOUT1?")
        ans1 = my_ps.read_data()
        my_ps.send_cmd("IOUT2?")
        ans2 = my_ps.read_data()
        print(f'ans1 is:{ans1}')
        print(f'ans2 is:{ans2}')
        if float(ans1[:-1]) < 0.1 or float(ans2[:-1]) < 0.1:
            my_ps.send_cmd("OUT0")
            time.sleep(3)
            my_ps.send_cmd("OUT1")
            my_ps.close()
            if get_check_ping_ext_count() < 3:
                increment_check_ping_ext_count()
                check_ping_exist(get_params_file()['ips']['unit_ip'], check_process_running, type)
    my_ps.close()

    if ping_result[0]:  # got ping
        rtt = ping_result[2]
        addr = ping_result[3]
        print(f'responses{addr} got replay in {rtt}')
    print(f'after list(check_status())[5]:{list(check_status())[5]}')
    print(f'after list(check_status()):{list(check_status())}')
    print(f'addr is:{ping_result[3]}')
    print(f'rtt is:{ping_result[2]}')
    end_time_full = datetime.datetime.now()
    time_diff_full = end_time_full - start_time_full
    ping_time_diff = time_diff_full.total_seconds()
    print(f'ping_time_diff: {ping_time_diff}')
    debug_to_file.debug(f'ping_time_diff: {ping_time_diff}')
    if type == 'terminal':
        get_terminal_process_list()
        read_mtd_from_terminal()
    # pdb.set_trace()
    if check_process_running:
        if type == 'terminal':
            while not check_process_exists(host, '/opt/zedboard/bin/hsModem', type):
                time.sleep(5)
                check_ping_exist(host, check_process_running, type)
            print(f'process hsmodem is running')
            debug_to_file.debug(f'process hsmodem is running')
    if type != 'terminal':
        while not check_process_exists(host, '/media/SDcard/mobileTerminal.elf', type) and \
                not check_process_exists(host, '/media/SDcard/catalina.elf', type):
            time.sleep(5)
            check_ping_exist(host, check_process_running, type)
        print(f'process mobileTerminal is running')
        debug_to_file.debug(f'process mobileTerminal is running')
        print(f'process catalina is running')
        debug_to_file.debug(f'process catalina is running')
    return [addr, rtt]


def check_ping_exist_only(host):
    print(f'check_ping_exist_only')

    source_ip = get_params_file()['ips']['computer_ip']  # The source IP address
    # source_ip = '192.168.1.66'  # The source IP address

    target_ip = host  # The target IP address

    delete_arp_entry2(host)

    count2 = 5  # Number of pings to send each interval
    interval = 1  # Interval in seconds

    ping_result = send_pings(source_ip, target_ip, count2, interval)
    print(f'ping_result_only:{ping_result}')

    addr = ''
    rtt = ''
    count = 0

    start_time = datetime.datetime.now()
    while not ping_result[0] and count < 3:
        end_time = datetime.datetime.now()
        time_diff = end_time - start_time
        seconds_in_day = 24 * 60 * 60
        time_diff_arr = divmod(time_diff.days * seconds_in_day + time_diff.seconds, 60)[0]  # (minutes, seconds)
        print(f'time_diff_arr_only:{time_diff_arr}')
        ping_result = send_pings(source_ip, target_ip, count2, interval)

    if ping_result[0]:  # got ping
        rtt = ping_result[2]
        addr = ping_result[3]
        print(f'responses{addr} got replay in {rtt} only')
    print(f'addr is:{ping_result[3]} only')
    print(f'rtt is:{ping_result[2]} only')
    return [addr, rtt]


def check_ping_exist3(host):
    print(f'check_ping_exist')
    print(f'list(check_status())[5]:{list(check_status())[5]}')
    print(f'list(check_status()):{list(check_status())}')
    if host == '192.168.1.5':
        delete_arp_entry2('192.168.1.5')
    else:
        delete_arp_entry2('192.168.1.35')
    no_ping = True
    mp = MultiPing([host])

    # Send the pings to those addresses
    mp.send()

    # With a 1 second timout, wait for responses (may return sooner if all
    # results are received).
    responses, no_responses = mp.receive(1)
    print(f'responses55555555555555555555555:{responses}')
    print(f'no_responses555555555555555555555555:{no_responses}')

    addr = ''
    rtt = ''
    count = 0
    start_time = datetime.datetime.now()
    while len(no_responses) != 0 and count < 3:
        print(f'len(no_responses):{len(no_responses)}')
        print(f'list(check_status()):{list(check_status())}')
        end_time = datetime.datetime.now()
        time_diff = end_time - start_time
        seconds_in_day = 24 * 60 * 60
        time_diff_arr = divmod(time_diff.days * seconds_in_day + time_diff.seconds, 60)[0]  # (minutes, seconds)
        print(f'time_diff_arr:{time_diff_arr}')
        if host == '192.168.1.5':
            print(f'pinging terminal to check if live')
            print(f'list(check_status())[51]:{list(check_status())[5]}')
            status = int(list(check_status())[5])
            print(f'status:{status}')
            if status == 0 or time_diff_arr > 2:
                turn_ps_on(0)
                time.sleep(2)
                turn_ps_on()
                print(f'inside list(check_status()):{list(check_status())}')
                count += 1
                print(f'count:{count}')
                start_time = datetime.datetime.now()
        else:
            print(f'pinging hub to check if live')
            if time_diff_arr > 3:
                reset_hub_card()
                count += 1
                start_time = datetime.datetime.now()

        # Create a MultiPing object to test hosts / addresses
        mp = MultiPing([host])

        # Send the pings to those addresses
        mp.send()

        # With a 1 second timout, wait for responses (may return sooner if all
        # results are received).
        responses, no_responses = mp.receive(1)

    my_ps = PowerSuplyGPD()
    if host == '192.168.1.5':
        my_ps.send_cmd("IOUT1?")
        ans1 = my_ps.read_data()
        my_ps.send_cmd("IOUT2?")
        ans2 = my_ps.read_data()
        if float(ans1[:-1]) < 0.1 or float(ans2[:-1]) < 0.1:
            my_ps.send_cmd("OUT0")
            time.sleep(3)
            my_ps.send_cmd("OUT1")
            my_ps.close()
            if get_check_ping_ext_count() < 3:
                increment_check_ping_ext_count()
                check_ping_exist(get_params_file()['ips']['unit_ip'])
    my_ps.close()

    if not no_responses:  # got ping
        for addr, rtt in responses.items():
            print(f'responses{addr} got replay in {rtt}')
    print(f'after list(check_status())[5]:{list(check_status())[5]}')
    print(f'after list(check_status()):{list(check_status())}')
    print(f'addr is:{addr}')
    print(f'rtt is:{rtt}')
    return [addr, rtt]


# def delete_arp_entry2(ip_address):
#     try:
#         administrator_name = get_administrator_name()
#         print(f"Administrator Account Name: {administrator_name}")
#         command = f'arp -d {ip_address}'
#         elevated_command = f"runas /user:{administrator_name} \"{command}\""
#         process = subprocess.Popen(elevated_command, shell=True)
#         process.wait()
#         print(f"ARP entry for {ip_address} deleted successfully.")
#     except subprocess.CalledProcessError as e:
#         print(f"Failed to delete ARP entry for {ip_address}. Error: {e}")


def delete_arp_entry2(ip_address):
    try:
        command = f'arp -d {ip_address}'
        subprocess.run(command, shell=True, check=True)
        print(f"ARP entry for {ip_address} deleted successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Failed to delete ARP entry for {ip_address}. Error: {e}")


def ConfigHubRxFreq(rcvC, all_strck, rxfreq=3098.5):
    all_strck.setRxFreqMsg["rxFreq"] = int(rxfreq * 1000000)
    # get_file_debugger().debug(f"all_strck.setRxFreqMsg['rxFreq']:{all_strck.setRxFreqMsg['rxFreq']}")
    rcvC.send_the_message("setRxFreqMsg", all_strck.setRxFreqMsg)
    time.sleep(0.3)


def ConfigHubTxFreq(rcvC, all_strck, txfreq=1521):
    all_strck.setTxFreqMsg["txFreq"] = txfreq * 1000000
    # get_file_debugger().debug(f"all_strck.setTxFreqMsg['txFreq']:{all_strck.setTxFreqMsg['txFreq']}")
    rcvC.send_the_message("setTxFreqMsg", all_strck.setTxFreqMsg)
    time.sleep(0.3)


def ConfigHubTxAtt(rcvC, all_strck, tx_att=45.5):
    all_strck.setTxGainMsg["txGain"] = float(tx_att)
    # get_file_debugger().debug(f"all_strck.setTxGainMsg['txGain']:{all_strck.setTxGainMsg['txGain']}")
    rcvC.send_the_message("setTxGainMsg", all_strck.setTxGainMsg)


def config_Hub_modem_tx(rcvDH, all_strck, test_name):
    global hwVersion
    # if hwVersion == "V2":
    if test_name == 'uplink':
        all_strck.hub_modemConfigMsg_v2["modType"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "modType"]
        all_strck.hub_modemConfigMsg_v2["symRate"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "symRate"]
        all_strck.hub_modemConfigMsg_v2["spreadFact"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "spreadFact"]
        all_strck.hub_modemConfigMsg_v2["preIntrvl"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "preIntrvl"]
        all_strck.hub_modemConfigMsg_v2["codeRate"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "codeRate"]
    elif test_name == 'downlink':
        all_strck.hub_modemConfigMsg_v2["modType"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "modType"]
        all_strck.hub_modemConfigMsg_v2["symRate"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "symRate"]
        all_strck.hub_modemConfigMsg_v2["spreadFact"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "spreadFact"]
        all_strck.hub_modemConfigMsg_v2["preIntrvl"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "preIntrvl"]
        all_strck.hub_modemConfigMsg_v2["codeRate"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "codeRate"]
    all_strck.hub_modemConfigMsg_v2["opcode"] = all_strck.iCD.IOT_MODEM_CONFIG_TX
    # get_file_debugger().debug(
    #     f"all_strck.hub_modemConfigMsg_v2['opcode']:{all_strck.hub_modemConfigMsg_v2['opcode']},"
    #     f"all_strck.hub_modemConfigMsg_v2['modType']:{all_strck.hub_modemConfigMsg_v2['modType']},"
    #     f"all_strck.hub_modemConfigMsg_v2['symRate']:{all_strck.hub_modemConfigMsg_v2['symRate']},"
    #     f"all_strck.hub_modemConfigMsg_v2['spreadFact']:{all_strck.hub_modemConfigMsg_v2['spreadFact']},"
    #     f"all_strck.hub_modemConfigMsg_v2['preIntrvl']:{all_strck.hub_modemConfigMsg_v2['preIntrvl']},"
    #     f"all_strck.hub_modemConfigMsg_v2['codeRate']:{all_strck.hub_modemConfigMsg_v2['codeRate']},")
    rcvDH.send_the_message("hub_modemConfigMsg_v2", all_strck.hub_modemConfigMsg_v2)


def config_Hub_modem_rx(rcvDH, all_strck, test_name):
    global hwVersion
    # if hwVersion == "V2":
    if test_name == 'uplink':
        all_strck.hub_modemConfigMsg_v2["modType"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "modType"]
        all_strck.hub_modemConfigMsg_v2["symRate"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "symRate"]
        all_strck.hub_modemConfigMsg_v2["spreadFact"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "spreadFact"]
        all_strck.hub_modemConfigMsg_v2["preIntrvl"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "preIntrvl"]
        all_strck.hub_modemConfigMsg_v2["codeRate"] = get_params_file()["tests"][9]["up_link"]["hub_modemconfig"][
            "codeRate"]
    elif test_name == 'downlink':
        all_strck.hub_modemConfigMsg_v2["modType"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "modType"]
        all_strck.hub_modemConfigMsg_v2["symRate"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "symRate"]
        all_strck.hub_modemConfigMsg_v2["spreadFact"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "spreadFact"]
        all_strck.hub_modemConfigMsg_v2["preIntrvl"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "preIntrvl"]
        all_strck.hub_modemConfigMsg_v2["codeRate"] = get_params_file()["tests"][8]["down_link"]["hub_modemconfig"][
            "codeRate"]
    all_strck.hub_modemConfigMsg_v2["opcode"] = all_strck.iCD.IOT_MODEM_CONFIG
    # get_file_debugger().debug(f"all_strck.hub_modemConfigMsg_v2['opcode']:{all_strck.hub_modemConfigMsg_v2['opcode']},"
    #                           f"all_strck.hub_modemConfigMsg_v2['modType']:{all_strck.hub_modemConfigMsg_v2['modType']},"
    #                           f"all_strck.hub_modemConfigMsg_v2['symRate']:{all_strck.hub_modemConfigMsg_v2['symRate']},"
    #                           f"all_strck.hub_modemConfigMsg_v2['spreadFact']:{all_strck.hub_modemConfigMsg_v2['spreadFact']},"
    #                           f"all_strck.hub_modemConfigMsg_v2['preIntrvl']:{all_strck.hub_modemConfigMsg_v2['preIntrvl']},"
    #                           f"all_strck.hub_modemConfigMsg_v2['codeRate']:{all_strck.hub_modemConfigMsg_v2['codeRate']},")
    rcvDH.send_the_message("hub_modemConfigMsg_v2", all_strck.hub_modemConfigMsg_v2)


def find_calib(freq):
    global params_file
    print(f'commfunctions_params_file:{params_file} ')
    # debug_to_file.debug(f'commfunctions_params_file:{params_file} ')
    calib_unit_to_sa = params_file["p1db_calibration"]["tx_unit_to_SA"]
    short_freq = round((freq / 1000), 1)
    if 24 <= short_freq < 26:
        return calib_unit_to_sa["25GHz"]
    elif 26 <= short_freq < 27:
        return calib_unit_to_sa["26GHz"]
    elif 27 <= short_freq < 28:
        return calib_unit_to_sa["27GHz"]
    elif 28 <= short_freq < 29:
        return calib_unit_to_sa["28GHz"]
    elif 29 <= short_freq < 30:
        return calib_unit_to_sa["29GHz"]
    elif 30 <= short_freq < 31:
        return calib_unit_to_sa["30GHz"]
    elif 31 <= short_freq < 32:
        return calib_unit_to_sa["31GHz"]
    elif 13 <= short_freq < 13.7:
        return calib_unit_to_sa["13.5GHz"]
    elif 13.7 <= short_freq < 13.9:
        return calib_unit_to_sa["13.7GHz"]
    elif 13.9 <= short_freq < 14:
        return calib_unit_to_sa["13.9GHz"]
    elif 14 <= short_freq < 14.2:
        return calib_unit_to_sa["14GHz"]
    elif 14.2 <= short_freq < 14.5:
        return calib_unit_to_sa["14.2GHz"]
    elif 14.5 <= short_freq < 16:
        return calib_unit_to_sa["14.5GHz"]
    else:
        print(f"freq {freq} couldn't find cal , should be in MHz.")
        # debug_to_file.debug(f"freq {freq} couldn't find cal , should be in MHz.")
        # im.logger.log(logging.ERROR, f"freq {freq} couldn't find cal , should be in MHz.")


def awake_ctrl_relay(chNum=1, openOclose=1, ip="192.168.1.100"):
    '''
    controls the AC relay.
    :param chNum:
    :param openOclose: if openOclose == 1 - means open, openOclose == 2 - means close
    :return:
    '''
    host_ip = ip
    trace = False
    my_timeout = 0.1

    relaySock = relD.Sr201(host_ip)
    relaySock.trace = trace
    if chNum == 1:
        if openOclose == 1:
            relaySock.do_open("open:1")
        elif openOclose == 2:
            relaySock.do_close("close:1")
    if chNum == 2:
        if openOclose == 1:
            relaySock.do_open("open:2")
        if openOclose == 2:
            relaySock.do_close("close:2")
    relaySock.do_status("status")
    time.sleep(my_timeout)
    relaySock.close()


def ctrl_relay(chNum=1, openOclose=1, ip="192.168.1.100"):
    '''
    controls the AC relay.
    :param chNum:
    :param openOclose: if openOclose == 1 - means open, openOclose == 2 - means close
    :return:
    '''
    host_ip = ip
    trace = False
    my_timeout = 0.1

    pingToRelay = 0
    pingToRelay = CheckPingAllAngles(host_ip, 5)
    index_connection = 0
    while pingToRelay == -1 and index_connection < 3:
        tk.messagebox.showwarning(title="Automation", message="check connection to relay2 and press ENTER...")
        time.sleep(3)
        pingToRelay = CheckPingAllAngles(host_ip, 5)
        print(f'pingToRelay:{pingToRelay}')
        # debug_to_file.debug(f'pingToRelay:{pingToRelay}')
        index_connection += 1
        ctrl_relay(chNum, openOclose, ip)
    pingToRelay = 0

    relaySock = relD.Sr201(host_ip)
    relaySock.trace = trace
    if chNum == 1:
        if openOclose == 1:
            relaySock.do_open("open:1")
        elif openOclose == 2:
            relaySock.do_close("close:1")
    if chNum == 2:
        if openOclose == 1:
            relaySock.do_open("open:2")
        if openOclose == 2:
            relaySock.do_close("close:2")
    relaySock.do_status("status")
    time.sleep(my_timeout)
    relaySock.close()


def tx_check_current_options(rcvD, test_name, icd, set_tpc_config=''):
    rcvD.set_TPC(20, set_tpc_config)
    rcvD.change_tx_state(2)
    time.sleep(3)
    a = []
    r = 0
    if get_product_type().lower() == 'ku' and get_static_or_dynamic() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
        r = len(icd.TPC_VEC_KU_DYNAMIC)
    elif get_product_type().lower() == 'ku' and get_static_or_dynamic() == 'static' and get_is_sau() == False and get_is_16x16() == False:
        r = len(icd.TPC_VEC_KU_STATIC)
    elif get_product_type().lower() == 'ka' and get_static_or_dynamic() == 'dynamic' and get_is_sau() == False and get_is_16x16() == False:
        r = len(icd.TPC_VEC_KA_DYNAMIC)
    elif get_product_type().lower() == 'ka' and get_static_or_dynamic() == 'static' and get_is_sau() == False and get_is_16x16() == False:
        r = len(icd.TPC_VEC_KA_STATIC)
    elif get_product_type().lower() == 'ka' and get_static_or_dynamic() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
        r = len(icd.TPC_VEC_SAU_KA_DYNAMIC)
    elif get_product_type().lower() == 'ku' and get_static_or_dynamic() == 'dynamic' and get_is_sau() == True and get_is_16x16() == False:
        r = len(icd.TPC_VEC_SAU_KU_DYNAMIC)
    elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic' and get_is_sau() == False and get_is_16x16() == True:
        r = len(icd.TPC_VEC_16x16_KU_DYNAMIC)
    debug_to_file.debug(f"test_name is: {test_name}, tpc list len is: {r}")
    debug_to_file.debug(f"test_name is: {test_name}, tpc list len range is: {range(r)}")
    for x in range(r):
        rcvD.set_TPC(x, set_tpc_config)
        time.sleep(3)
        print(f'test_name is: {test_name}, tpc val is: {x}')
        debug_to_file.debug(f"test_name is: {test_name}, tpc val is: {x}")
        sum = sum_ch_i_original()
        debug_to_file.debug(f"sum2:{sum}")
        a.append(sum)
    print(f'test_name is: {test_name}, len(a) is: {len(a)}')
    debug_to_file.debug(f"test_name is: {test_name}, len(a) is: {len(a)}")
    print(f'test_name is: {test_name}, a is: {a}')
    debug_to_file.debug(f"test_name is: {test_name}, a is:, a is: {a}")


def check_swu_mode():
    print("Sent grep command...")
    # debug_to_file.debug(f"Sent grep command...")
    from SW.sw_burn_via_ssh import SwViaSsh
    sw = SwViaSsh()
    sw.create_ssh_conn()
    sw.conn_to_host()
    r, output, error = sw.run_ssh_command("ps | grep swu")
    print(f"grep output is: {output}")
    # debug_to_file.debug(f"grep output is: {output}")
    swu_process_exist = False
    if "/opt/zedboard/bin/swu" in output:
        swu_process_exist = True
        print("swu process found!")
        # debug_to_file.debug(f"swu process found.")  # process exists
    else:
        print("swu process not found.")
        # debug_to_file.debug(f"swu process not found.")  # process doesn't exist
    sw.close_ssh_conn()
    return swu_process_exist


if __name__ == '__main__':
    # play_text('hi this is a test')
    # turn_ps_on(0)
    # turn_ps_on()
    # check_ping_exist('192.168.1.5')
    pdb.set_trace()
    relay_change_dc_to_power_supply()
    relay_change_power_supply_to_dc
    reset_engine_motor()
    pdb.set_trace()
    reset_engine_arduino()
    pdb.set_trace()
    # check_ping_exist_to_be_continue('192.168.1.5')
    # check_ping_exist3('192.168.1.5')
    # reset_awake()
    # pdb.set_trace()
    # ping_wifi = CheckPingAllAngles('192.168.0.1', 5)  # returns -1 if no ping
    # print(f'ping_wifi:{ping_wifi}')
    # turn_awake_on()
    # [channel1_off_currents, channel2_off_currents] = check_ps_currents()
    # print(f"channel1_off_currents is11: {channel1_off_currents}")
    # print(f"channel2_off_currents is11: {channel2_off_currents}")
    # # pdb.set_trace()
    # while True:
    #     # pdb.set_trace()
    #     turn_awake_off()
    #     [channel1_off_currents,channel2_off_currents] = check_ps_currents()
    #     print(f"channel1_off_currents is: {channel1_off_currents}")
    #     print(f"channel2_off_currents is: {channel2_off_currents}")
    #     # pdb.set_trace()
    #     turn_awake_on()
    #     # pdb.set_trace()
    #     [channel1_on_currents,channel2_on_currents] = check_ps_currents()
    #     print(f"channel1_on_currents is: {channel1_on_currents}")
    #     print(f"channel2_on_currents is: {channel2_on_currents}")
    # ctrl_relay()
    # reset_gps_amulator()
    # turn_gps_amulat or_on()
    # turn_gps_amulator_off()
    # reset_gps_amulator()
    # import pdb
    # pdb.set_trace()
    # turn_ps_on(0)
    # turn_ps_on()
    # turn_ps_output_on()
    # checkWifi()
    # set_sdm()
    # rcvD = ReceiveData()
    # self.rcvD.poly_and_enable_status()
    # change_tx_state(2)
    # pdb.set_trace()
    # ctrl_relay(chNum=2, openOclose=2, ip='192.168.1.150') #turn engine off
    # ctrl_relay(chNum=2, openOclose=1, ip='192.168.1.150') #turn engine on
    # ctrl_relay(chNum=1, openOclose=2,ip='192.168.1.150') #turn arduino off
    # ctrl_relay(chNum=1, openOclose=1,ip='192.168.1.150') #turn arduino on

    #  ////////// LEIA - "GPS RELAY" CHANNEL 2- FOR TURNING OFF AND ON TERMINAL
    # ctrl_relay(chNum=2, openOclose=2, ip='192.168.1.200')  # ///////// SHUTS TERMINAL OFF
    # ctrl_relay(chNum=2, openOclose=1, ip='192.168.1.200')  # /////////// TURNS TERMINAL ON
    # ////////// LEIA END - ADD TO FUNCTIONS + NEW TEST

    # ctrl_relay(chNum=2, openOclose=2)
    # ctrl_relay(chNum=1, openOclose=1)
    # ctrl_relay(chNum=2, openOclose=1)
    # reset_hub_card()
    # reset_tester_card()
    # time.sleep(10)
    # change_tx_state(1)
    # self.rcvD.poly_and_enable_status()
    # change_tx_state(2)

    # def ping_ip(ip_address):
    #     num_of_trys = '6'
    #     result = subprocess.run(['ping', '-n', num_of_trys, ip_address], capture_output=True, text=True)
    #     output = result.stdout
    #     print(f'output:{output}')
# #     #     debug_to_file.debug(f'output:{output}')
#     print(f'finish')
# #     #     debug_to_file.debug(f'finish')
#     if 'Reply from' in output:
#         string = output.split("\n")
#         print(f"string:{string}")
# #     #         debug_to_file.debug(f"string:{string}")
#         print(f"time:{string[2:int(num_of_trys) + 2]}")
# #     #         debug_to_file.debug(f"time:{string[2:int(num_of_trys) + 2]}")
#         print(f"time2:{string[int(num_of_trys) + 4:int(num_of_trys) + 5]}")
# #     #         debug_to_file.debug(f"time2:{string[int(num_of_trys) + 4:int(num_of_trys) + 5]}")
#         return True
#     else:
#         return False
# ip_address = '192.168.1.5'
# if ping_ip(ip_address):
#     print(f"The IP address {ip_address} is reachable.")
# #     #     debug_to_file.debug(f"The IP address {ip_address} is reachable.")
# else:
#     print(f"The IP address {ip_address} is not reachable.")
# #     #     debug_to_file.debug(f"The IP address {ip_address} is not reachable.")
# print('done')
# # debug_to_file.debug('done')
