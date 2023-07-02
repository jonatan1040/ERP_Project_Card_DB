from Drivers.Spectrum_bb60c import *
from Drivers.StepEngineCtrl import *
from Drivers.Terminal.iCDs import *
from Drivers.ExcelCtrl import *
from Drivers.DigAtt64bit import *
from Drivers.Terminal.SendDataMsg import *
from Tests.commFunctions import *
import TesterGUI.init_gui as im
from Tests.all_init import *
import logging
import json


class TxCalib(allInitDefinitions):
    def __init__(self, TxCalStatus, txCalLbl, product_type,all_strck,rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.mybb60csa = bb60c_scpi()
        self.status = []
        self.TxCalStatus = TxCalStatus
        self.txCalibLbl = txCalLbl
        self.prodType = product_type
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.rcvD.turn_search_mode()
        # if product_type == "Ka":
        #     self.params_file_path = '../TesterGUI/parameters.json'
        # elif product_type == "Ku":
        #     self.params_file_path = '../TesterGUI/parameters-ku.json'
        #
        # with open(self.params_file_path) as pf:
        #     self.parameters = json.load(pf)

        super().__init__()

    def get_sa_result(self):
        try:
            result = self.mybb60csa.peak_search()
            while result is None or isinstance(result, type(None)):
                time.sleep(5)
                print(f"{result} in result == None")
                result = self.get_sa_result()
                time.sleep(5)
            while result[1] == 0 or result[0] == 0:
                time.sleep(5)
                print(f"{result} in result[1] == 0 or result[0] == 0")
                result = self.get_sa_result()
                time.sleep(5)
            return result
        except TypeError:
            print("caught TypeError")
            time.sleep(8)
            self.mybb60csa.recover()
            self.get_sa_result()
        except:
            print("caught Exception")
            time.sleep(8)
            self.mybb60csa.recover()
            self.get_sa_result()

    def activate(self, id_general):
        im.logger.log(logging.INFO, f"TX Calibration Test Started at {datetime.now()}! ")

        self.TxCalStatus.set("Execution")
        self.txCalibLbl.config(bg="gold2")

        self.rcvD.poly_and_enable_status()
        dt = datetime.now().strftime('%d-%m-%Y')
        filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['debug_folder'])
        filename = str(filename).replace('{dt}', dt)
        filename = pathlib.Path(filename)
        filename.parent.mkdir(exist_ok=True, parents=True)
        logging.basicConfig(filename=filename, level=logging.DEBUG)

        freq_s = get_params_file()["tests"][5]["tx_cal"]["freq_tested"]

        angle_x = 0
        angle_y = 0
        res_cw = [0, -120]
        span = 0.5 * 1e6
        ref_lvl = -40.0

        # ----------System configuration before test:
        # -------------------------------------------
        # turn on tx
        logging.info("turning Tx on...")
        change_tx_state(2)
        self.rcvD.check_tx_state()
        open_Tx_pic() # only for static uut
        self.rcvD.turn_search_mode()  # 1d - 1

        gap_between_tx_cal()
        # calib to default -> off
        turn_tpc_calib(0)
        turn_lo_calib(1)

        logging.info("turning CW on...")
        set_cw()
        set_i_q(4000, 0)
        # --------------------------------------------

        self.ws6.append(["start time", datetime.now()])
        logging.info("configuring the excel...")
        self.ws6.append(["X", "Y", "uut Freq(GHz)", "tpc", "freq cw", "Pout-cw",
                    "freq lo", "Pout lo", "freq iq", "Pout iq", "daltaF cw-lo", "deltaF cw-iq", "daltaP cw-lo", "deltaP cw-iq" ])

        start_time = datetime.now()
        logging.info(f"starts at {start_time}")
        im.logger.log(logging.INFO, f"test Tx Cal started at {start_time}")
        print(start_time)

        tcxo_cal_dict = {
            "_id": id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            'date': datetime.now(),
            "start_time": start_time,
            "X": [],
            "Y": [],
            "uut_Freq(GHz)": [],
            "tpc": [],
            "freq_cw": [],
            "Pout_cw": [],
            "freq_lo": [],
            "Pout_lo": [],
            "freq_iq": [],
            "Pout_iq": [],
            "daltaF_cw-lo": [],
            "deltaF_cw-iq": [],
            "daltaP_cw-lo": [],
            "deltaP_cw-iq": [],
            "end_time": "3/09/2020 16:58:46 PM",
            "status": "pass",
            "details": []
        }

        self.mybb60csa.freq(3 * 1e9)
        self.mybb60csa.span(span)
        self.mybb60csa.rbw(50 * 1e3)
        self.mybb60csa.vbw(1 * 1e3)
        self.mybb60csa.ref_lvl(ref_lvl)

        try:
            for freq_i in freq_s:
                self.all_strck.Lmx2592FreqMsg["val"] = freq_i
                self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
                time.sleep(0.5)
                dynamic_antenna(rxtx=4, leftright=1, freq=freq_i, verShift=0, horShift=0)

                logging.info("config tester card ...")
                im.logger.log(logging.INFO, "config tester card ...")
                self.mytestercard.recover_connection()
                self.mytestercard.turn_on_amp_to_sa()
                if self.prodType == "Ka":
                    self.mytestercard.config_ka_downconverter(rfFreq=freq_i * 1e6, ifFreq=3000 * 1e6 + (self.parameters["downconverter_config"]["symbol_rate"] * self.parameters["downconverter_config"]["spread_factor"] * self.parameters["downconverter_config"]["constant"] * 1000))
                elif self.prodType == "Ku":
                    self.mytestercard.config_ku_downconverter(rfFreq=freq_i * 1e6, ifFreq=3000 * 1e6 + (self.parameters["downconverter_config"]["symbol_rate"] * self.parameters["downconverter_config"]["spread_factor"] * self.parameters["downconverter_config"]["constant"] * 1000))
                time.sleep(5)

                # TPC will be in p1dB point
                tpc_num = find_tpc(freq_i)

                print(f"freq is {freq_i} => tpc is {tpc_num}")
                im.logger.log(logging.INFO, f"freq is {freq_i} => tpc is {tpc_num}")
                set_TPC(tpc_num)

                res_cw = [0, -120]
                print(type(res_cw))
                im.logger.log(logging.DEBUG, f"type(res_cw) is {type(res_cw)}")

                print("waiting after changing freq... ")
                im.logger.log(logging.INFO, "waiting after changing freq... ")
                look_index = 0
                while (res_cw[1] < -80) and (look_index < 45):
                    self.mybb60csa.freq(2.999 * 1e9)
                    self.mybb60csa.ref_lvl(-20.0)
                    res_cw = self.get_sa_result()
                    print(f"res_cw[1] is {res_cw[1]}")
                    im.logger.log(logging.DEBUG, f"res_cw[1] is {res_cw[1]}")
                    ref_lvl = round(res_cw[1] + 25)
                    time.sleep(1)
                    look_index += 1
                    if look_index % 20 == 0:
                        self.all_strck.Lmx2592FreqMsg["val"] = freq_i
                        self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)

                res_lo = res_cw.copy()
                # measure Pout:
                logging.info("Read from sa...")
                look_index = 0
                while (res_cw[1] - res_lo[1] < 1) and (look_index < 10):
                    ref_lvl = -20.0  # to start far from signal
                    self.mybb60csa.freq(2.999 * 1e9)
                    self.mybb60csa.ref_lvl(ref_lvl)
                    time.sleep(1)
                    res_cw = self.get_sa_result()
                    ref_lvl = round(res_cw[1] + 20)
                    time.sleep(0.5)
                    self.mybb60csa.freq(3 * 1e9)
                    self.mybb60csa.ref_lvl(ref_lvl)
                    time.sleep(1)
                    res_lo = self.get_sa_result()
                    time.sleep(0.5)
                    look_index += 1
                if look_index > 9:
                    self.status.append("CW and LO signals were measured 10 times.")
                ref_lvl = round(res_lo[1] + 20)
                time.sleep(0.5)
                self.mybb60csa.rbw(10 * 1e3)
                self.mybb60csa.freq(3.001 * 1e9)
                time.sleep(1)
                self.mybb60csa.ref_lvl(ref_lvl)
                res_iq_emb = self.get_sa_result()
                time.sleep(0.5)
                self.ws6.append( [ angle_x, angle_y, float(freq_i * 1e6), int(tpc_num), float(res_cw[0]),
                              float(res_cw[1]), float(res_lo[0]), float(res_lo[1]), float(res_iq_emb[0]), float(res_iq_emb[1]),
                              float(res_cw[0] - res_lo[0]), float(res_cw[0] - res_iq_emb[0]),
                                   float(res_cw[1] - res_lo[1]), float(res_cw[1] - res_iq_emb[1]) ] )
                # db
                tcxo_cal_dict["X"].append(angle_x)
                tcxo_cal_dict["Y"].append(angle_x)
                tcxo_cal_dict["uut_Freq(GHz)"].append(round(float(freq_i * 1e6),2))
                tcxo_cal_dict["tpc"].append(round(int(tpc_num),2))
                tcxo_cal_dict["freq_cw"].append(round(float(res_cw[0]),2))
                tcxo_cal_dict["Pout_cw"].append(round(float(res_cw[1]),2))
                tcxo_cal_dict["freq_lo"].append(round(float(res_lo[0]),2))
                tcxo_cal_dict["Pout_lo"].append(round(float(res_lo[1]),2))
                tcxo_cal_dict["freq_iq"].append(round(float(res_iq_emb[0]),2))
                tcxo_cal_dict["Pout_iq"].append(round(float(res_iq_emb[1]),2))
                tcxo_cal_dict["daltaF_cw-lo"].append(round(float(res_cw[0] - res_lo[0]),2))
                tcxo_cal_dict["deltaF_cw-iq"].append(round(float(res_cw[0] - res_iq_emb[0]),2))
                tcxo_cal_dict["daltaP_cw-lo"].append(round(float(res_cw[1] - res_lo[1]),2))
                tcxo_cal_dict["deltaP_cw-iq"].append(round(float(res_cw[1] - res_iq_emb[1]),2))

                if abs(res_cw[1] - res_lo[1]) < 18:
                    self.ws6.append(["", "","","",""," unit out of range", float(res_cw[1] - res_lo[1]), " was < 18 "])
                    self.status.append(f"unit out of range {float(res_cw[1] - res_lo[1])} in freq {freq_i} was < 18")
                if abs(res_cw[1] - res_iq_emb[1]) < 25:
                    self.ws6.append(["", "", "", "", "", " unit out of range", float(res_cw[1] - res_iq_emb[1]), " was < 25 "])
                    self.status.append(f"unit out of range {float(res_cw[1] - res_iq_emb[1])} in freq {freq_i} was < 25")
                if abs(res_cw[0] - res_lo[0]) < 900000 or abs(res_cw[0] - res_lo[0]) > 1100000:
                    self.ws6.append(["", "","","",""," unit out of range", float(res_cw[0] - res_lo[0])])
                    self.status.append(f"unit out of range {float(abs(res_cw[0] - res_lo[0]))} in freq {freq_i} ")
                if abs(res_cw[0] - res_iq_emb[0]) < 1800000 or abs(res_cw[0] - res_iq_emb[0]) > 2200000:
                    self.ws6.append(["", "", "", "", "", " unit out of range", float(res_cw[0] - res_iq_emb[0])])
                    self.status.append(f"unit out of range {float(abs(res_cw[0] - res_iq_emb[0]))} in freq {freq_i} ")

            ref_lvl = -10
            self.mybb60csa.ref_lvl(ref_lvl)
            self.ws6.append(["status"])

            if len(self.status) == 0:
                self.TxCalStatus.set("Pass")
                self.txCalibLbl.config(bg="pale green")
                self.ws6.append(["", "Pass"])
                self.ws6.append(["", "The status is:"])
                # db
                tcxo_cal_dict["status"] = "Pass"
            else:
                self.ws6.append(self.status)
                self.TxCalStatus.set("Fail")
                self.txCalibLbl.config(bg="tomato")
                # db
                tcxo_cal_dict["status"] = "Fail"
                tcxo_cal_dict["details"] = self.status
                set_has_test_failed(True)


            self.ws6.append(["end time", datetime.now()])
            # db
            tcxo_cal_dict["end_time"] = datetime.now()
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[20]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            mycol.insert_one(tcxo_cal_dict)

            self.ws6.append(["duration", datetime.now() - start_time])
            print('Done Tx calibration !')
            im.logger.log(logging.INFO, f"duration {datetime.now() - start_time}")
            im.logger.log(logging.INFO, "Done Tx Cal test.")

        finally:
            print(datetime.now())
            logging.info(f"stoped at {datetime.now()}")
            set_cw(0)
            change_tx_state(1)
            self.mybb60csa.close_spike()
            self.mybb60csa.close_device()
            im.logger.log(logging.INFO, "saving excel...")
            self.me.set_product_type(self.prodType)
            self.me.saveTheWorkBookWithtimestamp()
            print(f'Done TX Calibration Test At {datetime.now()}!')
            im.logger.log(logging.INFO, f'Done TX Calibration Test At {datetime.now()}!')

