from tkinter import ttk
import tkinter.messagebox

from Drivers.testerCardDriver import TestCard
from TesterGUI.init_gui import *
import TesterGUI.tooltipModule as tt
from Tests.all_tests import *
from Drivers.ThreadWTrace import *
import TesterGUI.ConsoleUi as cu
from Tests.commFunctions import set_id_for_db_doc, get_tester_db_name, mongo_db, set_db_col, set_params_file, \
    set_tester_db_name, get_db_collection_names, set_serial_number, get_product_type, get_hw_version, \
    get_static_or_dynamic, turn_ps_on, get_id_for_db_doc, \
    get_params_file, get_serial_number, set_file_debugger, set_base_dir, check_ping_exist, GetParamsFromTerminal, \
    set_testercard, saveMtdFile, set_sn_input, change_tester_can_run, set_tester_type, reset_check_ping_ext_count, \
    set_is_sau, set_is_16x16, set_is_manufacturer, set_tester_selected_name, set_all_params_doc, ctrl_relay, \
    set_mongo_crad
from Tests.terminal_communication import TerminalDevice
from Tests.hub_communication import ReceiveHubData, ReceiveCatlainaData
from aws.get_mongodb_cradentials_from_aws import GetMongoCredentialsFromAws
from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
import logging
from datetime import datetime
import pdb
from Drivers.Terminal.terminalStrucks import icd_strucks
from Drivers.camera.camera import camera
import time


