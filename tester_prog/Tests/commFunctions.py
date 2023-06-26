import pdb
import subprocess
from Drivers.DigAtt64bit import *
from Drivers.StepEngineCtrl import *
from Drivers.SigGenCtrl import *
from Drivers.ConnectToWifi import *
from Drivers.Terminal.iCDs import *
from Drivers.PowerSuplyGPD import *
from TesterGUI.init_gui import *
import TesterGUI.init_gui as im
import tkinter.messagebox
import Drivers.RelayDriver as relD
import math
import json
import os
import pymongo
import datetime
import getpass
import pygame
from gtts import gTTS
import pathlib

from ecos.GetAllLinkDataAndPropertyFromSerialNumber import GetJabilXML


class PicVresionError(Exception):
    pass


class LowpwrCurr(Exception):
    pass


# all_strcks = icd_strucks()
# my_strFormats = all_strcks.strFormats
# sdm = None
# sdmhub = None
# sm = None


# def set_sdm():
#     global sdm
#     sdm = Send_The_Data()


# def set_sdmhub():
#     global sdmhub
#     sdmhub = Send_The_Data()  # get_params_file()["ips"]["hub_ip"]


# def set_sm():
#     global sm
#     sm = Send_Data()
# sm = Send_Data(get_params_file()["ips"]["hub_ip"])


# sdm = Send_The_Data()  # get_params_file()["ips"]["unit_ip"]
# sdmhub = Send_The_Data(get_params_file()["ips"]["hub_ip"])
# sm = Send_Data()

def poly_and_enable_status(rcvd):
    rcvd.send_the_message("polygon_update_search", rcvd.all_strck.polygon_update_search)
    time.sleep(2)
    rcvd.send_the_message("write_enable_status", rcvd.all_strck.write_enable_status)


p1db_tpc_result_for_tx_cal = []

# def set_p1db_tpc_result(p1db_tpc_result):
#     global p1db_tpc_result_for_tx_cal
#     p1db_tpc_result_for_tx_cal = p1db_tpc_result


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
has_test_failed = False
id_for_db_doc = 0
tester_db_name = ''
db_col1 = ''
eco_part_number = ''
eco_rev = ''
ecos_check = ''
p1db_selected_tpc_arr = 0
debug_to_file = ''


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
                        "mac_addresses", "sw_version_burned", "jabil_system_tester_review", 'system_parameters',  # 31-34
                        'testers_config', 'rx_communication', 'logs_macs_and_burnning_dict'  # 35-37
                        ]
    return collection_names


class mongo_db:
    def __init__(self, db_name, col_name):
        self.MONGO_DB_PASSWORD = "MG841752!"
        self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/{db_name}'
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
        self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/{another_db_name}'
        self.myclient = pymongo.MongoClient(self.con_str, tlsAllowInvalidCertificates=True)
        self.mydb = self.myclient[another_db_name]
        return self.mydb

    def change_to_another_db_and_col(self, another_db_name, another_col_name):
        self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/{another_db_name}'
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


def set_serial_number(unitSN=""):
    global unitSerialnum
    unitSerialnum = str(unitSN)


def get_serial_number():
    return unitSerialnum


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
        productType = 'Ku'
    else:
        productType = 'Ka'
    return productType


def get_product_type():
    return productType


def set_hw_version(hw_version, isjabil=1):
    global hwVersion
    print(f"set_hw_version:{hw_version}")
    print(f"set_hw_version1:{type(hw_version)}")
    if isjabil:
        hwVersion = hw_version.partition('ID')[-1]
        print(f"set_hw_version2:{hw_version.partition('ID')[-1]}")
    else:
        hwVersion = hw_version
    return hwVersion


def get_hw_version():
    return hwVersion


def set_params_file(param_file):
    global params_file
    params_file = param_file


# def set_params_file():
#     global params_file
#     print("getting system parameters file from DB")
#     im.logger.log(logging.INFO, "getting system parameters file from DB")
#     MONGO_DB_PASSWORD = "MG841752!"
#     con_str = f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
#     myclient = pymongo.MongoClient(con_str)
#     mydb = myclient.jabil_tester1
#     col_name = "system_parameters"
#     try:
#         collection = mydb[col_name]
#         params_file_from_db = collection.find_one(
#             {'cells.general_parameters.stORdy': stOrDy, 'cells.general_parameters.hardware_version': hwVersion,
#              'cells.general_parameters.product_type': productType})
#         params_file = dict(params_file_from_db)
#         return params_file
#     except Exception as e:
#         print(f"Error in mongo connection to collection {col_name} is: (can not file document of terminal "
#               f"params)", e)


def get_params_file():
    return params_file


# def set_params_path(tester_name):
#     global params_file
#     global params_file_paths
#     params_file_arr = params_file['cells'][0]['general_parameters']['tester_params']
#     for item in params_file_arr:
#         if item['name'] == tester_name:
#             params_file_paths = dict(item)
#
#
# def get_params_file():
#     return params_file_paths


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


class GetParamsFromTerminal:
    def __init__(self, tester_name):
        self.tester_name = tester_name
        # get from jabil xml the terminal name according to terminal serial number
        print("get terminal system name from jabil xml")
        im.logger.log(logging.INFO, "get terminal system name from jabil xml")
        jabil_init = GetJabilXML(unitSerialnum)
        jabil_init.get_data_from_serial_number()
        self.terminal_name = jabil_init.get_terminal_name_from_jabil_xml()
        print(f"self.terminal_name:{self.terminal_name}")

        print("setting system parameters")
        im.logger.log(logging.INFO, "setting system parameters")
        self.terminal_name_arr = self.terminal_name.split('_')
        print(f"self.terminal_name_arr:{self.terminal_name_arr}")
        # now that we have he terminal name from jabil lets set all the terminal global params
        set_product_type(self.terminal_name_arr[1])
        set_hw_version(self.terminal_name_arr[2])
        set_static_or_dynamic(self.terminal_name_arr[1])
        # get the params file from db according to global params
        # set_params_file()
        # set_params_path(self.tester_name)


def set_base_dir(BASE_DIR):
    global base_dir
    base_dir = BASE_DIR


def get_base_dir():
    return base_dir


def set_file_debugger(file_debugger):
    global debug_to_file
    debug_to_file = file_debugger


def get_file_debugger():
    return debug_to_file


def print_sn():
    print(unitSerialnum)


def ipus_all(rcvC, all_strck):
    # global hwVersion
    im.logger.log(logging.INFO, "Doing initial tester reset...")
    print("Doing initial tester reset...")
    turn_ps_on()
    time.sleep(2)
    im.logger.log(logging.INFO, "Turning unit ON with power supply...")
    print("Turning unit ON with power supply...")
    time.sleep(5)

    DigAtt_putMax()
    # signal_off()
    # checkWifi()
    # connectToHubWifi()
    Engine_GoToHome()
    Hub_Gold_Unit_off(rcvC, all_strck)
    # self.rcvD.turn_search_mode()  # turning search off
    reset_tester_card()
    # reset_hub_card()


