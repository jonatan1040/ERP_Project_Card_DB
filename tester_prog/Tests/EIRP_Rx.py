
from Drivers.Spectrum_bb60c import *
from Drivers.StepEngineCtrl import *
from Drivers.Terminal.iCDs import *
from Drivers.ExcelCtrl import *
from Drivers.DigAtt64bit import *
from Drivers.Terminal.SendDataMsg import *
from Tests.commFunctions import *
from Drivers.Terminal.ReadEthData import *
import TesterGUI.init_gui as im
from Tests.all_init import *
from datetime import *
import math
import time
import json


class eirp_rx(allInitDefinitions):
    def __init__(self, EirpRxStatus, eirpRxLbl, idGeneral, product_type,all_strck,rcvD):
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.prodType = get_product_type()
        self.parameters = get_params_file()

        self.freq_s = self.parameters["tests"][6]["eirp_rx"]["freq_tested"]
        self.ang_range_x = self.parameters["tests"][6]["eirp_rx"]["ang_range_x"]
        self.ang_range_y = self.parameters["tests"][6]["eirp_rx"]["ang_range_y"]
        self.stop_thread = False
        self.angle_x = 0
        self.angle_y = 0
        self.i = 0
        self.q = 0
        self.sum_i = self.sum_q = 0
        self.my_eng = MyStepEngine("azimuth")
        self.EirpRxStatus = EirpRxStatus
        self.eirpRxLabl = eirpRxLbl
        self.status = []
        self.id_general = idGeneral
        super().__init__()
        # checkWifi()
        # connectToHubWifi()
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()


    # read i, q
    def rcv_the_packets(self):
        ctime = time.time()
        for [data, addr] in self.rcvD.start_receiving():
            # print(f"data {data}  addr {addr}")
            self.rcvD.updateFeildsFromInputMsg()
            self.update_i_q()
            if self.stop_thread:
                break

    def update_i_q(self):
        if self.rcvD.all_strck.modemRegCommandMsg["addr"] == 14:
            self.i = self.rcvD.all_strck.modemRegCommandMsg["data"]
            # self.stop_thread = True
            #print(f"i is: {self.i}")
        elif self.rcvD.all_strck.modemRegCommandMsg["addr"] == 15:
            self.q = self.rcvD.all_strck.modemRegCommandMsg["data"]
            # self.stop_thread = True
            #print(f"q is: {self.q}")

    def send_packets(self):
        time_to_wait = 0.2
        while True:
            # print("sending ...")
            self.rcvD.send_receive_order()
            self.all_strck.modemRegCommandMsg["opcode"] = self.all_strck.iCD.MODEM_REGISTER
            self.all_strck.modemRegCommandMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
            self.all_strck.modemRegCommandMsg["addr"] = 15  # 15 (DEC) = 0xF (HEX)
            self.sdm.send_the_message("modemRegCommandMsg", self.all_strck.modemRegCommandMsg)
            time.sleep(time_to_wait)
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
        ConfigHubTxFreq(txfreq=1370)
        ConfigHubTxAtt(80)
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

    def activate(self, rx_w_pnt):
        im.logger.log(logging.INFO, f"Eirp RX Test Started at {datetime.now()}! ")

        self.EirpRxStatus.set("Execution")
        self.eirpRxLabl.config(bg="gold2")

        self.ws7.append(["X", "Y", "uut Freq(GHz)", "Pin_HW_Att", "Irms", "Qrms", "Rssi(I,Q)"])

        # db

        eirp_rx_results_dict = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            'date': datetime.now(),
            "x": [],
            "y": [],
            "freq_MHz": 17000,
            "Pin_HW_Att": 25,
            "Irms": [],
            "Qrms": [],
            "Rssi(I,Q)": [],
            "boresight_x_y": []
        }

        pntAng = [0, 0]
        borst_x = borst_y = -200
        borst_x_val = borst_y_val = -200
        if 19000 in self.freq_s:
            borst_freq = 19000
        else:
            borst_freq = self.freq_s[round(len(self.freq_s) / 2)]

        iq_config_stablity()
        avg_range = 3
        pwrList = []
        yAxis = range(self.ang_range_x[0], self.ang_range_x[1], self.ang_range_x[2])
        xAxis = range(self.ang_range_y[0], self.ang_range_y[1], self.ang_range_y[2])

        self.config_hub()
        hubTxFreq = 1370

        self.stop_thread = False
        self.t1 = threading.Thread(target=self.rcv_the_packets)
        self.t1.start()
        self.t2 = threading.Thread(target=self.send_packets)
        self.t2.start()
        print("threads were activated")
        im.logger.log(logging.INFO, "threads were activated")

        try:
            nnow = datetime.now()
            print(nnow)
            im.logger.log(logging.INFO, f"starts at {nnow}")
            wait_index = 0
            while self.i == 0 or self.q == 0:
                time.sleep(1)
                wait_index += 1
                if wait_index % 10 == 0:
                    print(f"wait_index is {wait_index} seconds")
                if wait_index > 90:
                    im.logger.log(logging.ERROR, f"ERROR ! Rx is not responding ! "
                                                 f"self.i was {self.i}, self.q was {self.q}")
                    exit(-1)
            print(f"during of delay : {datetime.now() - nnow}")
            im.logger.log(logging.INFO, f"during of delay : {datetime.now() - nnow}")
            print("------------------------entering the freq loop---------------")
            im.logger.log(logging.INFO, "------------------------entering the freq loop---------------")

            # every freq - configure frequency
            for freq_i in self.freq_s:
                # --------- changing the freq: - - - - - - - - - -
                self.all_strck.Admv4420FreqMsg["rfFreq"] = freq_i
                self.sdm.send_the_message("Admv4420FreqMsg", self.all_strck.Admv4420FreqMsg)
                time.sleep(0.5)
                print(f"freq is {freq_i}MHz")
                im.logger.log(logging.INFO, f"freq is {freq_i}MHz")

                noise_iq = 0
                ampHub = 60
                ConfigHubTxAtt(ampHub)
                time.sleep(1.2)  # wait for i and q to update
                rssi_iq = math.sqrt(self.i)

                self.config_tester_card(freq_i, hubTxFreq)
                print(f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                im.logger.log(logging.INFO, f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                for pnt in rx_w_pnt:
                    if pnt[0] == freq_i:
                        ampHub = pnt[1]

                ConfigHubTxAtt(ampHub)
                time.sleep(3)
                rssi_iq = math.sqrt(self.i)
                print(f"ampHub is {ampHub} , i is {self.i} , rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")
                im.logger.log(logging.INFO, f"rssi_iq is {rssi_iq}, noise_iq is {noise_iq}")

                # every angle - save to excel
                print("Entering the angle loop...")
                im.logger.log(logging.INFO, "Entering the angle loop...")
                self.my_eng.check_communication()
                wait_index = 0
                while self.i == 0 or self.q == 0:
                    time.sleep(0.1)
                    wait_index += 1
                    if wait_index % 10 == 0:
                        print(f"wait_index is {wait_index}")
                    if wait_index > 10 * 90:
                        im.logger.log(logging.ERROR, f"ERROR ! Rx is not responding ! "
                                                     f"self.i was {self.i}, self.q was {self.q}")

                # db
                eirp_rx_results_dict["freq_MHz"] = int(freq_i)
                eirp_rx_results_dict["Pin_HW_Att"] = float(ampHub)

                # change unit angle between -30 to +30:
                # x axis
                for ang in xAxis:
                    self.my_eng.rotate_absolute(str(ang))
                    time.sleep(3)  # waiting for i and q to be updated from unit

                    self.sum_i = self.sum_q = 0

                    for ii in range(avg_range):
                        self.sum_i = self.sum_i + self.i
                        time.sleep(0.4)
                    avg_i = self.sum_i / avg_range
                    for qq in range(avg_range):
                        self.sum_q = self.sum_q + self.q
                        time.sleep(0.4)
                    avg_q = self.sum_q / avg_range
                    #
                    # if freq_i == borst_freq:
                    #     if math.sqrt(self.i) > borst_x_val:
                    #         borst_x_val = math.sqrt(self.i)
                    #         borst_x = ang

                    pwrList.append(math.sqrt(avg_i))
                    self.ws7.append([int(ang), int(self.angle_y), float(freq_i * 1e6), float(ampHub),
                                     float(avg_i), float(avg_q), float(math.sqrt(avg_i))])

                    eirp_rx_results_dict["date"].append(datetime.now())
                    eirp_rx_results_dict["x"].append(int(ang))
                    eirp_rx_results_dict["y"].append(int(self.angle_y))
                    eirp_rx_results_dict["Irms"].append(float(avg_i))
                    eirp_rx_results_dict["Qrms"].append(float(avg_q))
                    eirp_rx_results_dict["Rssi(I,Q)"].append(float(math.sqrt(avg_i)))

                self.my_eng.get_to_home()

                # db
                im.logger.log(logging.INFO, "saving to DB")
                col_name = self.collection_names[27]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
                mycol.insert_one(eirp_rx_results_dict.copy())
                eirp_rx_results_dict["x"].clear()
                eirp_rx_results_dict["y"].clear()
                eirp_rx_results_dict["Irms"].clear()
                eirp_rx_results_dict["Qrms"].clear()
                eirp_rx_results_dict["Rssi(I,Q)"].clear()

                borst_x = xAxis[pwrList.index(max(pwrList))]
                if max(pwrList) < 5000 or min(pwrList) < 700:
                    self.status.append(f"wrong values in rx freq {freq_i} pwr is between: {min(pwrList)} and {max(pwrList)}")
                self.pltC.plotChart(xAxis, pwrList)
                im.logger.log(logging.INFO, f"saving plot: Eirp_Rx_Xaxis_freq_{freq_i}MHz")
                self.pltC.saveTheChart(f"Eirp_Rx_Xaxis_freq_{freq_i}MHz", self.params_file_path)
                self.pltC.refreshPlot()
                pwrList.clear()

                self.my_eng.change_engine_type()
                self.angle_x = 0
                # y axis
                for ang in yAxis:
                    self.my_eng.rotate_absolute(str(ang))
                    time.sleep(3)  # waiting for i and q to be updated from unit

                    self.sum_i = self.sum_q = 0
                    for ii in range(avg_range):
                        self.sum_i = self.sum_i + self.i
                        time.sleep(0.4)
                    avg_i = self.sum_i / avg_range
                    for qq in range(avg_range):
                        self.sum_q = self.sum_q + self.q
                        time.sleep(0.4)
                    avg_q = self.sum_q / avg_range

                    if freq_i == borst_freq:
                        if math.sqrt(self.i) > borst_y_val:
                            borst_y_val = math.sqrt(self.i)
                            borst_y = ang

                    pwrList.append(math.sqrt(avg_i))
                    self.ws7.append([int(self.angle_x), int(ang), float(freq_i * 1e6), float(ampHub),
                                     float(avg_i), float(avg_q), float(math.sqrt(avg_i))])

                    # db
                    eirp_rx_results_dict["date"].append(datetime.now())
                    eirp_rx_results_dict["x"].append(int(self.angle_x))
                    eirp_rx_results_dict["y"].append(int(ang))
                    eirp_rx_results_dict["Irms"].append(float(avg_i))
                    eirp_rx_results_dict["Qrms"].append(float(avg_q))
                    eirp_rx_results_dict["Rssi(I,Q)"].append(float(math.sqrt(avg_i)))

                # plot
                self.my_eng.get_to_home()
                self.my_eng.change_engine_type()

                borst_y = yAxis[pwrList.index(max(pwrList))]
                if max(pwrList) < 5000 or min(pwrList) < 700:
                    self.status.append(f"wrong values in rx freq {freq_i} pwr is between: {min(pwrList)} and {max(pwrList)}")
                self.pltC.plotChart(yAxis, pwrList)
                im.logger.log(logging.INFO, f"saving plot: Eirp_Rx_Yaxis_freq_{freq_i}MHz")
                self.pltC.saveTheChart(f"Eirp_Rx_Yaxis_freq_{freq_i}MHz", self.params_file_path)
                self.pltC.refreshPlot()
                pwrList.clear()

                self.angle_y = 0

                self.ws7.append(["freq", freq_i, "bor_x", borst_x, "bor_y", borst_y])

                if borst_x > pntAng[0] + 5 or borst_x < pntAng[0] - 5:
                    self.status.append(f"borst_x {borst_x} is out of range when pointing is {pntAng}.")
                if borst_y > pntAng[1] + 5 or borst_y < pntAng[1] - 5:
                    self.status.append(f"borst_y {borst_y} is out of range when pointing is {pntAng}.")

                # db
                eirp_rx_results_dict["boresight_x_y"] = [borst_x, borst_y]
                im.logger.log(logging.INFO, "saving to DB")
                col_name = self.collection_names[26]
                mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
                mycol.insert_one(eirp_rx_results_dict.copy())
                eirp_rx_results_dict["date"].append(datetime.now())
                eirp_rx_results_dict["x"].clear()
                eirp_rx_results_dict["y"].clear()
                eirp_rx_results_dict["Irms"].clear()
                eirp_rx_results_dict["Qrms"].clear()
                eirp_rx_results_dict["Rssi(I,Q)"].clear()

            print(datetime.now())
            self.ws7.append(["borst", "x", "y"])
            self.ws7.append(["", borst_x, borst_y])
            self.ws7.append(["", "Test Result:"])
            if len(self.status) > 0:
                self.EirpRxStatus.set("Fail")
                self.eirpRxLabl.config(bg="tomato")
                self.ws7.append(["", "Fail"])
                self.ws7.append(["", "The status is:"])
                self.ws7.append(self.status)
                set_has_test_failed(True)
            else:
                self.ws7.append(["", "Pass"])
            self.ws7.append(["end the test time", datetime.now()])
            self.ws7.append(["time the test took:", datetime.now() - nnow])
            im.logger.log(logging.INFO, f"ends at {datetime.now()}")

            # db
            eirp_rx_general_dict = {
                "_id": get_id_for_db_doc(),
                "location": get_tester_db_name(),
                "SN": get_serial_number(),
                'date': datetime.now(),
                "start_time": nnow,
                "uut_freq_MHz": self.freq_s,
                "end_time": datetime.now(),
                "status": self.EirpRxStatus.get(),
                "details": self.status
            }
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[23]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            mycol.insert_one(eirp_rx_general_dict)

        finally:
            change_tx_state(1)
            self.my_eng.close_engine()
            self.me.set_product_type(self.prodType)
            self.me.saveTheWorkBookWithtimestamp()

            self.stop_thread = True
            self.t1.join()
            self.t2.join()

            print(f'Done Eirp RX Test At {datetime.now()}!')
            im.logger.log(logging.INFO, f'Done Eirp RX Test At {datetime.now()}!')


if __name__ == '__main__':
    rx = eirp_rx("1", 30)
    rx_pnt = [[18000, 30, 1000], [19000, 25, 12000]]
    rx.activate(rx_pnt)


