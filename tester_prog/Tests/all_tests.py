import logging
import pdb
import threading
import time
from datetime import datetime, timezone
import pymongo

import TesterGUI.init_gui as im
import tkinter.messagebox
import json
import pathlib


# from Drivers.mac_add_assign import mac_management


class all_tests:
    def __init__(self, gui):
        from Tests.commFunctions import unitSerialnum, get_st_or_dy_int, tk, get_params_file,get_db_collection_names,get_id_for_db_doc
        # from Tests.terminal_communication import TerminalDevice
        # from Drivers.Terminal.terminalStrucks import icd_strucks
        self.rcvD = gui.rcvD
        self.rcvDH = gui.rcvDH
        self.rcvC = gui.rcvC
        self.all_strck = gui.all_strck
        # pdb.set_trace()
        self.terminal_vs_tester_parmas_check = 'fail'
        self.ecos_check = ''
        from Drivers.Spectrum_bb60c import bb60c_scpi
        self.sw_terminal_version = 'no version found'
        self.master = gui.win
        self.gui = gui
        self.unitSnum = unitSerialnum
        self.stOrDy = get_st_or_dy_int()
        # self.last_id_in_col = tk.IntVar()
        self.last_id_in_col = get_id_for_db_doc()
        print(f"self.last_id_in_col:{self.last_id_in_col}")
        self.mac_address=''
        # self.all_strck = icd_strucks()
        # self.rcvD = TerminalDevice(self.all_strck)
        # self.rcvD.connect2device('192.168.1.5', 8889)
        # print(f"self.last_id_in_col.get():{self.last_id_in_col.get()}")
        # self.mybb60csa = bb60c_scpi()
        # self.mybb60csa.close_spike()
        # self.mybb60csa.close_device()
        # pdb.set_trace()
        self.tester_names_with_location2 = gui.tester_names_with_location2
        # self.db_names = gui.db_names
        self.jabil_folder_path = get_params_file()['paths']['jabil_folder']
        self.golden_unit_compare_precentage = get_params_file()["golden_unit_compare_precentage"]
        # MONGO_DB_PASSWORD = "MG841752!"

        # con_str = f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
        # myclient = pymongo.MongoClient(con_str)
        # self.mydb = myclient.jabil_tester1
        # col_name = "general_tester_data"
        # from Tests.commFunctions import set_id_for_db_doc,get_tester_db_name
        # self.collection_names = get_db_collection_names()
        # col_name = self.db_col.change_to_another_db_and_col(get_tester_db_name(),self.collection_names)
        # self.col_db = col_name.change_to_another_db_and_col(get_tester_db_name(),col_name)
        # self.tester_params_path = ''
        #
        #
        # self.last_id_in_col.set(self.mycol.find().sort('_id', pymongo.DESCENDING).limit(1)[0]['_id'] + 1)
        # db_id = self.last_id_in_col.get()
        # print(f"db_id:{db_id}")
        # set_id_for_db_doc(db_id)

        from Tests.commFunctions import get_db_col,get_tester_db_name
        self.db_col=get_db_col()
        self.collection_names = get_db_collection_names()
        # col_name = self.collection_names[33]
        # col_name1 = "jabil_system_tester_review"
        self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[14])

    # ==============================
    #       General
    # ==============================

    # check MES system params (from get params from db in testerhisgui file) with params from configuration file (
    # get_params_file)
    def check_system_params(self):
        from Tests.commFunctions import get_product_type,get_hw_version,get_static_or_dynamic,get_params_file,set_has_test_failed
        print(f'get_product_type():{get_product_type()}')
        print(f"get_params_file()['product_type']:{get_params_file()['product_type']}")
        print(f"get_hw_version():{get_hw_version()}")
        print(f"get_params_file()['hardware_version']:{get_params_file()['hardware_version']}")
        print(f"get_static_or_dynamic():{get_static_or_dynamic()}")
        print(f"get_params_file()['stORdy']:{get_params_file()['stORdy']}")

        if get_product_type() == get_params_file()['product_type'] and get_hw_version() == get_params_file()['hardware_version'] and get_static_or_dynamic() == get_params_file()['stORdy']:
            self.terminal_vs_tester_parmas_check = 'pass'
        else:
            set_has_test_failed(True)
            self.terminal_vs_tester_parmas_check = 'fail'

    # check jabil eco against hisky eco
    def check_ecos(self):
        from ecos.create_and_compare_ecos import CreateJabilEcos
        from Tests.commFunctions import get_ecos_results,set_has_test_failed
        jabilecos = CreateJabilEcos()
        [pn_no_matches, rev_no_match] = jabilecos.create_jabil_eco_and_compare_with_hisky()
        ecos_results = get_ecos_results()
        print(f'ecos_results:{ecos_results}')
        if pn_no_matches or rev_no_match:
            set_has_test_failed(True)
            self.ecos_check = 'fail'
        else:
            self.ecos_check = 'pass'
        return jabilecos
        # pdb.set_trace()

    def first_prep(self, firstprepStatus, testTypeVar, testerNameVar, unitSnum, product_type,
                                stOrDy, last_id_in_col, firstPrepLbl, hw_version):

        # firstprepStatus, testTypeVar, testerNameVar, self.unitSnum, product_typeVar,   0 - 4
        # self.stOrDy, self.last_id_in_col.get(), firstPrepLbl , hw_version              5 - 8

        import Tests.FirstPrep as fip
        print(f'firstprepStatus:{firstprepStatus}')
        print(f'testTypeVar:{testTypeVar}')
        print(f'testerNameVar:{testerNameVar}')
        print(f'unitSnum:{unitSnum}')
        print(f'product_type:{product_type}')
        print(f'stOrDy:{stOrDy}')
        print(f'last_id_in_col:{last_id_in_col}')
        print(f'firstPrepLbl:{firstPrepLbl}')
        print(f'hw_version:{hw_version}')
        # im.logger.log(logging.INFO, f"first prep args are {fpArgs}")
        # pdb.set_trace()
        self.fp = fip.firstPrep(firstprepStatus, product_type, firstPrepLbl,self.all_strck,self.rcvD)
        # pdb.set_trace()
        self.sw_terminal_version = self.fp.activate(firstprepStatus, testTypeVar, testerNameVar, unitSnum, product_type,
                                                    stOrDy, last_id_in_col, firstPrepLbl, hw_version)
        # pdb.set_trace()

    def imu_gps(self, imuGpsStatus, product_type, imuGpsLbl, hw_version):
        import Tests.ImuNGps as igps
        self.ig = igps.imuNgps(imuGpsStatus, product_type, imuGpsLbl, hw_version,self.all_strck,self.rcvD)
        self.ig.activate(self.last_id_in_col)

    def voltage_sweep(self, voltageSweepStatus, product_type, hw_version, voltageSweepLbl):
        import Tests.voltageSweep as vlttest
        if hw_version == "V2":
            self.vt = vlttest.VoltageSweepTest(voltageSweepStatus, self.last_id_in_col, voltageSweepLbl,self.all_strck,self.rcvD)
            self.vt.test_in_range(product_type)

    # ==============================
    #       Tx
    # ==============================

    def tcxo_cal(self, TcxoCalStatus, tcxoCalLbl, product_type, hw_version):
        import Tests.TCXO_Cal as tcc
        self.tc = tcc.tcxo_cal(TcxoCalStatus, tcxoCalLbl, self.unitSnum.get(), product_type, hw_version,self.all_strck,self.rcvD)
        self.tc.activate(self.last_id_in_col)
        print(f'self.all_strck:{self.all_strck}')
        print(f'self.tc.all_strck:{self.tc.all_strck}')

    def eirp_tx(self, EirpTxtatus, eirpTxLbl, product_type, hw_version):
        import Tests.EIRP_Tx as eit
        self.et = eit.eirp_tx(EirpTxtatus, self.last_id_in_col, eirpTxLbl, product_type, hw_version,self.all_strck,self.rcvD)
        self.et.activate(self.stOrDy)

    def p1db(self, p1dBStatus, p1dbLbl, product_type, hw_version):
        import Tests.p1dB as p1d
        self.p1 = p1d.p1db(self.unitSnum, self.stOrDy, p1dBStatus, p1dbLbl, product_type, hw_version,self.all_strck,self.rcvD)
        self.p1.activate(self.last_id_in_col)

    def tx_cal_verification(self, TxCalStatus, txCalLbl, product_type):
        # from Tests.commFunctions import turn_search_mode
        # self.rcvD.turn_search_mode()  # turning search off
        import Tests.TxCal_LO_CWgap as txc
        self.tcv = txc.TxCalib(TxCalStatus, txCalLbl, product_type,self.all_strck,self.rcvD)
        self.tcv.activate(self.last_id_in_col)

    def TxActivate(self, EirpTx, p1dB, TxCal, EirpTxtatus, eirpTxLbl,
                   p1dBStatus, p1dbLbl, TxCalStatus, txCalLbl, product_type, hw_version):
        from Tests.commFunctions import turn_search_mode, get_has_test_failed
        # turn_search_mode()  # turning search off
        if EirpTx and not get_has_test_failed():
            self.eirp_tx(EirpTxtatus, eirpTxLbl, product_type, hw_version)
        if p1dB and not get_has_test_failed():
            self.p1db(p1dBStatus, p1dbLbl, product_type, hw_version)
        if TxCal and not get_has_test_failed():
            self.tx_cal_verification(TxCalStatus, txCalLbl, product_type)

    # ==============================
    #       Rx
    # ==============================
    def eirp_rx(self, EirpRxStatus, eirpRxLbl, product_type):
        import Tests.EIRP_Rx as eir
        self.er = eir.eirp_rx(EirpRxStatus, eirpRxLbl, self.last_id_in_col, product_type,self.all_strck,self.rcvD)
        try:
            self.er.activate(self.rx_w_pnt)
        except:
            # default values:
            im.logger.log(logging.INFO, "eirp_rx using default values for rx working point.")
            # for freqs: 18, 19, 20, 21 GHz:
            self.rx_w_pnt = [[18000, 30, 8067.76], [19000, 25, 8697.17],
                             [20000, 25, 8379.93], [21000, 10, 5656.63]]
            self.er.activate(self.rx_w_pnt)

    def rx_gain_nf(self, RxGainNFStatus, rxGainNFLbl, product_type):
        import Tests.RxGainNnf as rgnf
        self.gnf = rgnf.rx_gain_nf(RxGainNFStatus, rxGainNFLbl, self.last_id_in_col, product_type,self.all_strck,self.rcvD)
        try:
            self.gnf.activate(self.rx_w_pnt)
        except:
            # default values:
            im.logger.log(logging.INFO, "rx_gain_nf using default values for rx working point.")
            self.rx_w_pnt = [[18000, 30, 8067.76], [19000, 25, 8697.17],
                             [20000, 25, 8379.93], [21000, 10, 5656.63]]
            self.gnf.activate(self.rx_w_pnt)

    def find_rx_work_pnt(self, RxGainNFStatus, rxGainNFLbl, product_type):
        import Tests.RxGainNnf as rgnf
        self.gnf = rgnf.rx_gain_nf(RxGainNFStatus, rxGainNFLbl, self.last_id_in_col, product_type,self.all_strck,self.rcvD)
        self.rx_w_pnt = self.gnf.find_working_point()

    def RxActivate(self, EirpRx, RxGainNF, EirpRxStatus, eirpRxLbl, RxGainNFStatus, rxGainNFLbl, product_type):
        from Tests.commFunctions import ipus_all
        # ipus_all()
        if EirpRx or RxGainNF:
            self.find_rx_work_pnt(RxGainNFStatus, rxGainNFLbl, product_type)
        if EirpRx:
            self.eirp_rx(EirpRxStatus, eirpRxLbl, product_type)
        if RxGainNF:
            self.rx_gain_nf(RxGainNFStatus, rxGainNFLbl, product_type)

    # ==============================
    #       Link Test
    # ==============================
    def gpsfix_test(self, gpsfixStatus, gpsFixLbl, product_type):
        import Tests.Gps_fix as gpfix

        self.gpsFixT = gpfix.gpsfix(gpsfixStatus, gpsFixLbl, product_type,self.all_strck,self.rcvD)
        self.gpsFixT.activate(self.last_id_in_col)

    # def full_link(self, full_linkStatus, fullLinkLbl, product_type, hw_version):
    #     import Tests.full_link as fL
    #     from Tests.commFunctions import turn_search_mode
    #     self.rcvD.turn_search_mode()  # turning search off
    #
    #     self.fullLink = fL.full_link(self.stOrDy, full_linkStatus, fullLinkLbl, self.last_id_in_col,
    #                                  product_type, hw_version)
    #     # self.fullLink.create_link()
    #     self.fullLink.activate_full_link()

    def down_link(self, down_linkStatus, downLinkLbl, product_type, hw_version):
        import Tests.downlink as dL
        # from Tests.commFunctions import turn_search_mode
        # self.rcvD.turn_search_mode()  # turning search off

        self.downLink = dL.down_link(self.stOrDy, down_linkStatus, downLinkLbl, self.last_id_in_col,
                                     product_type, hw_version,self.all_strck,self.rcvD,self.rcvDH,self.rcvC)
        # self.downLink.create_link()
        self.downLink.activate_down_link()

    def up_link(self, up_linkStatus, upLinkLbl, product_type, hw_version):
        import Tests.uplink as uL
        # from Tests.commFunctions import turn_search_mode
        # self.rcvD.turn_search_mode()  # turning search off

        self.upLink = uL.up_link(self.stOrDy, up_linkStatus, upLinkLbl, self.last_id_in_col,
                                     product_type, hw_version,self.all_strck,self.rcvD,self.rcvDH,self.rcvC)
        # self.upLink.create_link()
        self.upLink.activate_up_link()

    def write_general_data_db(self):
        # print(self.mycol)
        # x = self.mycol.find_one()
        # print(x)
        from Tests.commFunctions import get_serial_number, get_ecos_results, get_static_or_dynamic, \
            get_st_or_dy_int, get_product_type, get_hw_version, get_params_file, get_id_for_db_doc
        # self.last_id_in_col.set(self.mycol.find().sort('_id', pymongo.DESCENDING).limit(1)[0]['_id'] + 1)
        # print(f'self.last_id_in_col.get()2:{self.last_id_in_col.get()}')
        print(f'self.last_id_in_col.get()3:{get_id_for_db_doc()}')
        # unitAntType = ""  # 1 is static 2 is dynamic
        # if self.stOrDy == 1:
        #     unitAntType = "static"
        # elif self.stOrDy == 2:
        #     unitAntType = "dynamic"
        print(f"get_ecos_results:{get_ecos_results()}")
        print(f"get_serial_number:{get_serial_number()}")
        print(f"get_static_or_dynamic:{get_static_or_dynamic()}")
        print(f"get_st_or_dy_int:{get_st_or_dy_int()}")
        print(f"get_product_type:{get_product_type()}")
        print(f"get_hw_version:{get_hw_version()}")
        print(f"get_params_file:{get_params_file()}")
        print(f"get_params_file:{get_params_file()}")
        from Tests.commFunctions import get_tester_db_name
        general_data_diction = {
            "_id": self.last_id_in_col,
            "SN": get_serial_number(),
            "Tester_name": get_params_file()['name'],
            "Location": get_tester_db_name(),
            "Antenna_type": get_static_or_dynamic(),
            "Product_type": get_product_type(),
            "Test_Date_start": f'{datetime.now()}',
            "Test_Date_end": "",
            "Tests_failed": [],
            "Final_test_result": "started"
        }
        print(general_data_diction)
        # filter = {
        #     'Test_Date': {
        #         '$eq': datetime(2021, 12, 20, 13, 13, 7, tzinfo=timezone.utc)
        #     }
        # }
        # result = self.mycol['jabil_tester']['general_tester_data'].find(
        #     filter=filter
        # )
        # pdb.set_trace()
        self.mycol.insert_one(general_data_diction)

    def send_mail(self, sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',  # Tester770
                  receiver_address=['Jonatanm@hiskysat.com'],
                  # ,'bennyv@hiskysat.com','yoria@hiskysat.com','Raffaele_coviello@jabil.com','Vincenzo_ciccarelli@jabil.com','Raffaele_russo@jmail.com','Francesco_perrotta@jabil.com','Antonio_dellagatta@jabil.com'
                  message_subject=None,
                  mail_content=None):
        import smtplib
        from email.mime.text import MIMEText
        # from Tests.commFunctions import get_serial_number
        # if message_subject is None:
        #     message_subject = f'Terminal SN-{get_serial_number()} {self.general_result} the maintenance test.'
        # if mail_content is None:
        #     mail_content = f"""Terminal SN-{get_serial_number()} {self.general_result} the maintenance test. failed tests are:\n {self.tests_failed}.\n Please do not reply to this message via e - mail.This address is automated, unattended, and cannot help with questions or requests. """
        message = MIMEText(mail_content)
        message['From'] = sender_address
        message['To'] = ", ".join(receiver_address)
        message['Subject'] = message_subject  # The subject line
        # message['Body'] = mail_content
        session = smtplib.SMTP('smtp.gmail.com', 587)  # use gmail with port
        session.starttls()  # enable security
        session.login(sender_address, sender_pass)  # login with mail_id and password
        session.sendmail(sender_address, receiver_address, message.as_string())
        session.quit()
        print('Mail Sent')

    def get_docs_from_db(self, col_name=None, filter=None, sort=None, limit=None):
        result = ''
        from Tests.commFunctions import get_tester_db_name
        if col_name is not None:
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            # MONGO_DB_PASSWORD = "MG841752!"
            # myclient = pymongo.MongoClient(
            #     f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester?retryWrites=true&w=majority',tlsAllowInvalidCertificates=True)
            # mycol = myclient["jabil_tester1"][col_name]
            if filter is not None and sort is not None and limit is not None:
                result = mycol.find(filter=filter, sort=sort, limit=limit)
            elif filter is not None and sort is not None:
                result = mycol.find(filter=filter, sort=sort)
            elif filter is not None:
                result = mycol.find(filter=filter)
        return result

    def compare_docs(self, specific_doc, last_doc, objects_keys_list):
        compare_result = False
        count = 0
        for search_key in objects_keys_list:
            if specific_doc[search_key] * (100 - self.golden_unit_compare_precentage) / 100 < last_doc[search_key] < \
                    specific_doc[search_key] * (self.golden_unit_compare_precentage + 100) / 100:
                count += 1
        if count == len(objects_keys_list):
            compare_result = True
        return compare_result

    def burn_mac_address_to_mtds(self,mac_address):
        # change params in mtd0 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        from Tests.commFunctions import get_params_file, base_dir, turn_ps_on
        from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        mtd_to_burn = "0"
        extention_type = get_params_file()["paths"]["mtd0_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        kwargs = {"macaddr": mac_address}
        db3.change_mtd0_file(**kwargs)

        # burn mtd0 file to terminal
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
            im.logger.log(logging.ERROR, "burn mtd1 failed")
        print('mtd0 was changed and burn to terminal')
        im.logger.log(logging.INFO, "mtd0 was changed and burn to terminal")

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
            im.logger.log(logging.ERROR, "burn mtd1 failed")

        # reboot after mtd file burn
        print(f"rebooting terminal after mtd0 and mtd1 burn")
        im.logger.log(logging.INFO, "rebooting terminal after mtd0 and mtd1 burn")
        # pdb.set_trace()
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        # time.sleep(18)
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # pdb.set_trace()


    def activateAll(self, *guiInputs):
        from Drivers.Terminal.terminalStrucks import icd_strucks
        # what test was chosen:
        firstprep = guiInputs[0]
        imuGps = guiInputs[1]
        TcxoCal = guiInputs[2]
        EirpTx = guiInputs[3]
        p1dB = guiInputs[4]
        TxCal = guiInputs[5]
        EirpRx = guiInputs[6]
        RxGainNF = guiInputs[7]
        down_link = guiInputs[8]
        gps_fix_test = guiInputs[9]
        testType = guiInputs[10]
        testerName = guiInputs[11]
        product_type = guiInputs[12]  # "Ka" / "Ku"
        # if guiInputs[13] == "static":
        #     self.stOrDy = 1  # static
        # else:
        #     self.stOrDy = 2  # dynamic

        # status of tests:
        firstprepStatus = guiInputs[14]
        imuGpsStatus = guiInputs[15]
        TcxoCalStatus = guiInputs[16]
        EirpTxtatus = guiInputs[17]
        p1dBStatus = guiInputs[18]
        TxCalStatus = guiInputs[19]
        EirpRxStatus = guiInputs[20]
        RxGainNFStatus = guiInputs[21]
        down_linkStatus = guiInputs[22]
        gpsfixStatus = guiInputs[23]
        passFailGen = guiInputs[24]

        # inputs from GUI:
        testTypeVar = guiInputs[25]
        testerNameVar = guiInputs[26]
        self.unitSnum = guiInputs[27]
        product_typeVar = guiInputs[28]

        # --------------------------------------------
        # -------------- labels to update ------------
        # --------------------------------------------
        firstPrepLbl = guiInputs[29]
        imuGpsLbl = guiInputs[30]
        tcxoCalLbl = guiInputs[31]
        eirpTxLbl = guiInputs[32]
        p1dbLbl = guiInputs[33]
        txCalLbl = guiInputs[34]
        eirpRxLbl = guiInputs[35]
        rxGainNFLbl = guiInputs[36]
        gpsFixLbl = guiInputs[37]
        downLinkLbl = guiInputs[38]
        generalResLbl = guiInputs[39]
        voltageSweepLbl = guiInputs[40]
        voltageSweepStatus = guiInputs[41]
        voltage_sweep = guiInputs[42]
        hw_version = guiInputs[43]
        # jabil_eco_status = guiInputs[44]
        isjabil = guiInputs[44]
        # testVoltagecheck = guiInputs[45]
        up_linkStatus = guiInputs[45]
        upLinkLbl = guiInputs[46]
        up_link = guiInputs[47]

        try:
            # check if spike is open then close it
            # import psutil
            # import os
            # for proc in psutil.process_iter():
            #     if proc.name() == 'Spike.exe':
            #         os.system("taskkill /f /im Spike.exe")

            self.write_general_data_db()
            # self.write_general_data_db()
            # from Tests.commFunctions import change_to_another_db_and_col
            # self.db_col = change_to_another_db_and_col(self.collection_names[35], self.collection_names[34])
            self.db_names = self.db_col.get_db_list()
            print(f'self.db_namesgggg:{self.db_names}')
            # save relevent DBs for dashboard app
            col_name = self.collection_names[34]
            self.col_db = self.db_col.change_to_another_db_and_col(self.collection_names[35], col_name)
            db_names_exist_in_db = self.col_db.count_documents({'_id': 1})
            # for item in db_names:
            #     print(f'item:{item}')
            print(f'db_names_exist_in_db:{db_names_exist_in_db}')
            # pdb.set_trace()
            # db_names = []
            # if db_names_exist_in_db == 0:
            db_names = ['jabil_tester1']
            for item in self.tester_names_with_location2:
                print(f'item333:{item}')
                for val in self.db_names:
                    print(f'val222:{val}')
                    if val == item:
                        self.db_col.change_to_another_db(item)
                        collection_list = self.db_col.get_collection_list_of_db()
                        print(f'val333:{val}')
                        if 'general_tester_data' in collection_list:
                            db_names.append(val)
            print(f'db_names:{db_names}')
            self.col_db.update_one({'_id': 1}, {"$set": {'db_names': db_names}}, upsert=True)


            jabil_system_tester_review = {
                "_id": self.last_id_in_col,
                "serial number": f'S{str(self.unitSnum.get())}',
                "C": "CHISKY",
                "I": "IHISKY",
                "N": f"NHISKY_{testerName.upper()}",
                "P": "PFinal FVT",
                "T": "",
                "Test_Date_start": f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                "Test_Date_end": "",
                "MSW": "",
                "MHW": "",
                "tests_status": {},
            }

            from Tests.commFunctions import get_db_col, get_tester_db_name,get_db_collection_names
            self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[33])

            # pdb.set_trace()
            self.mycol.insert_one(jabil_system_tester_review)

        except pymongo.errors.ServerSelectionTimeoutError:
            print("SSL handshake failed, check internet connection !")
            im.logger.log(logging.ERROR, "SSL handshake failed, check internet connection !")
            tkinter.messagebox.showerror(title="Automation Data base",
                                         message="Couldn't connect to data base, check the internet connection.")
            exit(-1)
        # if product_type == "Ka":
        #     self.tester_params_path = '../TesterGUI/parameters.json'
        # elif product_type == "Ku":
        #     self.tester_params_path = '../TesterGUI/ku_configs.json'
        # with open(self.tester_params_path) as pf:
        #     parameters = json.load(pf)
        # parameters["cells"][0]["general_parameters"]["unit_serial_number"] = self.unitSnum.get()
        # with open(self.tester_params_path, 'w') as json_file:
        #     json.dump(parameters, json_file, indent=4)

        from Tests.commFunctions import ipus_all
        ipus_all(self.rcvC,self.all_strck)  # restart all equipment for tester

        print("Starting the test...")
        im.logger.log(logging.INFO, "Starting the test...")

        print(f"testType {testTypeVar.get()}, tester name {testerNameVar.get()},"
              f"product type {product_typeVar} product {self.stOrDy}, HW version {hw_version}")
        im.logger.log(logging.INFO, f"testType {testTypeVar.get()}, "
                                    f"tester name {testerNameVar.get()}, "
                                    f"product type {product_typeVar} product {self.stOrDy}, "
                                    f"HW version {hw_version}")

        # change params in mtd2 file
        # from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        # from Tests.commFunctions import get_serial_number, get_params_file
        # mtd_to_burn = "2"
        # extention_type = get_params_file()["paths"]["mtd2_extention"]
        # db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        # db3.upload_mtd_file_to_mongo()
        # db3.download_mtd_file_to_mongo()
        # kwargs = {"system_sn": get_serial_number()}
        # db3.change_mtd2_file(**kwargs)

        # creating mtd2 file
        # from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        # from Tests.commFunctions import get_serial_number, get_params_file, base_dir, send_reboot, turn_ps_on
        # from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        # mtd_to_burn = "2"
        # extention_type = get_params_file()["paths"]["mtd2_extention"]
        # db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        # db3.upload_mtd_file_to_mongo()
        # db3.download_mtd_file_to_mongo()
        # kwargs = {"system_sn": get_serial_number()}
        # db3.change_mtd2_file(**kwargs)

        # burn mtd2 file to terminal
        # file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        # file_name = str(file_name).replace('{num}', mtd_to_burn)
        # download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        # file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        # burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
        # print(f"rebooting terminal after mtd2 burn")
        # im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
        # turn_ps_on(0)
        # turn_ps_on()
        # time.sleep(18)

        from Tests.commFunctions import PicVresionError, LowpwrCurr, get_has_test_failed,get_product_type
        try:
            self.check_system_params()
            # ecos check
            self.jabil_ecos_obj = ''
            if isjabil and not get_has_test_failed():
                self.jabil_ecos_obj = self.check_ecos()
                print(f'self.jabil_ecos_obj:{self.jabil_ecos_obj}')
            if firstprep and not get_has_test_failed():
                self.first_prep(firstprepStatus, testTypeVar, testerNameVar, self.unitSnum, product_type,
                                self.stOrDy, self.last_id_in_col, firstPrepLbl, hw_version)
            if imuGps and not get_has_test_failed():
                self.imu_gps(imuGpsStatus, product_type, imuGpsLbl, hw_version)
            if TcxoCal and not get_has_test_failed():
                self.tcxo_cal(TcxoCalStatus, tcxoCalLbl, product_type, hw_version)
            self.TxActivate(EirpTx, p1dB, TxCal, EirpTxtatus, eirpTxLbl, p1dBStatus,
                            p1dbLbl, TxCalStatus, txCalLbl, product_type, hw_version)
            self.RxActivate(EirpRx, RxGainNF, EirpRxStatus, eirpRxLbl, RxGainNFStatus, rxGainNFLbl, product_type)
            if gps_fix_test and not get_has_test_failed():
                self.gpsfix_test(gpsfixStatus, gpsFixLbl, product_type)
            if voltage_sweep and not get_has_test_failed():
                self.voltage_sweep(voltageSweepStatus, product_type, hw_version, voltageSweepLbl)
            if down_link and not get_has_test_failed():
                self.down_link(down_linkStatus, downLinkLbl, product_type, hw_version)
            if up_link and not get_has_test_failed():
                self.up_link(up_linkStatus, upLinkLbl, product_type, hw_version)
            if not firstprep and not imuGps and not TcxoCal and not EirpTx and not gps_fix_test \
                    and not p1dB and not TxCal and not EirpRx and not RxGainNF and not voltage_sweep and not down_link and not up_link:
                print("No test was chosen. Choose a test and try again.")
                im.logger.log(logging.WARNING, "No test was chosen. Choose a test and try again.")
        except PicVresionError as err:
            tkinter.messagebox.showerror(logging.ERROR, f"PIC version error ! can't continue. the reason is:{err}")
        except LowpwrCurr:
            tkinter.messagebox.showerror(logging.ERROR, f"Voltage in unit with battery is too low ! can't continue. ")
        # except IndexError as Ierr:
        #    tkinter.messagebox.showerror(logging.ERROR, f"Index error. {Ierr}")

        self.rcvD.disconnect()
        self.rcvDH.disconnect()
        self.rcvC.disconnect()
        # general_result = "Pass"
        # passFailGen.set("Pass")
        # generalResLbl.config(bg="pale green")
        # tests_failed = []
        # self.tests_passed = ["firstprep","imu","TcxoCal","EirpTx","p1dB","TxCal","EirpRx","RxGainNF","gpsfix","voltage_sweep","full_link"]
        # if firstprepStatus.get().lower() == "fail" or imuGpsStatus.get().lower() == "fail" \
        #         or TcxoCalStatus.get().lower() == "fail" or EirpTxtatus.get().lower() == "fail" \
        #         or p1dBStatus.get().lower() == "fail" or TxCalStatus.get().lower() == "fail" \
        #         or EirpRxStatus.get().lower() == "fail" or RxGainNFStatus.get().lower() == "fail" \
        #         or full_linkStatus.get().lower() == "fail" or gpsfixStatus.get().lower() == "fail" \
        #         or voltageSweepStatus.get().lower() == "fail":
        #     general_result = "Fail"
        #     passFailGen.set("Fail")
        #     generalResLbl.config(bg="tomato")
        #     if firstprepStatus.get().lower() == "fail":
        #         tests_failed.append("firstprep")
        #     if imuGpsStatus.get().lower() == "fail":
        #         tests_failed.append("imu")
        #     if TcxoCalStatus.get().lower() == "fail":
        #         tests_failed.append("TcxoCal")
        #     if EirpTxtatus.get().lower() == "fail":
        #         tests_failed.append("EirpTx")
        #     if p1dBStatus.get().lower() == "fail":
        #         tests_failed.append("p1dB")
        #     if TxCalStatus.get().lower() == "fail":
        #         tests_failed.append("TxCal")
        #     if EirpRxStatus.get().lower() == "fail":
        #         tests_failed.append("EirpRx")
        #     if RxGainNFStatus.get().lower() == "fail":
        #         tests_failed.append("RxGainNF")
        #     if full_linkStatus.get().lower() == "fail":
        #         tests_failed.append("full_link")
        #     if gpsfixStatus.get().lower() == "fail":
        #         tests_failed.append("gpsfix")
        #     if voltageSweepStatus.get().lower() == "fail":
        #         tests_failed.append("voltage_sweep")

        # pdb.set_trace()
        self.tests_failed = []
        self.tests_passed = []
        myquery = {"_id": self.last_id_in_col}
        newvalues = {"tests_status": {}}
        # pdb.set_trace()
        print(f'self.jabil_ecos_obj2:{self.jabil_ecos_obj}')

        if self.ecos_check.lower() == "fail":
            self.tests_failed.append("ecos_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fecos_check"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif self.ecos_check.lower() == "pass":
            self.tests_passed.append("ecos_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mecos_check"] = "qP"
        if self.terminal_vs_tester_parmas_check.lower() == "fail":
            self.tests_failed.append("terminal_vs_tester_parmas_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fterminal_vs_tester_parmas_check"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif self.terminal_vs_tester_parmas_check.lower() == "pass":
            self.tests_passed.append("terminal_vs_tester_parmas_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mterminal_vs_tester_parmas_check"] = "qP"
        if firstprepStatus.get().lower() == "fail":
            self.tests_failed.append("firstprep")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Ffirst_prep"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif firstprepStatus.get().lower() == "pass":
            self.tests_passed.append("firstprep")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mfirst_prep"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if imuGpsStatus.get().lower() == "fail":
            self.tests_failed.append("imu")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fimu"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif imuGpsStatus.get().lower() == "pass":
            self.tests_passed.append("imu")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mimu"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if TcxoCalStatus.get().lower() == "fail":
            self.tests_failed.append("TcxoCal")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Ftcxo_calibation"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif TcxoCalStatus.get().lower() == "pass":
            self.tests_passed.append("TcxoCal")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mtcxo_calibation"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if EirpTxtatus.get().lower() == "fail":
            self.tests_failed.append("EirpTx")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Feirp_tx"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif EirpTxtatus.get().lower() == "pass":
            self.tests_passed.append("EirpTx")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Meirp_tx"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if p1dBStatus.get().lower() == "fail":
            self.tests_failed.append("p1dB")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fp1db"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif p1dBStatus.get().lower() == "pass":
            self.tests_passed.append("p1dB")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mp1db"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if TxCalStatus.get().lower() == "fail":
            self.tests_failed.append("TxCal")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Ftx_calibraion"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif TxCalStatus.get().lower() == "pass":
            self.tests_passed.append("TxCal")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mtx_calibraion"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if EirpRxStatus.get().lower() == "fail":
            self.tests_failed.append("EirpRx")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Feirp_rx"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif EirpRxStatus.get().lower() == "pass":
            self.tests_passed.append("EirpRx")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Meirp_rx"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if RxGainNFStatus.get().lower() == "fail":
            self.tests_failed.append("RxGainNF")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Frx_gain_an_nf"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif RxGainNFStatus.get().lower() == "pass":
            self.tests_passed.append("RxGainNF")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mrx_gain_an_nf"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if voltageSweepStatus.get().lower() == "fail":
            self.tests_failed.append("voltage_sweep")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fgps"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif voltageSweepStatus.get().lower() == "pass":
            self.tests_passed.append("voltage_sweep")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mgps"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if gpsfixStatus.get().lower() == "fail":
            self.tests_failed.append("gpsfix")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fvoltage_swep"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif gpsfixStatus.get().lower() == "pass":
            self.tests_passed.append("gpsfix")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mvoltage_swep"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if down_linkStatus.get().lower() == "fail":
            self.tests_failed.append("down_link")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fdown_link"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif down_linkStatus.get().lower() == "pass":
            self.tests_passed.append("down_link")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mdown_link"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        if up_linkStatus.get().lower() == "fail":
            self.tests_failed.append("up_link")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fup_link"] = "qF"
                # self.mycol.update_one(myquery, newvalues)
        elif up_linkStatus.get().lower() == "pass":
            self.tests_passed.append("up_link")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mup_link"] = "qP"
                # self.mycol.update_one(myquery, newvalues)
        print(f'newvalues:{newvalues}')
        # pdb.set_trace()
        newvalues = {"$set": newvalues}
        self.mycol.update_one(myquery, newvalues)
        # pdb.set_trace()

        if len(self.tests_failed) > 0:
            self.general_result = "Fail"
            passFailGen.set("Fail")
            generalResLbl.config(bg="tomato")
        else:
            self.general_result = "Pass"
            passFailGen.set("Pass")
            generalResLbl.config(bg="pale green")
            # pdb.set_trace()

        # SAVING MAC ADDRESS TO DB AND TERMINAL
        from Tests.commFunctions import get_serial_number, get_params_file
        from Drivers.mac_add_assign import mac_management
        mac_obj = mac_management()
        mac_serial_exist = mac_obj.checkIfSNExist(get_serial_number())
        # pdb.set_trace()
        print(f"mac_serial_exist:{mac_serial_exist}")
        print(f"isjabil:{isjabil}")
        print(f"self.tests_passed:{self.tests_passed}")
        print(f"len(self.tests_passed):{len(self.tests_passed)}")
        print(
            f"tests_count:{firstprep, imuGps, TcxoCal, EirpTx, p1dB, TxCal, EirpRx, RxGainNF, down_link, up_link, gps_fix_test, voltage_sweep}")
        if mac_serial_exist == '': #and len(self.tests_passed) == get_params_file()['tests_passed_count_for_giving_mac']: and isjabil == 1:
            # pdb.set_trace()
            self.mac_address = mac_obj.add_mac(get_serial_number())
            self.burn_mac_address_to_mtds(self.mac_address)
            # pdb.set_trace()
        elif mac_serial_exist != '': #and len(self.tests_passed) == get_params_file()['tests_passed_count_for_giving_mac']: and isjabil == 1:
            self.mac_address = mac_serial_exist
            self.burn_mac_address_to_mtds(self.mac_address)

        # add test results to general_tester_data
        from Tests.commFunctions import get_tester_db_name,get_id_for_db_doc
        myquery = {"_id": get_id_for_db_doc()}
        col_name = self.collection_names[14]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        newvalues = {"$set": {
            'mac_address': self.mac_address}}
        mycol.update_one(myquery, newvalues)

        # pdb.set_trace()
        # updating general_data_diction in general_tester_data col in db
        from Tests.commFunctions import get_tester_db_name
        self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[14])
        newvalues = {"$set": {"Final_test_result": self.general_result}}
        # pdb.set_trace()
        self.mycol.update_one(myquery, newvalues)
        newvalues = {"$set": {"Tests_failed": self.tests_failed}}
        # pdb.set_trace()
        self.mycol.update_one(myquery, newvalues)
        newvalues = {"$set": {"Test_Date_end": f"{datetime.now()}"}}
        # pdb.set_trace()
        self.mycol.update_one(myquery, newvalues)
        # newvalues = {"$set": {"Status": f"{self.general_result}"}}
        # self.mycol.update_one(myquery, newvalues)

        print(f'jabil_eco_status:{self.jabil_ecos_obj}')
        # pdb.set_trace()
        if self.jabil_ecos_obj != '':
            # updating jabil_system_tester_review dict in jabil_system_tester_review col in db
            self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[33])
            newvalues = {"$set": {"Test_Date_end": f"]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"}}
            self.mycol.update_one(myquery, newvalues)
            newvalues = {"$set": {"MSW": f"d{self.sw_terminal_version}"}}
            self.mycol.update_one(myquery, newvalues)
            jabil_eco_status_doc = self.jabil_ecos_obj.get_hisky_eco_from_db_2()
            for doc in jabil_eco_status_doc:
                jabil_eco_status_doc = doc
            print(f"jabil_eco_status_doc:{jabil_eco_status_doc}")
            newvalues = {"$set": {"MHW": f"q{'P' if jabil_eco_status_doc['Status'].lower() == 'pass' else 'F'}"}}
            self.mycol.update_one(myquery, newvalues)
            newvalues = {"$set": {"T": f"T{'P' if passFailGen.get().lower() == 'pass' else 'F'}"}}
            self.mycol.update_one(myquery, newvalues)

            # adding ecos pass/fail
            from Tests.commFunctions import get_ecos_results
            ecos_results = get_ecos_results()
            eco_results = {}
            for item in ecos_results:
                eco_results = eco_results | item
            newvalues = {"$set": {'ecos_results': eco_results}}
            self.mycol.update_one(myquery, newvalues)

            # create and save jabil log file
            from Tests.commFunctions import get_serial_number, get_base_dir,get_tester_db_name
            # self.mycol2 = "jabil_system_tester_review"
            # self.collection2 = self.mydb[self.mycol2]
            self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[33])
            last_system_tester_review_doc = self.mycol.find({"serial number": f"S{get_serial_number()}"}).sort(
                "_id", pymongo.DESCENDING).limit(1)
            d = list(last_system_tester_review_doc)[0]
            final_path = pathlib.Path(self.jabil_folder_path)
            filename = pathlib.Path(get_base_dir(), 'jabil_tester_reviews')
            filename.mkdir(exist_ok=True, parents=True)
            filepath = pathlib.Path(filename,
                                    f"{get_serial_number()}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{self.general_result.upper()}_SYSTEM_TESTER_REVIEW.txt")
            with open(filepath.as_posix(), 'w') as f:
                f.write(d['serial number'] + '\n')
                f.write(d['C'] + '\n')
                f.write(d['I'] + '\n')
                f.write(d['N'] + '\n')
                f.write(d['P'] + '\n')
                f.write(d['T'] + '\n')
                f.write(d['Test_Date_start'] + '\n')
                f.write(d['Test_Date_end'] + '\n')
                f.write('MSW\n@\n' + d['MSW'] + '\n@\n')
                f.write('MHW\n@\n' + d['MHW'] + '\n@\n')
                for k1, v1 in d['ecos_results'].items():
                    f.write(k1 + '\n@\n' + v1 + '\n@\n')
                for k, v in d['tests_status'].items():
                    f.write(k + '\n@\n' + v + '\n@\n')
            import shutil
            shutil.copy(filepath, final_path)
            # filepath.unlink()

        # change mtd2
        # change params in mtd2 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        from Tests.commFunctions import base_dir, turn_ps_on,get_params_file
        from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        db3.upload_mtd_file_to_mongo()
        db3.download_mtd_file_to_mongo()
        kwargs = {'rx_freq_offset': 0.0, "tpc_num_p1db": [10, 10, 10]}
        db3.change_mtd2_file(**kwargs)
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
            im.logger.log(logging.ERROR, "burn mtd1 failed")

        # reboot after mtd file burn
        print(f"rebooting terminal after mtd0 and mtd1 burn")
        im.logger.log(logging.INFO, "rebooting terminal after mtd0 and mtd1 burn")
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        # time.sleep(18)
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # pdb.set_trace()

        # GOLDEN UNIT CHECK
        golden_unit_comaper_result = []
        from Tests.commFunctions import get_serial_number

        # collection_names[0]
        # ambient_temp_specified_id_doc = self.get_docs_from_db(col_name='first_prep_ambient_temp', filter={'SN': get_serial_number(),'_id': 233})
        # ambient_temp_last_doc = self.get_docs_from_db(col_name='first_prep_ambient_temp', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['average_ambient_temp']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=ambient_temp_specified_id_doc, last_doc=ambient_temp_last_doc, objects_keys_list=objects_keys_list))

        # # collection_names[32]
        # sw_version_specified_id_doc = self.get_docs_from_db(col_name='sw_version_burned', filter={'SN': get_serial_number(),'_id': 365})
        # sw_version_last_doc = self.get_docs_from_db(col_name='sw_version_burned', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['sw_version_burned']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=sw_version_specified_id_doc, last_doc=sw_version_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[5]
        # pic_version_specified_id_doc = self.get_docs_from_db(col_name='first_prep_pic_version', filter={'SN': get_serial_number(),'_id': 335})
        # pic_version_last_doc = self.get_docs_from_db(col_name='first_prep_pic_version', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['version_sw','version_hw','cpld_reg']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=pic_version_specified_id_doc, last_doc=pic_version_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[15]
        # imu_specified_id_doc = self.get_docs_from_db(col_name='imu_gps_status', filter={'SN': get_serial_number(),'_id': 366})
        # imu_last_doc = self.get_docs_from_db(col_name='imu_gps_status', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['rx_freq_offset']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=imu_specified_id_doc, last_doc=imu_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[0]
        # tcxo_specified_id_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number(),'_id': 357})
        # tcxo_last_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['rx_freq_offset']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=tcxo_specified_id_doc, last_doc=tcxo_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[0]
        # tcxo_specified_id_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number(),'_id': 357})
        # tcxo_last_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['rx_freq_offset']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=tcxo_specified_id_doc, last_doc=tcxo_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[0]
        # tcxo_specified_id_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number(),'_id': 357})
        # tcxo_last_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['rx_freq_offset']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=tcxo_specified_id_doc, last_doc=tcxo_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[0]
        # tcxo_specified_id_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number(),'_id': 357})
        # tcxo_last_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['rx_freq_offset']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=tcxo_specified_id_doc, last_doc=tcxo_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[0]
        # tcxo_specified_id_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number(),'_id': 357})
        # tcxo_last_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['rx_freq_offset']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=tcxo_specified_id_doc, last_doc=tcxo_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[0]
        # tcxo_specified_id_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number(),'_id': 357})
        # tcxo_last_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['rx_freq_offset']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=tcxo_specified_id_doc, last_doc=tcxo_last_doc, objects_keys_list=objects_keys_list))
        #
        # # collection_names[0]
        # tcxo_specified_id_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number(),'_id': 357})
        # tcxo_last_doc = self.get_docs_from_db(col_name='tcxo_cal', filter={'SN': get_serial_number()}, sort=list({'_id': -1}.items()), limit=1)
        # objects_keys_list = ['rx_freq_offset']
        # golden_unit_comaper_result.append(self.compare_docs(specific_doc=tcxo_specified_id_doc, last_doc=tcxo_last_doc, objects_keys_list=objects_keys_list))
        #
        #
        #
        # for x in tcxo_specified_id_doc:
        #     print(f'x is: {x}')
        #     print(f"rx_freq_offset is: {x['rx_freq_offset']}")
        # for x1 in tcxo_last_doc:
        #     print(f'x1 is: {x1}')
        # pdb.set_trace()
        #
        from Tests.commFunctions import get_serial_number, get_params_file
        if get_serial_number() in get_params_file()['golden_units'] and isjabil == 1:
            if self.general_result.lower() == 'pass':
                self.send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                               receiver_address=['Jonatanm@hiskysat.com','bennyv@hiskysat.com','yoria@hiskysat.com','leiag@hiskysat.com','Raffaele_coviello@jabil.com','Vincenzo_ciccarelli@jabil.com','Raffaele_russo@jmail.com','Francesco_perrotta@jabil.com','Antonio_dellagatta@jabil.com'],
                               message_subject=f"Terminal SN-{get_serial_number()} {self.general_result} the maintenance test. ",
                               mail_content=f"Terminal SN-{get_serial_number()} {self.general_result} the maintenance test.\n"
                                            f"\nPlease do not reply to this message via e - mail.This address is automated, "
                                            f"unattended, and cannot help with questions or requests.")
            elif self.general_result.lower() == 'fail':
                self.send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                               receiver_address=['Jonatanm@hiskysat.com','bennyv@hiskysat.com','yoria@hiskysat.com','leiag@hiskysat.com','Raffaele_coviello@jabil.com','Vincenzo_ciccarelli@jabil.com','Raffaele_russo@jmail.com','Francesco_perrotta@jabil.com','Antonio_dellagatta@jabil.com'],
                               message_subject=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} {self.general_result} the maintenance test.PLEASE STOP PRODUCTION LINE AND CONTACT BENNY OR JONATAN.",
                               mail_content=f"Terminal SN-{get_serial_number()}  in tester {get_params_file()['name']} and location {get_params_file()['location']} {self.general_result} the maintenance test.\n{self.general_result}ed tests are:\n{self.tests_failed}."
                                            f"\nPLEASE STOP PRODUCTION LINE AND CONTACT BENNY OR JONATAN.\nPlease do not reply to this message via e - mail.This address is automated, "
                                            f"unattended, and cannot help with questions or requests.")

