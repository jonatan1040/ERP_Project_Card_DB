import logging
import pdb
from datetime import datetime
import pymongo
import TesterGUI.init_gui as im
import tkinter.messagebox
import pathlib
from Tests.commFunctions import unitSerialnum, get_db_collection_names, \
    get_db_col, set_has_test_failed, get_has_test_failed, get_serial_number, \
    get_ecos_results, get_static_or_dynamic, get_st_or_dy_int, get_product_type, get_hw_version, get_params_file, \
    get_id_for_db_doc, get_tester_db_name, get_file_debugger, turn_ps_on, ipus_all, get_base_dir, PicVresionError, \
    LowpwrCurr, send_mail, get_testercard, get_16x16_ecos_results, get_is_manufacturer, get_tester_selected_name, \
    get_all_params_doc, get_is_16x16, get_real_test_status
from ecos.create_and_compare_ecos import CreateJabilEcos
import copy

from ecos.create_and_compare_ecos_16x16 import CreateManufacturerEcos
from ecos.sealing_serial_check import checkSealingEcos


class all_tests:
    def __init__(self, gui):
        self.rcvD = gui.rcvD
        self.rcvDH = gui.rcvDH
        self.rcvC = gui.rcvC
        self.all_strck = gui.all_strck
        self.terminal_vs_tester_parmas_check = 'fail'
        self.ecos_check = ''
        self._16x16ecos_check = ''
        self.sealing_test_status = ''
        self.sw_terminal_version = 'no version found'
        self.master = gui.win
        self.gui = gui
        self.unitSnum = unitSerialnum
        self.stOrDy = get_st_or_dy_int()
        self.last_id_in_col = get_id_for_db_doc()
        print(f"self.last_id_in_col:{self.last_id_in_col}")
        get_file_debugger().debug(f'self.last_id_in_col:{self.last_id_in_col}')
        self.mac_address = ''
        self.general_result = ''
        self.tester_names_with_location2 = gui.tester_names_with_location2
        self.jabil_folder_path = get_params_file()['paths']['jabil_folder']
        self.db_col = get_db_col()
        self.collection_names = get_db_collection_names()
        self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[14])
        self.init_time = datetime.now()
        self.init_time_from_test_start = datetime.now()
        self.end_time = 0
        self.test_duration = 0
        self.rma_status = None
        self.mytestercard = get_testercard()

    def create_test_duration(self, init_time, message):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))
        print(f'{message} self.end_time:{self.end_time}')
        get_file_debugger().debug(f'{message} self.end_time:{self.end_time}')
        print(f'{message} self.test_duration:{self.test_duration}')
        get_file_debugger().debug(f'{message} self.test_duration:{self.test_duration}')
        return self.test_duration, self.end_time

    # check MES system params (from get params from db in testerhisgui file) with params from configuration file (get_params_file)
    def check_system_params(self):
        im.logger.log(logging.INFO, "checking system params vs db")
        print(f'get_product_type().lower():{get_product_type().lower()}')
        get_file_debugger().debug(f'get_product_type().lower():{get_product_type().lower()}')
        print(f"get_params_file()['product_type'].lower():{get_params_file()['product_type'].lower()}")
        get_file_debugger().debug(
            f"get_params_file()['product_type'].lower():{get_params_file()['product_type'].lower()}")
        print(f"get_hw_version().lower():{get_hw_version().lower()}")
        get_file_debugger().debug(f"get_hw_version().lower():{get_hw_version().lower()}")
        print(f"get_params_file()['hardware_version'].lower():{get_params_file()['hardware_version'].lower()}")
        get_file_debugger().debug(
            f"get_params_file()['hardware_version'].lower():{get_params_file()['hardware_version'].lower()}")
        print(f"get_static_or_dynamic().lower():{get_static_or_dynamic().lower()}")
        get_file_debugger().debug(f"get_static_or_dynamic().lower():{get_static_or_dynamic().lower()}")
        print(f"get_params_file()['stORdy'].lower():{get_params_file()['stORdy'].lower()}")
        get_file_debugger().debug(f"get_params_file()['stORdy'].lower():{get_params_file()['stORdy'].lower()}")
        print(
            f"get_is_16x16() == bool(get_params_file()['tester_config']['is16x16']):{get_is_16x16() == bool(get_params_file()['tester_config']['is16x16'])}")
        get_file_debugger().debug(
            f"get_is_16x16() == bool(get_params_file()['tester_config']['is16x16']):{get_is_16x16() == bool(get_params_file()['tester_config']['is16x16'])}")
        if get_product_type().lower() == get_params_file()['product_type'].lower() and get_hw_version().lower() == \
                get_params_file()[
                    'hardware_version'].lower() and get_static_or_dynamic().lower() == get_params_file()[
            'stORdy'].lower() and get_is_16x16() == bool(get_params_file()['tester_config']['is16x16']):
            self.terminal_vs_tester_parmas_check = 'pass'
            im.logger.log(logging.INFO, "checking system params vs db pass")
            get_file_debugger().debug(f"checking system params vs db pass")
        else:
            set_has_test_failed(True)
            self.terminal_vs_tester_parmas_check = 'fail'
            im.logger.log(logging.INFO,
                          f"checking system params vs db fail, MES product_type is:{get_product_type()},db doc product_type is:{get_params_file()['product_type'].lower()}, MES hardware_version is:{get_hw_version()},db doc hardware_version is:{get_params_file()['hardware_version']}, MES stORdy is:{get_static_or_dynamic()},db doc stORdy is:{get_params_file()['stORdy']}, MES is16x16 is:{get_is_16x16()},db doc is16x16 is:{get_params_file()['tester_config']['is16x16']}")
            get_file_debugger().debug(
                f"checking system params vs db fail, MES product_type is:{get_product_type()},db doc product_type is:{get_params_file()['product_type'].lower()}, MES hardware_version is:{get_hw_version()},db doc hardware_version is:{get_params_file()['hardware_version']}, MES stORdy is:{get_static_or_dynamic()},db doc stORdy is:{get_params_file()['stORdy']}, MES is16x16 is:{get_is_16x16()},db doc is16x16 is:{get_params_file()['tester_config']['is16x16']}")
        message = f'check_system_params finish'
        self.test_duration, self.end_time = self.create_test_duration(self.init_time, message)

    # check jabil eco against hisky eco
    def check_sealing_ecos(self):
        im.logger.log(logging.INFO, "checking sealing test")
        print(f'checking sealing test')
        get_file_debugger().debug(f'checking sealing test')
        sealing_ecos = checkSealingEcos()
        self.sealing_result = sealing_ecos.get_sealing_test_result()
        self.rma_status = self.sealing_result[1]
        if self.sealing_result[0]:
            self.sealing_test_status = 'pass'
            im.logger.log(logging.INFO, f"sealing test result is: {self.sealing_test_status}")
        else:
            self.sealing_test_status = 'fail'
            im.logger.log(logging.INFO, f"sealing test result is: {self.sealing_test_status}")
        message = f'check_sealing_ecos finish'
        self.test_duration, self.end_time = self.create_test_duration(self.init_time, message)

    # check manufacturer eco against hisky eco
    def check_manufacturer_ecos(self):
        im.logger.log(logging.INFO, "checking ecos between manufacturer and hisky")
        manufacturer_ecos = CreateManufacturerEcos()
        manufacturer_ecos_return = manufacturer_ecos.create_manufacturer_eco_and_compare_with_hisky(self.rma_status)
        print(f'manufacturer_ecos_return:{manufacturer_ecos_return}')
        if manufacturer_ecos_return is not None:
            [manufacturer_pn_no_matches, manufacturer_rev_no_match] = manufacturer_ecos_return
        _16x16_ecos_results = get_16x16_ecos_results()
        print(f'_16x16_ecos_results:{_16x16_ecos_results}')
        get_file_debugger().debug(f'_16x16_ecos_results:{_16x16_ecos_results}')
        if manufacturer_ecos_return is not None:
            if manufacturer_pn_no_matches or manufacturer_rev_no_match:
                set_has_test_failed(True)
                self._16x16ecos_check = 'fail'
                im.logger.log(logging.INFO,
                              "checking ecos fail, hisky eco doc was found but there was a mismatch between hisky eco and manufacturer")
                send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                          receiver_address=get_params_file()["email_addresses"]["eco_manufacturer_mismatch"],
                          message_subject=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} has a mismatch between hisky eco and manufacturer",
                          mail_content=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} eco mismatch between hisky eco and manufacturer"
                                       f"pn_no_matches is: {manufacturer_pn_no_matches} and rev_no_match is: {manufacturer_rev_no_match}\n"
                                       f"please contact hisky tester support\n"
                                       f"\nPlease do not reply to this message via e - mail.This address is automated, "
                                       f"unattended, and cannot help with questions or requests.")
            else:
                self._16x16ecos_check = 'pass'
                im.logger.log(logging.INFO, "checking ecos between pass")
        else:
            set_has_test_failed(True)
            self._16x16ecos_check = 'fail'
            im.logger.log(logging.INFO, "checking ecos fail,hisky eco doc was not found")
            send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                      receiver_address=get_params_file()["email_addresses"]["hisky_eco_not_found_manufacturer"],
                      message_subject=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} could not find the eco from hisky",
                      mail_content=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} could not find the eco from hisky"
                                   f"please contact hisky tester support\n"
                                   f"\nPlease do not reply to this message via e - mail.This address is automated, "
                                   f"unattended, and cannot help with questions or requests.")

        message = f'manufacturer_ecos finish'
        self.test_duration, self.end_time = self.create_test_duration(self.init_time, message)
        return manufacturer_ecos

    # check jabil eco against hisky eco
    def check_ecos(self):
        im.logger.log(logging.INFO, "checking ecos between jabil and hisky")
        jabilecos = CreateJabilEcos()
        jabilecos_return = jabilecos.create_jabil_eco_and_compare_with_hisky(self.rma_status)
        print(f'jabilecos_return:{jabilecos_return}')
        if jabilecos_return is not None:
            [pn_no_matches, rev_no_match] = jabilecos_return
        ecos_results = get_ecos_results()
        print(f'ecos_results:{ecos_results}')

        get_file_debugger().debug(f'ecos_results:{ecos_results}')

        if jabilecos_return is not None:
            if pn_no_matches or rev_no_match:
                set_has_test_failed(True)
                self.ecos_check = 'fail'
                im.logger.log(logging.INFO,
                              "checking ecos fail, hisky eco doc was found but there was a mismatch between hisky eco and jabil")
                send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                          receiver_address=get_params_file()["email_addresses"]["eco_jabil_mismatch"],
                          message_subject=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} has a mismatch between hisky eco and jabil",
                          mail_content=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} eco mismatch between hisky eco and jabil"
                                       f"pn_no_matches is: {pn_no_matches} and rev_no_match is: {rev_no_match}\n"
                                       f"please contact hisky tester support\n"
                                       f"\nPlease do not reply to this message via e - mail.This address is automated, "
                                       f"unattended, and cannot help with questions or requests.")
            else:
                self.ecos_check = 'pass'
                im.logger.log(logging.INFO, "checking ecos between pass")
        else:
            set_has_test_failed(True)
            self.ecos_check = 'fail'
            im.logger.log(logging.INFO, "checking ecos fail,hisky eco doc was not found")
            send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                      receiver_address=get_params_file()["email_addresses"]["hisky_eco_not_found_jabil"],
                      message_subject=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} could not find the eco from hisky",
                      mail_content=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} could not find the eco from hisky"
                                   f"please contact hisky tester support\n"
                                   f"\nPlease do not reply to this message via e - mail.This address is automated, "
                                   f"unattended, and cannot help with questions or requests.")
        message = f'check_ecos finish'
        self.test_duration, self.end_time = self.create_test_duration(self.init_time, message)
        return jabilecos

    def first_prep(self, firstprepStatus, testTypeVar, testerNameVar, unitSnum, product_type,
                   stOrDy, last_id_in_col, firstPrepLbl, hw_version, isjabil):
        # firstprepStatus, testTypeVar, testerNameVar, self.unitSnum, product_typeVar,   0 - 4
        # self.stOrDy, self.last_id_in_col.get(), firstPrepLbl , hw_version              5 - 8
        import Tests.FirstPrep as fip
        print(f'firstprepStatus:{firstprepStatus}')
        get_file_debugger().debug(f'firstprepStatus:{firstprepStatus}')
        print(f'testTypeVar:{testTypeVar}')
        get_file_debugger().debug(f'testTypeVar:{testTypeVar}')
        print(f'testerNameVar:{testerNameVar}')
        get_file_debugger().debug(f'testerNameVar:{testerNameVar}')
        print(f'unitSnum:{unitSnum}')
        get_file_debugger().debug(f'unitSnum:{unitSnum}')
        print(f'product_type:{product_type}')
        get_file_debugger().debug(f'product_type:{product_type}')
        print(f'stOrDy:{stOrDy}')
        get_file_debugger().debug(f'stOrDy:{stOrDy}')
        print(f'last_id_in_col:{last_id_in_col}')
        get_file_debugger().debug(f'last_id_in_col:{last_id_in_col}')
        print(f'firstPrepLbl:{firstPrepLbl}')
        get_file_debugger().debug(f'firstPrepLbl:{firstPrepLbl}')
        print(f'hw_version:{hw_version}')
        get_file_debugger().debug(f'hw_version:{hw_version}')
        self.fp = fip.firstPrep(firstprepStatus, product_type, firstPrepLbl, self.all_strck, self.rcvD)
        self.sw_terminal_version = self.fp.activate(firstprepStatus, testTypeVar, testerNameVar, unitSnum, product_type,
                                                    stOrDy, last_id_in_col, firstPrepLbl, hw_version, isjabil)

    def imu_gps(self, imuGpsStatus, product_type, imuGpsLbl, hw_version):
        import Tests.ImuNGps as igps
        self.ig = igps.imuNgps(imuGpsStatus, product_type, imuGpsLbl, hw_version, self.all_strck, self.rcvD)
        self.ig.activate(self.last_id_in_col)

    def voltage_sweep(self, voltageSweepStatus, product_type, hw_version, voltageSweepLbl):
        import Tests.voltageSweep as vlttest
        # if hw_version == "V2":
        self.vt = vlttest.VoltageSweepTest(voltageSweepStatus, self.last_id_in_col, voltageSweepLbl, self.all_strck,
                                           self.rcvD)
        self.vt.activate()

    def tcxo_cal(self, TcxoCalStatus, tcxoCalLbl, product_type, hw_version):
        import Tests.TCXO_Cal as tcc
        self.tc = tcc.tcxo_cal(TcxoCalStatus, tcxoCalLbl, self.unitSnum.get(), product_type, hw_version, self.all_strck,
                               self.rcvD)
        self.tc.activate(self.last_id_in_col)
        print(f'self.all_strck:{self.all_strck}')
        get_file_debugger().debug(f'self.all_strck:{self.all_strck}')
        print(f'self.tc.all_strck:{self.tc.all_strck}')
        get_file_debugger().debug(f'self.tc.all_strck:{self.tc.all_strck}')

    def eirp_tx(self, EirpTxtatus, eirpTxLbl, product_type, hw_version):
        import Tests.EIRP_Tx as eit
        self.et = eit.eirp_tx(EirpTxtatus, self.last_id_in_col, eirpTxLbl, product_type, hw_version, self.all_strck,
                              self.rcvD)
        self.et.activate(self.stOrDy)

    def oscillation(self, oscillationStatus, oscillationLbl, product_type, hw_version):
        import Tests.oscillation_test as os
        self.os = os.Oscillation(self.unitSnum, self.stOrDy, oscillationStatus, oscillationLbl, product_type,
                                 hw_version, self.all_strck,
                                 self.rcvD)
        self.os.activate(self.last_id_in_col)

    def p1db(self, p1dBStatus, p1dbLbl, product_type, hw_version, is_p1db_active):
        import Tests.p1dB as p1d
        self.p1 = p1d.p1db(self.unitSnum, self.stOrDy, p1dBStatus, p1dbLbl, product_type, hw_version, self.all_strck,
                           self.rcvD, is_p1db_active)
        self.p1.activate(self.last_id_in_col)

    def tx_cal_verification(self, TxCalStatus, txCalLbl, product_type):
        import Tests.TxCal_LO_CWgap as txc
        self.tcv = txc.TxCalib(TxCalStatus, txCalLbl, product_type, self.all_strck, self.rcvD)
        self.tcv.activate(self.last_id_in_col)

    def eirp_rx(self, EirpRxStatus, eirpRxLbl, product_type):
        import Tests.EIRP_Rx as eir
        self.er = eir.eirp_rx(EirpRxStatus, eirpRxLbl, self.last_id_in_col, product_type, self.all_strck, self.rcvD)
        try:
            self.er.activate(self.rx_w_pnt)
        except:
            # for freqs: 18, 19, 20, 21 GHz:
            self.rx_w_pnt = [[18000, 30, 8067.76], [19000, 25, 8697.17],
                             [20000, 25, 8379.93], [21000, 10, 5656.63]]
            self.er.activate(self.rx_w_pnt)

    def rx_gain_nf(self, RxGainNFStatus, rxGainNFLbl, product_type):
        import Tests.RxGainNnf as rgnf
        self.gnf = rgnf.rx_gain_nf(RxGainNFStatus, rxGainNFLbl, self.last_id_in_col, product_type, self.all_strck,
                                   self.rcvD)
        try:
            self.gnf.activate(self.rx_w_pnt)
        except:
            self.rx_w_pnt = [[18000, 30, 8067.76], [19000, 25, 8697.17],
                             [20000, 25, 8379.93], [21000, 10, 5656.63]]
            self.gnf.activate(self.rx_w_pnt)

    def find_rx_work_pnt(self, RxGainNFStatus, rxGainNFLbl, product_type):
        import Tests.RxGainNnf as rgnf
        self.gnf = rgnf.rx_gain_nf(RxGainNFStatus, rxGainNFLbl, self.last_id_in_col, product_type, self.all_strck,
                                   self.rcvD)
        self.rx_w_pnt = self.gnf.find_working_point()

    def gpsfix_test(self, gpsfixStatus, gpsFixLbl, product_type):
        import Tests.Gps_fix as gpfix
        self.gpsFixT = gpfix.gpsfix(gpsfixStatus, gpsFixLbl, product_type, self.all_strck, self.rcvD)
        self.gpsFixT.activate(self.last_id_in_col)

    def down_link(self, down_linkStatus, downLinkLbl, product_type, hw_version, is_downlink_active, downlink_evm,
                  downlink_evmStatus, downlink_evmLbl):
        import Tests.downlink as dL
        self.downLink = dL.down_link(self.stOrDy, down_linkStatus, downLinkLbl,
                                     product_type, hw_version, self.all_strck, self.rcvD, self.rcvDH, self.rcvC,
                                     is_downlink_active, downlink_evm, downlink_evmStatus, downlink_evmLbl)
        self.downlink_evm_test_results = self.downLink.activate_down_link()

    def catalina_test(self, catalinaStatus, catalinaLbl, product_type, hw_version):
        import Tests.catalina as dL
        self.catalina = dL.catalina(self.stOrDy, catalinaStatus, catalinaLbl,
                                    product_type, hw_version, self.all_strck, self.rcvD, self.rcvDH, self.rcvC)
        self.catalina.activate_catalina()

    def up_link(self, up_linkStatus, upLinkLbl, product_type, hw_version, uplink_evm, uplink_evmStatus, uplink_evmLbl):
        import Tests.uplink as uL
        self.upLink = uL.up_link(self.stOrDy, up_linkStatus, upLinkLbl, self.last_id_in_col,
                                 product_type, hw_version, self.all_strck, self.rcvD, self.rcvDH, self.rcvC, uplink_evm,
                                 uplink_evmStatus, uplink_evmLbl)
        self.uplink_evm_test_results = self.upLink.activate_up_link()

    def logs_macs_and_burnning(self, logs_macs_and_burnning_status, logs_macs_and_burnning_lbl, product_type,
                               hw_version, isjabil, p1dBStatus):
        import Tests.logs_macs_and_burnning as lmb
        self.logsMacsAndBurnning = lmb.logs_macs_and_burnning(self.stOrDy, logs_macs_and_burnning_status,
                                                              logs_macs_and_burnning_lbl, self.last_id_in_col,
                                                              product_type, hw_version, isjabil, self.all_strck,
                                                              self.rcvD, self.rcvDH, self.rcvC, p1dBStatus)
        self.logsMacsAndBurnning.activate_logs_macs_and_burnning()

    def write_general_data_db(self, aws_connection_message):
        print(f'self.last_id_in_col.get()3:{get_id_for_db_doc()}')
        get_file_debugger().debug(f'self.last_id_in_col.get()3:{get_id_for_db_doc()}')
        print(f"get_ecos_results:{get_ecos_results()}")
        get_file_debugger().debug(f"get_ecos_results:{get_ecos_results()}")
        print(f"get_serial_number:{get_serial_number()}")
        get_file_debugger().debug(f"get_serial_number:{get_serial_number()}")
        print(f"get_static_or_dynamic:{get_static_or_dynamic()}")
        get_file_debugger().debug(f"get_static_or_dynamic:{get_static_or_dynamic()}")
        print(f"get_st_or_dy_int:{get_st_or_dy_int()}")
        get_file_debugger().debug(f"get_st_or_dy_int:{get_st_or_dy_int()}")
        print(f"get_product_type:{get_product_type()}")
        get_file_debugger().debug(f"get_product_type:{get_product_type()}")
        print(f"get_hw_version:{get_hw_version()}")
        get_file_debugger().debug(f"get_hw_version:{get_hw_version()}")
        print(f"get_params_file:{get_params_file()}")
        get_file_debugger().debug(f"get_params_file:{get_params_file()}")
        print(f'self.aws_connection_message6:{aws_connection_message}')

        def replace_dots_with_underscores(obj):
            new_obj = copy.deepcopy(obj)
            if isinstance(new_obj, dict):
                for key in list(new_obj.keys()):
                    new_key = key.replace(".", "_")
                    if new_key != key:
                        new_obj[new_key] = new_obj.pop(key)
                    new_obj[new_key] = replace_dots_with_underscores(new_obj[new_key])
            elif isinstance(new_obj, list):
                for i in range(len(new_obj)):
                    new_obj[i] = replace_dots_with_underscores(new_obj[i])
            return new_obj

        updated_doc = replace_dots_with_underscores(get_params_file())
        print(f"updated_doc:{updated_doc}")
        get_file_debugger().debug(f"updated_doc:{updated_doc}")

        general_data_diction = {
            "_id": self.last_id_in_col,
            "SN": get_serial_number(),
            "Tester_name": get_params_file()['name'],
            "Location": get_tester_db_name(),
            "Antenna_type": get_static_or_dynamic(),
            "Product_type": get_product_type(),
            "Tester_params": updated_doc,
            "Test_Date_start": f'{self.init_time}',
            "aws_connection_message": aws_connection_message,
            "Test_Date_end": "",
            "Test_Date_duration": "",
            "Tests_failed": [],
            "Final_test_result": "started"
        }
        print(f"general_data_diction:{general_data_diction}")
        get_file_debugger().debug(f"general_data_diction:{general_data_diction}")
        self.mycol.insert_one(general_data_diction)

    def get_docs_from_db(self, col_name=None, filter=None, sort=None, limit=None):
        result = ''
        if col_name is not None:
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            if filter is not None and sort is not None and limit is not None:
                result = mycol.find(filter=filter, sort=sort, limit=limit)
            elif filter is not None and sort is not None:
                result = mycol.find(filter=filter, sort=sort)
            elif filter is not None:
                result = mycol.find(filter=filter)
        return result

    def activateAll(self, *guiInputs):
        firstprep = guiInputs[0]
        imuGps = guiInputs[1]
        TcxoCal = guiInputs[2]
        EirpTx = guiInputs[3]
        oscillation = guiInputs[56]
        p1dB = guiInputs[4]
        TxCal = guiInputs[5]
        EirpRx = guiInputs[6]
        RxGainNF = guiInputs[7]
        down_link = guiInputs[8]
        gps_fix_test = guiInputs[9]
        testType = guiInputs[10]
        testerName = guiInputs[11]
        product_type = guiInputs[12]  # "Ka" / "Ku"
        firstprepStatus = guiInputs[14]
        imuGpsStatus = guiInputs[15]
        TcxoCalStatus = guiInputs[16]
        EirpTxtatus = guiInputs[17]
        p1dBStatus = guiInputs[18]
        TxCalStatus = guiInputs[19]
        EirpRxStatus = guiInputs[20]
        oscillationStatus = guiInputs[57]
        RxGainNFStatus = guiInputs[21]
        down_linkStatus = guiInputs[22]
        gpsfixStatus = guiInputs[23]
        passFailGen = guiInputs[24]
        testTypeVar = guiInputs[25]
        testerNameVar = guiInputs[26]
        self.unitSnum = guiInputs[27]
        product_typeVar = guiInputs[28]
        firstPrepLbl = guiInputs[29]
        imuGpsLbl = guiInputs[30]
        tcxoCalLbl = guiInputs[31]
        eirpTxLbl = guiInputs[32]
        oscillationLbl = guiInputs[58]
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
        isjabil = guiInputs[44]
        up_linkStatus = guiInputs[45]
        upLinkLbl = guiInputs[46]
        up_link = guiInputs[47]
        logs_macs_and_burnning = guiInputs[48]
        logs_macs_and_burnning_status = guiInputs[49]
        logs_macs_and_burnning_lbl = guiInputs[50]
        issau = guiInputs[51]
        catalina = guiInputs[52]
        catalinaStatus = guiInputs[53]
        catalinaLbl = guiInputs[54]
        is16x16 = guiInputs[55]
        aws_connection_message = guiInputs[60]
        is_p1db_active = guiInputs[61]
        is_downlink_active = guiInputs[62]
        downlink_evm = guiInputs[63]
        downlink_evmStatus = guiInputs[64]
        downlink_evmLbl = guiInputs[65]
        uplink_evm = guiInputs[66]
        uplink_evmStatus = guiInputs[67]
        uplink_evmLbl = guiInputs[68]

        print(f'self.aws_connection_message5:{aws_connection_message}')
        try:
            self.write_general_data_db(aws_connection_message)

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
            self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[33])
            self.mycol.insert_one(jabil_system_tester_review)

        except pymongo.errors.ServerSelectionTimeoutError:
            print("SSL handshake failed, check internet connection !")
            get_file_debugger().debug("SSL handshake failed, check internet connection !")
            im.logger.log(logging.ERROR, "SSL handshake failed, check internet connection !")
            tkinter.messagebox.showerror(title="Automation Data base",
                                         message="Couldn't connect to data base, check the internet connection.")
            exit(-1)

        message = f'create doc in DB collection of general_tester_data'
        self.test_duration, self.end_time = self.create_test_duration(self.init_time, message)
        self.init_time = datetime.now()

        ipus_all(self.rcvC, self.all_strck)  # restart all equipment for tester

        message = f'ipus_all'
        self.test_duration, self.end_time = self.create_test_duration(self.init_time, message)
        self.init_time = datetime.now()

        self.mytestercard.recover_connection()
        print("Starting the test...")
        get_file_debugger().debug("SSL handshake failed, check internet connection !")
        im.logger.log(logging.INFO, "Starting the tests...")
        print(f"testType: {testTypeVar.get()}, tester name: {testerNameVar.get()},"
              f"product type: {product_typeVar} product: {self.stOrDy}, HW version: {hw_version}")
        get_file_debugger().debug(f"testType {testTypeVar.get()}, tester name {testerNameVar.get()},"
                                  f"product type {product_typeVar} product {self.stOrDy}, HW version {hw_version}")
        im.logger.log(logging.INFO, f"testType {testTypeVar.get()}, "
                                    f"tester name {testerNameVar.get()}, "
                                    f"product type {product_typeVar} product {self.stOrDy}, "
                                    f"HW version {hw_version}")
        try:
            if isjabil:
                self.check_system_params()
                self.init_time = datetime.now()
            if isjabil and not get_has_test_failed() and get_serial_number() not in get_params_file()["golden_units"]:
                self.check_sealing_ecos()
                self.init_time = datetime.now()
            if is16x16 and get_is_manufacturer() and not get_has_test_failed() and get_serial_number() not in \
                    get_params_file()["golden_units"]:
                self.check_manufacturer_ecos()
                self.init_time = datetime.now()
            # ecos check
            self.jabil_ecos_obj = ''
            if isjabil and get_serial_number() not in get_params_file()["golden_units"] and not get_has_test_failed():
                self.jabil_ecos_obj = self.check_ecos()
                print(f'self.jabil_ecos_obj:{self.jabil_ecos_obj}')
                get_file_debugger().debug(f'self.jabil_ecos_obj:{self.jabil_ecos_obj}')
                self.init_time = datetime.now()
            #     remove all that use get_params_files or anything related to sw +qspi version before here
            #     only now set the params file and the sw+qspi version
            # set params file for the run
            # set the sq+qspi+st version

            # self.tester_selected_name = get_tester_selected_name()
            # self.all_params_docs = get_all_params_doc()
            # for tests_config in self.all_params_docs:
            #     print(f"tests_config['name']:{tests_config['name']}")
            #     print(f"tests_config['type']:{tests_config['type']}")
            #     if tests_config['name'] == self.tester_selected_name and tests_config['type'] == "debug":
            #         check from ecos (jabil/manu) what is the system name
            #
            #         set_product_type(self.product_type.get())
            #         set_hw_version(self.hw_version.get(), self.isjabil.get())
            #         set_static_or_dynamic(self.stOrDy.get())
            #         set_is_sau(self.issau.get())
            #         set_is_16x16(self.is16x16.get())
            #         set_is_manufacturer(self.ismanufacturer.get())
            #
            #         get from mongo according to system

            if gps_fix_test and not get_has_test_failed():
                self.gpsfix_test(gpsfixStatus, gpsFixLbl, product_type)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    gpsfixStatus = get_real_test_status()["gpsfixStatus"]

            if firstprep and not get_has_test_failed():
                self.first_prep(firstprepStatus, testTypeVar, testerNameVar, self.unitSnum, product_type,
                                self.stOrDy, self.last_id_in_col, firstPrepLbl, hw_version, isjabil)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    firstprepStatus = get_real_test_status()["firstprepStatus"]
            if imuGps and not get_has_test_failed():
                self.imu_gps(imuGpsStatus, product_type, imuGpsLbl, hw_version)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    imuGpsStatus = get_real_test_status()["imuGpsStatus"]
            if voltage_sweep and not get_has_test_failed():
                self.voltage_sweep(voltageSweepStatus, product_type, hw_version, voltageSweepLbl)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    voltageSweepStatus = get_real_test_status()["voltageSweepStatus"]
            if TcxoCal and not get_has_test_failed():
                self.tcxo_cal(TcxoCalStatus, tcxoCalLbl, product_type, hw_version)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    TcxoCalStatus = get_real_test_status()["TcxoCalStatus"]
            if EirpTx and not get_has_test_failed():
                self.eirp_tx(EirpTxtatus, eirpTxLbl, product_type, hw_version)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    EirpTxtatus = get_real_test_status()["EirpTxtatus"]
            # print(f"EirpTx:{EirpTx},isjabil:{isjabil}")
            # if not EirpTx and not isjabil:
            if oscillation and not get_has_test_failed():
                self.oscillation(oscillationStatus, oscillationLbl, product_type, hw_version)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    oscillationStatus = get_real_test_status()["oscillationStatus"]
            if p1dB and not get_has_test_failed():
                self.p1db(p1dBStatus, p1dbLbl, product_type, hw_version, is_p1db_active)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    p1dBStatus = get_real_test_status()["p1dBStatus"]
            if TxCal and not get_has_test_failed():
                self.tx_cal_verification(TxCalStatus, txCalLbl, product_type)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    TxCalStatus = get_real_test_status()["TxCalStatus"]
            # if EirpRx or RxGainNF:
            #     self.find_rx_work_pnt(RxGainNFStatus, rxGainNFLbl, product_type)
            #     RxGainNFStatus = get_real_test_status()["RxGainNFStatus"]
            if EirpRx:
                self.eirp_rx(EirpRxStatus, eirpRxLbl, product_type)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    EirpRxStatus = get_real_test_status()["EirpRxStatus"]
            if RxGainNF:
                self.rx_gain_nf(RxGainNFStatus, rxGainNFLbl, product_type)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    RxGainNFStatus = get_real_test_status()["RxGainNFStatus"]
            if down_link and not get_has_test_failed():
                # pdb.set_trace()
                self.down_link(down_linkStatus, downLinkLbl, product_type, hw_version, is_downlink_active, downlink_evm,
                               downlink_evmStatus, downlink_evmLbl)
                # pdb.set_trace()
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    down_linkStatus = get_real_test_status()["down_linkStatus"]
                    if downlink_evm == 1 and self.downlink_evm_test_results:
                        downlink_evmStatus = get_real_test_status()["downlink_evmStatus"]
            if catalina and not get_has_test_failed():
                self.catalina_test(catalinaStatus, catalinaLbl, product_type, hw_version)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    catalinaStatus = get_real_test_status()["catalinaStatus"]
            if up_link and not get_has_test_failed():
                self.up_link(up_linkStatus, upLinkLbl, product_type, hw_version, uplink_evm, uplink_evmStatus,
                             uplink_evmLbl)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    up_linkStatus = get_real_test_status()["up_linkStatus"]
                    if uplink_evm == 1 and self.uplink_evm_test_results:
                        uplink_evmStatus = get_real_test_status()["uplink_evmStatus"]
            if logs_macs_and_burnning and not get_has_test_failed():
                self.logs_macs_and_burnning(logs_macs_and_burnning_status, logs_macs_and_burnning_lbl, product_type,
                                            hw_version, isjabil, p1dBStatus)
                if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
                    logs_macs_and_burnning_status = get_real_test_status()["logs_macs_and_burnning_status"]
            if not firstprep and not imuGps and not TcxoCal and not EirpTx and not oscillation and not gps_fix_test \
                    and not p1dB and not TxCal and not EirpRx and not RxGainNF and not voltage_sweep and not down_link and not catalina and not up_link and not logs_macs_and_burnning:
                print("No test was chosen. Choose a test and try again.")
                get_file_debugger().debug("No test was chosen. Choose a test and try again.")
                im.logger.log(logging.WARNING, "No test was chosen. Choose a test and try again.")
        except PicVresionError as err:
            tkinter.messagebox.showerror(logging.ERROR, f"PIC version error ! can't continue. the reason is:{err}")
        except LowpwrCurr:
            tkinter.messagebox.showerror(logging.ERROR, f"Voltage in unit with battery is too low ! can't continue. ")

        self.tests_failed = []
        self.tests_passed = []
        myquery = {"_id": self.last_id_in_col}
        newvalues = {"tests_status": {}}
        print(f'self.jabil_ecos_obj2:{self.jabil_ecos_obj}')
        get_file_debugger().debug(f'self.jabil_ecos_obj2:{self.jabil_ecos_obj}')

        if self.sealing_test_status == "fail":
            self.tests_failed.append("sealing_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fsealing_check"] = "qF"
        elif self.sealing_test_status == "pass":
            self.tests_passed.append("sealing_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Msealing_check"] = "qP"
        if self._16x16ecos_check.lower() == "fail":
            self.tests_failed.append("manufacturer_ecos_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fecos_check"] = "qF"
        elif self._16x16ecos_check.lower() == "pass":
            self.tests_passed.append("manufacturer_ecos_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mecos_check"] = "qP"
        if self.ecos_check.lower() == "fail":
            self.tests_failed.append("ecos_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fecos_check"] = "qF"
        elif self.ecos_check.lower() == "pass":
            self.tests_passed.append("ecos_check")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mecos_check"] = "qP"
        # if self.terminal_vs_tester_parmas_check.lower() == "fail":
        #     self.tests_failed.append("terminal_vs_tester_parmas_check")
        #     if self.jabil_ecos_obj != '':
        #         newvalues["tests_status"]["Fterminal_vs_tester_parmas_check"] = "qF"
        # elif self.terminal_vs_tester_parmas_check.lower() == "pass":
        #     self.tests_passed.append("terminal_vs_tester_parmas_check")
        #     if self.jabil_ecos_obj != '':
        #         newvalues["tests_status"]["Mterminal_vs_tester_parmas_check"] = "qP"
        if gpsfixStatus.get().lower() == "fail":
            self.tests_failed.append("gpsfix")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fgps"] = "qF"
        elif gpsfixStatus.get().lower() == "pass":
            self.tests_passed.append("gpsfix")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mgps"] = "qP"
        if firstprepStatus.get().lower() == "fail":
            self.tests_failed.append("firstprep")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Ffirst_prep"] = "qF"
        elif firstprepStatus.get().lower() == "pass":
            self.tests_passed.append("firstprep")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mfirst_prep"] = "qP"
        if imuGpsStatus.get().lower() == "fail":
            self.tests_failed.append("imu")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fimu"] = "qF"
        elif imuGpsStatus.get().lower() == "pass":
            self.tests_passed.append("imu")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mimu"] = "qP"
        if voltageSweepStatus.get().lower() == "fail":
            self.tests_failed.append("voltage_sweep")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fvoltage_sweep"] = "qF"
        elif voltageSweepStatus.get().lower() == "pass":
            self.tests_passed.append("voltage_sweep")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mvoltage_sweep"] = "qP"
        if TcxoCalStatus.get().lower() == "fail":
            self.tests_failed.append("TcxoCal")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Ftcxo_calibation"] = "qF"
        elif TcxoCalStatus.get().lower() == "pass":
            self.tests_passed.append("TcxoCal")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mtcxo_calibation"] = "qP"
        if EirpTxtatus.get().lower() == "fail":
            self.tests_failed.append("EirpTx")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Feirp_tx"] = "qF"
        elif EirpTxtatus.get().lower() == "pass":
            self.tests_passed.append("EirpTx")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Meirp_tx"] = "qP"
        if oscillationStatus.get().lower() == "fail":
            self.tests_failed.append("oscillation")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Foscillation"] = "qF"
        elif oscillationStatus.get().lower() == "pass":
            self.tests_passed.append("oscillation")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Moscillation"] = "qP"
        if p1dBStatus.get().lower() == "fail":
            self.tests_failed.append("p1dB")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fp1db"] = "qF"
        elif p1dBStatus.get().lower() == "pass":
            self.tests_passed.append("p1dB")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mp1db"] = "qP"
        if TxCalStatus.get().lower() == "fail":
            self.tests_failed.append("TxCal")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Ftx_calibraion"] = "qF"
        elif TxCalStatus.get().lower() == "pass":
            self.tests_passed.append("TxCal")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mtx_calibraion"] = "qP"
        if EirpRxStatus.get().lower() == "fail":
            self.tests_failed.append("EirpRx")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Feirp_rx"] = "qF"
        elif EirpRxStatus.get().lower() == "pass":
            self.tests_passed.append("EirpRx")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Meirp_rx"] = "qP"
        if RxGainNFStatus.get().lower() == "fail":
            self.tests_failed.append("RxGainNF")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Frx_gain_an_nf"] = "qF"
        elif RxGainNFStatus.get().lower() == "pass":
            self.tests_passed.append("RxGainNF")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mrx_gain_an_nf"] = "qP"
        if down_linkStatus.get().lower() == "fail":
            self.tests_failed.append("down_link")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fdown_link"] = "qF"
        elif down_linkStatus.get().lower() == "pass":
            self.tests_passed.append("down_link")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mdown_link"] = "qP"
        if downlink_evmStatus.get().lower() == "fail":
            self.tests_failed.append("downlink_evm")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fdownlink_evm"] = "qF"
        elif downlink_evmStatus.get().lower() == "pass":
            self.tests_passed.append("downlink_evm")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mdownlink_evm"] = "qP"
        if up_linkStatus.get().lower() == "fail":
            self.tests_failed.append("up_link")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fup_link"] = "qF"
        elif up_linkStatus.get().lower() == "pass":
            self.tests_passed.append("up_link")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mup_link"] = "qP"
        if uplink_evmStatus.get().lower() == "fail":
            self.tests_failed.append("uplink_evm")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Fuplink_evm"] = "qF"
        elif uplink_evmStatus.get().lower() == "pass":
            self.tests_passed.append("uplink_evm")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Muplink_evm"] = "qP"
        if logs_macs_and_burnning_status.get().lower() == "fail":
            self.tests_failed.append("logs_macs_and_burnning")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Flogs_macs_and_burnning"] = "qF"
        elif logs_macs_and_burnning_status.get().lower() == "pass":
            self.tests_passed.append("logs_macs_and_burnning")
            if self.jabil_ecos_obj != '':
                newvalues["tests_status"]["Mlogs_macs_and_burnning"] = "qP"
        print(f'newvalues:{newvalues}')
        get_file_debugger().debug(f'newvalues:{newvalues}')
        newvalues = {"$set": newvalues}
        self.mycol.update_one(myquery, newvalues)

        if get_params_file()['tests'][0]['firstPrep']['light_indecatore'] == 1:
            from Tests.commFunctions import turn_light_indecatore
            turn_light_indecatore(1, 2, '192.168.1.10')
        if len(self.tests_failed) > 0:
            self.general_result = "Fail"
            passFailGen.set("Fail")
            generalResLbl.config(bg="tomato")
            if get_params_file()['tests'][0]['firstPrep']['light_indecatore'] == 1:
                from Tests.commFunctions import turn_light_indecatore
                turn_light_indecatore(2, 1, '192.168.1.11')
        else:
            self.general_result = "Pass"
            passFailGen.set("Pass")
            generalResLbl.config(bg="pale green")
            if get_params_file()['tests'][0]['firstPrep']['light_indecatore'] == 1:
                from Tests.commFunctions import turn_light_indecatore
                turn_light_indecatore(1, 1, '192.168.1.11')

        # updating general_data_diction in general_tester_data col in db
        self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[14])
        newvalues = {"$set": {"Final_test_result": self.general_result}}
        self.mycol.update_one(myquery, newvalues)
        newvalues = {"$set": {"Tests_failed": self.tests_failed}}
        self.mycol.update_one(myquery, newvalues)

        # if get_params_file()["tester_config"]["without_checking_pass_fail_carteira"] == 1:
        #     passFailGen = "Pass"

        print(f'jabil_eco_status:{self.jabil_ecos_obj}')
        get_file_debugger().debug(f'jabil_eco_status:{self.jabil_ecos_obj}')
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
            get_file_debugger().debug(f"jabil_eco_status_doc:{jabil_eco_status_doc}")
            newvalues = {"$set": {"MHW": f"q{'P' if jabil_eco_status_doc['Status'].lower() == 'pass' else 'F'}"}}
            self.mycol.update_one(myquery, newvalues)
            newvalues = {"$set": {"T": f"T{'P' if passFailGen.get().lower() == 'pass' else 'F'}"}}
            self.mycol.update_one(myquery, newvalues)

            # adding ecos pass/fail
            ecos_results = get_ecos_results()
            eco_results = {}
            for item in ecos_results:
                eco_results = eco_results | item
            newvalues = {"$set": {'ecos_results': eco_results}}
            self.mycol.update_one(myquery, newvalues)

            # create and save jabil log file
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
            # Define the folder path
            extra_path = pathlib.Path("C:/jabil_tester_reviews")
            # Ensure the folder exists
            extra_path.mkdir(parents=True, exist_ok=True)
            shutil.copy(filepath, extra_path / pathlib.Path(filepath).name)

        if get_serial_number() in get_params_file()['golden_units'] and isjabil == 1:
            if self.general_result.lower() == 'pass':
                send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                          receiver_address=get_params_file()["email_addresses"][
                              "golden_unit_in_jabil_maintenance_result"],
                          message_subject=f"Terminal SN-{get_serial_number()} {self.general_result} the maintenance test. ",
                          mail_content=f"Terminal SN-{get_serial_number()}  in tester {get_params_file()['name']} and location {get_params_file()['location']} {self.general_result} the maintenance test.\n"
                                       f"\nPlease do not reply to this message via e - mail.This address is automated, "
                                       f"unattended, and cannot help with questions or requests.")
            elif self.general_result.lower() == 'fail':
                send_mail(sender_address='hiskytester@gmail.com', sender_pass='xfajhqthtwftwtow',
                          receiver_address=get_params_file()["email_addresses"][
                              "golden_unit_in_jabil_maintenance_result"],
                          message_subject=f"Terminal SN-{get_serial_number()} in tester {get_params_file()['name']} and location {get_params_file()['location']} {self.general_result} the maintenance test.PLEASE STOP PRODUCTION LINE AND CONTACT BENNY OR JONATAN.",
                          mail_content=f"Terminal SN-{get_serial_number()}  in tester {get_params_file()['name']} and location {get_params_file()['location']} {self.general_result} the maintenance test.\n{self.general_result}ed tests are:\n{self.tests_failed}."
                                       f"\nPLEASE STOP PRODUCTION LINE AND CONTACT BENNY OR JONATAN.\nPlease do not reply to this message via e - mail.This address is automated, "
                                       f"unattended, and cannot help with questions or requests.")

        message = f'finish all_tests'
        self.create_test_duration(self.init_time_from_test_start, message)
        self.mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), self.collection_names[14])
        newvalues = {"$set": {"Test_Date_duration": f"{self.test_duration}"}}
        self.mycol.update_one(myquery, newvalues)
        newvalues = {"$set": {"Test_Date_end": f"{self.end_time}"}}
        self.mycol.update_one(myquery, newvalues)

        print("All Tests are Done.")
        get_file_debugger().debug("All Tests are Done.")
        im.logger.log(logging.INFO, "All Tests are Done.")

        if self.general_result != '':
            turn_ps_on(0)

        self.gui.stop_test_click(self.tests_failed, self.tests_passed, the_title='Test runs finished',
                                 the_message='All tests runs finished,thanks')