def delete_arp_entry(ip_address):
    try:
        administrator_name = get_administrator_name()
        print("Administrator Account Name:", administrator_name)
        command = f'arp -d {ip_address}'
        elevated_command = f"runas /user:{administrator_name} \"{command}\""
        process = subprocess.Popen(elevated_command, shell=True)
        process.wait()
        print(f"ARP entry for {ip_address} deleted successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Failed to delete ARP entry for {ip_address}. Error: {e}")


def get_administrator_name():
    administrator_name = ''
    current_username = getpass.getuser()
    users = os.popen('net user').read()
    for line in users.splitlines():
        if "Administrator" in line:
            administrator_name = line.split()[0]
            break
        # else:
        #     administrator_name = ""
    return administrator_name

# ip_address = '192.168.0.1'
# administrator_name = get_administrator_name()
# print("Administrator Account Name:", administrator_name)
# delete_arp_entry(ip_address,administrator_name)


# def delete_arp_entry(ip_address):
#     try:
#         # Execute the arp -d command with the specified IP address
#         command = ['arp', '-d', ip_address]
#         subprocess.run(command, check=True)
#         print(f"ARP entry for {ip_address} deleted successfully.")
#     except subprocess.CalledProcessError as e:
#         print(f"Failed to delete ARP entry for {ip_address}. Error: {e}")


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


def turn_ps_on(onoff=1,test=''):
    # import pdb
    my_ps = PowerSuplyGPD()
    if get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'dynamic':
        my_ps.send_cmd("TRACK2")
        my_ps.send_cmd(f"VSET4:0")
        my_ps.send_cmd(f"VSET3:0")
        my_ps.send_cmd(f"VSET2:0")
        if test == 'eirp':
            my_ps.send_cmd(f"VSET1:12")
        else:
            my_ps.send_cmd(f"VSET1:15")
        # my_ps.send_cmd(f"OUT{onoff}")
    elif get_product_type().lower() == 'ku' and get_static_or_dynamic().lower() == 'static':
        my_ps.send_cmd("TRACK2")
        my_ps.send_cmd(f"VSET4:0")
        my_ps.send_cmd(f"VSET3:0")
        my_ps.send_cmd(f"VSET2:0")
        my_ps.send_cmd(f"VSET1:25")
    my_ps.send_cmd(f"OUT{onoff}")
    # pdb.set_trace()
    print(f'turn_ps_on_stat:{onoff}')
    my_ps.close()


def reset_hub_card():
    im.logger.log(logging.INFO, "Sending reset to hub card...")
    print("Sending reset to hub card...")
    ctrl_relay(chNum=1, openOclose=2)
    time.sleep(0.5)
    ctrl_relay(chNum=1, openOclose=1)
    # time.sleep(120)
    print(f'get_params_file()["ips"]["hub_ip"]:{get_params_file()["ips"]["hub_ip"]}')
    check_ping_exist(get_params_file()["ips"]["hub_ip"], 'any')
    print(f'reset to hub...')


def reset_tester_card():
    im.logger.log(logging.INFO, "Sending reset to tester card...")
    print("Sending reset to tester card...")
    ctrl_relay(chNum=2, openOclose=2)
    time.sleep(1)
    ctrl_relay(chNum=2, openOclose=1)
    time.sleep(2)
    print(f'reset_tester_card')


# def get_params_file():
#     global params_file
#     script_path = os.path.abspath(__file__)  # i.e. /path/to/dir/foobar.py
#     script_dir = os.path.split(script_path)[0]  # i.e. /path/to/dir/
#     spilted_script = script_dir.split("\\")
#     # print(f'spilted_script is {spilted_script}')
#     abs_file_path = ''
#     for dir in spilted_script:
#         abs_file_path += f'{dir}/'
#         if dir == 'tester_prog':
#             break
#     abs_file_path += params_file
#     # abs_file_path = f'{spilted_script[0]}/{spilted_script[1]}/{spilted_script[2]}/{spilted_script[3]}/{spilted_script[4]}/{spilted_script[5]}{params_file}'
#     # print(f'params_file is {params_file}')
#     # print(f'abs path is {abs_file_path}')
#     return abs_file_path


times_trying = 0


def checkWifi():
    global unitSerialnum
    global times_trying
    # import pdb
    # pdb.set_trace()
    uut_ip = get_params_file()["ips"]["unit_wifi_ip"]
    try:
        a = CheckPingAllAngles(uut_ip, 3)
        if a == -1:
            print("Could not ping to terminal wifi")
            im.logger.log(logging.INFO, "Could not ping to terminal wifi")
        else:
            print("Ping to terminal wifi is ok")
            im.logger.log(logging.INFO, "Ping to terminal wifi is ok")
    except OSError:
        print(f"OSError: [WinError 10055] ping was error, trying ping again ...")
        time.sleep(2)
        a = CheckPingAllAngles(uut_ip, 3)
    # print(a)
    if a == -1:
        # check wifi to the unit
        myWifi = Wifi_Connection()
        try:
            print("trying to connect to Terminal wifi...")
            im.logger.log(logging.INFO, "trying to connect to Terminal wifi...")
            times_trying += 1
            net = myWifi.wifi_connect_to_terminal(unitSerialnum)
            if times_trying > 5:
                ctrl_relay()
                time.sleep(1)
                tkinter.messagebox.showwarning(title="Automation wifi",
                                               message="couldn't connect to unit wifi, check the unit.")
                times_trying = 0
                checkWifi()
            elif net == None:
                print("couldn't connect to unit wifi, trying again...")
                im.logger.log(logging.WARNING, "couldn't connect to unit wifi, trying again...")
                checkWifi()
            else:
                print(f"connected to {net}")
                im.logger.log(logging.INFO, f"connected to {net}")
                times_trying = 0
                return [1, myWifi]
        except:
            print("Exception occured, trying again.")
            im.logger.log(logging.ERROR, "Exception occured, trying again.")
            checkWifi()


def connectToHubWifi():
    global times_trying
    '''check wifi to the hub'''

    uut_ip = get_params_file()["ips"]["hub_wifi_ip"]
    a = CheckPingAllAngles(uut_ip, 3)
    if a == -1:
        myWifi = Wifi_Connection()
        # try:
        print("trying to connect to Hub wifi...")
        im.logger.log(logging.INFO, "trying to connect to Hub wifi...")
        times_trying += 1
        net = myWifi.wifi_connect_to_hub()
        if times_trying > 5:
            tkinter.messagebox.showwarning(title="Automation wifi",
                                           message="couldn't connect to HUB wifi, check the unit.")
            times_trying = 0
            connectToHubWifi()
        elif net == None:
            print("couldn't connect to hub wifi, trying again...")
            im.logger.log(logging.WARNING, "couldn't connect to hub wifi, trying again...")
            connectToHubWifi()
        else:
            print(f"connected to {net}")
            im.logger.log(logging.INFO, f"connected to {net}")
            times_trying = 0
            return 1
        # except:
        #     print("Exception occured, trying again.")
        #     im.logger.log(logging.ERROR, "Exception occured, trying again.")
        #     connectToHubWifi()


