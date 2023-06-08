#  =================
#  imports
# =================
# print('__file__={0:<35} | __name__={1:<20} | __package__={2:<20}'.format(__file__,__name__,str(__package__)))
import pdb
import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext
import tkinter.messagebox

from SW.burn_version_to_terminal import MongoConn
from TesterGUI.init_gui import *
import TesterGUI.tooltipModule as tt
from Tests.all_tests import *
from Drivers.ThreadWTrace import *
# from Tests.all_init import *
import TesterGUI.ConsoleUi as cu
import TesterGUI.init_gui as im
# import pkg_resources.py2_warn
# import queue
import json
from Tests.commFunctions import mongo_db, set_db_col
from Tests.commFunctions import get_db_collection_names
from Drivers.Terminal.SendMsg import Send_Data


class HiSkyTGui():
    def __init__(self):
        from Drivers.Terminal.terminalStrucks import icd_strucks
        self.tester_names_with_location2 = []
        self.debugger_testers = []
        self.production_testers = []
        self.all_params_docs = []
        self.collection_names = get_db_collection_names()
        self.db_col = mongo_db(self.collection_names[35], self.collection_names[34])
        set_db_col(self.db_col)
        self.col_db = self.db_col.get_col_db()
        # self.db_names = self.db_col.get_db_list()
        self.tester_selected = []
        self.tester_params = []
        self.var_holder = {}
        self.win = tk.Tk()
        # self.win.geometry('500x500')
        self.win.title("Tester hiSky GUI")
        self.colors = ["white", "Blue", "Gold", "Red", "peachpuff3", "magenta",
                       "misty rose", "salmom", "wheet1", "gray77", "pale green", "gold2", "orange2", "light grey"]
        self.win.configure(background=self.colors[10])
        self.entryLen = 25
        self.myPrintText = tk.StringVar()
        self.tester_names = []
        self.tester_names_with_location = []
        self.get_tester_list_from_db()
        self.create_widgets()
        self.tester_selected_name = ''
        self.all_strck = icd_strucks()

        # self.rcvDH = Send_Data()

        # from Tests.commFunctions import mongo_db
        # self.db_col = mongo_db('jabil_tester1','system_parameters')
        # self.col_db = self.db_col.get_col_db()
        # self.col_db = self.db_col.switch_to_other_col('general_tester_data')
        # pdb.set_trace()
        # for item in self.col_db:
        #     print(item)
        # self.MONGO_DB_PASSWORD = "MG841752!"
        # self.con_str = f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
        # self.myclient = pymongo.MongoClient(con_str)
        # self.mydb = self.myclient.jabil_tester1
        # self.col_name = "system_parameters"
        # self.col_db = mydb[col_name]
        # pdb.set_trace()

    def get_tester_list_from_db(self):
        # MONGO_DB_PASSWORD = "MG841752!"
        # con_str = f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
        # myclient = pymongo.MongoClient(con_str)
        # mydb = myclient.jabil_tester1
        # col_name = "system_parameters"
        # collection = mydb[col_name]
        from Tests.commFunctions import mongo_db
        # self.col_db = self.db_col.switch_to_other_col('general_tester_data')
        # self.col_db = self.db_col.change_to_another_db_and_col('testers_config','system_parameters')
        params_file_from_db = self.col_db.find({})
        # print(f"fff:{type(dict(params_file_from_db))}")
        # params_file = dict(params_file_from_db)
        for item in params_file_from_db:
            if item['_id'] != 1:
                # print(item['cells'])
                self.all_params_docs.append(dict(item))
        print(f'self.all_params_docs:{self.all_params_docs}')
        for item in self.all_params_docs:
            self.tester_names.append([item['name'], item['type']])
            self.tester_names_with_location.append(item['name'] + ' ' + item['location'])
            self.tester_names_with_location2.append(item['name'] + '-' + item['location'])
            # self.tester_params = item['cells'][0]['general_parameters']['tester_params']
            # print(f"tester_params:{self.tester_params}")
            # for item2 in self.tester_params:
            #     self.tester_names.append(item2['name'])
        print(f'self.tester_names:{self.tester_names}')
        print(f'self.tester_names_with_location:{self.tester_names_with_location}')
        # db_names = []
        # for item in self.tester_names_with_location2:
        #     print(f'item333:{item}')
        #     for val in self.db_names:
        #         print(f'val222:{val}')
        #         if val == item:
        #             self.db_col.change_to_another_db(item)
        #             collection_list = self.db_col.get_collection_list_of_db()
        #             print(f'val333:{val}')
        #             if 'general_tester_data' in collection_list:
        #                 db_names.append(val)
        # print(f'db_names:{db_names}')
        # self.col_db.update_one({'_id':1}, {"$set":{'db_names': db_names}},upsert=True)
        # pdb.set_trace()

    def create_widgets(self):
        # Change the main window icon
        self.win.iconbitmap(pathlib.Path(BASE_DIR, 'tester_prog', 'TesterGUI', 'images', 'hisky2.ico').as_posix())
        # './images/hisky2.ico'
        # C:/Users/Erezp/PycharmProjects/ERP_Project/tester_prog/TesterGUI

        style = ttk.Style()
        style.configure("BW.TFrame", background=self.colors[9])

        tabControl = ttk.Notebook(self.win)
        self.prodTab = ttk.Frame(tabControl)
        self.prodTab.configure(style="BW.TFrame")
        tabControl.add(self.prodTab, text="Tests options")
        # tt.create_ToolTip(self.prodTab, 'production tab control')
        tabControl.grid(column=0, row=4)
        tab2 = ttk.Frame(tabControl)
        # tabControl.add(tab2, text="Tab 2")

        # ---------------Create Tests frame -----------------------
        self.testsFrame = ttk.LabelFrame(self.prodTab, text='')
        self.testsFrame.grid(column=0, row=0, sticky='WE', padx=10, pady=5)
        self.prodtabRowI = 1

        self.test_type()
        self.create_test_chbxs()
        self.activate_buttons()
        self.allprintedTextToClient()

        # Add some space around each label
        for child in self.win.winfo_children():
            child.grid_configure(padx=3, pady=2)

    def pCombxChng(self, event):
        print(self.product_type.get())

    def operate_camera(self):
        # self.all_params_docs
        # self.all_params_docs[0]['cells'][3]['testers_dbs'][0]
        # list(self.tester_selected[0].keys())
        # self.tester_selected[0].keys()
        # pdb.set_trace()
        from Drivers.camera.camera import camera
        camera()

    def test_type(self):
        style = ttk.Style()
        style.configure("BW.TLabel", background=self.colors[3])

        # Creaet a container to hold labels
        self.type_frame = ttk.LabelFrame(self.win, text='Test Configuration: ')
        self.type_frame.grid(column=0, row=0, sticky=tk.W)
        # self.type_frame.configure(style="BW.TLabel")

        # ---------Test type entry
        self.type_lbl = ttk.Label(self.type_frame, text="Test Type: ", font=("Tahoma", 12))
        self.type_lbl.grid(column=0, row=1, sticky=tk.W)
        self.testType = tk.StringVar(value='system')
        self.testTypeEntry = ttk.Entry(self.type_frame, width=self.entryLen,
                                       textvariable=self.testType)
        self.testTypeEntry.grid(column=1, row=1, sticky=tk.W)
        tt.create_ToolTip(self.testTypeEntry, 'What is the test type: system, tx, rx, etc.')

        self.show_debugger = tk.IntVar()
        self.show_debuggercheck = tk.Checkbutton(self.type_frame, text="Show Debug Testers"
                                                 , variable=self.show_debugger, command=self.toggle_show_debugger)
        self.show_debuggercheck.deselect()
        # self.show_debuggercheck.select()
        self.show_debuggercheck.configure(state='normal')
        self.show_debuggercheck.grid(column=2, row=1, sticky=tk.W)

        # ---------Tester name entry
        self.tester_lbl = ttk.Label(self.type_frame, text="Tester Name: ", font=("Tahoma", 12))
        self.tester_lbl.grid(column=0, row=2, sticky=tk.W)
        # self.testerName = tk.StringVar(value='tester1')
        # self.testerNameEntry = ttk.Entry(self.type_frame, width=self.entryLen,
        #                                  textvariable=self.testerName)
        # self.testerNameEntry.grid(column=1, row=2, sticky=tk.W)
        # tt.create_ToolTip(self.testerNameEntry, 'What is the tester box number.')

        for item in self.tester_names:
            print(f'444:{item[1]}')
            if item[1] != 'debug':
                self.production_testers.append(item)
            else:
                self.debugger_testers.append(item)

        self.tester_names = self.production_testers + self.debugger_testers
        # pdb.set_trace()
        print(f'self.tester_names22:{self.tester_names}')
        for i, tester_name_arr in enumerate(self.tester_names):
            #     print(tester_name)
            # self.tester_name_var['%s'][f'{tester_name}']
            # self.var_holder = {f'tester_name_var_key{i}':tester_name}
            print(f"tester_name2:{tester_name_arr[0]}")
            print(f'i:{i}')
            print(f'type(i):{type(i)}')
            print(f'tester_name_arr[1]:{tester_name_arr[1]}')
            # h=i
            if tester_name_arr[1] != 'debug':
                print(f'tester_name_arr[1]2:{tester_name_arr[1]}')
                self.var_holder[f'{tester_name_arr[0]}'] = tk.IntVar()
                self.Choose_all1check = tk.Checkbutton(self.type_frame, text=tester_name_arr[0],
                                                       variable=self.var_holder[f'{tester_name_arr[0]}'],
                                                       command=self.set_tester_config)
                self.Choose_all1check.deselect()
                # print(f'self.all_params_docs:{self.all_params_docs}')
                # for item in self.all_params_docs:
                #     print(f'item:{item}')
                #     if tester_name == item['name'] and item['type'] == 'debugger':
                #         self.Choose_all1check.grid_forget()
                #         # pdb.set_trace()
                #         self.last_production_index.append(i)
                #     else:
                #         # self.Choose_all1check.configure(state='disabled')
                #         self.Choose_all1check.grid(column=i + 1, row=2, sticky=tk.W)
                # if tester_name_arr[1] != 'debugger':
                self.Choose_all1check.grid(column=i + 1, row=2, sticky=tk.W)
                # self.last_production_index=i
            # else:
            #     self.debugger_arr.append(tester_name_arr[0])
            # print(f"self.var_holder[f'{tester_name_arr[0]}']2222:{self.var_holder[f'{tester_name_arr[0]}']}")
        # print(f"self.var_holder3333:{self.var_holder}")

        # ---------unit serial number entry
        self.sn_lbl = ttk.Label(self.type_frame, text="Unit Serial Number: ", font=("Tahoma", 12))
        self.sn_lbl.grid(column=0, row=3, sticky=tk.W)
        self.unitSnumber = tk.StringVar()
        self.serialNumEntry = ttk.Entry(self.type_frame, width=self.entryLen,
                                        textvariable=self.unitSnumber)
        self.serialNumEntry.grid(column=1, row=3, sticky=tk.W)
        # self.unitSnumber.set('29500000000005')
        # self.unitSnumber.set('29200100000086')
        # self.unitSnumber.set('29500000000890')
        # self.unitSnumber.set('29500000000876')
        textbox = ttk.Entry(self.serialNumEntry, textvariable=self.unitSnumber)
        textbox.pack()
        tt.create_ToolTip(self.serialNumEntry, 'Scan/Insert Unit Serial Number from Barcode')

        # ------------ product choose combobox
        self.type_lbl = ttk.Label(self.type_frame, text="Tester type : ", font=("Tahoma", 12))
        self.type_lbl.grid(column=0, row=4, sticky=tk.W)
        self.stOrDy = tk.StringVar()
        self.type_cmbx = ttk.Combobox(self.type_frame, width=14, textvariable=self.stOrDy
                                      , state='readonly')
        self.type_cmbx['values'] = ("dynamic", "static")
        self.type_cmbx.grid_forget()
        self.type_cmbx.current(0)
        tt.create_ToolTip(self.type_cmbx, 'What is the Terminal type.')

        # ------------ product choose combobox
        self.product_type_lbl = ttk.Label(self.type_frame, text="Tester product : ", font=("Tahoma", 12))
        self.product_type_lbl.grid_forget()
        self.product_type = tk.StringVar()
        self.product_type_cmbx = ttk.Combobox(self.type_frame, width=14, textvariable=self.product_type
                                              , state='readonly')
        self.product_type_cmbx['values'] = ("Ku", "Ka")
        self.product_type_cmbx.grid_forget()
        self.product_type_cmbx.current(0)
        # self.product_type_cmbx.bind("<<ComboboxSelected>>", self.pCombxChng)
        tt.create_ToolTip(self.product_type_cmbx, 'What is the Terminal type.')

        # ------------ HW version choose combobox
        self.hw_version_lbl = ttk.Label(self.type_frame, text="HW version : ", font=("Tahoma", 12))
        self.hw_version_lbl.grid_forget()
        self.hw_version = tk.StringVar()
        self.hw_version_cmbx = ttk.Combobox(self.type_frame, width=14, textvariable=self.hw_version
                                            , state='readonly')
        self.hw_version_cmbx['values'] = ("V2", "V1")
        self.hw_version_cmbx.grid_forget()
        self.hw_version_cmbx.current(0)
        tt.create_ToolTip(self.hw_version_cmbx, 'What is the HW version.')

        # ---------------------- camera button ---------------------
        # pdb.set_trace()
        # cameraImg = tk.PhotoImage(
        #     file=pathlib.Path(BASE_DIR, 'tester_prog', 'Drivers', 'camera', 'cameras.png').as_posix())
        # # cameraImg = tk.PhotoImage(file=pathlib.Path(BASE_DIR, 'tester_prog', 'bb_series', 'examples', 'python', '0.png').as_posix())
        # cameraImg1 = cameraImg.subsample(2, 2)
        # self.camera_button = ttk.Button(self.type_frame, text="Take SN Photo",
        #                                 image=cameraImg1,
        #                                 command=lambda: self.operate_camera())
        # # bg='light grey',
        # # style='my.TButton')
        # self.camera_button.grid(column=2, row=4, ipady=5, ipadx=5, padx=5, pady=5, sticky=tk.W)
        # self.camera_button.image = cameraImg1

    def create_db_doc_id(self):
        from Tests.commFunctions import set_id_for_db_doc, get_tester_db_name
        # pdb.set_trace()
        col = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[14])
        print(f'create_db_doc_id:{col}')
        res = list(col.find())
        if not len(res):
            set_id_for_db_doc(1)
        else:
            set_id_for_db_doc(col.find().sort('_id', pymongo.DESCENDING).limit(1)[0]['_id'] + 1)

    def create_test_chbxs(self):
        # -------- checkboxes of all tests to choose from:
        # ------------Choose all ---------
        self.Choose_all = tk.IntVar()
        Choose_allcheck = tk.Checkbutton(self.testsFrame, text="Choose all"
                                         , variable=self.Choose_all, command=self.select_all_tests)
        Choose_allcheck.deselect()
        Choose_allcheck.configure(state='disabled')
        Choose_allcheck.grid(column=1, row=0, sticky=tk.W)

        self.isjabil = tk.IntVar()
        isjabilcheck = tk.Checkbutton(self.testsFrame, text="Jabil Location"
                                      , variable=self.isjabil)
        isjabilcheck.deselect()
        # isjabilcheck.select()
        isjabilcheck.configure(state='disabled')
        isjabilcheck.grid(column=2, row=0, sticky=tk.W)

        ttk.Label(self.testsFrame, text="-------------General: --------------").grid(column=1, row=self.prodtabRowI,
                                                                                     sticky=tk.W)
        tk.Label(self.testsFrame, text="-------------Test Status: ----------").grid(column=1, row=self.prodtabRowI,
                                                                                    sticky=tk.W)
        # ------------Test 1 ---------
        self.prodtabRowI += 1
        self.firstprep = tk.IntVar()
        Test1check = tk.Checkbutton(self.testsFrame, text="Check Ethernet/Wifi connection+sw ver+PICregs"
                                    , variable=self.firstprep)
        # Test1check.select()
        Test1check.deselect()
        Test1check.configure(state='disabled')
        Test1check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.firstprepStatus = tk.StringVar()
        self.firstPrepLbl = tk.Label(self.testsFrame, textvariable=self.firstprepStatus)
        self.firstPrepLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.firstprepStatus.set('N/A')

        # ------------Test 2 ---------
        self.prodtabRowI += 1
        self.imuGps = tk.IntVar()
        Test2check = tk.Checkbutton(self.testsFrame, text="IMU test"
                                    , variable=self.imuGps)
        Test2check.deselect()
        # Test2check.select()
        Test2check.configure(state='disabled')
        Test2check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        self.imuGpsStatus = tk.StringVar()
        self.imuGpsLbl = tk.Label(self.testsFrame, textvariable=self.imuGpsStatus)
        self.imuGpsLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.imuGpsStatus.set('N/A')
        # ------------Test 3 ---------
        self.prodtabRowI += 1
        self.TcxoCal = tk.IntVar()
        Test3check = tk.Checkbutton(self.testsFrame, text="TCXO calibration test"
                                    , variable=self.TcxoCal)
        # Test3check.select()
        Test3check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        Test3check.deselect()
        # Test3check.select()
        Test3check.configure(state='disabled')
        self.TcxoCalStatus = tk.StringVar()
        self.tcxoCalLbl = tk.Label(self.testsFrame, textvariable=self.TcxoCalStatus)
        self.tcxoCalLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.TcxoCalStatus.set('N/A')
        # ------------Test 4 ---------
        self.prodtabRowI += 1
        self.EirpTx = tk.IntVar()
        Test4check = tk.Checkbutton(self.testsFrame, text="EIRP Tx test"
                                    , variable=self.EirpTx)
        # Test4check.select()
        Test4check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        Test4check.deselect()
        # Test4check.select()
        Test4check.configure(state='disabled')
        self.EirpTxtatus = tk.StringVar()
        self.eirpTxLbl = tk.Label(self.testsFrame, textvariable=self.EirpTxtatus)
        self.eirpTxLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.EirpTxtatus.set('N/A')
        # ------------Test 5 ---------
        self.prodtabRowI += 1
        self.p1dB = tk.IntVar()
        Test5check = tk.Checkbutton(self.testsFrame, text="p1dB test"
                                    , variable=self.p1dB)
        Test5check.deselect()
        # Test5check.select()
        Test5check.configure(state='disabled')
        Test5check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.p1dBStatus = tk.StringVar()
        self.p1dbLbl = tk.Label(self.testsFrame, textvariable=self.p1dBStatus)
        self.p1dbLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.p1dBStatus.set('N/A')
        # ------------Test 6 ---------
        self.prodtabRowI += 1
        self.TxCal = tk.IntVar()
        Test6check = tk.Checkbutton(self.testsFrame, text="Tx Calibration test"
                                    , variable=self.TxCal)
        Test6check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        # Test6check.select()
        Test6check.deselect()
        Test6check.configure(state='disabled')
        self.TxCalStatus = tk.StringVar()
        self.txCalLbl = tk.Label(self.testsFrame, textvariable=self.TxCalStatus)
        self.txCalLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.TxCalStatus.set('N/A')
        # ------------Test 7 ---------
        self.prodtabRowI += 1
        self.EirpRx = tk.IntVar()
        Test7check = tk.Checkbutton(self.testsFrame, text="EIRP Rx test"
                                    , variable=self.EirpRx)
        # Test7check.select()
        Test7check.deselect()
        Test7check.configure(state='disabled')
        Test7check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.EirpRxStatus = tk.StringVar()
        self.eirpRxLbl = tk.Label(self.testsFrame, textvariable=self.EirpRxStatus)
        self.eirpRxLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.EirpRxStatus.set('N/A')
        # ------------Test 8 ---------
        self.prodtabRowI += 1
        self.RxGainNF = tk.IntVar()
        Test8check = tk.Checkbutton(self.testsFrame, text="Rx Gain and NF test"
                                    , variable=self.RxGainNF)
        # Test8check.select()
        Test8check.deselect()
        Test8check.configure(state='disabled')
        Test8check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.RxGainNFStatus = tk.StringVar()
        self.rxGainNFLbl = tk.Label(self.testsFrame, textvariable=self.RxGainNFStatus)
        self.rxGainNFLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.RxGainNFStatus.set('N/A')
        # ------------Test Gps fix ---------
        self.prodtabRowI += 1
        self.gps_fix = tk.IntVar()
        TestGpscheck = tk.Checkbutton(self.testsFrame, text="Gps fix"
                                      , variable=self.gps_fix)
        TestGpscheck.deselect()
        # TestGpscheck.select()
        TestGpscheck.configure(state='disabled')
        TestGpscheck.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.gpsfixStatus = tk.StringVar()
        self.gpsFixLbl = tk.Label(self.testsFrame, textvariable=self.gpsfixStatus)
        self.gpsFixLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.gpsfixStatus.set('N/A')

        # ------------Test Voltage Sweep ---------
        self.prodtabRowI += 1
        self.voltage_sweep = tk.IntVar()
        self.TestVoltagecheck = tk.Checkbutton(self.testsFrame, text="Voltage sweep"
                                               , variable=self.voltage_sweep)
        # self.TestVoltagecheck.select()
        self.TestVoltagecheck.deselect()
        self.TestVoltagecheck.configure(state='disabled')
        self.TestVoltagecheck.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        self.voltageSweepStatus = tk.StringVar()
        self.voltageSweepLbl = tk.Label(self.testsFrame, textvariable=self.voltageSweepStatus)
        self.voltageSweepLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.voltageSweepStatus.set('N/A')

        # ------------Test Down link ---------------------------------------------
        self.prodtabRowI += 1
        self.down_link = tk.IntVar()
        downcheck = tk.Checkbutton(self.testsFrame, text="Down Link"
                                   , variable=self.down_link)
        downcheck.deselect()
        # downcheck.select()
        downcheck.configure(state='disabled')
        downcheck.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.down_linkStatus = tk.StringVar()
        self.downLinkLbl = tk.Label(self.testsFrame, textvariable=self.down_linkStatus)
        self.downLinkLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.down_linkStatus.set('N/A')
        # ------------Test up link ---------------------------------------------
        self.prodtabRowI += 1
        self.up_link = tk.IntVar()
        upcheck = tk.Checkbutton(self.testsFrame, text="Up Link"
                                 , variable=self.up_link)
        upcheck.deselect()
        # upcheck.select()
        upcheck.configure(state='disabled')
        upcheck.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.up_linkStatus = tk.StringVar()
        self.upLinkLbl = tk.Label(self.testsFrame, textvariable=self.up_linkStatus)
        self.upLinkLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.up_linkStatus.set('N/A')

        # --------------Test logs_and_burnning---------------------------------------------------
        self.prodtabRowI += 1
        self.logs_and_burnning = tk.IntVar()
        logs_and_burnning_check = tk.Checkbutton(self.testsFrame, text="logs_and_burnning"
                                                 , variable=self.logs_and_burnning)
        # Test1check.select()
        logs_and_burnning_check.deselect()
        logs_and_burnning_check.configure(state='disabled')
        logs_and_burnning_check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.logs_and_burnning_status = tk.StringVar()
        self.logs_and_burnning_lbl = tk.Label(self.testsFrame, textvariable=self.logs_and_burnning_status)
        self.logs_and_burnning_lbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.logs_and_burnning_status.set('N/A')

        # ------------------ result summary -------------------------
        self.prodtabRowI += 1
        self.passFailGen = tk.StringVar()
        tk.Label(self.testsFrame, text="General result : ", bg=self.colors[4]).grid(column=1,
                                                                                    row=self.prodtabRowI,
                                                                                    sticky=tk.W)
        self.generalResLbl = tk.Label(self.testsFrame, textvariable=self.passFailGen)
        self.generalResLbl.grid(column=2, row=self.prodtabRowI, sticky=tk.W)
        self.passFailGen.set('N/A')

    def allprintedTextToClient(self):
        # ---------------Create print frame -----------------------
        self.console_frame = ttk.LabelFrame(self.prodTab, text='System Messages : ')
        self.console_frame.grid(column=1, row=0, sticky='WE', padx=10, pady=5)

        self.console = cu.ConsoleUi(self.console_frame)

    def updateTextArea(self, msg):
        self.text_area.configure(state='normal')
        self.text_area.insert(tk.INSERT, msg + '\n')
        # self.text_area.configure(state='disabled')
        # Autoscroll to the bottom
        self.text_area.yview(tk.END)

    def toggle_show_debugger(self):
        show_debugger = self.show_debugger.get()
        print(f'here:{show_debugger}')
        print(f'here:{type(show_debugger)}')
        # print(f'self.last_production_index:{self.last_production_index}')
        print(f'self.tester_names:{self.tester_names}')
        print(f'reversed(list(enumerate(self.tester_names))):{reversed(list(enumerate(self.tester_names)))}')
        if show_debugger == 1:
            for i, val in enumerate(self.tester_names):
                if val[1] == 'debug':
                    print('here')
                    self.var_holder[f'{val[0]}'] = tk.IntVar()
                    print(f"self.var_holder[f'{val[0]}']:{self.var_holder[f'{val[0]}']}")
                    print(f'val[0]:{val[0]}')
                    print(f'self.var_holder:{self.var_holder}')
                    self.Choose_allcheck = tk.Checkbutton(self.type_frame, text=val[0],
                                                           variable=self.var_holder[f'{val[0]}'],
                                                           command=self.set_tester_config)
                    self.Choose_all2check.deselect()
                    self.Choose_all2check.grid(column=i + 1, row=2, sticky=tk.W)
        else:
            for i, val in reversed(list(enumerate(self.tester_names))):
                if val[1] == 'debug':
                    print(f'val:{val}')
                    print(f'i:{i}')
                    # pdb.set_trace()
                    self.Choose_all2check.destroy() # .grid_forget()

    def toggle_input_fields_chbxs(self):
        print(f'len(self.tester_selected):{len(self.tester_selected)}')
        if len(self.tester_selected) > 0:
            from Tests.commFunctions import get_params_file
            params = get_params_file()
            # params['product_type']
            # params['hardware_version']
            # params['stORdy']
            self.type_lbl.grid(column=0, row=4, sticky=tk.W)
            self.type_cmbx.grid(column=1, row=4, sticky=tk.W)
            self.type_cmbx.set(params['stORdy'])
            self.type_cmbx.configure(state='disabled')
            self.product_type_lbl.grid(column=0, row=5, sticky=tk.W)
            self.product_type_cmbx.grid(column=1, row=5, sticky=tk.W)
            self.product_type_cmbx.set(params['product_type'])
            self.product_type_cmbx.configure(state='disabled')
            self.hw_version_lbl.grid(column=0, row=6, sticky=tk.W)
            self.hw_version_cmbx.grid(column=1, row=6, sticky=tk.W)
            self.hw_version_cmbx.set(params['hardware_version'])
            self.hw_version_cmbx.configure(state='disabled')
        else:
            self.type_lbl.grid_remove()
            self.type_cmbx.grid_remove()
            self.product_type_lbl.grid_remove()
            self.product_type_cmbx.grid_remove()
            self.hw_version_lbl.grid_remove()
            self.hw_version_cmbx.grid_remove()

    def set_tester_config(self):
        from Tests.commFunctions import set_tester_db_name
        self.Choose_all.set(0)
        self.select_all_tests()
        self.tester_selected = []
        real_tests_var = {'choose_all': self.Choose_all, 'isjabil': self.isjabil, 'firstprep': self.firstprep,
                          'imugps': self.imuGps, 'tcxocal': self.TcxoCal, 'eirptx': self.EirpTx, 'p1dB': self.p1dB,
                          'txcal': self.TxCal, 'eirprx': self.EirpRx, 'rxgainnf': self.RxGainNF,
                          'gps_fix': self.gps_fix, 'voltage_sweep': self.voltage_sweep, 'down_link': self.down_link,
                          'up_link': self.up_link, 'logs_and_burnning': self.logs_and_burnning}
        print(f"self.var_holder4444:{self.var_holder}")
        for k, v in self.var_holder.items():
            print(f'k:{k},v:{v}')
            print(f"self.var_holder[f'tester_name_var_key']111:{v.get()}")
            if v.get() == 1:
                self.tester_selected.append({k: v})
                print(f'self.tester_selected{self.tester_selected}')
        # if len(testers_selected) == 1:
        # for item in self.tester_params['tester_config']:
        if len(self.tester_selected) == 1:
            print(f'self.tester_selected2:{self.tester_selected}')
            for item in self.tester_selected:
                for i in item:
                    print(i)
                    for k in self.all_params_docs:
                        if i == k['name']:
                            # print(f'here', self.all_params_docs[0]['cells'][3]['testers_dbs'][0][k])
                            self.tester_db_name = k['name'] + '-' + k['location']
                            set_tester_db_name(self.tester_db_name)
                    # pdb.set_trace()
            # a=self.tester_selected[0].keys()
            # self.all_params_docs[0]['cells'][3]['testers_dbs'][0]
            # b=list(a)
            #
            # pdb.set_trace()
            for k, v in enumerate(self.tester_selected[0]):
                self.tester_selected_name = v
                print(f'vvvvv:{v}')
            # if self.tester_params['name']==self.tester_selected[0]:
            for tests_config in self.all_params_docs:
                if tests_config['name'] == self.tester_selected_name:
                    print(f"tests_config['tester_config']:{tests_config['tester_config']}")
                    print(f"tests_config['tester_config']222:{tests_config}")
                    from Tests.commFunctions import set_params_file
                    set_params_file(tests_config)
                    for k, v in tests_config['tester_config'].items():
                        print(f'k:{k},v:{v}')
                        for k1, v1 in real_tests_var.items():
                            if k == k1:
                                # print(f'inside k:{k},inside v:{v}')
                                print(f'k1:{k1},v1:{v1}')
                                real_tests_var[k1].set(v)
                                # pdb.set_trace()
                    self.start_test.configure(state='active')  # Enable the button.
            print(f'real_tests_var:{real_tests_var}')
            self.toggle_input_fields_chbxs()
            # pdb.set_trace()
        else:
            for k, v in self.var_holder.items():
                self.var_holder[f'{k}'].set(0)
            self.Choose_all.set(0)
            self.select_all_tests()
            self.tester_selected = []
            # self.isjabil.set(1)
            self.toggle_input_fields_chbxs()
            # self.isjabil.set(0)
            self.start_test.configure(state='disabled')  # Enable the button.
            tkinter.messagebox.showwarning(title="Automation", message="choose only one tester name")
            from Tests.commFunctions import set_params_file
            set_params_file({})
            return
        from Tests.commFunctions import get_params_file
        print(f'params file is:{get_params_file()}')
        # pdb.set_trace()

    def select_all_tests(self):
        if self.Choose_all.get():
            self.firstprep.set(1)
            self.imuGps.set(1)
            self.TcxoCal.set(1)
            self.EirpTx.set(1)
            self.p1dB.set(1)
            self.TxCal.set(1)
            self.EirpRx.set(1)
            self.RxGainNF.set(1)
            self.gps_fix.set(1)
            self.voltage_sweep.set(1)
            self.down_link.set(1)
            self.up_link.set(1)
            self.logs_and_burnning.set(1)
        else:
            self.firstprep.set(0)
            self.imuGps.set(0)
            self.TcxoCal.set(0)
            self.EirpTx.set(0)
            self.p1dB.set(0)
            self.TxCal.set(0)
            self.EirpRx.set(0)
            self.RxGainNF.set(0)
            self.gps_fix.set(0)
            self.voltage_sweep.set(0)
            self.down_link.set(0)
            self.up_link.set(0)
            self.logs_and_burnning.set(0)

    def activate_buttons(self):
        s = ttk.Style()
        s.configure('my.TButton', font=('tahoma', 14))
        # ---------------------- start the test btn ---------------------
        playImg = tk.PhotoImage(
            file=pathlib.Path(BASE_DIR, 'tester_prog', 'TesterGUI', 'images', 'play2image.png').as_posix())
        tImg1 = playImg.subsample(2, 2)
        self.prodtabRowI += 1
        self.start_test = ttk.Button(self.testsFrame, text="Start the test !",
                                     image=tImg1,
                                     command=self.start_test_click,
                                     style='my.TButton')
        self.start_test.grid(column=1, row=self.prodtabRowI, ipady=5, ipadx=5,
                             padx=5, pady=5, sticky=tk.W)
        self.start_test.image = tImg1
        # self.start_test.configure(state='disabled')

        # ---------------------- stop the test btn ---------------------
        stopImg = tk.PhotoImage(
            file=pathlib.Path(BASE_DIR, 'tester_prog', 'TesterGUI', 'images', 'stop1image.png').as_posix())
        tImg2 = stopImg.subsample(2, 2)
        self.stop_test = ttk.Button(self.testsFrame, text="Stop the test !",
                                    image=tImg2,
                                    command=self.stop_test_click,
                                    style='my.TButton')
        self.stop_test.grid(column=2, row=self.prodtabRowI, ipady=5, ipadx=5,
                            padx=5, pady=5, sticky=tk.W)
        self.stop_test.image = tImg2

    def start_test_click(self):
        # everything that has .get() is if the checkbox/input field was checked or not,
        # all others are the text labels of the field
        from Tests.commFunctions import set_serial_number, set_product_type, set_hw_version, set_static_or_dynamic, \
            set_params_file, get_product_type, get_hw_version, get_static_or_dynamic, turn_ps_on
        set_serial_number(self.unitSnumber.get())
        self.start_test.configure(state='disabled')

        self.create_db_doc_id()
        from Tests.commFunctions import get_id_for_db_doc
        print(f'id is:{get_id_for_db_doc()}')

        # selected_tester = []
        # for i, v in enumerate(self.tester_names):
        #     # print(f"i,v:{v},{self.var_holder[f'tester_name_var_key{i}'].get()}")
        #     print(f"value:{self.var_holder[f'tester_name_var_key{i}'].get()} and tester name is : {v}")
        #     if self.var_holder[f'tester_name_var_key{i}'].get() == 1:
        #         print(f'v:{v}')
        #         selected_tester.append(v)
        # if len(selected_tester) == 1:
        #     # ---------Tester name entry
        #     self.testerName = tk.StringVar(value=selected_tester[0])
        #     self.testerNameEntry = ttk.Entry(self.type_frame, width=self.entryLen,
        #                                      textvariable=self.testerName)
        #     print(f'self.testerName:{self.testerName}')
        # if len(self.tester_selected_name) == 1:
        # ---------Tester name entry
        # keys = [k for k, v in self.tester_selected[0].items()][0]
        print(f'keys:{self.tester_selected_name}')
        self.testerName = tk.StringVar(value=self.tester_selected_name)
        self.testerNameEntry = ttk.Entry(self.type_frame, width=self.entryLen,
                                         textvariable=self.testerName)
        print(f'self.testerName:{self.testerName}')

        # # save relevent DBs for dashboard app
        # col_name = self.collection_names[34]
        # self.col_db = self.db_col.change_to_another_db_and_col(self.collection_names[35], col_name)
        # db_names_exist_in_db = self.col_db.count_documents({'_id':1})
        # # for item in db_names:
        # #     print(f'item:{item}')
        # print(f'db_names_exist_in_db:{db_names_exist_in_db}')
        # # pdb.set_trace()
        # # db_names = []
        # # if db_names_exist_in_db == 0:
        # db_names = ['jabil_tester1']
        # for item in self.tester_names_with_location2:
        #     print(f'item333:{item}')
        #     for val in self.db_names:
        #         print(f'val222:{val}')
        #         if val == item:
        #             self.db_col.change_to_another_db(item)
        #             collection_list = self.db_col.get_collection_list_of_db()
        #             print(f'val333:{val}')
        #             if 'general_tester_data' in collection_list:
        #                 db_names.append(val)
        # print(f'db_names:{db_names}')
        # self.col_db.update_one({'_id': 1}, {"$set": {'db_names': db_names}}, upsert=True)
        # elif db_names_exist_in_db == 1:
        #     existing_db_names = self.col_db.find({'_id': 1})
        #     existing_db_name = ''
        #     for item in existing_db_names:
        #         print(f'item:{item}')
        #         existing_db_name = item
        #     print(f'd:{existing_db_name}')
        #     db_names = existing_db_name['db_names']
        #     print(f'db_names:{db_names}')
        #     for item in self.tester_names_with_location2:
        #         print(f'item333:{item}')
        #         for val in self.db_names:
        #             print(f'val222:{val}')
        #             if val == item and val not in existing_db_name['db_names']:
        #                 self.db_col.change_to_another_db(item)
        #                 collection_list = self.db_col.get_collection_list_of_db()
        #                 print(f'val333:{val}')
        #                 if 'general_tester_data' in collection_list:
        #                     db_names.append(val)
        #     print(f'db_names:{db_names}')
        #     self.col_db.update_one({'_id': 1}, {"$set": {'db_names': db_names}}, upsert=True)
        # else:
        #     print('there is more then one db_names doc in db,only one doc of db_names allowed in db')
        # pdb.set_trace()

        # get params from db
        # JabilEcos = ''
        if self.isjabil.get():
            from Tests.commFunctions import GetParamsFromTerminal
            # set HW version + product type + stOrDy from jabil xml + get correct parma file from db
            GetParamsFromTerminal(self.testerName.get().lower().lower())
        else:
            from Tests.commFunctions import get_params_file
            set_product_type(self.product_type.get())
            set_hw_version(self.hw_version.get(), self.isjabil.get())
            set_static_or_dynamic(self.stOrDy.get())
            # get the params file from db
            # set_params_file()
            # set_params_path(self.testerName.get().lower())

        turn_ps_on()
        time.sleep(2)
        from Tests.commFunctions import check_ping_exist, get_params_file
        check_ping_exist(get_params_file()['ips']['unit_ip'])
        # time.sleep(60)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        product_type = get_product_type()
        hw_version = get_hw_version()
        st_or_dy = get_static_or_dynamic()
        from Tests.commFunctions import set_base_dir, get_params_file
        print(f"get_params_file(): {get_params_file()}")
        print(f'BASE DIR:{BASE_DIR}')
        set_base_dir(BASE_DIR)

        from Tests.terminal_communication import TerminalDevice
        from Tests.hub_communication import ReceiveHubData, ReceiveCatlainaData
        self.rcvD = TerminalDevice(self.all_strck,'192.168.1.5', 8889)
        self.rcvDH = ReceiveHubData(self.all_strck)
        self.rcvC = ReceiveCatlainaData(self.all_strck)

        # change params in mtd2 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        from Tests.commFunctions import get_params_file, get_serial_number, base_dir, turn_ps_on
        from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        db3.upload_mtd_file_to_mongo()
        db3.download_mtd_file_to_mongo()
        self.tpc_slope = get_params_file()["tests"][4]["p1db"]["tpc_slope"]
        kwargs = {'system_sn': get_serial_number(), 'mac_address': '0', 'digital_serial_number': '0',
                  'rf_rx_serial_number': '0',
                  'rf_tx_serial_number': '0', 'rf_rx_hw_rev': '0', 'rf_tx_hw_rev': '0', 'dac_val': 0,
                  'rx_freq_offset': 0.0, 'tx_offset_invert': 0, 'ambient': 25.0, 'slope': self.tpc_slope, 'RFtemp': 0,
                  'digital': 0
            , 'total_tpc': 57, 'total_temps': 1, 'total_freqs': 3}
        db3.change_mtd2_file(**kwargs)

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
            im.logger.log(logging.ERROR, "burn mtd1 failed")

        print(f"rebooting terminal after mtd2 burn")
        im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
        from Drivers.PowerSuplyGPD import check_status
        # turn_ps_on(0)
        # check_status()
        # pdb.set_trace()
        # time.sleep(2)
        # check_status()
        # pdb.set_trace()
        # turn_ps_on()
        # check_status()
        # pdb.set_trace()
        # time.sleep(60)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        # pdb.set_trace()
        # ecos check
        # if self.isjabil.get():
        #     from ecos.create_and_compare_ecos import CreateJabilEcos
        #     from Tests.commFunctions import get_ecos_results
        #     # check jabil eco against hisky eco
        #     JabilEcos = CreateJabilEcos()
        #     JabilEcos.create_jabil_eco_and_compare_with_hisky()
        #     ecos_results = get_ecos_results()
        #     print(f'ecos_results:{ecos_results}')
        #     # pdb.set_trace()

        guiInputs = [self.firstprep.get(), self.imuGps.get(), self.TcxoCal.get(),  # 0-2
                     self.EirpTx.get(), self.p1dB.get(), self.TxCal.get(), self.EirpRx.get(),  # 3-6
                     self.RxGainNF.get(), self.down_link.get(), self.gps_fix.get(),  # 7-9
                     self.testType.get(), self.testerName.get().lower(), product_type, st_or_dy,  # 10-13
                     self.firstprepStatus, self.imuGpsStatus, self.TcxoCalStatus, self.EirpTxtatus,  # 14-17
                     self.p1dBStatus, self.TxCalStatus, self.EirpRxStatus, self.RxGainNFStatus,  # 18-21
                     self.down_linkStatus, self.gpsfixStatus, self.passFailGen,  # 22-24
                     self.testType, self.testerName, self.unitSnumber, product_type,  # 25-28
                     self.firstPrepLbl, self.imuGpsLbl, self.tcxoCalLbl, self.eirpTxLbl,  # 29-32
                     self.p1dbLbl, self.txCalLbl, self.eirpRxLbl, self.rxGainNFLbl, self.gpsFixLbl,  # 33-37
                     self.downLinkLbl, self.generalResLbl, self.voltageSweepLbl, self.voltageSweepStatus,  # 38-41
                     self.voltage_sweep.get(), hw_version, self.isjabil.get(), self.up_linkStatus, self.upLinkLbl, # 42-46
                     self.up_link.get(), self.logs_and_burnning.get(), self.logs_and_burnning_status,self.logs_and_burnning_lbl  # 47-50
                     ]

        # add test results to general_tester_data
        from Tests.commFunctions import get_id_for_db_doc, get_db_collection_names
        myquery = {"_id": get_id_for_db_doc()}
        # self.col_name = "general_tester_data"
        # self.collection_names = get_db_collection_names()
        col_name = self.collection_names[14]
        self.col_db = self.db_col.change_to_another_db_and_col(self.tester_db_name, col_name)
        # self.col_db = mydb[col_name]
        newvalues = {"$set": {'test_choosen': {'firstprep': self.firstprep.get(), 'imu': self.imuGps.get(),
                                               'tcxo': self.TcxoCal.get(), 'eirp_tx': self.EirpTx.get(),
                                               'p1db': self.p1dB.get(), 'tx_calibration': self.TxCal.get(),
                                               'eirp_rx': self.EirpRx.get(), 'rx_gain_nf': self.RxGainNF.get(),
                                               'gps': self.gps_fix.get(), 'voltage_sweep': self.voltage_sweep.get(),
                                               'down_link': self.down_link.get(), 'up_link': self.up_link.get(),
                                               'logs_and_burnning': self.logs_and_burnning.get()}}}
        self.col_db.update_one(myquery, newvalues)

        if len(self.unitSnumber.get()) < 14:
            tkinter.messagebox.showwarning(title="Automation", message="unit SN in not long enough.")
            return

        # from Tests.terminal_communication import TerminalDevice
        # from Drivers.Terminal.terminalStrucks import icd_strucks
        # self.all_strck = icd_strucks()
        # self.rcvD = TerminalDevice(self.all_strck)
        self.rcvD.connect2device()
        self.rcvDH.hub_connect_socket('192.168.1.35', 8889)
        self.rcvDH.hub_send_receive_order()
        # self.rcvC.catalina_connect_socket('192.168.1.35', 8888)
        # self.rcvC.catalina_send_receive_order()
        from Tests.commFunctions import ConfigHubTxAtt, config_Hub_modem_tx
        # pdb.set_trace()
        from Drivers.Terminal.SendDataMsg import Send_The_Data
        # sm = Send_Data()
        # sdm = Send_The_Data()
        # ConfigHubTxAtt(self.rcvC,self.all_strck, float(50))
        # config_Hub_modem_tx(self.rcvDH,self.all_strck)
        # ConfigHubTxFreq(self.rcvC,self.hub_tx)
        # pdb.set_trace()
        # self.rcvDH.open_hub_socket()
        # self.rcvDH.disconnect()
        self.my_all_test = all_tests(self)
        self.sTT = thread_with_trace(target=self.my_all_test.activateAll,
                                     args=guiInputs,
                                     daemon=True)
        self.sTT.start()
        # self.start_test.state(["disabled"])  # Enable the button.

    def stop_test_click(self, tests_failed=[], tests_passed=[], the_title='Warning message',
                        the_message='Stop button was pressed - stop and close test runs'):
        im.logger.log(logging.INFO, the_message)
        print(the_message)
        if len(tests_failed) > 0:
            the_message += '\nfailed tests:\n'
            for test in tests_failed:
                the_message += test + '\n'
            the_message += '\npassed tests:\n'
            for test in tests_passed:
                the_message += test + '\n'
            tkinter.messagebox.showinfo(title=the_title, message=the_message)
        else:
            the_message += '\npassed tests:\n'
            for test in tests_passed:
                the_message += test + '\n'
            tkinter.messagebox.showinfo(title=the_title, message=the_message)

        # the_title1 = 'Warning message'
        # the_message1 = 'Wait for tester to finish all processes (mtd2 burn)'
        # tkinter.messagebox.showinfo(title=the_title1, message=the_message1)

        # # change mtd1
        # # change params in mtd1 file
        # from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        # from Tests.commFunctions import base_dir, turn_ps_on, get_params_file
        # from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        #
        # mtd_to_burn = "1"
        # extention_type = get_params_file()["paths"]["mtd1_extention"]
        # db1 = MongoConn_mtd(mtd_to_burn, extention_type)
        # db1.upload_mtd_file_to_mongo()
        # db1.download_mtd_file_to_mongo()
        # kwargs = {'password': 'p', 'ssid': 's', 'b': 'b', 'version': 'v', 'udp_rx': 'udprx', 'udp_tx': 'udptx'
        #     , 'i': 'i', 'i_val': '0', 'gps_lat': 'gpslat', 'gps_long': 'gpslong', 'gps_alt': 'gpsalt', 'fms': 'fms'
        #     , 'fms_gpspeed': 'fms-gpspeed'}
        # db1.change_mtd1_file(**kwargs)
        #
        # # pdb.set_trace()
        # # burn mtd1 file to terminal
        # file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        # file_name = str(file_name).replace('{num}', mtd_to_burn)
        # download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        # file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        # try:
        #     # self.me.saveMtdFile(file_location)
        #     burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
        #     print('mtd1 was changed and burn to terminal')
        #     im.logger.log(logging.INFO, "mtd1 was changed and burn to terminal")
        # except:
        #     print("burn mtd1 failed")
        #     im.logger.log(logging.ERROR, "burn mtd1 failed")
        #
        # # reboot after mtd file burn
        # print(f"rebooting terminal after mtd1 burn")
        # im.logger.log(logging.INFO, "rebooting terminal after mtd1 burn")
        # turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        # time.sleep(30)
        # time.sleep(10)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        # # change mtd2
        # # change params in mtd2 file
        # mtd_to_burn = "2"
        # extention_type = get_params_file()["paths"]["mtd2_extention"]
        # db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        # db3.upload_mtd_file_to_mongo()
        # db3.download_mtd_file_to_mongo()
        # kwargs = {'rx_freq_offset': 0.0, "tpc_num_p1db": [10, 10, 10]}
        # db3.change_mtd2_file(**kwargs)
        # # pdb.set_trace()
        #
        # # burn mtd2 file to terminal
        # file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        # file_name = str(file_name).replace('{num}', mtd_to_burn)
        # download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        # file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        # try:
        #     burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
        #     print('mtd2 was changed and burn to terminal')
        #     im.logger.log(logging.INFO, "mtd2 was changed and burn to terminal")
        # except:
        #     print("burn mtd2 failed")
        #     im.logger.log(logging.ERROR, "burn mtd2 failed")
        #
        # # reboot after mtd file burn
        # print(f"rebooting terminal after mtd1 and mtd2 burn")
        # im.logger.log(logging.INFO, "rebooting terminal after mtd1 and mtd2 burn")
        # turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        # # time.sleep(18)
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # # pdb.set_trace()

        # is_test_stoped = tkinter.messagebox.askyesno(title='Restart GUI', message='Do you want to restart GUI?')
        # print(f"is_test_stoped:{is_test_stoped}")
        # if is_test_stoped:
        # the_title2 = 'Warning message'
        # the_message2 = 'Tester finished all processes, Thanks'
        # tkinter.messagebox.showinfo(title=the_title2, message=the_message2)
        from Tests.commFunctions import turn_ps_on
        turn_ps_on(0)
        time.sleep(2)
        self.win.destroy()
        # tgui = HiSkyTGui()
        # tgui.win.mainloop()
        # else:
        #     self.win.destroy()


# ======================
# Start GUI
# ======================

# create gui base dir
import pathlib

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
# print(f"this is BASE DIR:{BASE_DIR}")
# print(f"this is BASE DIR2:{pathlib.Path(BASE_DIR)}")
# create an instance of the class
if __name__ == '__main__':
    Tgui = HiSkyTGui()

    # use instance variable to call mainloop via win
    Tgui.win.mainloop()
