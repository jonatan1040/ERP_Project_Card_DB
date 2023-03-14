from Drivers.SigGenCtrl import *
from Drivers.Spectrum_bb60c import *
from Drivers.StepEngineCtrl import *
from Drivers.Terminal.iCDs import *
from Drivers.ExcelCtrl import *
from Drivers.DigAtt64bit import *
from Drivers.Terminal.SendDataMsg import *
from Tests.commFunctions import *
from Drivers.Terminal.ReadEthData import *
from Tests.all_init import *
import math
import time
import json
from datetime import datetime


class rx_gain_nf(allInitDefinitions):

    def __init__(self, RxGainNFStatus, rxGainNFLbl, id_general, product_type,all_strck,rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.prodType = get_product_type()
        self.parameters = get_params_file()

        self.freq_s = self.parameters["tests"][7]["rx_gain_nf"]["freq_tested"]
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.stop_thread = False
        self.calib = 100 # estimated, will be measured
        self.rf_snr = self.bb_snr = self.rx_gain = self.nf = 0
        self.angle_x = 0
        self.angle_y = 0
        self.sum_noise_iq = 0
        self.i = 0
        self.q = 0
        self.work_points = []
        self.RxGainNFStatus = RxGainNFStatus
        self.rxGainNFLabl = rxGainNFLbl
        self.status = []
        self.id_general = id_general
        super().__init__()
        # checkWifi()
        # connectToHubWifi()
        self.rcvD.send_receive_order()
        self.rcvDH.send_receive_order()
        self.rcvDH.send_hub_receive_order()

    #read i, q
    def rcv_the_packets(self):
        self.rcvD.send_receive_order()
        for [data, addr] in self.rcvD.start_receiving():
            self.rcvD.updateFeildsFromInputMsg()
            self.update_i_q()
            if self.stop_thread:
                break


    def update_i_q(self):
        if self.rcvD.all_strck.modemRegCommandMsg["addr"] == 14:
            self.i = self.rcvD.all_strck.modemRegCommandMsg["data"]
        elif self.rcvD.all_strck.modemRegCommandMsg["addr"] == 15:
            self.q = self.rcvD.all_strck.modemRegCommandMsg["data"]
        ctime = time.time()
        if (self.i == 0 or self.q == 0) and time.time() - ctime == 30:
            self.rcvD.send_receive_order()
            ctime = time.time()
        #print(f"i is {self.i}, q is {self.q}")


    def send_packets(self):
        time_to_wait = 2
        while True:
            #print("sending ...")
            self.all_strck.modemRegCommandMsg["opcode"] = self.all_strck.iCD.MODEM_REGISTER
            self.all_strck.modemRegCommandMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
            self.all_strck.modemRegCommandMsg["addr"] = 15 # 15 (DEC) = 0xF (HEX)
            self.sdm.send_the_message("modemRegCommandMsg", self.all_strck.modemRegCommandMsg)
            time.sleep(0.5)
            self.all_strck.modemRegCommandMsg["addr"] = 14  # 14 (DEC) = 0xE (HEX)
            self.sdm.send_the_message("modemRegCommandMsg", self.all_strck.modemRegCommandMsg)
            time.sleep(time_to_wait)
            if self.stop_thread:
                break

    def config_hub(self):
        #connectToHubWifi()
        print("configuring hub...")
        im.logger.log(logging.INFO, "configuring hub...")
        ConfigHubRxFreq(rxfreq=3098)
        for i in range(2):
            ConfigHubTxFreq(txfreq=1370)
            ConfigHubTxAtt()
            modemSelCW()
        print("finished configuring hub.")
        im.logger.log(logging.INFO, "finished configuring hub.")
        #checkWifi()

    def config_tester_card(self, terminal_rxfreq, hubTxFreq):
        print("config tester card ...")
        im.logger.log(logging.INFO, "config tester card ...")
        self.mytestercard.recover_connection()
        self.mytestercard.config_upconverter(rfFreq=(terminal_rxfreq + 1) * 1e6, ifFreq=hubTxFreq * 1e6)
        self.mytestercard.set_upConverterATT1(0)
        self.mytestercard.set_upConverterATT2(0)
        time.sleep(5)

    def find_working_point(self):
        self.ws8.append(["X", "Y", "uut Freq(GHz)", "Calib", "Pin_HW_Att", "Irms", "Qrms", "Rssi(I,Q)",
                         "Noise(I,Q)", "RF_SNR", "BB_SNR", "Rx_Gain", "NF"])

        # db
        working_pnt_dict = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "date": datetime.now(),
            "x": [],
            "y": [],
            "freq_MHz": 1,
            "Calib": 100,
            "Pin_HW_Att": [],
            "Irms": [],
            "Qrms": [],
            "Rssi(I,Q)": [],
            "Noise(I,Q)": [],
            "RF_SNR": [],
            "BB_SNR": [],
            "Rx_Gain": [],
            "NF": []
        }

        working_pnt_results = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            'date': datetime.now(),
            "start_time": "",
            "working_points": [],
            "end_time": ""
        }

        iq_config_stablity()

        self.config_hub()
        hubTxFreq = 1370
        self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
        self.all_strck.modemConfigMsg_v2["symRate"] = 22
        self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
        self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
        self.rcvD.config_modem_rx()

        self.stop_thread = False
        t1 = threading.Thread(target=self.rcv_the_packets)
        t1.start()
        t2 = threading.Thread(target=self.send_packets)
        t2.start()
        print("threads were activated")
        im.logger.log(logging.INFO, "threads were activated")

        try:
            nnow = datetime.now()
            print(nnow)
            im.logger.log(logging.INFO, f"starts at {nnow}")
            while self.i == 0 or self.q == 0:
                time.sleep(0.0001)
            print(f"during of delay : {datetime.now() - nnow}")
            im.logger.log(logging.INFO, f"during of delay : {datetime.now() - nnow}")
            print("------------------------entering the freq loop---------------")
            im.logger.log(logging.INFO, "------------------------entering the freq loop---------------")

            # every freq - configure frequency
            for freq_i in self.freq_s:
                # --------- changing the freq: - - - - - - - - - -
                self.all_strck.Admv4420FreqMsg["rfFreq"] = freq_i
                self.sdm.send_the_message("Admv4420FreqMsg", self.all_strck.Admv4420FreqMsg)
                time.sleep(1)
                print(f"freq is {freq_i}MHz")
                im.logger.log(logging.INFO, f"freq is {freq_i}MHz")
                dynamic_antenna(rxtx=0, leftright=1, freq=freq_i * 10e3, verShift=0, horShift=0)
                dynamic_antenna(rxtx=0, leftright=0, freq=freq_i * 10e3, verShift=0, horShift=0)
                self.config_tester_card(freq_i, hubTxFreq)
                self.all_strck.modemConfigMsg_v2["modType"] = self.all_strck.iCD.MOD_BPSK
                self.all_strck.modemConfigMsg_v2["symRate"] = 22
                self.all_strck.modemConfigMsg_v2["spreadFact"] = 32
                self.all_strck.modemConfigMsg_v2["preIntrvl"] = 50
                self.rcvD.config_modem_rx()
                ConfigHubTxAtt(80)
                while self.i == 0 or self.q == 0:
                    time.sleep(0.0001)
                # calculate avg - noise_iq
                self.sum_noise_iq = 0
                for n in range(5):
                    time.sleep(3)  # wait for i and q to update
                    noise_iq = math.sqrt(self.i)
                    self.sum_noise_iq = self.sum_noise_iq + noise_iq
                    print(f"--------noise is {noise_iq}")
                    im.logger.log(logging.INFO, f"--------noise is {noise_iq}")
                noise_iq = self.sum_noise_iq / 5

                ampHub = 60
                ConfigHubTxAtt(ampHub)
                time.sleep(1.2)  # wait for i and q to update
                rssi_iq = math.sqrt(self.i)

                print(f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                im.logger.log(logging.INFO, f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                timesRx = 0
                save_all_points = []
                allAmpHub = range(60, -1, -5)
                self.config_tester_card(freq_i, hubTxFreq)
                working_pnt_dict["freq_MHz"] = freq_i
                for ampHub in allAmpHub:
                    print(f"ampHub is {ampHub} , i is {self.i} , rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                    im.logger.log(logging.INFO, f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                    ConfigHubTxAtt(ampHub)
                    time.sleep(5)
                    timesRx += 1
                    rssi_iq = math.sqrt(self.i)
                    save_all_points.append(rssi_iq)
                    # calculate:
                    ampSig = 10
                    self.rf_snr = ampSig + 87 - self.calib
                    self.bb_snr = 20 * math.log(rssi_iq / noise_iq, 10)
                    self.nf = self.rf_snr - self.bb_snr
                    self.rx_gain = 20 * math.log(rssi_iq - 17 - (ampSig - self.calib), 10)
                    self.ws8.append([int(self.angle_x), int(self.angle_y), float(freq_i * 1e6),
                                     float(self.calib), float(ampHub), float(math.sqrt(self.i)),
                                     float(math.sqrt(self.q)), float(rssi_iq), float(noise_iq), float(self.rf_snr),
                                     float(self.bb_snr), float(self.rx_gain), float(self.nf)])

                    working_pnt_dict["x"].append(int(self.angle_x))
                    working_pnt_dict["y"].append(int(self.angle_y))
                    working_pnt_dict["Pin_HW_Att"].append(float(ampHub))
                    working_pnt_dict["Irms"].append(float(math.sqrt(self.i)))
                    working_pnt_dict["Qrms"].append(float(math.sqrt(self.q)))
                    working_pnt_dict["Rssi(I,Q)"].append(float(rssi_iq))
                    working_pnt_dict["Noise(I,Q)"].append(float(noise_iq))
                    working_pnt_dict["RF_SNR"].append(float(self.rf_snr))
                    working_pnt_dict["BB_SNR"].append(float(self.bb_snr))
                    working_pnt_dict["Rx_Gain"].append(float(self.rx_gain))
                    working_pnt_dict["NF"].append(float(self.nf))

                pointK = 0
                pointK = (save_all_points[0] + save_all_points[-1]) / 2
                nearest = 0
                nearest = save_all_points[min(range(len(save_all_points)),
                                              key=lambda uu: abs(save_all_points[uu]-pointK))]
                ne_inx = save_all_points.index(nearest)
                self.work_points.append([freq_i, allAmpHub[ne_inx], save_all_points[ne_inx]])

                im.logger.log(logging.INFO, "saving to DB")
                col_name = "Rx_Working_point_data"
                mycol = self.mydb[col_name]
                mycol.insert_one(working_pnt_dict.copy())

                working_pnt_dict["x"].clear()
                working_pnt_dict["y"].clear()
                working_pnt_dict["Pin_HW_Att"].clear()
                working_pnt_dict["Irms"].clear()
                working_pnt_dict["Qrms"].clear()
                working_pnt_dict["Rssi(I,Q)"].clear()
                working_pnt_dict["Noise(I,Q)"].clear()
                working_pnt_dict["RF_SNR"].clear()
                working_pnt_dict["BB_SNR"].clear()
                working_pnt_dict["Rx_Gain"].clear()
                working_pnt_dict["NF"].clear()

            print(self.work_points)
            print(datetime.now())
            im.logger.log(logging.INFO, f"RxGainNnf finding working point ends at {datetime.now()}")

        finally:
            change_tx_state(1)
            modemSelCW(val=1)  # return to modem

            self.ws8.append(["", "work points:"])
            self.ws8.append(["freq", "HUB HW att", "sqrt(i)"])
            for wp in self.work_points:
                self.ws8.append(wp)
            self.me.saveTheWorkBookWithtimestamp()

            # db
            working_pnt_results["start_time"] = nnow
            # the data is: freq, HUB HW att, sqrt(i)
            working_pnt_results["working_points"] = self.work_points
            working_pnt_results["end_time"] = datetime.now()

            col_name = self.collection_names[24]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            mycol.insert_one(working_pnt_results)

            self.stop_thread = True
            t1.join()
            t2.join()

            print('Done find Rx working point !')
            im.logger.log(logging.INFO, 'Done find Rx working point !')
            return self.work_points

    def activate(self, rx_w_pnt):
        im.logger.log(logging.INFO, f"RX Gain and NF Test Started at {datetime.now()}! ")

        self.RxGainNFStatus.set("Execution")
        self.rxGainNFLbl.config(bg="gold2")

        ''' find noise figure and rx gain '''

        self.ws8.append(["X", "Y", "uut Freq(GHz)", "Calib", "Pin_HW_Att", "Irms", "Qrms", "Rssi(I,Q)",
                         "Noise(I,Q)", "RF_SNR", "BB_SNR", "Rx_Gain", "NF"])

        iq_config_stablity()

        self.config_hub()
        hubTxFreq = 1370

        # db
        rx_gain_nf_dict = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "date": datetime.now(),
            "x": [],
            "y": [],
            "freq_MHz": 1,
            "Calib": 100,
            "Pin_HW_Att": [],
            "Irms": [],
            "Qrms": [],
            "Rssi(I,Q)": [],
            "Noise(I,Q)": [],
            "RF_SNR": [],
            "BB_SNR": [],
            "Rx_Gain": [],
            "NF": []
        }

        rx_gain_nf_dict_results = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            'date': datetime.now(),
            "start_time": "",
            "end_time": ""
        }

        self.stop_thread = False
        t1 = threading.Thread(target=self.rcv_the_packets)
        t1.start()
        t2 = threading.Thread(target=self.send_packets)
        t2.start()
        print("threads were activated")
        im.logger.log(logging.INFO, "threads were activated")

        try:
            nnow = datetime.now()
            print(nnow)
            im.logger.log(logging.INFO, f"starts at {nnow}")
            while self.i == 0 or self.q == 0:
                time.sleep(0.0001)
            print(f"during of delay : {datetime.now() - nnow}")
            im.logger.log(logging.INFO, f"during of delay : {datetime.now() - nnow}")
            print("------------------------entering the freq loop---------------")
            im.logger.log(logging.INFO, "------------------------entering the freq loop---------------")

            # every freq - configure frequency
            for freq_i in self.freq_s:
                # --------- changing the freq: - - - - - - - - - -
                self.all_strck.Admv4420FreqMsg["rfFreq"] = freq_i
                self.sdm.send_the_message("Admv4420FreqMsg", self.all_strck.Admv4420FreqMsg)
                time.sleep(1)
                print(f"freq is {freq_i}MHz")
                im.logger.log(logging.INFO, f"freq is {freq_i}MHz")

                print("config tester card ...")
                im.logger.log(logging.INFO, "config tester card ...")
                self.mytestercard.recover_connection()
                self.mytestercard.config_upconverter(rfFreq=(freq_i + 1) * 1e6, ifFreq=hubTxFreq * 1e6)
                self.mytestercard.set_upConverterATT1(0)
                self.mytestercard.set_upConverterATT2(0)
                time.sleep(5)

                ConfigHubTxAtt(80)
                while self.i == 0 or self.q == 0:
                    time.sleep(0.0001)
                # calculate avg - noise_iq
                self.sum_noise_iq = 0
                for n in range(5):
                    time.sleep(3)  # wait for i and q to update
                    noise_iq = math.sqrt(self.i)
                    if noise_iq == 0:
                        print(f"noise iq is zero - {noise_iq}")
                        im.logger.log(logging.INFO, f"noise iq is zero - {noise_iq}")
                        continue
                    self.sum_noise_iq = self.sum_noise_iq + noise_iq
                    print(f"--------noise is {noise_iq}")
                    im.logger.log(logging.INFO, f"--------noise is {noise_iq}")
                noise_iq = self.sum_noise_iq / 5

                for pnt in rx_w_pnt:
                    if pnt[0] == freq_i:
                        ampHub = pnt[1]

                ConfigHubTxAtt(ampHub)
                time.sleep(1.2)  # wait for i and q to update
                rssi_iq = math.sqrt(self.i)

                print(f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                im.logger.log(logging.INFO, f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                # calculating avg:
                im.logger.log(logging.INFO, "Calculating avg from 5 i,q samples:")
                rssi_iq_sum = 0
                for n in range(5):
                    print(f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                    im.logger.log(logging.INFO, f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                    ConfigHubTxAtt(ampHub)
                    time.sleep(2)
                    rssi_iq = math.sqrt(self.i)
                    rssi_iq_sum += rssi_iq

                rssi_iq = rssi_iq_sum / 5

                # calculate:
                ampSig = 10
                self.rf_snr = ampSig + 87 - self.calib
                self.bb_snr = 20 * math.log(rssi_iq / noise_iq, 10)
                self.nf = self.rf_snr - self.bb_snr
                self.rx_gain = 20 * math.log(rssi_iq - 17 - (ampSig - self.calib), 10)
                self.ws8.append([int(self.angle_x), int(self.angle_y), float(freq_i * 1e6),
                                 float(self.calib), float(ampHub), float(math.sqrt(self.i)),
                                 float(math.sqrt(self.q)), float(rssi_iq), float(noise_iq), float(self.rf_snr),
                                 float(self.bb_snr), float(self.rx_gain), float(self.nf)])

                # db
                rx_gain_nf_dict["freq_MHz"] = freq_i
                rx_gain_nf_dict["x"].append(int(self.angle_x))
                rx_gain_nf_dict["y"].append(int(self.angle_y))
                rx_gain_nf_dict["Pin_HW_Att"].append(float(ampHub))
                rx_gain_nf_dict["Irms"].append(float(math.sqrt(self.i)))
                rx_gain_nf_dict["Qrms"].append(float(math.sqrt(self.q)))
                rx_gain_nf_dict["Rssi(I,Q)"].append(float(rssi_iq))
                rx_gain_nf_dict["Noise(I,Q)"].append(float(noise_iq))
                rx_gain_nf_dict["RF_SNR"].append(float(self.rf_snr))
                rx_gain_nf_dict["BB_SNR"].append(float(self.bb_snr))
                rx_gain_nf_dict["Rx_Gain"].append(float(self.rx_gain))
                rx_gain_nf_dict["NF"].append(float(self.nf))

                im.logger.log(logging.INFO, "saving to DB")
                col_name = self.collection_names[25]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
                print(f'rx_gain_nf_dict is {rx_gain_nf_dict}')
                mycol.insert_one(rx_gain_nf_dict.copy())

                rx_gain_nf_dict["x"].clear()
                rx_gain_nf_dict["y"].clear()
                rx_gain_nf_dict["Pin_HW_Att"].clear()
                rx_gain_nf_dict["Irms"].clear()
                rx_gain_nf_dict["Qrms"].clear()
                rx_gain_nf_dict["Rssi(I,Q)"].clear()
                rx_gain_nf_dict["Noise(I,Q)"].clear()
                rx_gain_nf_dict["RF_SNR"].clear()
                rx_gain_nf_dict["BB_SNR"].clear()
                rx_gain_nf_dict["Rx_Gain"].clear()
                rx_gain_nf_dict["NF"].clear()

            print(datetime.now())
            self.ws8.append(["end time:", datetime.now()])
            im.logger.log(logging.INFO, f"RxGainNnf ends at {datetime.now()}")

        finally:
            change_tx_state(1)
            modemSelCW(val=1)  # return to modem

            set_product_type(self.prodType)
            self.me.saveTheWorkBookWithtimestamp()

            # db
            rx_gain_nf_dict_results["start_time"] = nnow
            rx_gain_nf_dict_results["end_time"] = datetime.now()

            col_name = self.collection_names[25]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            mycol.insert_one(rx_gain_nf_dict_results)

            self.stop_thread = True
            t1.join()
            t2.join()

            print(f'Done RX Gain and NF Test At {datetime.now()}!')
            im.logger.log(logging.INFO, f'Done RX Gain and NF Test At {datetime.now()}!')