def DigAtt_putMax():
    myAtt = DigAtt64()
    myAtt.set_attenuation(58.0)


def signal_off():
    try:
        mySig = MySignalGenerator("tx")
        mySig.turnModOff()
        mySig.turnRFOff()
        mySig.closeConnection()
    except:
        print("turn tx signal generator on... and press yes")
        im.logger.log(logging.ERROR, "turn tx signal generator on... and press yes")
        ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                message="turn tx signal generator on... and press Retry")

        if ans:
            signal_off()
        else:
            print("press yes when told...")
            im.logger.log(logging.INFO, "press yes when told...")
            ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                    message="turn tx signal generator on... and press Retry")
            signal_off()
    try:
        mySig = MySignalGenerator("rx")
        mySig.turnModOff()
        mySig.turnRFOff()
        mySig.closeConnection()
    except:
        print("turn rx signal generator on... and press yes")
        im.logger.log(logging.ERROR, "turn rx signal generator on... and press yes")
        ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                message="turn rx signal generator on... and press Retry")
        if ans:
            signal_off()
        else:
            print("press yes when told...")
            im.logger.log(logging.INFO, "press yes when told...")
            ans = tkinter.messagebox.askretrycancel(title="Automation warning",
                                                    message="turn tx signal generator on... and press Retry")
            signal_off()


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


def get_unit_path(unitSN):
    from Tests.commFunctions import get_base_dir
    dt = datetime.now().strftime('%d-%m-%Y')
    filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['comm_functions'])
    # filename.parent.mkdir(exist_ok=True)
    filename = str(filename).replace('{sn}', get_serial_number())
    filename = str(filename).replace('{dt}', dt)
    filename = pathlib.Path(filename)
    # snPath = filename
    # mkDir(snPath)
    filename.mkdir(exist_ok=True, parents=True)
    return filename


def mkDir(dirpath):
    try:
        os.mkdir(dirpath)
    except OSError:
        print("Directory %s already exist" % dirpath)
    else:
        print("Successfully created the directory %s " % dirpath)


# def find_all_sn_data(unitSNumber):
#     global params_file
#     sn_found = False
#     # with open(f'{params_file}') as pf:
#     #     parameters = json.load(pf)
#
#     RH_excel_file = params_file["cells"][2]["tests"][0]["firstPrep"]["RH_Excel_file"]
#
#     wb = load_workbook(RH_excel_file)
#     ws = wb.active
#
#     for val in range(2, ws.max_row + 1):
#         if str(ws['B' + str(val)].value) == str(unitSNumber).replace(" ", ""):
#             sn_found = True
#             all_sn_data = list(ws.rows)[val - 1]  # rows start from 1, but list is zero based
#
#     if not sn_found:
#         tk.messagebox.showwarning(title="Automation", message="No matching Serial Number found in Excel")
#         find_all_sn_data(unitSNumber)
#         exit(-1)
#     else:
#         return all_sn_data


def is_float(text):
    # check for nan/infinity etc.
    if text.isalpha():
        return False
    try:
        float(text)
        return True
    except ValueError:
        return False


# def getRHprops(unitSNumber):
#     global params_file
#     # params_file = '/TesterGUI/parameters-ku.json'
#     all_sn_data = []
#     all_headlines = []
#
#     all_sn_data = find_all_sn_data(unitSNumber)
#
#     # with open(f'{params_file}') as pf:
#     #     parameters = json.load(pf)
#
#     RH_excel_file = params_file["cells"][2]["tests"][0]["firstPrep"]["RH_Excel_file"]
#
#     wb = load_workbook(RH_excel_file)
#     ws = wb.active
#
#     max_col = ws.max_column
#     all_headlines.clear()
#     for i in range(1, max_col + 1):
#         cell_obj = ws.cell(row=1, column=i)
#         all_headlines.append(cell_obj.value)
#
#     update_tpc_system_info(all_headlines, all_sn_data, unitSNumber)
#
#     data_from_RHexcel = []
#     for d in range(len(all_sn_data)):
#         data_from_RHexcel.append(all_sn_data[d].value)
#     return [all_headlines, data_from_RHexcel]


# def check_if_exist(unitSNumber):
#     import pathlib
#     import random
#     unit_path = get_unit_path(unitSNumber)
#
#     with open(f'{get_unit_path(unitSNumber)}/tpc.json', 'w') as json_file:
#         json.dump(get_params_file()['cells'][4], json_file, separators=(',', ':'))
#
#     file = pathlib.Path(unit_path, 'tpc.json')
#     if file.exists():
#         with open(f'{get_unit_path(unitSNumber)}/tpc.json') as f:
#             tpc_data = json.load(f)
#     else:
#         with open(
#                 'C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB222/TesterResults/Template/tpcnew.json') as f:
#             tpc_data = json.load(f)
#
#     save_json(unitSNumber, tpc_data)


def save_json(tpc_data, file_path):
    with open(file_path, 'w') as json_file:
        json.dump(tpc_data, json_file, separators=(',', ':'))


def save_json_indent(unitSNumber, tpc_data):
    with open(f'{get_unit_path(unitSNumber)}/tpc.json', 'w') as json_file:
        output = json.dumps(tpc_data, indent=2)
        json_file.write(collapse_json(output, indent=16))


def update_tpc_system_info(all_headlines, all_sn_data, unitSNumber):
    # check_if_exist(unitSNumber)
    with open(f'{get_unit_path(unitSNumber)}/tpc.json') as f:
        tpc_data = json.load(f)

    for i in range(len(all_headlines)):
        if all_headlines[i].lower() == "system_serial_number":
            tpc_data["cells"][0]["system info"]["system_serial_number"] = int(unitSNumber)
        if all_headlines[i].lower() == "digital_serial_number":
            tpc_data["cells"][0]["system info"]["digital_serial_number"] = all_sn_data[i].value
        if all_headlines[i].lower() == "rf_rx_serial number":
            tpc_data["cells"][0]["system info"]["rf_rx_serial_number"] = all_sn_data[i].value
        if all_headlines[i].lower() == "rf_tx_serial number":
            tpc_data["cells"][0]["system info"]["rf_tx_serial_number"] = all_sn_data[i].value
        if all_headlines[i].lower() == "rf_rx_revision":
            tpc_data["cells"][0]["system info"]["rf_rx_hw_rev"] = all_sn_data[i].value
        if all_headlines[i].lower() == "rf_tx_revision":
            tpc_data["cells"][0]["system info"]["rf_tx_hw_rev"] = all_sn_data[i].value

    save_json(tpc_data, unitSNumber)