class HiSkyTGui():
    def __init__(self):
        self.check_vars = []
        self.tester_names_with_location2 = []
        self.debugger_testers = []
        self.production_testers = []
        self.all_params_docs = []
        # connect to aws and get mongo db cradentials
        aws_mongo_crad = GetMongoCredentialsFromAws()
        mongo_uri, mongo_password = aws_mongo_crad.get_mongo_credentials()
        set_mongo_crad(mongo_uri, mongo_password)
        self.collection_names = get_db_collection_names()
        self.db_col = mongo_db(self.collection_names[35], self.collection_names[34])
        set_db_col(self.db_col)
        self.col_db = self.db_col.get_col_db()
        self.tester_selected = []
        self.tester_params = []
        self.var_holder = {}
        self.win = tk.Tk()
        self.win.title("Tester hiSky GUI")
        self.colors = ["white", "Blue", "Gold", "Red", "peachpuff3", "magenta",  # 0-5
                       "misty rose", "salmom", "wheet1", "gray77", "pale green", "gold2", "orange2", "light grey",
                       "#add8e6"]  # 6-14
        self.win.configure(background=self.colors[14])
        self.entryLen = 20
        self.myPrintText = tk.StringVar()
        self.tester_names = []
        self.tester_names_with_location = []
        self.get_tester_list_from_db()
        self.create_widgets()
        self.tester_selected_name = ''
        self.all_strck = icd_strucks()
        self.prodction_tester_doc = ''

    def get_tester_list_from_db(self):
        params_file_from_db = self.col_db.find({})
        for item in params_file_from_db:
            if item['_id'] != 1:
                self.all_params_docs.append(dict(item))
        print(f'self.all_params_docs:{self.all_params_docs}')
        print(f'self.all_params_docs type:{type(self.all_params_docs)}')
        reordered_list = sorted(self.all_params_docs, key=lambda x: x['gui_order_number'])
        self.all_params_docs = reordered_list
        for item in self.all_params_docs:
            self.tester_names.append([item['name'], item['type']])
            self.tester_names_with_location.append(item['name'] + ' ' + item['location'])
            self.tester_names_with_location2.append(item['name'] + '-' + item['location'])
        print(f'self.tester_names:{self.tester_names}')
        print(f'self.tester_names_with_location:{self.tester_names_with_location}')

    def create_widgets(self):
        # Change the main window icon
        self.win.iconbitmap(pathlib.Path(BASE_DIR, 'tester_prog', 'TesterGUI', 'images', 'hisky2.ico').as_posix())
        style = ttk.Style()
        style.configure("BW.TFrame", background=self.colors[9], font=("Helvetica", 12))
        self.prodtabRowI = 1

        # Create the main window
        self.win.grid_rowconfigure(0, weight=1)
        self.win.grid_columnconfigure(0, weight=1)

        # # Create a Notebook
        self.main_frame = ttk.Frame(self.win)
        self.main_frame.pack(fill="both", expand=True)

        self.upper_frame = ttk.Frame(self.main_frame)
        self.upper_frame.pack(fill="both", expand=True)

        # self.checkbox_frame2 = ttk.Frame(self.checkbox_frame)
        # self.checkbox_frame2.pack(fside="right", ill="both", expand=True)

        # self.checkbox_frame3 = ttk.Frame(self.checkbox_frame)
        # self.checkbox_frame3.pack(side="left", fill="both", expand=True)
        #
        # self.checkbox_frame4 = ttk.Frame(self.checkbox_frame)
        # self.checkbox_frame4.pack(side="left", fill="both", expand=True)

        self.lower_frame = ttk.Frame(self.main_frame)
        self.lower_frame.pack(fill="both", expand=True)

        # Create the first frame within the parent frame
        self.frame1 = ttk.Frame(self.lower_frame)
        self.frame1.pack(side="left", fill="both", expand=True)

        # Create the second frame within the parent frame
        self.frame2 = ttk.Frame(self.lower_frame)
        self.frame2.pack(side="right", fill="both", expand=True)

        # Add widgets to frame1
        self.prodTab = tk.Label(self.frame1, text="")
        self.prodTab.pack()

        # self.prodTab2 = tk.Label(self.checkbox_frame2, text="")
        # self.prodTab2.pack()

        # self.prodTab3 = tk.Label(self.checkbox_frame3, text="")
        # self.prodTab3.pack()
        #
        # self.prodTab4 = tk.Label(self.checkbox_frame4, text="")
        # self.prodTab4.pack()

        self.test_type()
        self.create_test_chbxs()
        self.activate_buttons()
        self.allprintedTextToClient()

    def pCombxChng(self, event):
        print(self.product_type.get())

    def operate_camera(self):
        # self.all_params_docs
        # self.all_params_docs[0]['cells'][3]['testers_dbs'][0]
        # list(self.tester_selected[0].keys())
        # self.tester_selected[0].keys()
        # pdb.set_trace()
        camera()

    def test_type(self):
        style = ttk.Style()
        style.configure("BW.TLabel", background=self.colors[3])

        self.frame3 = ttk.Frame(self.upper_frame)
        self.frame3.pack(fill="both", expand=True)

        self.frame4 = ttk.Frame(self.frame3)
        self.frame4.pack(side="left", fill="both", expand=True)

        self.type_lbl = ttk.Label(self.frame4, text="Test Type: ", font=("Helvetica", 12))
        self.type_lbl.grid(column=1, row=0)
        self.testType = tk.StringVar(value='system')
        self.testTypeEntry = ttk.Entry(self.frame4, width=self.entryLen,
                                       textvariable=self.testType)
        self.testTypeEntry.grid(column=2, row=0)
        tt.create_ToolTip(self.testTypeEntry, 'What is the test type: system, tx, rx, etc.')

        # ---------Test show debugger
        self.frame5 = ttk.Frame(self.frame3)
        self.frame5.pack(side="right", fill="both", expand=True)
        self.show_debugger = tk.IntVar()
        self.show_debuggercheck = tk.Checkbutton(self.frame4, text="Show Debug Testers"
                                                 , variable=self.show_debugger, command=self.toggle_show_debugger)
        self.show_debuggercheck.deselect()
        self.show_debuggercheck.configure(state='normal')
        self.show_debuggercheck.grid(column=3, row=0)

        # ---------Tester name entry
        self.frame6 = ttk.Frame(self.upper_frame)
        self.frame6.pack(fill="both", expand=True)
        self.tester_lbl = ttk.Label(self.frame6, text="Tester Name: ", font=("Helvetica", 12))
        self.tester_lbl.grid(column=0, row=0)

        for item in self.tester_names:
            print(f'444:{item[1]}')
            if item[1] != 'debug':
                self.production_testers.append(item)
            else:
                self.debugger_testers.append(item)

        self.tester_names = self.production_testers + self.debugger_testers
        print(f'self.tester_names22:{self.tester_names}')
        for i, tester_name_arr in enumerate(self.tester_names):
            print(f"tester_name2:{tester_name_arr[0]}")
            print(f'i:{i}')
            print(f'type(i):{type(i)}')
            print(f'tester_name_arr[1]:{tester_name_arr[1]}')
            if tester_name_arr[1] != 'debug':
                print(f'tester_name_arr[1]2:{tester_name_arr[1]}')
                self.var_holder[f'{tester_name_arr[0]}'] = tk.IntVar()
                self.Choose_all1check = tk.Checkbutton(self.frame6, text=tester_name_arr[0],
                                                       variable=self.var_holder[f'{tester_name_arr[0]}'],
                                                       command=self.set_tester_config)
                self.Choose_all1check.deselect()
                self.Choose_all1check.grid(column=i + 1, row=0)

        # ---------unit serial number entry
        self.frame7 = ttk.Frame(self.upper_frame)
        self.frame7.pack(fill="both", expand=True)
        self.sn_lbl = ttk.Label(self.frame7, text="Unit Serial Number: ", font=("Helvetica", 12))
        self.sn_lbl.grid(column=0, row=0)
        self.unitSnumber = tk.StringVar()
        self.serialNumEntry = ttk.Entry(self.frame7, width=self.entryLen,
                                        textvariable=self.unitSnumber)
        self.serialNumEntry.grid(column=1, row=0)

        self.unitSnumber.set('29500000005779')

        def validate_input(event):
            input_text = textbox.get()
            if len(input_text) == 4 or len(input_text) == 14:
                set_sn_input(True)
                if change_tester_can_run():
                    self.start_test.configure(state='active')
            else:
                set_sn_input(False)
                if not change_tester_can_run():
                    self.start_test.configure(state='disabled')

        textbox = ttk.Entry(self.serialNumEntry, textvariable=self.unitSnumber)
        textbox.grid(column=1, row=3, sticky=tk.W)
        textbox.bind("<KeyRelease>", validate_input)
        tt.create_ToolTip(self.serialNumEntry, 'Scan/Insert Unit Serial Number from Barcode')

        # ------------ product choose combobox
        self.frame8 = ttk.Frame(self.upper_frame)
        self.frame8.pack(fill="both", expand=True)
        self.type_lbl = ttk.Label(self.frame8, text="Tester type: ", font=("Helvetica", 12))
        self.type_lbl.grid(column=0, row=0)
        self.stOrDy = tk.StringVar()
        self.type_cmbx = ttk.Combobox(self.frame8, width=14, textvariable=self.stOrDy
                                      , state='readonly')
        self.type_cmbx['values'] = ("dynamic", "static")
        self.type_cmbx.grid(column=1, row=0)
        # self.type_cmbx.grid_forget()
        self.type_cmbx.configure(state='disabled')
        # self.type_cmbx.current(0)
        self.type_cmbx.set("")

        tt.create_ToolTip(self.type_cmbx, 'What is the Terminal type.')

        # ------------ product choose combobox
        self.frame9 = ttk.Frame(self.upper_frame)
        self.frame9.pack(fill="both", expand=True)
        self.product_type_lbl = ttk.Label(self.frame9, text="Tester product: ", font=("Helvetica", 12))
        # self.product_type_lbl.grid_forget()
        self.product_type_lbl.grid(column=0, row=0)
        self.product_type = tk.StringVar()
        self.product_type_cmbx = ttk.Combobox(self.frame9, width=14, textvariable=self.product_type
                                              , state='readonly')
        self.product_type_cmbx['values'] = ("Ku", "Ka")
        # self.product_type_cmbx.grid_forget()
        self.product_type_cmbx.configure(state='disabled')
        self.product_type_cmbx.grid(column=1, row=0)
        # self.product_type_cmbx.current(1)
        self.product_type_cmbx.set("")
        tt.create_ToolTip(self.product_type_cmbx, 'What is the Terminal type.')

        # ------------ HW version choose combobox
        self.frame10 = ttk.Frame(self.upper_frame)
        self.frame10.pack(fill="both", expand=True)
        self.hw_version_lbl = ttk.Label(self.frame10, text="HW version : ", font=("Helvetica", 12))
        self.hw_version_lbl.grid(column=0, row=0)
        # self.hw_version_lbl.grid_forget()
        self.hw_version = tk.StringVar()
        self.hw_version_cmbx = ttk.Combobox(self.frame10, width=14, textvariable=self.hw_version
                                            , state='readonly')
        self.hw_version_cmbx['values'] = ("V2", "V1")
        self.hw_version_cmbx.grid(column=1, row=0)
        # self.hw_version_cmbx.grid_forget()
        self.hw_version_cmbx.configure(state='disabled')
        # self.hw_version_cmbx.current(0)
        self.hw_version_cmbx.set("")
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
        col = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[14])
        print(f'create_db_doc_id:{col}')
        if col.count_documents({}) == 0:  # Count documents with an empty query
            set_id_for_db_doc(1)
        else:
            set_id_for_db_doc(col.find().sort('_id', pymongo.DESCENDING).limit(1)[0]['_id'] + 1)

    def create_test_chbxs(self):

        self.checkbox_frame = ttk.Frame(self.upper_frame)
        self.checkbox_frame.pack(fill="both", expand=True)

        self.checkbox_frame1 = ttk.Frame(self.checkbox_frame)
        self.checkbox_frame1.pack(side="left", fill="both", expand=True)

        # Add widgets to frame1
        # self.prodTab1 = tk.Label(self.checkbox_frame1, text="")
        # self.prodTab1.pack()

        # -------- checkboxes of all tests to choose from:
        # ------------Choose all ---------
        self.Choose_all = tk.IntVar()
        Choose_allcheck = tk.Checkbutton(self.checkbox_frame1, text="Choose all"
                                         , variable=self.Choose_all, command=self.select_all_tests)
        Choose_allcheck.deselect()
        Choose_allcheck.configure(state='disabled')
        Choose_allcheck.grid(column=1, row=0, sticky=tk.W)

        # ------------is jabil checkbox ---------
        self.isjabil = tk.IntVar()
        self.isjabilcheck = tk.Checkbutton(self.checkbox_frame1, text="Jabil Location"
                                           , variable=self.isjabil)
        self.isjabilcheck.deselect()
        # self.isjabilcheck.select()
        self.isjabilcheck.configure(state='disabled')
        self.isjabilcheck.grid(column=2, row=0, sticky=tk.W)
        # ------------is sau checkbox ---------
        self.issau = tk.IntVar()
        self.issaucheck = tk.Checkbutton(self.checkbox_frame1, text="is SAU"
                                         , variable=self.issau)
        self.issaucheck.deselect()
        # self.issaucheck.select()
        self.issaucheck.configure(state='disabled')
        # self.issaucheck.grid(column=3, row=0, sticky=tk.W)

        # ------------is 16x16 checkbox ---------
        self.is16x16 = tk.IntVar()
        self.is16x16check = tk.Checkbutton(self.checkbox_frame1, text="is 16x16"
                                           , variable=self.is16x16)
        self.is16x16check.deselect()
        # self.is16x16check.select()
        self.is16x16check.configure(state='disabled')
        # self.is16x16check.grid(column=4, row=0, sticky=tk.W)

        # ------------is manufacturercheck checkbox ---------
        self.ismanufacturer = tk.IntVar()
        self.ismanufacturercheck = tk.Checkbutton(self.checkbox_frame1, text="is manufacturer"
                                                  , variable=self.ismanufacturer)
        self.ismanufacturercheck.deselect()
        # self.ismanufacturercheck.select()
        self.ismanufacturercheck.configure(state='disabled')
        # self.ismanufacturercheck.grid(column=4, row=0, sticky=tk.W)

        ttk.Label(self.prodTab, text="-------------General: --------------").grid(column=1, row=self.prodtabRowI,
                                                                                  sticky=tk.W)
        tk.Label(self.prodTab, text="-------------Test Status: ----------").grid(column=2, row=self.prodtabRowI,
                                                                                 sticky=tk.W)
        # ------------Test 1 ---------
        self.prodtabRowI += 1
        self.firstprep = tk.IntVar()
        Test1check = tk.Checkbutton(self.prodTab, text="Check Ethernet/Wifi connection+sw ver+PICregs"
                                    , variable=self.firstprep)
        Test1check.deselect()
        Test1check.configure(state='disabled')
        Test1check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.firstprepStatus = tk.StringVar()
        self.firstPrepLbl = tk.Label(self.prodTab, textvariable=self.firstprepStatus)
        self.firstPrepLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.firstprepStatus.set('N/A')

        # ------------Test 2 ---------
        self.prodtabRowI += 1
        self.imuGps = tk.IntVar()
        Test2check = tk.Checkbutton(self.prodTab, text="IMU test"
                                    , variable=self.imuGps)
        Test2check.deselect()
        Test2check.configure(state='disabled')
        Test2check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        self.imuGpsStatus = tk.StringVar()
        self.imuGpsLbl = tk.Label(self.prodTab, textvariable=self.imuGpsStatus)
        self.imuGpsLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.imuGpsStatus.set('N/A')

        # ------------Test Voltage Sweep ---------
        self.prodtabRowI += 1
        self.voltage_sweep = tk.IntVar()
        self.TestVoltagecheck = tk.Checkbutton(self.prodTab, text="Voltage sweep"
                                               , variable=self.voltage_sweep)
        self.TestVoltagecheck.deselect()
        self.TestVoltagecheck.configure(state='disabled')
        self.TestVoltagecheck.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        self.voltageSweepStatus = tk.StringVar()
        self.voltageSweepLbl = tk.Label(self.prodTab, textvariable=self.voltageSweepStatus)
        self.voltageSweepLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.voltageSweepStatus.set('N/A')

        # ------------Test 3 ---------
        self.prodtabRowI += 1
        self.TcxoCal = tk.IntVar()
        Test3check = tk.Checkbutton(self.prodTab, text="TCXO calibration test"
                                    , variable=self.TcxoCal)
        Test3check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        Test3check.deselect()
        Test3check.configure(state='disabled')
        self.TcxoCalStatus = tk.StringVar()
        self.tcxoCalLbl = tk.Label(self.prodTab, textvariable=self.TcxoCalStatus)
        self.tcxoCalLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.TcxoCalStatus.set('N/A')
        # ------------Test 4 ---------
        self.prodtabRowI += 1
        self.EirpTx = tk.IntVar()
        Test4check = tk.Checkbutton(self.prodTab, text="EIRP Tx test"
                                    , variable=self.EirpTx)
        Test4check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        Test4check.deselect()
        Test4check.configure(state='disabled')
        self.EirpTxtatus = tk.StringVar()
        self.eirpTxLbl = tk.Label(self.prodTab, textvariable=self.EirpTxtatus)
        self.eirpTxLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.EirpTxtatus.set('N/A')
        # ------------Test 4.5 ---------
        self.prodtabRowI += 1
        self.oscillation = tk.IntVar()
        oscillation = tk.Checkbutton(self.prodTab, text="Oscillation test"
                                     , variable=self.oscillation)
        oscillation.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        oscillation.deselect()
        oscillation.configure(state='disabled')
        self.oscillationStatus = tk.StringVar()
        self.oscillationLbl = tk.Label(self.prodTab, textvariable=self.oscillationStatus)
        self.oscillationLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.oscillationStatus.set('N/A')
        # ------------Test 5 ---------
        self.prodtabRowI += 1
        self.p1dB = tk.IntVar()
        Test5check = tk.Checkbutton(self.prodTab, text="p1dB test"
                                    , variable=self.p1dB)
        Test5check.deselect()
        Test5check.configure(state='disabled')
        Test5check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.p1dBStatus = tk.StringVar()
        self.p1dbLbl = tk.Label(self.prodTab, textvariable=self.p1dBStatus)
        self.p1dbLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.p1dBStatus.set('N/A')
        # ------------Test 6 ---------
        self.prodtabRowI += 1
        self.TxCal = tk.IntVar()
        Test6check = tk.Checkbutton(self.prodTab, text="Tx Calibration test"
                                    , variable=self.TxCal)
        Test6check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)
        Test6check.deselect()
        Test6check.configure(state='disabled')
        self.TxCalStatus = tk.StringVar()
        self.txCalLbl = tk.Label(self.prodTab, textvariable=self.TxCalStatus)
        self.txCalLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.TxCalStatus.set('N/A')
        # ------------Test 7 ---------
        self.prodtabRowI += 1
        self.EirpRx = tk.IntVar()
        Test7check = tk.Checkbutton(self.prodTab, text="EIRP Rx test"
                                    , variable=self.EirpRx)
        Test7check.deselect()
        Test7check.configure(state='disabled')
        Test7check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.EirpRxStatus = tk.StringVar()
        self.eirpRxLbl = tk.Label(self.prodTab, textvariable=self.EirpRxStatus)
        self.eirpRxLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.EirpRxStatus.set('N/A')
        # ------------Test 8 ---------
        self.prodtabRowI += 1
        self.RxGainNF = tk.IntVar()
        Test8check = tk.Checkbutton(self.prodTab, text="Rx Gain and NF test"
                                    , variable=self.RxGainNF)
        Test8check.deselect()
        Test8check.configure(state='disabled')
        Test8check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.RxGainNFStatus = tk.StringVar()
        self.rxGainNFLbl = tk.Label(self.prodTab, textvariable=self.RxGainNFStatus)
        self.rxGainNFLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.RxGainNFStatus.set('N/A')
        # ------------Test Gps fix ---------
        self.prodtabRowI += 1
        self.gps_fix = tk.IntVar()
        TestGpscheck = tk.Checkbutton(self.prodTab, text="Gps fix"
                                      , variable=self.gps_fix)
        TestGpscheck.deselect()
        TestGpscheck.configure(state='disabled')
        TestGpscheck.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.gpsfixStatus = tk.StringVar()
        self.gpsFixLbl = tk.Label(self.prodTab, textvariable=self.gpsfixStatus)
        self.gpsFixLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.gpsfixStatus.set('N/A')

        # ------------Test Down link ---------------------------------------------
        self.prodtabRowI += 1
        self.down_link = tk.IntVar()
        downcheck = tk.Checkbutton(self.prodTab, text="Down Link"
                                   , variable=self.down_link)
        downcheck.deselect()
        downcheck.configure(state='disabled')
        downcheck.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.down_linkStatus = tk.StringVar()
        self.downLinkLbl = tk.Label(self.prodTab, textvariable=self.down_linkStatus)
        self.downLinkLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.down_linkStatus.set('N/A')

        # ------------Test Catalina ---------------------------------------------
        self.prodtabRowI += 1
        self.catalina = tk.IntVar()
        catalina = tk.Checkbutton(self.prodTab, text="Catalina"
                                  , variable=self.catalina)
        catalina.deselect()
        catalina.configure(state='disabled')
        catalina.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.catalinaStatus = tk.StringVar()
        self.catalinaLbl = tk.Label(self.prodTab, textvariable=self.catalinaStatus)
        self.catalinaLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.catalinaStatus.set('N/A')

        # ------------Test up link ---------------------------------------------
        self.prodtabRowI += 1
        self.up_link = tk.IntVar()
        upcheck = tk.Checkbutton(self.prodTab, text="Up Link"
                                 , variable=self.up_link)
        upcheck.deselect()
        upcheck.configure(state='disabled')
        upcheck.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.up_linkStatus = tk.StringVar()
        self.upLinkLbl = tk.Label(self.prodTab, textvariable=self.up_linkStatus)
        self.upLinkLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.up_linkStatus.set('N/A')

        # --------------Test logs_and_burnning---------------------------------------------------
        self.prodtabRowI += 1
        self.logs_and_burnning = tk.IntVar()
        logs_and_burnning_check = tk.Checkbutton(self.prodTab, text="logs_and_burnning"
                                                 , variable=self.logs_and_burnning)
        logs_and_burnning_check.deselect()
        logs_and_burnning_check.configure(state='disabled')
        logs_and_burnning_check.grid(column=1, row=self.prodtabRowI, sticky=tk.W)

        self.logs_and_burnning_status = tk.StringVar()
        self.logs_and_burnning_lbl = tk.Label(self.prodTab, textvariable=self.logs_and_burnning_status)
        self.logs_and_burnning_lbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.logs_and_burnning_status.set('N/A')

        # ------------------ result summary -------------------------
        self.prodtabRowI += 1
        self.passFailGen = tk.StringVar()
        tk.Label(self.prodTab, text="General result : ", bg=self.colors[4]).grid(column=1,
                                                                                 row=self.prodtabRowI,
                                                                                 sticky=tk.W)
        self.generalResLbl = tk.Label(self.prodTab, textvariable=self.passFailGen)
        self.generalResLbl.grid(column=2, row=self.prodtabRowI, sticky="nsew")
        self.passFailGen.set('N/A')

    def allprintedTextToClient(self):
        # ---------------Create print frame -----------------------
        self.console_frame = ttk.LabelFrame(self.frame2, text='System Messages:')
        self.console_frame.pack(fill="both", expand=True)
        # self.console_frame.grid(column=1, row=0, sticky='WE', padx=10, pady=5)
        self.console = cu.ConsoleUi(self.console_frame)

    # def updateTextArea(self, msg):
    #     self.text_area.configure(state='normal')
    #     self.text_area.insert(tk.INSERT, msg + '\n')
    #     # Autoscroll to the bottom
    #     self.text_area.yview(tk.END)

    def toggle_show_debugger(self):
        show_debugger = self.show_debugger.get()
        print(f'self.tester_names:{self.tester_names}')
        print(f'self.check_vars:{self.check_vars}')
        if show_debugger == 1:
            for i, val in enumerate(self.tester_names):
                if val[1] == 'debug':
                    print('here')
                    self.var_holder[f'{val[0]}'] = tk.IntVar()
                    print(f'self.var_holder:{self.var_holder}')
                    self.Choose_all2check = tk.Checkbutton(self.frame6, text=val[0],
                                                           variable=self.var_holder[f'{val[0]}'],
                                                           command=self.set_tester_config)
                    self.Choose_all2check.deselect()
                    self.Choose_all2check.grid(column=i + 1, row=0)
                    self.check_vars.append(self.Choose_all2check)
        else:
            for i in range(len(self.check_vars)):
                print(f'self.check_vars2:{self.check_vars}')
                print(f'ihhhhh:{i}')
                print(f'len(self.check_vars):{len(self.check_vars)}')
                print(f'len(self.check_vars)-i:{len(self.check_vars) - 1}')
                self.check_vars[len(self.check_vars) - 1].deselect()
                self.check_vars.pop(-1).destroy()
            self.Choose_all.set(0)
            self.select_all_tests()
            self.tester_selected = []
            self.toggle_input_fields_chbxs()
            self.start_test.configure(state='disabled')  # Enable the button.
            set_params_file({})

    def toggle_input_fields_chbxs(self):
        print(f'len(self.tester_selected):{len(self.tester_selected)}')
        if len(self.tester_selected) > 0:
            # params = get_params_file()
            self.type_lbl.grid(column=0, row=4, sticky=tk.W)
            self.type_cmbx.grid(column=1, row=4, sticky=tk.W)
            self.type_cmbx.configure(state='disabled')
            self.product_type_lbl.grid(column=0, row=5, sticky=tk.W)
            self.product_type_cmbx.grid(column=1, row=5, sticky=tk.W)
            self.product_type_cmbx.configure(state='disabled')
            self.hw_version_lbl.grid(column=0, row=6, sticky=tk.W)
            self.hw_version_cmbx.grid(column=1, row=6, sticky=tk.W)
            self.hw_version_cmbx.configure(state='disabled')
            print(f"self.prodction_tester_doc['type']:{self.prodction_tester_doc['type']}")
            self.type_cmbx.set('')
            self.product_type_cmbx.set('')
            self.hw_version_cmbx.set('')
            # if self.prodction_tester_doc['type'] == "production":
            #     self.type_cmbx.set(get_params_file()['stORdy'])
            #     self.product_type_cmbx.set(get_params_file()['product_type'])
            #     self.hw_version_cmbx.set(get_params_file()['hardware_version'])
            # print(f'self.product_type_cmbx.get():{self.product_type_cmbx.get()}')
            # set_product_type(self.product_type_cmbx.get())
            # print(f'self.hw_version_cmbx.get():{self.hw_version_cmbx.get()}')
            # set_hw_version(self.hw_version_cmbx.get(), self.isjabil.get())
            # print(f'self.type_cmbx.get():{self.type_cmbx.get()}')
            # set_static_or_dynamic(self.type_cmbx.get())
            # pdb.set_trace()
        else:
            self.type_cmbx.set('')
            self.product_type_cmbx.set('')
            self.hw_version_cmbx.set('')

    def set_tester_config(self):
        self.Choose_all.set(0)
        self.isjabil.set(0)
        self.is16x16.set(0)
        self.ismanufacturer.set(0)
        self.issau.set(0)
        self.select_all_tests()
        self.tester_selected = []
        real_tests_var = {'choose_all': self.Choose_all, 'issau': self.issau,
                          'ismanufacturer': self.ismanufacturer, 'isjabil': self.isjabil,
                          'is16x16': self.is16x16, 'firstprep': self.firstprep,
                          'imugps': self.imuGps, 'tcxocal': self.TcxoCal, 'eirptx': self.EirpTx,
                          'oscillation': self.oscillation, 'p1dB': self.p1dB,
                          'txcal': self.TxCal, 'eirprx': self.EirpRx, 'rxgainnf': self.RxGainNF,
                          'gps_fix': self.gps_fix, 'voltage_sweep': self.voltage_sweep, 'catalina': self.catalina,
                          'down_link': self.down_link,
                          'up_link': self.up_link, 'logs_and_burnning': self.logs_and_burnning}
        print(f"self.var_holder4444:{self.var_holder}")
        for k, v in self.var_holder.items():
            print(f'k:{k},v:{v}')
            print(f"self.var_holder[f'tester_name_var_key']111:{v.get()}")
            if v.get() == 1:
                self.tester_selected.append({k: v})
                print(f'self.tester_selected{self.tester_selected}')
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
            for k, v in enumerate(self.tester_selected[0]):
                self.tester_selected_name = v
                print(f'vvvvv:{v}')
            set_tester_selected_name(self.tester_selected_name)
            set_all_params_doc(self.all_params_docs)
            for tests_config in self.all_params_docs:
                print(f"tests_config['name']:{tests_config['name']}")
                print(f"tests_config['type']:{tests_config['type']}")
                if tests_config['name'] == self.tester_selected_name:
                    self.prodction_tester_doc = tests_config
                    self.isjabil.set(self.prodction_tester_doc["tester_config"]["isjabil"])
                    if tests_config['type'] == "production":
                        print(f"tests_config['tester_config']:{tests_config['tester_config']}")
                        print(f"tests_config['tester_config']222:{tests_config}")
                        # if tests_config['tester_config']['issau'] == 1:
                        #     self.issaucheck.grid(column=3, row=0, sticky=tk.W)
                        #     self.issau.set(self.prodction_tester_doc["tester_config"]["issau"])
                        # set_is_sau(self.prodction_tester_doc["tester_config"]["issau"])
                        # if tests_config['tester_config']['is16x16'] == 1:
                        #     self.is16x16check.grid(column=4, row=0, sticky=tk.W)
                        #     self.is16x16.set(self.prodction_tester_doc["tester_config"]["is16x16"])
                        # set_is_16x16(self.prodction_tester_doc["tester_config"]["is16x16"])
                        # if tests_config['tester_config']['ismanufacturer'] == 1:
                        #     self.ismanufacturercheck.grid(column=5, row=0, sticky=tk.W)
                        #     self.ismanufacturer.set(self.prodction_tester_doc["tester_config"]["ismanufacturer"])
                        # set_is_manufacturer(self.prodction_tester_doc["tester_config"]["ismanufacturer"])
                        set_params_file(tests_config)
                        for k, v in tests_config['tester_config'].items():
                            print(f'k:{k},v:{v}')
                            for k1, v1 in real_tests_var.items():
                                if k == k1:
                                    print(f'k1:{k1},v1:{v1}')
                                    real_tests_var[k1].set(v)
                    set_tester_type(True)
                    if change_tester_can_run():
                        self.start_test.configure(state='active')  # Enable the button.
            print(f'real_tests_var:{real_tests_var}')
            self.toggle_input_fields_chbxs()
        else:
            for k, v in self.var_holder.items():
                self.var_holder[f'{k}'].set(0)
                print(f"jo self.var_holder[f'{k}']: {self.var_holder[f'{k}']}")
            self.Choose_all.set(0)
            self.select_all_tests()
            self.issaucheck.grid_remove()
            self.is16x16check.grid_remove()
            self.ismanufacturercheck.grid_remove()
            self.tester_selected = []
            self.toggle_input_fields_chbxs()
            set_tester_type(False)
            if not change_tester_can_run():
                self.start_test.configure(state='disabled')  # Enable the button.
            tkinter.messagebox.showwarning(title="Automation", message="choose only one tester name")
            set_params_file({})
            return
        # print(f'params file is:{get_params_file()}')

    def create_popup(self, doc=False):
        # Popup window setup
        popup = tk.Toplevel(self.win)
        popup.title("Choose Configure Tester")
        # popup.geometry("300x150")

        # Label and dropdown for "Type"
        tk.Label(popup, text="Type:", anchor="w").grid(column=0, row=0, padx=5, pady=5, sticky="w")
        popup_stOrDy = tk.StringVar(value=self.stOrDy.get())
        type_cmbx_popup = ttk.Combobox(popup, textvariable=popup_stOrDy, state='readonly', justify="left")
        type_cmbx_popup['values'] = self.type_cmbx['values']
        type_cmbx_popup.grid(column=1, row=0, padx=5, pady=5, sticky="w")

        # Label and dropdown for "Product Type"
        tk.Label(popup, text="Product Type:", anchor="w").grid(column=0, row=1, padx=5, pady=5, sticky="w")
        popup_product_type = tk.StringVar(value=self.product_type.get())
        product_type_cmbx_popup = ttk.Combobox(popup, textvariable=popup_product_type, state='readonly', justify="left")
        product_type_cmbx_popup['values'] = self.product_type_cmbx['values']
        product_type_cmbx_popup.grid(column=1, row=1, padx=5, pady=5, sticky="w")

        # Label and dropdown for "HW Version"
        tk.Label(popup, text="HW Version:", anchor="w").grid(column=0, row=2, padx=5, pady=5, sticky="w")
        popup_hw_version = tk.StringVar(value=self.hw_version.get())
        hw_version_cmbx_popup = ttk.Combobox(popup, textvariable=popup_hw_version, state='readonly', justify="left")
        hw_version_cmbx_popup['values'] = self.hw_version_cmbx['values']
        hw_version_cmbx_popup.grid(column=1, row=2, padx=5, pady=5, sticky="w")

        popup_issau = tk.IntVar(value=self.issau.get())
        popup_is16x16 = tk.IntVar(value=self.is16x16.get())
        popup_ismanufacturer = tk.IntVar(value=self.ismanufacturer.get())
        if doc:
            issau_chk_popup = tk.Checkbutton(popup, text="sau", variable=popup_issau, state='disabled')
            is16x16_chk_popup = tk.Checkbutton(popup, text="16x16", variable=popup_is16x16, state='disabled')
            ismanufacturer_chk_popup = tk.Checkbutton(popup, text="manufacturer", variable=popup_ismanufacturer,
                                                      state='disabled')
        else:
            issau_chk_popup = tk.Checkbutton(popup, text="sau", variable=popup_issau)
            issau_chk_popup.grid(column=1, row=4, padx=5, pady=5, sticky="w")
            is16x16_chk_popup = tk.Checkbutton(popup, text="16x16", variable=popup_is16x16)
            is16x16_chk_popup.grid(column=1, row=5, padx=5, pady=5, sticky="w")
            ismanufacturer_chk_popup = tk.Checkbutton(popup, text="manufacturer", variable=popup_ismanufacturer)
            ismanufacturer_chk_popup.grid(column=1, row=6, padx=5, pady=5, sticky="w")

        # Confirm and cancel buttons
        confirm_button = ttk.Button(popup, text="Confirm",
                                    command=lambda: self.apply_changes(popup_stOrDy, popup_product_type,
                                                                       popup_hw_version,
                                                                       popup_issau, popup_is16x16, popup_ismanufacturer,
                                                                       popup))
        confirm_button.grid(column=0, row=7, columnspan=2, pady=10)

        # Wait until the popup window is closed
        self.win.wait_window(popup)
        print("End of create_popup")

    def apply_changes(self, stOrDy_var, product_type_var, hw_version_var, issau, is16x16, ismanufacturer,
                      popup):
        # Update main dropdown values with popup selection
        from Tests.commFunctions import set_static_or_dynamic, set_product_type, set_hw_version
        self.type_cmbx.set(stOrDy_var.get())
        self.product_type_cmbx.set(product_type_var.get())
        self.hw_version_cmbx.set(hw_version_var.get())
        set_static_or_dynamic(stOrDy_var.get())
        set_product_type(product_type_var.get())
        set_hw_version(hw_version_var.get(), 0)
        type = '8x8'
        if issau.get() == 1:
            self.issaucheck.grid(column=3, row=0, sticky=tk.W)
            type = 'sau'
        if is16x16.get() == 1:
            self.is16x16check.grid(column=4, row=0, sticky=tk.W)
            type = '16x16'
        if ismanufacturer.get() == 1:
            self.ismanufacturercheck.grid(column=5, row=0, sticky=tk.W)
        self.issau.set(issau.get())
        self.is16x16.set(is16x16.get())
        self.ismanufacturer.set(ismanufacturer.get())

        self.win.update()
        popup.destroy()
        # return stOrDy_var, product_type_var, hw_version_var

    def select_all_tests(self):
        if self.Choose_all.get():
            self.firstprep.set(1)
            self.imuGps.set(1)
            self.TcxoCal.set(1)
            self.EirpTx.set(1)
            self.oscillation.set(1)
            self.p1dB.set(1)
            self.TxCal.set(1)
            self.EirpRx.set(1)
            self.RxGainNF.set(1)
            self.gps_fix.set(1)
            self.voltage_sweep.set(1)
            self.catalina.set(1)
            self.down_link.set(1)
            self.up_link.set(1)
            self.logs_and_burnning.set(1)
        else:
            self.firstprep.set(0)
            self.imuGps.set(0)
            self.TcxoCal.set(0)
            self.EirpTx.set(0)
            self.oscillation.set(0)
            self.p1dB.set(0)
            self.TxCal.set(0)
            self.EirpRx.set(0)
            self.RxGainNF.set(0)
            self.gps_fix.set(0)
            self.voltage_sweep.set(0)
            self.catalina.set(0)
            self.down_link.set(0)
            self.up_link.set(0)
            self.logs_and_burnning.set(0)

    def activate_buttons(self):
        s = ttk.Style()
        s.configure('my.TButton', font=('Helvetica', 14))
        # ---------------------- start the test btn ---------------------
        playImg = tk.PhotoImage(
            file=pathlib.Path(BASE_DIR, 'tester_prog', 'TesterGUI', 'images', 'play2image.png').as_posix())
        tImg1 = playImg.subsample(2, 2)
        self.prodtabRowI += 1
        self.start_test = ttk.Button(self.prodTab, text="Start the test !",
                                     image=tImg1,
                                     command=self.start_test_click,
                                     style='my.TButton')
        self.start_test.grid(column=1, row=self.prodtabRowI, ipady=5, ipadx=5,
                             padx=5, pady=5, sticky=tk.W)
        self.start_test.image = tImg1
        self.start_test.configure(state='disabled')

        # ---------------------- stop the test btn ---------------------
        stopImg = tk.PhotoImage(
            file=pathlib.Path(BASE_DIR, 'tester_prog', 'TesterGUI', 'images', 'stop1image.png').as_posix())
        tImg2 = stopImg.subsample(2, 2)
        self.stop_test = ttk.Button(self.prodTab, text="Stop the test !",
                                    image=tImg2,
                                    command=self.stop_test_click,
                                    style='my.TButton')
        self.stop_test.grid(column=2, row=self.prodtabRowI, ipady=5, ipadx=5,
                            padx=5, pady=5, sticky=tk.W)
        self.stop_test.image = tImg2

    def start_test_click(self):
        # everything that has .get() is if the checkbox/input field was checked or not,
        # all others are the text labels of the field
        set_serial_number(self.unitSnumber.get())
        # set_serial_number('29500000003887')

        self.start_test.configure(state='disabled')
        self.create_db_doc_id()
        print(f'id is:{get_id_for_db_doc()}')
        print(f'keys:{self.tester_selected_name}')
        self.testerName = tk.StringVar(value=self.tester_selected_name)
        self.testerNameEntry = ttk.Entry(width=self.entryLen,
                                         textvariable=self.testerName)
        print(f'self.testerName:{self.testerName}')
        if self.isjabil.get():
            print('GetParamsFromTerminal')
            GetParamsFromTerminal(self.testerName.get().lower().lower())
            self.type_cmbx.set(get_static_or_dynamic())
            self.product_type_cmbx.set(get_product_type())
            self.hw_version_cmbx.set(get_hw_version)
            from Tests.commFunctions import get_is_16x16
            if get_is_16x16():
                self.is16x16.set(1)
                self.is16x16check.grid(column=4, row=0, sticky=tk.W)
        else:
            col = self.db_col.change_to_another_db_and_col(self.collection_names[35], self.collection_names[34])
            print(f'create_db_doc_id:{col}')
            res = list(col.find({'name': self.tester_selected_name}))
            print(f'res:{res}')
            mycol = self.db_col.change_to_another_db_and_col('assembly', 'general_data')
            doc = mycol.find({'Device_serial_number': str(get_serial_number())}).sort("Date", -1).limit(1)
            doc1 = {}
            for x in doc:
                doc1 = x
            doc = doc1

            # product_type = None
            # static_or_dynamic = None
            # hw_version_cmbx = None
            # sau = False
            # size_16x16 = False
            # manufacturer = False
            manufacturer_name = ''
            print(f'doc:{doc}')
            print(
                f'res[0]["tester_config"]["terminal_config_pop_up"]:{res[0]["tester_config"]["terminal_config_pop_up"]}')
            print(f'res[0]["type"]:{res[0]["type"]}')
            if not doc:
                print(f'no doc')
                if res[0]['type'] == "debug" and res[0]["tester_config"]["terminal_config_pop_up"] == 1:
                    self.create_popup()
                    # static_or_dynamic = self.stOrDy.get()
                    # product_type = self.product_type.get()
                    # hw_version_cmbx = self.hw_version.get()
                    # if self.issau.get() == 1:
                    #     sau = True
                    # if self.is16x16.get() == 1:
                    #     size_16x16 = True
                    # if self.ismanufacturer.get() == 1:
                    #     manufacturer = True
                else:
                    print(f"the doc was not found in assembly collection")
                    tk.messagebox.showwarning(
                        title="Automation",
                        message=f"the doc was not found in assembly collection"
                    )
                    turn_ps_on(0)
                    self.win.destroy()
                    exit(1)
            else:
                catalog_number = doc['Catalog_number']
                # Determine product_type and static_or_dynamic based on catalog_number
                from Tests.commFunctions import set_product_type, set_static_or_dynamic
                if "DKA" in catalog_number:
                    set_product_type("ka")
                    set_static_or_dynamic("dynamic")
                    # product_type = "ka"
                    # static_or_dynamic = "dynamic"
                elif "DKU" in catalog_number:
                    set_product_type("ku")
                    set_static_or_dynamic("dynamic")
                    # product_type = "ku"
                    # static_or_dynamic = "dynamic"
                elif "FKU" in catalog_number:
                    set_product_type("ka")
                    set_static_or_dynamic("static")
                    # product_type = "ku"
                    # static_or_dynamic = "static"
                elif "ELTD" in catalog_number:
                    set_product_type("ka")
                    set_static_or_dynamic("dynamic")
                # Check for additional attributes
                if "EL" in catalog_number:
                    # sau = True
                    self.issau.set(1)
                    set_is_sau(1)
                    self.issaucheck.grid(column=3, row=0, sticky=tk.W)
                if "16" in catalog_number:
                    # size_16x16 = True
                    self.is16x16.set(1)
                    set_is_16x16(1)
                    self.is16x16check.grid(column=4, row=0, sticky=tk.W)
                    if "Radion assembled" == doc['Notes']:
                        # manufacturer = True
                        manufacturer_name = doc['Notes']
                        self.ismanufacturer.set(1)
                        set_is_manufacturer(1)
                        self.ismanufacturercheck.grid(column=5, row=0, sticky=tk.W)
                if "Radion assembled" == doc['Notes']:
                    if res[0]['type'] == "production":
                        if res[0]["tester_config"]["terminal_config_pop_up"] == 1:
                            print(
                                f"can not run doc with Radion assembled and type production with terminal_config_pop_up 1,change terminal_config_pop_up to 0")
                            tk.messagebox.showwarning(
                                title="Automation",
                                message=f"can not run doc with Radion assembled and type production with terminal_config_pop_up 1,change terminal_config_pop_up to 0"
                            )
                            turn_ps_on(0)
                            self.win.destroy()
                            exit(1)
                        # else:
                        #     doc['Catalog_number']
                        # self.create_popup(True)
                        # static_or_dynamic = self.stOrDy.get()
                        # product_type = self.product_type.get()
                        # hw_version_cmbx = self.hw_version.get()
                    else:
                        print(
                            f"the doc was found in assembly collection and its Radion assembled, but the tester type is debug")
                        tk.messagebox.showwarning(
                            title="Automation",
                            message=f"the doc was found in assembly collection and its Radion assembled, but the tester type is debug"
                        )
                        turn_ps_on(0)
                        self.win.destroy()
                        exit(1)

                elif "Radion assembled" != doc['Notes']:
                    # if res[0]['type'] == "production":
                    #     setup the params config without popup
                    if res[0]['type'] == "debug":
                        # if res[0]["tester_config"]["terminal_config_pop_up"] == 1:
                        # self.is16x16.set(1)
                        # self.ismanufacturer.set(0)
                        # self.issau.set(0)
                        # self.create_popup(True)
                        # static_or_dynamic = self.stOrDy.get()
                        # product_type = self.product_type.get()
                        # hw_version_cmbx = self.hw_version.get()
                        if res[0]["tester_config"]["terminal_config_pop_up"] == 0:
                            print(
                                f"the doc was found in assembly collection,but the notes says it was assembeld by {doc['Notes']},did not got popup of configu because terminal_config_pop_up is 0 and tester should be production")
                            tk.messagebox.showwarning(
                                title="Automation",
                                message=f"the doc was found in assembly collection,but the notes says it was assembeld by {doc['Notes']},did not got popup of configu because terminal_config_pop_up is 0 and tester should be production"
                            )
                            turn_ps_on(0)
                            self.win.destroy()
                            exit(1)
                    else:
                        print(
                            f"the doc was not radion assembled so it can not in production mode, only debug")
                        tk.messagebox.showwarning(
                            title="Automation",
                            message=f"the doc was not radion assembled so it can not in production mode, only debug"
                        )
                        turn_ps_on(0)
                        self.win.destroy()
                        exit(1)

            # static_or_dynamic = self.stOrDy.get()
            # product_type = self.product_type.get()
            # hw_version_cmbx = self.hw_version.get()
            # if product_type.lower() == 'ku':
            #     self.product_type_cmbx.current(0)  # Ku, Ka
            # else:
            #     self.product_type_cmbx.current(1)
            # if static_or_dynamic.lower() == 'dynamic':
            #     self.type_cmbx.current(0)  # dynamic, static
            # else:
            #     self.type_cmbx.current(1)
            # if hw_version_cmbx is None:
            #     self.hw_version_cmbx.current(1)  # V1,V2
            # elif hw_version_cmbx is not None and hw_version_cmbx.lower() == 'v1':
            #     self.hw_version_cmbx.current(1)
            # elif hw_version_cmbx is not None and hw_version_cmbx.lower() == 'v2':
            #     self.hw_version_cmbx.current(0)
            # if size_16x16:
            #     self.is16x16.set(1)
            # else:
            #     self.is16x16.set(0)
            # if sau:
            #     self.issau.set(1)
            # else:
            #     self.issau.set(0)
            # if manufacturer:
            #     self.ismanufacturer.set(1)
            # else:
            #     self.ismanufacturer.set(0)

            # print(f'self.product_type_cmbx.get():{self.product_type_cmbx.get()}')
            # set_product_type(self.product_type_cmbx.get())
            # print(f'self.hw_version_cmbx.get():{self.hw_version_cmbx.get()}')
            # set_hw_version(self.hw_version_cmbx.get(), self.isjabil.get())
            # print(f'self.type_cmbx.get():{self.type_cmbx.get()}')
            # set_static_or_dynamic(self.type_cmbx.get())
            # print(f'self.issau.get():{self.issau.get()}')
            # set_is_sau(self.issau.get())
            # print(f'self.is16x16.get():{self.is16x16.get()}')
            # set_is_16x16(self.is16x16.get())
            # print(f'self.ismanufacturer.get():{self.ismanufacturer.get()}')
            # set_is_manufacturer(self.ismanufacturer.get())

        from Tests.commFunctions import get_is_16x16, get_is_sau, get_is_manufacturer
        for tests_config in get_all_params_doc():
            print(f"tests_config['name']2121:{tests_config['name']}")
            print(f"tests_config['type']2121:{tests_config['type']}")
            if tests_config['name'] == get_tester_selected_name() and tests_config['type'] == "debug":
                print(f"tests_config['tester_config']22222:{tests_config['tester_config']}")
                print(f"tests_config['tester_config']22222:{tests_config}")
                type = '8x8'
                try:
                    config = tests_config[get_static_or_dynamic()][get_product_type()]
                except KeyError:
                    config = None
                # except:
                #     tk.messagebox.showwarning(
                #         title="Automation",
                #         message=f"Did not find the correct params like static/dynamic, ka/ku, 8x8/16x16/sau in system parameters collection"
                #     )
                #     turn_ps_on(0)
                #     self.win.destroy()
                if config is not None and type in config:
                    if get_is_sau():
                        #     self.issaucheck.grid(column=3, row=0, sticky=tk.W)
                        type = 'sau'
                    if get_is_16x16():
                        #     self.is16x16check.grid(column=4, row=0, sticky=tk.W)
                        type = '16x16'
                    # if get_is_manufacturer() == 1:
                    #     self.ismanufacturercheck.grid(column=5, row=0, sticky=tk.W)
                    # set_is_sau(config[type]['tester_config']['issau'])
                    # set_is_16x16(config[type]['tester_config']['is16x16'])
                    # set_is_manufacturer(config[type]['tester_config']['ismanufacturer'])
                    print(f'tests_config:{tests_config}')
                    set_params_file(config[type])
                else:
                    tk.messagebox.showwarning(
                        title="Automation",
                        message=f"Did not find {get_static_or_dynamic()}, {get_product_type()}, {type} in system parameters collection"
                    )
                    turn_ps_on(0)
                    self.win.destroy()
                    exit(1)
        # pdb.set_trace()
        # create new debugger save into a file
        dt = datetime.now().strftime('%d-%m-%Y')
        dt2 = datetime.now().strftime('%d-%m-%Y,%H-%M-%S')
        filename = pathlib.Path(BASE_DIR, get_params_file()['paths']['debug_folder'])
        filename = str(filename).replace('{sn}', get_serial_number())
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename, "test_run_logs")
        filename.mkdir(exist_ok=True, parents=True)
        log_file = pathlib.Path(filename) / f'{get_serial_number()}_{dt2}_log_file'
        logging.basicConfig(level=logging.DEBUG)
        file_logger = logging.getLogger('file')
        file_handler = logging.FileHandler(log_file)
        file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s')
        file_handler.setFormatter(file_formatter)
        file_logger.setLevel(logging.DEBUG)
        file_logger.addHandler(file_handler)
        set_file_debugger(file_logger)

        print(f"get_params_file(): {get_params_file()}")
        file_logger.debug(f"get_params_file(): {get_params_file()}")
        print(f"get_is_16x16():{get_is_16x16()}")
        print(f"get_is_sau():{get_is_sau()}")
        print(f"get_is_manufacturer():{get_is_manufacturer()}")
        product_type = get_product_type()
        hw_version = get_hw_version()
        st_or_dy = get_static_or_dynamic()
        print(f"get_product_type(): {get_product_type()}")
        print(f"get_hw_version(): {get_hw_version()}")
        print(f"get_static_or_dynamic(): {get_static_or_dynamic()}")

        if self.isjabil.get() and (product_type == "" or hw_version == "" or st_or_dy == ""):
            tk.messagebox.showwarning(
                title="Automation",
                message=f"Did not find the correct params like static/dynamic, ka/ku, 8x8/16x16/sau in system parameters collection"
            )
            turn_ps_on(0)
            self.win.destroy()
            exit(1)

        ctrl_relay(chNum=1, openOclose=1, ip='192.168.1.50')
        turn_ps_on()
        time.sleep(2)
        print(f'BASE DIR:{BASE_DIR}')
        file_logger.debug(f'BASE DIR:{BASE_DIR}')
        set_base_dir(BASE_DIR)
        check_ping_exist(get_params_file()['ips']['unit_ip'])

        # create communication object with terminal,hub and catalina
        self.rcvD = TerminalDevice(self.all_strck, get_params_file()["ips"]["unit_ip"], 8889)
        self.rcvDH = ReceiveHubData(self.all_strck)
        self.rcvC = ReceiveCatlainaData(self.all_strck)

        mytestercard = TestCard()
        set_testercard(mytestercard)

        # remove hwVer from mtd0
        kwargs = {"remove_hwver": True}
        mtd_to_burn = "0"
        extention_type = get_params_file()["paths"]["mtd0_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        db3.upload_mtd_file_to_mongo()
        db3.download_mtd_file_to_mongo()
        db3.change_mtd0_file(**kwargs)
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        saveMtdFile(file_location)

        from Tests.commFunctions import get_is_16x16
        if get_is_16x16():
            from SW.sw_burn_via_ssh import SwViaSsh
            sw = SwViaSsh()
            sw.create_ssh_conn()
            sw.conn_to_host()
            sw.ssh_mount()
            # check if the file terminal configuration exist on terminal
            is_file_exist = sw.check_if_file_exist(f'/mnt/{get_serial_number()}_Terminal_Configuration.json')
            if is_file_exist:
                sw.delete_file_from_device(f'/mnt/{get_serial_number()}_Terminal_Configuration.json')
                sw.ssh_sync()
            sw.ssh_umount()
            sw.close_ssh_conn()

        # change params in mtd2 file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        db3.upload_mtd_file_to_mongo()
        db3.download_mtd_file_to_mongo()
        self.tpc_slope = get_params_file()["tests"][4]["p1db"]["tpc_slope"]
        from Tests.commFunctions import get_is_16x16
        if get_is_16x16():
            kwargs = {'system_sn': get_serial_number(), 'mac_address': '0', 'digital_serial_number': '0',
                      'rf_rx_serial_number': '0',
                      'rf_tx_serial_number': '0', 'rf_rx_hw_rev': '0', 'rf_tx_hw_rev': '0', 'dac_val': 0,
                      'rx_freq_offset': 0.0, 'tx_offset_invert': 0, 'v': 0, 'ambient': 25.0, 'slope': self.tpc_slope,
                      'RFtemp': 0,
                      'digital': 0
                , 'total_tpc': 57, 'total_temps': 1, 'total_freqs': 3,
                      # "add_16_structure": True,
                      # "change_16_structure": {"rx_freq": [10500, 11000, 11500], "tpc_rx_temp": [48, 48, 48],
                      #                         "tpc_rx_val": [1.3, 1.3, 1.3]}
                      }
        else:
            kwargs = {'system_sn': get_serial_number(), 'mac_address': '0', 'digital_serial_number': '0',
                      'rf_rx_serial_number': '0',
                      'rf_tx_serial_number': '0', 'rf_rx_hw_rev': '0', 'rf_tx_hw_rev': '0', 'dac_val': 0,
                      'rx_freq_offset': 0.0, 'tx_offset_invert': 0, 'v': 0, 'ambient': 25.0, 'slope': self.tpc_slope,
                      'RFtemp': 0,
                      'digital': 0
                , 'total_tpc': 57, 'total_temps': 1, 'total_freqs': 3, "remove_16_structure": True}
        db3.change_mtd2_file(**kwargs)
        # burn mtd2 file to terminal for mvp
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(get_base_dir(), get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            from Tests.commFunctions import get_is_sau
            saveMtdFile(file_location)
            if get_is_sau():  # burn mtd2 file to terminal for mvp
                from mtd_burn.burn_mtd_file_to_terminal import SauBurnMtd
                sau = SauBurnMtd()
                sau.conn_to_host()
                sau.sau_burn_mtd2()
                sau.close_ssh_conn()
                print('mtd2 was changed and burn to terminal')
            else:  # burn mtd2 file to terminal for sau
                burn_mtd_file(str(int(mtd_to_burn) + 1), file_location, self.rcvD)
                print('mtd2 was changed and burn to terminal')
                file_logger.debug(f'mtd2 was changed and burn to terminal')
        except:
            print("burn mtd2 failed")
            file_logger.debug(f'burn mtd2 failed')
        print(f"rebooting terminal after mtd2 burn")
        file_logger.debug(f'rebooting terminal after mtd2 burn')
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        guiInputs = [self.firstprep.get(), self.imuGps.get(), self.TcxoCal.get(),  # 0-2
                     self.EirpTx.get(), self.p1dB.get(), self.TxCal.get(), self.EirpRx.get(),  # 3-6
                     self.RxGainNF.get(), self.down_link.get(), self.gps_fix.get(),  # 7-9
                     self.testType.get(), self.testerName.get().lower(), product_type.lower(), st_or_dy,  # 10-13
                     self.firstprepStatus, self.imuGpsStatus, self.TcxoCalStatus, self.EirpTxtatus,  # 14-17
                     self.p1dBStatus, self.TxCalStatus, self.EirpRxStatus, self.RxGainNFStatus,  # 18-21
                     self.down_linkStatus, self.gpsfixStatus, self.passFailGen,  # 22-24
                     self.testType, self.testerName, self.unitSnumber, product_type.lower(),  # 25-28
                     self.firstPrepLbl, self.imuGpsLbl, self.tcxoCalLbl, self.eirpTxLbl,  # 29-32
                     self.p1dbLbl, self.txCalLbl, self.eirpRxLbl, self.rxGainNFLbl, self.gpsFixLbl,  # 33-37
                     self.downLinkLbl, self.generalResLbl, self.voltageSweepLbl, self.voltageSweepStatus,  # 38-41
                     self.voltage_sweep.get(), hw_version, self.isjabil.get(), self.up_linkStatus, self.upLinkLbl,
                     # 42-46
                     self.up_link.get(), self.logs_and_burnning.get(), self.logs_and_burnning_status,
                     self.logs_and_burnning_lbl,  # 47-50
                     self.issau.get(), self.catalina.get(), self.catalinaStatus, self.catalinaLbl,  # 51-54
                     self.is16x16.get(), self.oscillation.get(), self.oscillationStatus, self.oscillationLbl,  # 55-58
                     self.ismanufacturer.get()  # 59
                     ]

        # add test results to general_tester_data
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        self.col_db = self.db_col.change_to_another_db_and_col(self.tester_db_name, col_name)
        newvalues = {"$set": {'test_choosen': {'firstprep': self.firstprep.get(), 'imu': self.imuGps.get(),
                                               'tcxo': self.TcxoCal.get(), 'eirp_tx': self.EirpTx.get(),
                                               'oscillation': self.oscillation.get(),
                                               'p1db': self.p1dB.get(), 'tx_calibration': self.TxCal.get(),
                                               'eirp_rx': self.EirpRx.get(), 'rx_gain_nf': self.RxGainNF.get(),
                                               'gps': self.gps_fix.get(), 'voltage_sweep': self.voltage_sweep.get(),
                                               'Catalina': self.catalina.get(),
                                               'down_link': self.down_link.get(), 'up_link': self.up_link.get(),
                                               'logs_and_burnning': self.logs_and_burnning.get()}}}
        self.col_db.update_one(myquery, newvalues)

        # if len(self.unitSnumber.get()) != 14 or len(self.unitSnumber.get()) != 4:
        #     tkinter.messagebox.showwarning(title="Automation", message="unit SN in not long enough.")
        #     return

        self.rcvD.connect2device()
        self.rcvDH.hub_connect_socket(get_params_file()["ips"]["hub_ip"], 8889)
        self.rcvDH.hub_send_receive_order()

        from aws.uploading_downloading_from_aws_s3 import awsS3
        from Tests.commFunctions import set_s3_connection
        s3 = awsS3()
        s3.connect_to_s3()
        set_s3_connection(s3)

        def kill_process(inner_sw, process_name, timeout, interval):
            """
            Kill a process by name and verify it is terminated.

            :param sw: SSH connection object
            :param process_name: Name of the process to kill
            :param timeout: Maximum time to wait for process termination
            :param interval: Time interval between checks
            """
            r, output, error = inner_sw.run_ssh_command(f"ps | grep {process_name} | grep -v grep")

            while f"/opt/zedboard/bin/{process_name}" in output:
                # Extract PID from the output
                pid = output.split()[0]  # Extract first word (PID)
                print(f"Killing process {process_name} with PID: {pid}")

                # Kill the process
                inner_sw.run_ssh_command(f"kill {pid}")

                # Wait before checking again
                time.sleep(interval)

                # Re-run the process check
                r, output, error = inner_sw.run_ssh_command(f"ps | grep {process_name} | grep -v grep")
                time.sleep(timeout)

            print(f"Process '{process_name}' is no longer running.")

        def modify_logfile_level(sw, file_path, target_level=0):
            """
            Modify the 'LOGFILELEVEL' value in hsmodem_log.cfg to the specified level.

            :param sw: SSH connection object
            :param file_path: Path to the hsmodem_log.cfg file
            :param target_level: Desired LOGFILELEVEL value (default: 4)
            """
            # Ensure the file is executable
            sw.run_ssh_command(f"chmod a+x {file_path}")

            while True:
                # Read the file content
                r, content, error = sw.run_ssh_command(f"cat {file_path}")
                if error:
                    print(f"Error reading file: {error}")
                    return  # Exit function if error occurs

                # Modify LOGFILELEVEL value if not already set to target_level
                updated_content = []
                log_level_changed = False

                for line in content.splitlines():
                    if line.startswith("LOGFILELEVEL"):
                        current_level = line.split()[-1]
                        if current_level != str(target_level):
                            updated_content.append(f"LOGFILELEVEL {target_level}")
                            log_level_changed = True
                        else:
                            updated_content.append(line)
                    else:
                        updated_content.append(line)

                # If the level is already correct, break the loop
                if not log_level_changed:
                    print(f"LOGFILELEVEL is already set to {target_level}.")
                    return  # Ensure function exits
                # Create a temporary file with modified content
                sw.run_ssh_command(f"echo '{chr(10).join(updated_content)}' | tee {file_path} > /dev/null")

                print(f"Updated {file_path}: Set LOGFILELEVEL to {target_level}")

                # Verify the change
                r, out, error = sw.run_ssh_command(f"cat {file_path}")
                print(f"Verification Output:\n{out}")

                if f"LOGFILELEVEL {target_level}" in out:
                    print("Modification confirmed.")
                    return  # **Exit the function to prevent getting stuck**

                print("Modification failed, retrying...")
                time.sleep(1)  # Avoid rapid looping

        def disconnect_paramiko(sw):
            sw.close_scp_conn()
            sw.close_ssh_conn()

        def connect_paramiko(sw):
            time.sleep(3)
            sw.create_ssh_conn()
            time.sleep(0.5)
            sw.conn_to_host()
            time.sleep(0.5)
            sw.conn_via_scp_to_host()
            time.sleep(0.5)

        def kill_process2(output):
            while "/opt/zedboard/bin/hsModem" in output:
                # connect_paramiko(sw)
                kill_process(sw, "hsModem", 5, 2)
                # disconnect_paramiko(sw)
                # connect_paramiko(sw)
                r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
                # disconnect_paramiko(sw)
                print(f'output:{output}')

        def turn_hsmodem_on(output):
            while not "/opt/zedboard/bin/hsModem" in output:
                connect_paramiko(sw)
                time.sleep(5)
                sw.run_ssh_command(f"/opt/zedboard/bin/hsModem")
                disconnect_paramiko(sw)
                connect_paramiko(sw)
                r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
                disconnect_paramiko(sw)
                print(f'output2:{output}')

        pdb.set_trace()
        from SW.sw_burn_via_ssh import SwViaSsh
        sw = SwViaSsh()
        connect_paramiko(sw)
        # r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
        # disconnect_paramiko(sw)
        # connect_paramiko(sw)
        # print(f'kill process')
        # kill_process2(output)
        # Modify log file configuration
        # disconnect_paramiko(sw)
        log_file_path = "/etc/hsmodem_log.cfg"  # Update with actual path
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # reset_check_ping_ext_count()
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # connect_paramiko(sw)
        # pdb.set_trace()
        # modify_logfile_level(sw, log_file_path)

        # Ensure the file is executable
        sw.run_ssh_command(f"chmod a+x {log_file_path}")

        continue_loop = True
        while continue_loop:
            # Read the file content
            r, content, error = sw.run_ssh_command(f"cat {log_file_path}")
            if error:
                print(f"Error reading file: {error}")
                continue_loop = False

            # Modify LOGFILELEVEL value if not already set to target_level
            updated_content = []
            log_level_changed = False

            for line in content.splitlines():
                if line.startswith("LOGFILELEVEL"):
                    current_level = line.split()[-1]
                    if current_level != str(0):
                        updated_content.append(f"LOGFILELEVEL {0}")
                        log_level_changed = True
                    else:
                        updated_content.append(line)
                else:
                    updated_content.append(line)

            # If the level is already correct, break the loop
            if not log_level_changed:
                print(f"LOGFILELEVEL is already set to {0}.")
                continue_loop = False
            # Create a temporary file with modified content
            sw.run_ssh_command(f"echo '{chr(10).join(updated_content)}' > {log_file_path}")
            print(f"Updated {log_file_path}: Set LOGFILELEVEL to {0}")

            # Verify the change
            r, out, error = sw.run_ssh_command(f"cat {log_file_path}")
            print(f"Verification Output:\n{out}")

            if f"LOGFILELEVEL {0}" in out:
                print("Modification confirmed.")
                continue_loop = False

            # print("Modification failed, retrying...")
            # time.sleep(1)  # Avoid rapid looping



        # disconnect_paramiko(sw)
        # pdb.set_trace()
        # connect_paramiko(sw)
        # r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
        # disconnect_paramiko(sw)
        # pdb.set_trace()
        # connect_paramiko(sw)
        output = ''
        client = sw.get_client()
        print(f'client: {client}')
        print(f'before /opt/zedboard/bin/hsModem')
        r, output, error = sw.run_ssh_command("ps | grep opt | awk '{print $1}' | head -n -1 | while read pid; do kill -9 $pid; done")
        # while not "hsModem START" in output:
            # connect_paramiko(sw)
        # r, output, error = sw.run_ssh_command("/opt/zedboard/bin/hsModem\n")
        print(f'output1:{output}')
        stdin, stdout, stderr = client.exec_command("/opt/zedboard/bin/hsModem\n")
        output = stdout.read().decode('utf-8')
        print(f"output555:{output}")
        get_file_debugger().debug(f"output:{output}")
        error = stderr.read().decode('utf-8')
        print(f"error:{error}")
            # r, output, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
            # disconnect_paramiko(sw)
        # turn_hsmodem_on(output)
        disconnect_paramiko(sw)
        pdb.set_trace()
        from Tests.commFunctions import saveHsmodemFile
        connect_paramiko(sw)
        filename = saveHsmodemFile()
        pdb.set_trace()
        # disconnect_paramiko(sw)
        # connect_paramiko(sw)
        r, out, error = sw.run_ssh_command("ps | grep hsModem | grep -v grep")
        print(f'out: {out}')
        sw.download_file_from_terminal("/tmp/hsmodem.log", pathlib.Path(filename,"hsmodemlog" + datetime.now().strftime('%d-%m-%Y_%H-%M-%S')))
        # disconnect_paramiko(sw)
        sw.close_scp_conn()
        sw.close_ssh_conn()
        pdb.set_trace()

        self.my_all_test = all_tests(self)
        self.sTT = thread_with_trace(target=self.my_all_test.activateAll,
                                     args=guiInputs,
                                     daemon=True)
        self.sTT.start()

    def stop_test_click(self, tests_failed=[], tests_passed=[], the_title='Warning message',
                        the_message='Stop button was pressed - stop and close test runs'):
        # im.logger.log(logging.INFO, the_message)
        print(f'stop_test_click message:{the_message}')
        # get_file_debugger().debug(f'stop_test_click message:{the_message}')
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
        turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        self.win.destroy()
        exit(1)


# ======================
# Start GUI
# ======================

# create gui base dir
import pathlib

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
# create an instance of the class
if __name__ == '__main__':
    Tgui = HiSkyTGui()

    # use instance variable to call mainloop via win
    Tgui.win.mainloop()
