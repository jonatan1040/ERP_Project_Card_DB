from Drivers.DigAtt64bit import DigAtt64

from Drivers.ExcelCtrl import *
from Drivers.Terminal.SendDataMsg import *
from Drivers.Terminal.SendMsg import *
from Drivers.Terminal.ReadEthData import *
from Drivers.Terminal.ReadEth import *
# from Drivers.Spectrum_bb60c import *
from Drivers.plotAchart import *
import pymongo      # must do in cmd win --- pip install pymongo[srv]
from pymongo.errors import ConnectionFailure
import Drivers.testerCardDriver as tstC
import tkinter as tk


MONGO_DB_PASSWORD = "MG841752!"


class allInitDefinitions():

    log = logging.getLogger('start_receiving')

    # Terminal
    # all_strck = icd_strucks()
    iCD = Drivers.Terminal.iCDs

    # from Tests.terminal_communication import TerminalDevice
    # rcvD = TerminalDevice()
    # rcvD.connect2device('192.168.1.5',8889)

    # from Tests.commFunctions import get_params_file
    # parameters = get_params_file()
    #
    # sdm = Send_The_Data()
    # # sdm_hub = Send_The_Data(get_params_file()['ips']['hub_ip'])
    # sm_hub = Send_Data()
    #
    # # ---------------------------
    # rcvD = ReceiveData()
    # rcvD.send_receive_order()

    # def get_rcvD(self, rcvD=None):
    #     return rcvD
    # ---------------------------
    # rcvDH = ReceiveHubData()
    # rcvDH.send_hub_receive_order()
    # rcvDH.send_receive_order()
    # ---------------------------

    # Excel
    me = MyExcel()
    # ws1 = me.ws  # .my_sheet
    # me.change_sheet_title(ws1, "first prep")
    # ws2 = me.create_new_sheet("imuNgps")
    # ws3 = me.create_new_sheet("TCXO cal")
    # ws4 = me.create_new_sheet("EiRP_Tx")
    # ws5 = me.create_new_sheet("p1dB")
    # ws6 = me.create_new_sheet("Tx Cal")
    # ws7 = me.create_new_sheet("EiRP_Rx")
    # ws8 = me.create_new_sheet("Rx_Gain_NF")
    # ws10 = me.create_new_sheet("voltage sweep")
    # ws9 = me.create_new_sheet("full link")

    # tester card
    mytestercard = tstC.TestCard()

    # Digital attenuator
    myAtt = DigAtt64()
    # plot
    pltC = pltAchart()

    # db
    from bb_series.examples.python.bb60c import bb60c_scpi2
    bb60c = bb60c_scpi2()

    # myclient = pymongo.MongoClient(
    #     f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester?retryWrites=true&w=majority')

    # try:
        # The ismaster command is cheap and does not require auth.

    # except ConnectionFailure:
    #     print("Server not available")
    #     im.logger.log(logging.INFO, "MongoDB - Server not available")
    #     tk.messagebox.showwarning(title="DB Error", message="MongoDB - Server not available. check LAN and start again.")
    #     exit(-1)

    # mydb = myclient["jabil_tester1"]

    # any change in this collection must come in the end
    # collection_names = ["first_prep_ambient_temp", "first_prep_current_consumption", "first_prep_excel_RH_Data", # 0-2
    #                     "first_prep_gui_textbx", "first_prep_led_status", "first_prep_pic_version", # 3-5
    #                     "first_prep_ping_stat", "first_prep_reboot_time", "first_prep_status",  # 6-8
    #                     "first_prep_temp", "first_prep_temp_changes", "full_link_DL_toTerminal",    # 9-11
    #                     "full_link_UL_toHub", "full_link_general", "general_tester_data",   # 12-14
    #                     "imu_gps_status", "p1db_results", "tcxo_cal",   # 15-17
    #                     "p1db_pwr_results", "full_link_cross_poll", "tx_calibration",   # 18-20
    #                     "gps_fix_status", "eirp_tx_general", "eirp_rx_general", # 21-23
    #                     "Rx_Working_point_results", "rx_gain_nf_results", "eirp_rx_results_dict_y_axis",    # 24-26
    #                     "eirp_rx_results_dict_x_axis", "eirp_tx_main", "eirp_tx_shift", "voltage_sweep",  # 27-30
    #                     "mac_addresses","sw_version_burned"  # 31-32
    #                     ]

    def __init__(self):
        pass


if __name__ == '__main__':
    ad = allInitDefinitions()
    print(f"the length of collection_names is: {len(ad.collection_names)}")