def CheckPingAllAngles(host, n=0):
    from multiping import MultiPing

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

    for addr, rtt in responses.items():
        RTT = rtt

    if no_responses:
        # Sending pings once more, but just to those addresses that have not
        # responded, yet.
        mp.send()
        responses, no_responses = mp.receive(1)
        RTT = -1

    return RTT


def check_ping_exist(host, type='terminal'):
    from multiping import MultiPing
    # import pdb
    print(f'check_ping_exist')
    print(f'list(check_status())[5]:{list(check_status())[5]}')
    print(f'list(check_status()):{list(check_status())}')
    if type == 'terminal':
        delete_arp_entry(get_params_file()['ips']['unit_ip'])
    else:
        delete_arp_entry(get_params_file()['ips']['hub_ip'])
    no_ping = True
    mp = MultiPing([host])

    # Send the pings to those addresses
    mp.send()

    # With a 1 second timout, wait for responses (may return sooner if all
    # results are received).
    responses, no_responses = mp.receive(1)
    # pdb.set_trace()
    # no_responses = ['']
    # responses = {}
    addr = ''
    rtt = ''
    count = 0
    start_time = datetime.datetime.now()
    # while len(no_responses) != 0 and no_ping is True:
    while len(no_responses) != 0:
        print(f'len(no_responses):{len(no_responses)}')
        print(f'list(check_status()):{list(check_status())}')
        print(f'type:{type}')
        end_time = datetime.datetime.now()
        time_diff = end_time - start_time
        seconds_in_day = 24 * 60 * 60
        time_diff_arr = divmod(time_diff.days * seconds_in_day + time_diff.seconds, 60)[0]  # (minutes, seconds)
        if type == 'terminal':
            print(f'pinging terminal to check if live')
            print(f'list(check_status())[51]:{list(check_status())[5]}')
            status = int(list(check_status())[5])
            # status1 = int(list(check_status())[0])
            # status2 = int(list(check_status())[1])
            # pdb.set_trace()
            print(f'status:{status}')
            # print(f'status1:{status1}')
            # if count == 0:
            if status == 0 or time_diff_arr > 3:
                # pdb.set_trace()
                turn_ps_on(0)
                time.sleep(2)
                turn_ps_on()
                print(f'inside list(check_status()):{list(check_status())}')
                # count += 1
                print(f'count:{count}')
                start_time = datetime.datetime.now()
            # delete_arp_entry(get_params_file()['ips']['unit_ip'])
        else:
            print(f'pinging hub to check if live')
            if time_diff_arr > 3:
                reset_hub_card()
                # no_ping = False

        # Create a MultiPing object to test hosts / addresses
        mp = MultiPing([host])

        # Send the pings to those addresses
        mp.send()

        # With a 1 second timout, wait for responses (may return sooner if all
        # results are received).
        responses, no_responses = mp.receive(1)
    i = 0
    if i < 7:
        i += 1
        for addr, rtt in responses.items():
            print(f'responses{addr} got replay in {rtt}')
    print(f'after list(check_status())[5]:{list(check_status())[5]}')
    print(f'after list(check_status()):{list(check_status())}')
    # import pdb
    # pdb.set_trace()
    return [addr, rtt]


def change_tx_state(stat=0):
    # turn Tx off
    if stat == 0:
        print("turning tx off...")
        im.logger.log(logging.INFO, "turning tx off...")
        antPwrCtrl(antTyp=4, pwrMod=0)
    # turn Tx save
    elif stat == 1:
        print("turning tx save...")
        im.logger.log(logging.INFO, "turning tx save...")
        antPwrCtrl(antTyp=4, pwrMod=1)
    # turn Tx on
    elif stat == 2:
        print("turning tx on...")
        im.logger.log(logging.INFO, "turning tx on...")
        antPwrCtrl(antTyp=4, pwrMod=2)


# def change_tx_state(2):
#     # turn Tx on
#     print("turning tx on...")
#     im.logger.log(logging.INFO, "turning tx on...")
#     # all_strcks.MxFEAxiRegMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
#     # all_strcks.MxFEAxiRegMsg["addr"] = 0x17
#     # all_strcks.MxFEAxiRegMsg["data"] = 0x7
#     # sdm.send_the_message("MxFEAxiRegMsg", all_strcks.MxFEAxiRegMsg)
#     # time.sleep(0.5)
#     # antPwrCtrl(antTyp=4, pwrMod=2)
#     antPwrCtrl(antTyp=4, pwrMod=2)


def turn_rx_off():
    # turn Rx off
    print("turning rx off...")
    im.logger.log(logging.INFO, "turning rx off...")
    # all_strcks.MxFEAxiRegMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
    # all_strcks.MxFEAxiRegMsg["addr"] = 0x17
    # all_strcks.MxFEAxiRegMsg["data"] = 0x7
    # sdm.send_the_message("MxFEAxiRegMsg", all_strcks.MxFEAxiRegMsg)
    # time.sleep(0.5)
    # antPwrCtrl(antTyp=0, pwrMod=2)
    antPwrCtrl(antTyp=0, pwrMod=0)


def antPwrCtrl(antTyp=4, pwrMod=1):
    all_strcks.antPwrCtrlMsg["antType"] = antTyp
    all_strcks.antPwrCtrlMsg["pwrMode"] = pwrMod
    print("631", sdm)
    if sdm is None:
        set_sdm()
        print("634", sdm)
    print("635", sdm)
    sdm.send_the_message("antPwrCtrlMsg", all_strcks.antPwrCtrlMsg)
    time.sleep(0.5)


def open_Tx_pic():
    all_strcks.PICReadWriteMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
    all_strcks.PICReadWriteMsg["addr"] = 1
    all_strcks.PICReadWriteMsg["data"] = 0
    if sdm is None:
        set_sdm()
    sdm.send_the_message("PICReadWriteMsg", all_strcks.PICReadWriteMsg)
    time.sleep(0.5)


def gap_between_tx_cal(gap=1e6):
    val = (gap * math.pow(2, 32)) / (40 * 1e6)
    all_strcks.modemRegCommandMsg["opcode"] = all_strcks.iCD.MODEM_REGISTER
    all_strcks.modemRegCommandMsg["addr"] = int(0x50)
    all_strcks.modemRegCommandMsg["data"] = int(val)
    sdm.send_the_message("modemRegCommandMsg", all_strcks.modemRegCommandMsg)
    time.sleep(0.5)


def iq_config_stablity():
    all_strcks.modemRegCommandMsg["opcode"] = all_strcks.iCD.MODEM_REGISTER
    all_strcks.modemRegCommandMsg["addr"] = int(0x10)
    all_strcks.modemRegCommandMsg["data"] = 1
    if sdm is None:
        set_sdm()
    sdm.send_the_message("modemRegCommandMsg", all_strcks.modemRegCommandMsg)
    time.sleep(0.5)
    # alfa
    all_strcks.modemRegCommandMsg["opcode"] = all_strcks.iCD.MODEM_REGISTER
    all_strcks.modemRegCommandMsg["addr"] = int(0x11)
    all_strcks.modemRegCommandMsg["data"] = int(0xd)
    sdm.send_the_message("modemRegCommandMsg", all_strcks.modemRegCommandMsg)
    time.sleep(0.5)
    # scale
    all_strcks.modemRegCommandMsg["opcode"] = all_strcks.iCD.MODEM_REGISTER
    all_strcks.modemRegCommandMsg["addr"] = int(0x12)
    all_strcks.modemRegCommandMsg["data"] = int(0xd)
    sdm.send_the_message("modemRegCommandMsg", all_strcks.modemRegCommandMsg)
    time.sleep(0.5)