<<<<<<< Updated upstream
=======
        self.create_test_duration()
        self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[14])
        newvalues = {"$set": {"Test_Date_duration": f"{self.test_duration}"}}
        self.mycol.update_one(myquery, newvalues)

        newvalues = {"$set": {"Test_Date_end": f"{self.end_time}"}}
        self.mycol.update_one(myquery, newvalues)

>>>>>>> Stashed changes
        print("All Tests are Done.")
        im.logger.log(logging.INFO, "All Tests are Done.")
        # pdb.set_trace()
        # threading.main_thread()
        # from TesterGUI.TesterHiSGui import Tgui
        # from TesterGUI.TesterHiSGui import Tgui
        from Tests.commFunctions import turn_ps_on
        turn_ps_on(0)
        time.sleep(2)
        self.gui.stop_test_click(self.tests_failed, self.tests_passed, the_title='Test runs finished',
                                 the_message='All tests runs finished,thanks')


if __name__ == "__main__":
    import certifi

    MONGO_DB_PASSWORD = "MG841752!"

    con_str = \
        f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}' \
        f'@cluster0.nfwjm.mongodb.net/jabil_tester?retryWrites=true&w=majority'
    myclient = pymongo.MongoClient(con_str,tlsAllowInvalidCertificates=True)
    mydb = myclient.jabil_tester1
    print(mydb)
    # col_name = "articles"
    col_name = "general_tester_data"
    mycol = mydb[col_name]
    x = mycol.find_one()
    print(x)
    # my_all_test = all_tests()
    # my_all_test.activateAll()
    print("Done")
