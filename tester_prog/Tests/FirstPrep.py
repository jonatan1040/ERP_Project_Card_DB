from Drivers.conSSH import *
from Tests.all_init import *
import tkinter.messagebox
from ecos.create_and_compare_ecos import *


class firstPrep(allInitDefinitions):
    def __init__(self, win, firstprepStatus, product_type, firstPrepLbl):
        self.master = win
        self.stop_thread = False
        self.temp_change = []
        self.firstPrepStatus = firstprepStatus
        self.firstPrepLabl = firstPrepLbl
        self.status = []
        self.curTest = False
        self.TempTest = False
        self.unitVer_Adr0 = 1
        self.stOdy_Adr1 = 1
        self.paInVolt_Adr2 = 0
        self.paOutVolt_Adr3 = 0
        self.RfTemp_Adr8 = 0
        self.ambTemp = 0
        self.pwrCntr = 0
        self.IsUnitStaticXL = False
        # self.my_mac = mac_management()

        # db arrays:
        self.volt_arr = []
        self.curr_arr = []
        self.runtime2empty = []
        self.avgtime2full = []
        self.bat_precent = []
        self.bat_temp = []
        self.digital_temp = []
        self.rf_temp = []

        # temp status variables
        self.cur_negative_test = "fail"
        self.temp_rais_test = "fail"

        self.parameters = get_params_file()
        self.time_to_test = self.parameters["cells"][2]["tests"][0]["firstPrep"]["time_to_test"]
        super().__init__()

    def rcv_the_packets(self):
        ctime = time.time()
        print("thread rcv started...")
        im.logger.log(logging.INFO, "thread rcv started...")
        try:
            for [data, addr] in self.rcvD.start_receiving():
                # logging.debug(f"data {data} addr {addr}")
                self.rcvD.updateFeildsFromInputMsg()
                self.updatePicRegs()
                # if time.time() - ctime > 10:
                #     self.update_batstat_excel()
                #     ctime = time.time()
                if self.stop_thread:
                    break
        except struct.error:
            tkinter.messagebox.showerror(title="Automation",
                                         message="wrong version in SD card ! stop and start again.")

    def updatePicRegs(self):
        print(f"self.rcvD.all_strck.PICReadWriteMsg['data']: {self.rcvD.all_strck.PICReadWriteMsg['data']}")
        if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 0:  # sw
            self.unitVer_Adr0 = self.rcvD.all_strck.PICReadWriteMsg["data"]
        elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 1:  # hw
            self.stOdy_Adr1 = self.rcvD.all_strck.PICReadWriteMsg["data"]
        elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 2:
            self.paInVolt_Adr2 = self.rcvD.all_strck.PICReadWriteMsg["data"]
        elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 3:
            self.paOutVolt_Adr3 = self.rcvD.all_strck.PICReadWriteMsg["data"]
        elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8:
            self.RfTemp_Adr8 = self.rcvD.all_strck.PICReadWriteMsg["data"]

    def update_batstat_excel(self):
        batTemp = []
        if self.rcvD.all_strck.batParamRep["voltage"] != 0:
            remainingCapacity = self.rcvD.all_strck.batParamRep["remainingCapacity"]
            fullChargeCapacity = self.rcvD.all_strck.batParamRep["fullChargeCapacity"]
            BatCapacityInPercent = (float(remainingCapacity / 1000) * 100) / (float(fullChargeCapacity / 1000))
            tempBat = self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15
            batCurrent = self.rcvD.all_strck.batParamRep["current"] / 1000

            if self.curTest:
                if self.pwrCntr > 2:
                    raise LowpwrCurr("Current in unit with battery is too low.")
                if batCurrent < -0.5:
                    self.pwrCntr += 1
                    ()
                    tkinter.messagebox.showwarning(title="Automation",
                                                   message="Please check unit is properly connected to power connector.")
                if self.hw_version != "V2":
                    if tempBat > 40:
                        batCurrent = round(batCurrent)
                        if batCurrent != 0:
                            self.status.append(f"bat current {batCurrent} != 0")
                    else:
                        if batCurrent > 1 or batCurrent < 0:
                            self.status.append(
                                f"bat Current {batCurrent} is out of range (although temp of bat {tempBat} <= 40)")

            #  -------------  Temp tolerance checks for current test : ---------
            if self.curTest:
                if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8:
                    self.RfTemp_Adr8 = self.rcvD.all_strck.PICReadWriteMsg["data"]
                if self.rcvD.all_strck.batParamRep["digTemp"] > 62 or self.rcvD.all_strck.batParamRep["digTemp"] < 20:
                    self.status.append(f"curTest dig Temp {self.rcvD.all_strck.batParamRep['digTemp']} out of range")
                if (
                        self.RfTemp_Adr8 > 65 or self.RfTemp_Adr8 < 20) and self.RfTemp_Adr8 != 255 and self.RfTemp_Adr8 != 0:
                    self.status.append(f"curTest RF Temp {self.RfTemp_Adr8} out of range")
                if self.hw_version != "V2":
                    if tempBat > 50 or tempBat < 20:
                        self.status.append(f"curTest temp Bat {tempBat} out of range")

                # --- battery voltage tollerance ----
                if self.hw_version != "V2":
                    if self.rcvD.all_strck.batParamRep["voltage"] / 1000 < 10 or self.rcvD.all_strck.batParamRep[
                        "voltage"] / 1000 > 12.8:
                        self.status.append(
                            f"battery voltage {self.rcvD.all_strck.batParamRep['voltage'] / 1000} is out of range")

                #  -------------  Temp tolerance checks for temperatur test : ---------
                if self.rcvD.all_strck.batParamRep["digTemp"] > 80 or self.rcvD.all_strck.batParamRep["digTemp"] < 20:
                    self.status.append(f"TempTest dig Temp {self.rcvD.all_strck.batParamRep['digTemp']} out of range")
                if (
                        self.RfTemp_Adr8 > 80 or self.RfTemp_Adr8 < 20) and self.RfTemp_Adr8 != 255 and self.RfTemp_Adr8 != 0:
                    self.status.append(f"TempTest RF Temp {self.RfTemp_Adr8} out of range")
                if self.hw_version != "V2":
                    if batCurrent < -3.7:
                        self.status.append(f"TempTest bat Current {batCurrent} out of range")

                # --- battery voltage tollerance ----
                if self.hw_version != "V2":
                    if self.rcvD.all_strck.batParamRep["voltage"] / 1000 > 12.8:
                        self.status.append(
                            f"TempTest battery voltage {self.rcvD.all_strck.batParamRep['voltage'] / 1000} "
                            f"is out of range")

            if self.TempTest:
                batTemp.append(self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15)
                if batCurrent < 0:
                    self.cur_negative_test = True

                if self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15 > min(batTemp):
                    self.temp_rais_test = True

            # add data to arrays:
            self.volt_arr.append(self.rcvD.all_strck.batParamRep["voltage"] / 1000)
            self.curr_arr.append(batCurrent)
            self.runtime2empty.append(self.rcvD.all_strck.batParamRep["runTimeToEmpty"])
            self.avgtime2full.append(self.rcvD.all_strck.batParamRep["avgTimeToFull"])
            self.bat_precent.append(BatCapacityInPercent)
            self.bat_temp.append(self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15)
            self.digital_temp.append(self.rcvD.all_strck.batParamRep["digTemp"])
            self.rf_temp.append(self.RfTemp_Adr8)

            self.ws1.append([self.rcvD.all_strck.batParamRep["voltage"] / 1000, batCurrent,
                             self.rcvD.all_strck.batParamRep["runTimeToEmpty"],
                             self.rcvD.all_strck.batParamRep["avgTimeToFull"],
                             BatCapacityInPercent, self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15,
                             self.rcvD.all_strck.batParamRep["digTemp"], self.RfTemp_Adr8])

    def send_packets(self):
        time_to_wait = 0.5
        while True:
            self.rcvD.send_receive_order()
            # read rf temp
            self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
            self.all_strck.PICReadWriteMsg["addr"] = 8
            self.sdm.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            time.sleep(time_to_wait)
            # read SW VER
            self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
            self.all_strck.PICReadWriteMsg["addr"] = 0
            self.sdm.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            time.sleep(time_to_wait)
            # read static / dynamic - 0x0-static, 0x1-dynamic_ka, 0x2-dynamic_ku
            self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
            self.all_strck.PICReadWriteMsg["addr"] = 1
            self.sdm.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            time.sleep(time_to_wait)
            # read A2D pa sense in
            self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
            self.all_strck.PICReadWriteMsg["addr"] = 2
            self.sdm.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            time.sleep(time_to_wait)
            # read A2D pa sense out
            self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.SPI_READ
            self.all_strck.PICReadWriteMsg["addr"] = 3
            self.sdm.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
            time.sleep(time_to_wait)
            antPwrCtrl()  # make sure tx is SAVE mode and pic is responding
            antPwrCtrl()
            time.sleep(time_to_wait)
            if self.stop_thread:
                break



    # def sendReboot(self):
    #
    #     unit_ip = get_params_path()["ips"]["unit_ip"]
    #
    #     A = ViMach(usernameProxy='tester', passwordProxy='root')
    #     A.Reset_VM()
    #     STA = SSH_Terminal(hostname=unit_ip, username='root', password='root', proxy=A.proxy,
    #                        usernameProxy='tester', passwordProxy='root')
    #     STA.Write('reboot')
    #     A.close_VMware()
    #     ping = CheckPingAllAngles(unit_ip, 2)
    #     while (ping == -1):
    #         time.sleep(5)
    #         ping = CheckPingAllAngles(unit_ip, 2)
    #     time.sleep(10)

    # def currentConsumptionTest(self):
    #     turn_tx_off()
    #     self.curTest = True
    #     # check bat status every 10 sec and upload to excel
    #     print("checking battery status ...")
    #     im.logger.log(logging.INFO, "checking battery status ...")
    #     if self.stOrDy != 1:
    #         self.ws1.append(["bat Status: "])
    #         self.ws1.append(
    #             ["voltage", "current", "RunTime2Empty", "AvgTime2Full", "Bat Precent", "Bat Temp", "Digital Temp",
    #              "Rf Temp"])
    #
    #     self.stop_thread = False
    #     t1 = threading.Thread(target=self.rcv_the_packets)
    #     t1.start()
    #     t2 = threading.Thread(target=self.send_packets)
    #     t2.start()
    #     print("waiting for the test to finish...")
    #     im.logger.log(logging.INFO, "waiting for the test to finish...")
    #     time.sleep(self.time_to_test)  # here should wait 1 minutes
    #     print("finished waiting.")
    #     im.logger.log(logging.INFO, "finished waiting.")
    #     self.stop_thread = True
    #     t1.join()
    #     t2.join()
    #     print('thread currentConsumptionTest killed')
    #     im.logger.log(logging.INFO, "thread currentConsumptionTest killed")
    #     self.temp_change.append(round(self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15))
    #     self.temp_change.append(self.rcvD.all_strck.batParamRep["digTemp"])
    #     self.temp_change.append(self.RfTemp_Adr8)
    #
    #     self.curTest = False
    #     # unplug unit from external voltage
    #     # wait for 10 min - check voltage/ current graph
    #     if len(self.status) == 0:
    #         return "Pass"
    #     else:
    #         return "fail"

    # def temptest(self):
    #     # asking user to unplug voltage wire from unit:
    #     if self.stOrDy != 1:
    #         im.logger.log(logging.INFO, f"disconnecting dynamic unit from AC...")
    #         ctrl_relay(chNum=1, openOclose=2)
    #         time.sleep(5)
    #
    #     # configuring terminal:
    #     turn_tx_on()
    #     self.TempTest = True
    #     self.all_strck.Lmx2592FreqMsg["val"] = 29001
    #     self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
    #     time.sleep(1)
    #     print("checking temperature status ...")
    #     im.logger.log(logging.INFO, "checking temperature status ...")
    #     time.sleep(10)
    #     # taking temperature samples :
    #     self.stop_thread = False
    #     t1 = threading.Thread(target=self.rcv_the_packets)
    #     t1.start()
    #     t2 = threading.Thread(target=self.send_packets)
    #     t2.start()
    #     print("waiting for the test to finish...")
    #     im.logger.log(logging.INFO, "waiting for the test to finish...")
    #     time.sleep(self.time_to_test)  # here should wait 10 seconds
    #     print("finished waiting.")
    #     im.logger.log(logging.INFO, "finished waiting.")
    #     self.stop_thread = True
    #     t1.join()
    #     t2.join()
    #     print('thread temptest killed')
    #     im.logger.log(logging.INFO, "thread temptest killed")
    #     self.temp_change.append(round(self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15))
    #     self.temp_change.append(self.rcvD.all_strck.batParamRep["digTemp"])
    #     self.temp_change.append(self.RfTemp_Adr8)
    #     turn_tx_off()
    #     self.TempTest = False
    #     if self.stOrDy != 1:
    #         im.logger.log(logging.INFO, f"connecting dynamic unit back to AC...")
    #         ctrl_relay()
    #         time.sleep(10)
    #         # checkWifi()
    #
    #     if self.cur_negative_test and self.temp_rais_test:
    #         return "Pass"
    #     else:
    #         if not self.cur_negative_test:
    #             self.status.append(f"Current is not negative (not discharging).")
    #         if not self.temp_rais_test:
    #             self.status.append("The temperature didn't increase.")
    #         return "fail"

    # def read_pa_voltages(self):
    #     self.stop_thread = False
    #     t1 = threading.Thread(target=self.rcv_the_packets)
    #     t1.start()
    #     t2 = threading.Thread(target=self.send_packets)
    #     t2.start()
    #     print("waiting for the test to finish...")
    #     im.logger.log(logging.INFO, "waiting for the test to finish...")
    #     paV_index = 0
    #     while (self.paInVolt_Adr2 == 0 or self.paOutVolt_Adr3 == 0):
    #         time.sleep(0.5)
    #         paV_index += 1
    #         if paV_index > 60:
    #             self.status.append("couldn't get pa Voltages after 30 seconds.")
    #             print("couldn't get pa Voltages after 30 seconds.")
    #             im.logger.log(logging.ERROR, "couldn't get pa Voltages after 30 seconds.")
    #             if paV_index > 70:
    #                 tkinter.messagebox.showwarning(title="Automation", message="couldn't get pa Voltages, check unit SD version.")
    #                 paV_index = 0
    #     print("finished waiting.")
    #     im.logger.log(logging.INFO, "finished waiting.")
    #     self.stop_thread = True
    #     t1.join()
    #     t2.join()
    #     print('thread temptest killed')

    # def updateTpcjson(self, unitSNumber):
    #
    #     check_if_exist(unitSNumber)
    #     with open(f'{get_unit_path(unitSNumber)}/tpc.json') as f:
    #         tpc_data = json.load(f)
    #
    #     # if self.stOrDy == 1:
    #     tpc_data["cells"][0]["system info"]["mac_address"] = self.my_mac.get_mac()
    #     # else:
    #     #     tpc_data["cells"][0]["system info"]["mac_address"] = ""
    #     tpc_data["cells"][1]["temperature"]["ambient"] = round(float(self.ambTemp), 0)
    #     tpc_data["cells"][1]["temperature"]["RFtemp"] = self.temp_change[-1]
    #     tpc_data["cells"][1]["temperature"]["digital"] = self.temp_change[-2]
    #
    #     save_json(unitSNumber, tpc_data)

    # def get_RH_props(self, unitSnumber):
    #     try:
    #         props = getRHprops(unitSnumber)
    #         return props
    #     except IndexError:
    #         tk.messagebox.showwarning(title="Automation", message="No matching Serial Number found in Excel")
    #         time.sleep(3)
    #         self.get_RH_props(unitSnumber)
    #     except TypeError:
    #         print("TypeError, trying again")
    #         time.sleep(3)
    #         self.get_RH_props(unitSnumber)
    #
    # def txt_files_burn(self, unitSnumber, macad):
    #     import os.path
    #     from os import path
    #     unit_path = get_unit_path(unitSnumber)
    #     file1_path = f"{unit_path}/mtd0.txt"
    #     file2_path = f"{unit_path}/mtd1.txt"
    #
    #     if not path.exists(file1_path):
    #         f1 = open(file1_path, "x")
    #     else:
    #         f1 = open(file1_path, "w")
    #
    #     f1.write(f"<hiSkyId>{unitSnumber.replace(' ', '')}</hiSkyId><macaddr>{macad}</macaddr>")
    #
    #     f1.close()
    #
    #     if not path.exists(file2_path):
    #         f2 = open(file2_path, "x")
    #     else:
    #         f2 = open(file2_path, "w")
    #     f2.write(f"<p>admin123</p><s>{unitSnumber}WF</s>")
    #     f2.close()

    def activate(self, fpArgs):
        print(f"fpArgs in firstprep is {fpArgs}")

        testType = fpArgs[1].get()
        testerName = fpArgs[2].get()
        unitSnumber = fpArgs[3].get()
        product_type = fpArgs[4]
        self.stOrDy = fpArgs[5]
        id_general = fpArgs[6]
        self.hw_version = fpArgs[8]

        # self.IsUnitStaticXL = True
        self.me.setSerialno(unitSnumber)
        print("Hello unit number:  ", unitSnumber)
        im.logger.log(logging.INFO, f"Hello unit number: {unitSnumber} ")

        # get terminal SW version
        self.stop_thread = False
        t1 = threading.Thread(target=self.rcvD.rcv_the_packets)
        t1.start()
        t2 = threading.Thread(target=self.rcvD.send_get_version)
        t2.start()
        print("waiting for getting SW VERSION")
        im.logger.log(logging.INFO, "waiting for getting SW VERSION")
        time.sleep(self.time_to_test)  # here should wait 1 minutes
        print("finished waiting.")
        im.logger.log(logging.INFO, "finished waiting.")
        self.stop_thread = True
        self.stop_thread = False

        print(f"self.all_strck.get_ver_status['data'] :{self.all_strck.get_ver_status['data']}")
        # self.send_get_version()
        # self.rcvD.send_get_version()
        # self.rcvD.rcv_the_packets()

        # rcvD.send_receive_order(demandOpcodeNum=0x3d)
        # fm.rcv_the_packets(wait_for_optcode=61)
        # def rcv_version(self):
        #     FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
        #     # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
        #     print("receiving ...")
        #     for [data, addr] in self.rcvD.start_receiving():
        #         logging.debug(f"data {data} addr {addr}")
        #         # print(f"data {data} addr {addr}")
        #         logging.info(f"{data[0]}")
        #         self.rcvD.updateFeildsFromInputMsg()
        #         # if wait_for_optcode and data[0] == wait_for_optcode:
        #         #     return self.rcvD




        print("Try to connect to terminal wifi")
        im.logger.log(logging.INFO, "Try to connect to terminal wifi")
        checkWifi()
        print("Terminal wifi network connected")
        im.logger.log(logging.INFO, "Terminal wifi network connected")
        round_ping = -1
        round_ping_eth = -1
        ping = CheckPingAllAngles(get_params_path()["ips"]["unit_wifi_ip"], 5)  # returns -1 if no ping
        self.ws1.append(["", "pingStatus"])
        if ping != -1:
            round_ping = round(ping * 1000, 5)
        self.ws1.append(["", round_ping, "msec"])
        ping_eth = CheckPingAllAngles(get_params_path()["ips"]["unit_ip"], 5)  # returns -1 if no ping
        self.ws1.append(["", "pingEthStatus"])
        if ping_eth != -1:
            round_ping_eth = round(ping_eth * 1000, 5)
        self.ws1.append(["", round_ping_eth, "msec"])
        # db
        ping_stat_dict = {
            "date": datetime.now(),
            "_id": id_general,
            "pingStatus_msec": round_ping,
            "pingEthStatus_msec": round_ping_eth
        }
        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[6]
        mycol = self.mydb[col_name]
        mycol.insert_one(ping_stat_dict)

        self.stop_thread = False
        t1 = threading.Thread(target=self.rcv_the_packets)
        t1.start()
        t2 = threading.Thread(target=self.send_packets)
        t2.start()
        print("waiting for getting PICregs")
        im.logger.log(logging.INFO, "waiting for getting PICregs")
        time.sleep(self.time_to_test)  # here should wait 1 minutes
        print("finished waiting.")
        im.logger.log(logging.INFO, "finished waiting.")
        self.stop_thread = True

        pic_regs_from_params = self.parameters["cells"][0]["general_parameters"]["pic_regs_info"]
        # check sw version match
        if pic_regs_from_params['sw_ver'] == self.unitVer_Adr0:
            self.status.append(self.unitVer_Adr0)
            print("SW ver match")
            im.logger.log(logging.INFO, "SW ver match")
        else:
            print(
                f"SW ver not match, terminal sw ver is {self.unitVer_Adr0}, sw ver from params is {pic_regs_from_params['sw_ver']}")
            im.logger.log(logging.INFO,
                          f"SW ver not match, terminal sw ver is {self.unitVer_Adr0}, sw ver from params is {pic_regs_from_params['sw_ver']}")

        # check hw version match
        if pic_regs_from_params['hw_ver'] == self.stOdy_Adr1:
            self.status.append(self.stOdy_Adr1)
            print("HW ver match")
            im.logger.log(logging.INFO, "HW ver match")
        else:
            print(
                f"HW ver not match, terminal hw ver is {self.stOdy_Adr1}, hw ver from params is {pic_regs_from_params['hw_ver']}")
            im.logger.log(logging.INFO,
                          f"HW ver not match, terminal hw ver is {self.stOdy_Adr1}, hw ver from params is {pic_regs_from_params['hw_ver']}")

        self.ws1.append(["version_sw", "version_hw"])
        self.ws1.append([self.unitVer_Adr0, self.stOdy_Adr1])
        # db
        pic_read_dict = {
            "date": datetime.now(),
            "_id": id_general,
            "version_sw": self.unitVer_Adr0,
            "version_hw": self.stOdy_Adr1
        }
        # ----------------db-------------------
        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[5]
        mycol = self.mydb[col_name]
        mycol.insert_one(pic_read_dict)
        # # -------------------------------------
        print(f"len(self.status) {len(self.status)}")
        if len(self.status) == 2:
            self.firstPrepStatus.set("Pass")
            self.firstPrepLabl.config(bg="pale green")
            self.ws1.append(["", "test status is"])
            self.ws1.append(["", "Pass"])
            # db
            status_dict = {
                "date": datetime.now(),
                "_id": id_general,
                "status": "Pass",
                "details": self.status
            }
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[8]
            mycol = self.mydb[col_name]
            mycol.insert_one(status_dict)
        else:
            self.firstPrepStatus.set("Fail")
            self.firstPrepLabl.config(bg="tomato")
            self.ws1.append(["", "test status is"])
            self.ws1.append(self.status)
            # db
            status_dict = {
                "date": datetime.now(),
                "_id": id_general,
                "status": "Fail",
                "details": self.status
            }
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[8]
            mycol = self.mydb[col_name]
            mycol.insert_one(status_dict)

        set_product_type(product_type)
        self.me.saveTheWorkBookWithtimestamp()

        print('Done first prep !')
        im.logger.log(logging.INFO, 'Done first prep !')


if __name__ == "__main__":
    d = firstPrep()
    d.currentConsumptionTest()