def set_TPC(tpc_indx, test_name=''):
    global productType
    if productType == "Ka":
        tpc71val = TPC_VEC[tpc_indx][0]
        tpcPIC4val = TPC_VEC[tpc_indx][1]
    elif test_name == 'tcxo':
        if productType == "Ku" and stOrDy == 'dynamic':
            tpc71val = 0x00
            tpcPIC4val = TPC_VEC_KU[tpc_indx][1]
        elif productType == "Ku" and stOrDy == 'static':
            tpc71val = 0x00
            tpcPIC4val = TPC_VEC_KU_STATIC[tpc_indx][1]
    elif test_name != 'tcxo':
        if productType == "Ku" and stOrDy == 'dynamic':
            tpc71val = TPC_VEC_KU[tpc_indx][0]
            tpcPIC4val = TPC_VEC_KU[tpc_indx][1]
        elif productType == "Ku" and stOrDy == 'static':
            tpc71val = TPC_VEC_KU_STATIC[tpc_indx][0]
            tpcPIC4val = TPC_VEC_KU_STATIC[tpc_indx][1]
    else:
        tpc71val = TPC_VEC[tpc_indx][0]
        tpcPIC4val = TPC_VEC[tpc_indx][1]
        print("no hw version was chosen...")
        print(f'tpc71val:{tpc71val}')
        print(f'tpcPIC4val:{tpcPIC4val}')
        # tpc71val = hex(tpc71val)
        # tpcPIC4val = hex(tpcPIC4val)
        print(f'hex tpc71val1:{tpc71val}')
        print(f'hex tpcPIC4val1:{tpcPIC4val}')

    print(f"tpc71val is {tpc71val} tpcPIC4val is {tpcPIC4val}")
    # send the tpc message:
    if sdm is None:
        set_sdm()
    all_strcks.PICReadWriteMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
    all_strcks.PICReadWriteMsg["addr"] = 4
    all_strcks.PICReadWriteMsg["data"] = tpcPIC4val
    sdm.send_the_message("PICReadWriteMsg", all_strcks.PICReadWriteMsg)
    time.sleep(0.2)
    all_strcks.MxFEAxiRegMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
    all_strcks.MxFEAxiRegMsg["addr"] = 0x71
    all_strcks.MxFEAxiRegMsg["data"] = tpc71val
    sdm.send_the_message("MxFEAxiRegMsg", all_strcks.MxFEAxiRegMsg)
    time.sleep(0.2)


def set_i_q(i_val=0x246f, q_val=0x246f):
    if sdm is None:
        set_sdm()
    all_strcks.MxFEAxiRegMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
    all_strcks.MxFEAxiRegMsg["addr"] = 0x6f
    all_strcks.MxFEAxiRegMsg["data"] = i_val
    sdm.send_the_message("MxFEAxiRegMsg", all_strcks.MxFEAxiRegMsg)
    time.sleep(0.2)
    all_strcks.MxFEAxiRegMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
    all_strcks.MxFEAxiRegMsg["addr"] = 0x70
    all_strcks.MxFEAxiRegMsg["data"] = q_val
    sdm.send_the_message("MxFEAxiRegMsg", all_strcks.MxFEAxiRegMsg)
    time.sleep(0.2)


def set_tpc_to_MB(tpcParamsToMB):
    if sdm is None:
        set_sdm()
    print(f"tpcParamsToMB from commFunctions is {tpcParamsToMB}")
    all_strcks.tpcToMB["temp_total"] = tpcParamsToMB[0]
    all_strcks.tpcToMB["tpc_total"] = tpcParamsToMB[1]
    all_strcks.tpcToMB["freq_total"] = tpcParamsToMB[2]
    all_strcks.tpcToMB["tpc_p1dB_1"] = tpcParamsToMB[3]
    all_strcks.tpcToMB["tpc_p1dB_2"] = tpcParamsToMB[4]
    all_strcks.tpcToMB["tpc_p1dB_3"] = tpcParamsToMB[5]
    all_strcks.tpcToMB["tpc_p1dB_4"] = tpcParamsToMB[6]
    all_strcks.tpcToMB["tpc_p1dB_5"] = tpcParamsToMB[7]
    all_strcks.tpcToMB["tpc_p1dB_6"] = tpcParamsToMB[8]
    all_strcks.tpcToMB["tpc_p1dB_7"] = tpcParamsToMB[9]
    all_strcks.tpcToMB["tpc_p1dB_8"] = tpcParamsToMB[10]
    all_strcks.tpcToMB["tpc_p1dB_9"] = tpcParamsToMB[11]
    all_strcks.tpcToMB["temp_p1dB_1"] = tpcParamsToMB[12]
    all_strcks.tpcToMB["temp_p1dB_2"] = tpcParamsToMB[13]
    all_strcks.tpcToMB["temp_p1dB_3"] = tpcParamsToMB[14]
    all_strcks.tpcToMB["temp_p1dB_4"] = tpcParamsToMB[15]
    all_strcks.tpcToMB["temp_p1dB_5"] = tpcParamsToMB[16]
    all_strcks.tpcToMB["temp_p1dB_6"] = tpcParamsToMB[17]
    all_strcks.tpcToMB["temp_p1dB_7"] = tpcParamsToMB[18]
    all_strcks.tpcToMB["temp_p1dB_8"] = tpcParamsToMB[19]
    all_strcks.tpcToMB["temp_p1dB_9"] = tpcParamsToMB[20]
    all_strcks.tpcToMB["freq_1"] = tpcParamsToMB[21]
    all_strcks.tpcToMB["freq_2"] = tpcParamsToMB[22]
    all_strcks.tpcToMB["freq_3"] = tpcParamsToMB[23]
    all_strcks.tpcToMB["freq_4"] = tpcParamsToMB[24]
    all_strcks.tpcToMB["freq_5"] = tpcParamsToMB[25]
    all_strcks.tpcToMB["freq_6"] = tpcParamsToMB[26]
    all_strcks.tpcToMB["freq_7"] = tpcParamsToMB[27]
    all_strcks.tpcToMB["freq_8"] = tpcParamsToMB[28]
    all_strcks.tpcToMB["freq_9"] = tpcParamsToMB[29]
    all_strcks.tpcToMB["slope"] = tpcParamsToMB[30]
    sdm.send_the_message("tpcToMB", all_strcks.tpcToMB)
    time.sleep(0.2)


def set_cw(val=1):
    if sdm is None:
        set_sdm()
    if val == 1:
        print("turning cw on...")
        im.logger.log(logging.INFO, "turning cw on...")
    all_strcks.MxFEAxiRegMsg["addr"] = 0x6e
    all_strcks.MxFEAxiRegMsg["data"] = val  # 0 is modem, 1 is CW
    sdm.send_the_message("MxFEAxiRegMsg", all_strcks.MxFEAxiRegMsg)
    time.sleep(0.2)


def send_reboot():
    from Tests.all_init import allInitDefinitions
    if sdm is None:
        set_sdm()
    print("sending reboot to Terminal...")
    im.logger.log(logging.INFO, "Sending reboot to Terminal...")
    allInitDefinitions.rcvD.send_the_message("sendReboot", all_strcks.sendReboot)
    time.sleep(5)


def modemSelCW(rcvC, all_strck, val=2):
    # if sdmhub is None:
    #     set_sdmhub()
    all_strck.modemRegCommandMsg["opcode"] = all_strck.iCD.MODEM_REGISTER
    all_strck.modemRegCommandMsg["cmd"] = 170
    all_strck.modemRegCommandMsg["addr"] = 5
    all_strck.modemRegCommandMsg["data"] = val  # for MODEM SGNAL value will be 1
    rcvC.send_the_message("modemRegCommandMsg", all_strck.modemRegCommandMsg)
    time.sleep(0.3)


def ConfigHubRxFreq(rcvC, all_strck, rxfreq=3098.5):
    # if sm is None:
    #     set_sm()
    all_strck.setRxFreqMsg["rxFreq"] = int(rxfreq * 1000000)
    rcvC.send_the_message("setRxFreqMsg", all_strck.setRxFreqMsg)
    time.sleep(0.3)


def ConfigHubTxFreq(rcvC, all_strck, txfreq=1521):
    # if sm is None:
    #     set_sm()
    all_strck.setTxFreqMsg["txFreq"] = txfreq * 1000000
    rcvC.send_the_message("setTxFreqMsg", all_strck.setTxFreqMsg)
    time.sleep(0.3)


def ConfigHubTxAtt(rcvC, all_strck, tx_att=45.5):
    # import pdb
    # if sm is None:
    #     set_sm()
    all_strck.setTxGainMsg["txGain"] = float(tx_att)
    # pdb.set_trace()
    rcvC.send_the_message("setTxGainMsg", all_strck.setTxGainMsg)
    # pdb.set_trace()


def config_modem_tx():
    if sdm is None:
        set_sdm()
    global hwVersion
    if hwVersion == "V2":
        all_strcks.modemConfigMsg_v2["modType"] = all_strcks.iCD.MOD_BPSK
        all_strcks.modemConfigMsg_v2["opcode"] = all_strcks.iCD.IOT_MODEM_CONFIG_TX
        all_strcks.modemConfigMsg_v2["symRate"] = 22
        all_strcks.modemConfigMsg_v2["spreadFact"] = 32
        all_strcks.modemConfigMsg_v2["preIntrvl"] = 50
        sdm.send_the_message("modemConfigMsg_v2", all_strcks.modemConfigMsg_v2)
    elif hwVersion == "V1":
        all_strcks.modemConfigMsg["opcode"] = all_strcks.iCD.IOT_MODEM_CONFIG_TX
        sdm.send_the_message("modemConfigMsg", all_strcks.modemConfigMsg)


def config_modem_rx():
    if sdm is None:
        set_sdm()
    global hwVersion
    if hwVersion == "V2":
        all_strcks.modemConfigMsg_v2["modType"] = all_strcks.iCD.MOD_BPSK
        all_strcks.modemConfigMsg_v2["opcode"] = all_strcks.iCD.IOT_MODEM_CONFIG
        all_strcks.modemConfigMsg_v2["symRate"] = 22
        all_strcks.modemConfigMsg_v2["spreadFact"] = 32
        all_strcks.modemConfigMsg_v2["preIntrvl"] = 50
        sdm.send_the_message("modemConfigMsg_v2", all_strcks.modemConfigMsg_v2)
    elif hwVersion == "V1":
        all_strcks.modemConfigMsg["opcode"] = all_strcks.iCD.IOT_MODEM_CONFIG
        sdm.send_the_message("modemConfigMsg", all_strcks.modemConfigMsg)


def config_Hub_modem_tx(rcvDH, all_strck, symRate, spreadFact):
    # if sdmhub is None:
    #     set_sdmhub()
    global hwVersion
    if hwVersion == "V2":
        all_strck.hub_modemConfigMsg_v2["modType"] = all_strck.iCD.MOD_BPSK
        all_strck.hub_modemConfigMsg_v2["symRate"] = symRate
        all_strck.hub_modemConfigMsg_v2["spreadFact"] = spreadFact
        all_strck.hub_modemConfigMsg_v2["preIntrvl"] = 50
    all_strck.hub_modemConfigMsg_v2["opcode"] = all_strck.iCD.IOT_MODEM_CONFIG_TX
    rcvDH.send_the_message("hub_modemConfigMsg_v2", all_strck.hub_modemConfigMsg_v2)


def config_Hub_modem_rx(rcvDH, all_strck, symRate, spreadFact):
    # if sdmhub is None:
    #     set_sdmhub()
    global hwVersion
    if hwVersion == "V2":
        all_strck.hub_modemConfigMsg_v2["modType"] = all_strck.iCD.MOD_BPSK
        all_strck.hub_modemConfigMsg_v2["symRate"] = symRate
        all_strck.hub_modemConfigMsg_v2["spreadFact"] = spreadFact
        all_strck.hub_modemConfigMsg_v2["preIntrvl"] = 50
    all_strck.hub_modemConfigMsg_v2["opcode"] = all_strck.iCD.IOT_MODEM_CONFIG
    rcvDH.send_the_message("hub_modemConfigMsg_v2", all_strck.hub_modemConfigMsg_v2)


# def config_tester_card(freqFrom, freqTo):
#     logging.info("configuring the tester card...")
#     print("configuring the tester card...")
#     im.logger.log(logging.INFO, "configuring the tester card...")
#     mytestercard.recover_connection()
#     mytestercard.turn_on_amp_to_sa()
#     if get_product_type() == "Ka":
#         mytestercard.config_ka_downconverter(rfFreq=freqFrom * 1e6, ifFreq=freqTo * 1e6)
#     elif get_product_type() == "Ku":
#         mytestercard.config_ku_downconverter(rfFreq=freqFrom * 1e6, ifFreq=freqTo * 1e6)
#     time.sleep(1)


def reset_freq_offset():
    if sdm is None:
        set_sdm()
    all_strcks.modemRegCommandMsg["opcode"] = all_strcks.iCD.MODEM_REGISTER
    all_strcks.modemRegCommandMsg["cmd"] = all_strcks.iCD.TX_SPI_WRITE
    all_strcks.modemRegCommandMsg["addr"] = 80  # 0x50
    all_strcks.modemRegCommandMsg["data"] = 0
    sdm.send_the_message("modemRegCommandMsg", all_strcks.modemRegCommandMsg)


def read_i():
    pass


def read_q():
    pass


def calculate_p1db(real_line):
    p1db = [0, 0]
    delta = []
    previous_real_line_point = [0, 0]
    for pout, tpc in real_line[::-1]:
        if tpc >= 1:
            pout_deltas = pout - previous_real_line_point[0]
            delta.append([pout_deltas, pout, tpc])
        previous_real_line_point = [pout, tpc]
    print(f'delta:{delta}')
    for pout_delta, pout1, tpc1 in delta:
        if abs(pout_delta) >= 0.4:
            p1db[0] = real_line[::-1][tpc1 - 1][0]
            p1db[1] = real_line[::-1][tpc1 - 1][1]
            print(f'pout_delta:{pout_delta},pout1:{pout1},tpc1:{tpc1}')
            break
    print(f'p1db:{p1db}')

    # global productType
    # p1db = []  # point, value
    # p1dbp = 100
    # p1 = p2 = 0
    # delta = []
    # ther = 0
    # ther_slope = 4
    # p1db_index = 0
    # ther_line = []  # theoretical line
    # tpc_tbl_sz = len(real_line) - 1
    # # if productType == "Ku":
    # #     tpc_tbl_sz = len(all_strcks.iCD.TPC_VEC_KU)
    # # else:
    # #     tpc_tbl_sz = 50 - 1  # len(all_strcks.iCD.TPC_VEC)
    #
    # # produce the delta array between tpc points:
    # for pout, a in real_line:
    #     p2 = p1
    #     p1 = pout
    #     delta.append(p2 - p1)
    #
    # print(f"delta is {delta}")
    #
    # for a in range(2, tpc_tbl_sz):
    #     if (abs(delta[a]) > 0.9) and (abs(delta[a + 1]) > 0.9):
    #         ther = a
    #         break
    #
    # # creating the linear theoretical line
    # for b in range(tpc_tbl_sz):
    #     ther_line.append(real_line[ther][0] - (ther + ther_slope - b))
    #
    # min_d_abs = []
    # min_d = []
    # for c in range(tpc_tbl_sz):
    #     min_d_abs.append(abs(ther_line[c] - real_line[c][0]))
    #     min_d.append(ther_line[c] - real_line[c][0])
    #
    # # find min value place in the array:
    # minmind = min(min_d_abs)
    # minmind_index = min_d_abs.index(minmind)
    # zero_crossings = np.where(np.diff(np.sign(min_d)))[0]
    #
    # while (min_d_abs[minmind_index + 1] > 0.9 and min_d_abs[minmind_index + 1] < 1.4) or minmind_index < zero_crossings[
    #     -1] - 3:
    #     min_d_abs[minmind_index] = 100
    #     min_d[minmind_index] = 100
    #     minmind = min(min_d_abs)
    #     minmind_index = min_d_abs.index(minmind)
    #
    # # looking in the real line where p1db is:
    # print("-----------looking in the real line where p1db is--------------------")
    # p1db_index = minmind_index
    # while abs(delta[p1db_index]) < 0.5:
    #     print(f"delta[p1db_index] is {delta[p1db_index]} with index {p1db_index}")
    #     p1db_index -= 1
    #
    # for r in range(p1db_index, len(delta)):
    #     if abs(delta[r]) > 0.5:
    #         print(f"---------------abs(delta[r]) {abs(delta[r])} > 0.5,"
    #               f" p1db_index_optional is {r}------ p1db_index is {p1db_index}")
    #         p1db_index = r

    # p1db.append(real_line[p1db_index][0])  # power
    # p1db.append(real_line[p1db_index][1])  # tpc_num

    print(f"found p1db {p1db}")
    return p1db


def make_a_sound():
    import winsound

    duration_of_beep = 500
    winsound.Beep(600, duration_of_beep)
    winsound.Beep(500, duration_of_beep)
    winsound.Beep(400, duration_of_beep)
    winsound.Beep(300, duration_of_beep)
    winsound.Beep(300, duration_of_beep)
    winsound.Beep(400, duration_of_beep)
    winsound.Beep(500, duration_of_beep)
    winsound.Beep(600, duration_of_beep)


def find_calib(freq):
    global params_file
    # with open(f'{params_file}') as pf:
    #     parameters = json.load(pf)
    print(f'commfunctions_params_file:{params_file} ')
    # dictionary of freq and calib:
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
        im.logger.log(logging.ERROR, f"freq {freq} couldn't find cal , should be in MHz.")


def turn_tpc_calib(stat=0):
    if sdm is None:
        set_sdm()
    time.sleep(0.8)
    all_strcks.setTpcCalibStat["data"] = stat
    sdm.send_the_message("setTpcCalibStat", all_strcks.setTpcCalibStat)
    time.sleep(0.8)


def turn_lo_calib(stat=0):
    if sdm is None:
        set_sdm()
    time.sleep(0.8)
    all_strcks.setLoCalibStat["data"] = stat
    sdm.send_the_message("setLoCalibStat", all_strcks.setLoCalibStat)
    time.sleep(0.8)


def turn_fn_calib(stat=0):
    if sdm is None:
        set_sdm()
    time.sleep(0.8)
    all_strcks.setFnPllCalib["data"] = stat
    sdm.send_the_message("setFnPllCalib", all_strcks.setFnPllCalib)
    time.sleep(0.8)


def turn_search_mode(stat=1):
    if sdm is None:
        set_sdm()
    time.sleep(0.8)
    all_strcks.dynSoftRegMsg["data"] = stat
    sdm.send_the_message("dynSoftRegMsg", all_strcks.dynSoftRegMsg)
    time.sleep(0.8)


# def find_tpc(freq=29000):
#     # with open(f'{params_file_paths}') as pf:
#     parameters = params_file
#
#     # dictionary of freq and calib:
#     if p1db_tpc_result_for_tx_cal != []:
#         tpc_results = p1db_tpc_result_for_tx_cal
#     else:
#         tpc_results = parameters["cells"][3]["general_results"]["p1db"]["tpc_result"]
#     tpc_freqs_checked = parameters["cells"][3]["general_results"]["p1db"]["freq_GHz"]
#
#     if freq / 1000 in tpc_freqs_checked:
#         for freqc in tpc_freqs_checked:
#             if freq / 1000 == freqc:
#                 return tpc_results[tpc_freqs_checked.index(freqc)]
#     else:
#         print(f"freq {freq} couldn't find tpc result.")
#         im.logger.log(logging.INFO, f"freq {freq} couldn't find tpc result.")
#         return tpc_results[-1]  # must return something


def dynamic_antenna(rxtx=4, leftright=1, freq=29000, verShift=0, horShift=0):
    if sdm is None:
        set_sdm()
    all_strcks.phaseSetDynamicMsg["rtx"] = rxtx  # Tx
    all_strcks.phaseSetDynamicMsg["freqRf"] = freq
    all_strcks.phaseSetDynamicMsg["verShift"] = verShift
    all_strcks.phaseSetDynamicMsg["horShift"] = horShift
    all_strcks.phaseSetDynamicMsg["leftRight"] = leftright
    sdm.send_the_message("phaseSetDynamicMsg", all_strcks.phaseSetDynamicMsg)
    time.sleep(0.5)


def collapse_json(text, indent=12):
    """Compacts a string of json data by collapsing whitespace after the
    specified indent level

    NOTE: will not produce correct results when indent level is not a multiple
    of the json indent level
    """
    initial = " " * indent
    out = []  # final json output
    sublevel = []  # accumulation list for sublevel entries
    pending = None  # holder for consecutive entries at exact indent level
    for line in text.splitlines():
        if line.startswith(initial):
            if line[indent] == " ":
                # found a line indented further than the indent level, so add
                # it to the sublevel list
                if pending:
                    # the first item in the sublevel will be the pending item
                    # that was the previous line in the json
                    sublevel.append(pending)
                    pending = None
                item = line.strip()
                sublevel.append(item)
                if item.endswith(","):
                    sublevel.append(" ")
            elif sublevel:
                # found a line at the exact indent level *and* we have sublevel
                # items. This means the sublevel items have come to an end
                sublevel.append(line.strip())
                out.append("".join(sublevel))
                sublevel = []
            else:
                # found a line at the exact indent level but no items indented
                # further, so possibly start a new sub-level
                if pending:
                    # if there is already a pending item, it means that
                    # consecutive entries in the json had the exact same
                    # indentation and that last pending item was not the start
                    # of a new sublevel.
                    out.append(pending)
                pending = line.rstrip()
        else:
            if pending:
                # it's possible that an item will be pending but not added to
                # the output yet, so make sure it's not forgotten.
                out.append(pending)
                pending = None
            if sublevel:
                out.append("".join(sublevel))
            out.append(line)
    return "\n".join(out)


def ctrl_relay(chNum=1, openOclose=1):
    '''
    controls the AC relay.
    :param chNum:
    :param openOclose: if openOclose == 1 - means open, openOclose == 2 - means close
    :return:
    '''
    host_ip = "192.168.1.100"
    trace = False
    my_timeout = 0.1

    pingToRelay = 0
    pingToRelay = CheckPingAllAngles(host_ip, 5)
    index_connection = 0
    while pingToRelay == -1 and index_connection < 3:
        tk.messagebox.showwarning(title="Automation", message="check connection to relay2 and press ENTER...")
        time.sleep(3)
        pingToRelay = CheckPingAllAngles(host_ip, 5)
        print(pingToRelay)
        index_connection += 1
        ctrl_relay(chNum, openOclose)

    pingToRelay = 0

    relaySock = relD.Sr201(host_ip)
    relaySock.trace = trace
    # print(f"chNum={chNum}, openOclose={openOclose}")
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
    # relaySock.do_reset("reset")
    # time.sleep(my_timeout)
    relaySock.do_status("status")
    time.sleep(my_timeout)
    # relaySock.do_config("config")
    # time.sleep(my_timeout)
    relaySock.close()


def ctrl_dynamic_relay(chNum=1, openOclose=1):
    '''
    controls the AC relay.
    :param chNum:
    :param openOclose: if openOclose == 1 - means open, openOclose == 2 - means close
    :return:
    '''
    host_ip = "192.168.1.102"
    trace = False
    my_timeout = 0.1

    pingToRelay = 0
    pingToRelay = CheckPingAllAngles(host_ip, 5)
    index_connection = 0
    while pingToRelay == -1 and index_connection < 3:
        tk.messagebox.showwarning(title="Automation", message="check connection to relay2 and press ENTER...")
        time.sleep(3)
        pingToRelay = CheckPingAllAngles(host_ip, 5)
        print(pingToRelay)
        index_connection += 1
        ctrl_dynamic_relay(chNum, openOclose)

    pingToRelay = 0
    relaySock = relD.Sr201(host_ip)
    relaySock.trace = trace

    # print(f"chNum={chNum}, openOclose={openOclose}")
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
    # relaySock.do_reset("reset")
    # time.sleep(my_timeout)
    relaySock.do_status("status")
    time.sleep(my_timeout)
    # relaySock.do_config("config")
    # time.sleep(my_timeout)
    relaySock.close()


# if __name__ == "__main__":
# connectToHubWifi()
# ping = -100
# ping = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)
# print(ping)
# change_tx_state(2)
# send_reboot()
# get_params_file()
# checkWifi()
# set_tpc_to_MB([0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0])
# turn_ps_on(1)   # 1 - on , 0 - off
# ctrl_relay(chNum=2, openOclose=1)
# time.sleep(1)
# ctrl_dynamic_relay(chNum=1, openOclose=1)
# turn_search_mode(1)
# all_manu_data = getRHprops(29200100000033)
# if 'digital board name' in all_manu_data[0]:
# print(all_manu_data[0].index('digital board name'))
#    digPNindex = all_manu_data[0].index('digital board name')
#    print(all_manu_data[1][digPNindex])
#    if '108' not in all_manu_data[1][digPNindex]:
#        print("Add MAC")

# modemSelCW()

# print("Done")

if __name__ == '__main__':
    play_text('hi this is a test')
    import pdb
    pdb.set_trace()
    turn_ps_on(0)
    # turn_ps_on()
    # turn_ps_output_on()
    # checkWifi()
    # set_sdm()
    # rcvD = ReceiveData()
    # self.rcvD.poly_and_enable_status()
    # change_tx_state(2)
    # ctrl_relay(chNum=1, openOclose=2)
    # ctrl_relay(chNum=2, openOclose=2)
    # ctrl_relay(chNum=1, openOclose=1)
    # ctrl_relay(chNum=2, openOclose=1)
    # reset_hub_card()
    # reset_tester_card()
    # time.sleep(10)
    # change_tx_state(1)
    # self.rcvD.poly_and_enable_status()
    # change_tx_state(2)

    def ping_ip(ip_address):
        num_of_trys = '6'
        result = subprocess.run(['ping', '-n', num_of_trys, ip_address], capture_output=True, text=True)
        output = result.stdout
        print(f'output:{output}')
        print(f'finish')
        if 'Reply from' in output:
            string = output.split("\n")
            print(f"string:{string}")
            print(f"time:{string[2:int(num_of_trys) + 2]}")
            print(f"time2:{string[int(num_of_trys) + 4:int(num_of_trys) + 5]}")
            return True
        else:
            return False


    ip_address = '192.168.1.5'
    if ping_ip(ip_address):
        print(f"The IP address {ip_address} is reachable.")
    else:
        print(f"The IP address {ip_address} is not reachable.")

    print('done')