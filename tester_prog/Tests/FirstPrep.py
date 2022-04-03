import pathlib

from Drivers.ExcelCtrl import *
from Drivers.Terminal.SendDataMsg import *
from Drivers.Terminal.ReadEthData import *
from Tests.commFunctions import *
from Drivers.conSSH import *
from Tests.all_init import *
import TesterGUI.init_gui as im
import TesterGUI.ExAbilities.guiPopupEx as appu
from Drivers.mac_add_assign import mac_management
from Drivers.PcSensor import PcSensor
from tkinter import *
import tkinter.messagebox
import json
from datetime import datetime
import pdb
from ecos.GetAllLinkDataAndPropertyFromSerialNumber import *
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
        self.unitVer_Adr0 = 0
        self.stOdy_Adr1 = 0
        self.paInVolt_Adr2 = 0
        self.paOutVolt_Adr3 = 0
        self.RfTemp_Adr8 = 0
        self.ambTemp = 0
        self.pwrCntr = 0
        self.IsUnitStaticXL = False
        # self.my_mac = mac_management()

        # db arrays:
        self.volt_arr = []
        self. curr_arr = []
        self.runtime2empty = []
        self.avgtime2full = []
        self.bat_precent = []
        self.bat_temp = []
        self.digital_temp = []
        self.rf_temp = []

        # temp status variables
        self.cur_negative_test = "fail"
        self.temp_rais_test = "fail"

        # self.tester_params_path = ''
        # if product_type == "Ka":
        #     self.tester_params_path = '../TesterGUI/parameters.json'
        # elif product_type == "Ku":
        #     self.tester_params_path = '../TesterGUI/ku_configs.json'
        #
        # with open(self.tester_params_path) as pf:
        #     self.parameters = json.load(pf)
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
        '''except ValueError:
            print(f"rcv_the_packets with {ValueError}")
        except:
            self.rcv_the_packets()'''

    def updatePicRegs(self):
        # print(f"self.rcvD.all_strck.PICReadWriteMsg['addr']: {self.rcvD.all_strck.PICReadWriteMsg['addr']}")
        print(f"self.rcvD.all_strck.PICReadWriteMsg['data']: {self.rcvD.all_strck.PICReadWriteMsg['data']}")
        if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 0: #sw
            self.unitVer_Adr0 = self.rcvD.all_strck.PICReadWriteMsg["data"]
        elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 1: #hw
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
                if (self.RfTemp_Adr8 > 65 or self.RfTemp_Adr8 < 20) and self.RfTemp_Adr8 != 255 and self.RfTemp_Adr8 != 0:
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
                if (self.RfTemp_Adr8 > 80 or self.RfTemp_Adr8 < 20) and self.RfTemp_Adr8 != 255 and self.RfTemp_Adr8 != 0:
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

    def sendReboot(self):

        unit_ip = self.parameters["cells"][0]["general_parameters"]["unit_ip"]

        A = ViMach(usernameProxy='tester', passwordProxy='root')
        A.Reset_VM()
        STA = SSH_Terminal(hostname=unit_ip, username='root', password='root', proxy=A.proxy,
                           usernameProxy='tester', passwordProxy='root')
        STA.Write('reboot')
        A.close_VMware()
        ping = CheckPingAllAngles(unit_ip, 2)
        while (ping == -1):
            time.sleep(5)
            ping = CheckPingAllAngles(unit_ip, 2)
        time.sleep(10)

    def currentConsumptionTest(self):
        turn_tx_off()
        self.curTest = True
        # check bat status every 10 sec and upload to excel
        print("checking battery status ...")
        im.logger.log(logging.INFO, "checking battery status ...")
        if self.stOrDy != 1:
            self.ws1.append(["bat Status: "])
            self.ws1.append(
                ["voltage", "current", "RunTime2Empty", "AvgTime2Full", "Bat Precent", "Bat Temp", "Digital Temp",
                 "Rf Temp"])

        self.stop_thread = False
        t1 = threading.Thread(target=self.rcv_the_packets)
        t1.start()
        t2 = threading.Thread(target=self.send_packets)
        t2.start()
        print("waiting for the test to finish...")
        im.logger.log(logging.INFO, "waiting for the test to finish...")
        time.sleep(self.time_to_test)  # here should wait 1 minutes
        print("finished waiting.")
        im.logger.log(logging.INFO, "finished waiting.")
        self.stop_thread = True
        t1.join()
        t2.join()
        print('thread currentConsumptionTest killed')
        im.logger.log(logging.INFO, "thread currentConsumptionTest killed")
        self.temp_change.append(round(self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15))
        self.temp_change.append(self.rcvD.all_strck.batParamRep["digTemp"])
        self.temp_change.append(self.RfTemp_Adr8)

        self.curTest = False
        # unplug unit from external voltage
        # wait for 10 min - check voltage/ current graph
        if len(self.status) == 0:
            return "Pass"
        else:
            return "fail"

    def temptest(self):
        # asking user to unplug voltage wire from unit:

        if self.stOrDy != 1:
            # ()
            im.logger.log(logging.INFO, f"disconnecting dynamic unit from AC...")
            ctrl_relay(chNum=1, openOclose=2)
            time.sleep(5)
            # ctrl_relay()
            # im.logger.log(logging.INFO, "Please unplug unit(if battery exist) and press a key")
            # tkinter.messagebox.showinfo("Alert message",
            #                             "Please unplug unit from AC Adapter (if battery exist) and press a key")

        # input("Please unplug unit and press a key")
        # configuring terminal:
        turn_tx_on()
        self.TempTest = True
        self.all_strck.Lmx2592FreqMsg["val"] = 29001
        self.sdm.send_the_message("Lmx2592FreqMsg", self.all_strck.Lmx2592FreqMsg)
        time.sleep(1)
        print("checking temperature status ...")
        im.logger.log(logging.INFO, "checking temperature status ...")
        time.sleep(10)
        # taking temperature samples :
        self.stop_thread = False
        t1 = threading.Thread(target=self.rcv_the_packets)
        t1.start()
        t2 = threading.Thread(target=self.send_packets)
        t2.start()
        print("waiting for the test to finish...")
        im.logger.log(logging.INFO, "waiting for the test to finish...")
        time.sleep(self.time_to_test)  # here should wait 10 seconds
        print("finished waiting.")
        im.logger.log(logging.INFO, "finished waiting.")
        self.stop_thread = True
        t1.join()
        t2.join()
        print('thread temptest killed')
        im.logger.log(logging.INFO, "thread temptest killed")
        self.temp_change.append(round(self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15))
        self.temp_change.append(self.rcvD.all_strck.batParamRep["digTemp"])
        self.temp_change.append(self.RfTemp_Adr8)
        turn_tx_off()
        self.TempTest = False
        if self.stOrDy != 1:
            # ()
            im.logger.log(logging.INFO, f"connecting dynamic unit back to AC...")
            ctrl_relay()
            time.sleep(10)
            # checkWifi()
            # im.logger.log(logging.INFO, "Please plug unit to AC adapter and press a key")
            # tkinter.messagebox.showinfo("Alert message",
            #                             "Please plug unit (if battery exist) to AC adapter and press a key")
        # input("Please plug unit to AC adapter and press a key")
        if self.cur_negative_test and self.temp_rais_test:
            return "Pass"
        else:
            if not self.cur_negative_test:
                self.status.append(f"Current is not negative (not discharging).")
            if not self.temp_rais_test:
                self.status.append("The temperature didn't increase.")
            return "fail"

    def read_pa_voltages(self):
        self.stop_thread = False
        t1 = threading.Thread(target=self.rcv_the_packets)
        t1.start()
        t2 = threading.Thread(target=self.send_packets)
        t2.start()
        print("waiting for the test to finish...")
        im.logger.log(logging.INFO, "waiting for the test to finish...")
        paV_index = 0
        while (self.paInVolt_Adr2 == 0 or self.paOutVolt_Adr3 == 0):
            time.sleep(0.5)
            paV_index += 1
            if paV_index > 60:
                self.status.append("couldn't get pa Voltages after 30 seconds.")
                print("couldn't get pa Voltages after 30 seconds.")
                im.logger.log(logging.ERROR, "couldn't get pa Voltages after 30 seconds.")
                if paV_index > 70:
                    tkinter.messagebox.showwarning(title="Automation", message="couldn't get pa Voltages, check unit SD version.")
                    paV_index = 0
        print("finished waiting.")
        im.logger.log(logging.INFO, "finished waiting.")
        self.stop_thread = True
        t1.join()
        t2.join()
        print('thread temptest killed')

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

    def get_RH_props(self, unitSnumber):
        try:
            props = getRHprops(unitSnumber)
            return props
        except IndexError:
            tk.messagebox.showwarning(title="Automation", message="No matching Serial Number found in Excel")
            time.sleep(3)
            self.get_RH_props(unitSnumber)
        except TypeError:
            print("TypeError, trying again")
            time.sleep(3)
            self.get_RH_props(unitSnumber)

    def txt_files_burn(self, unitSnumber, macad):
        import os.path
        from os import path
        unit_path = get_unit_path(unitSnumber)
        file1_path = f"{unit_path}/mtd0.txt"
        file2_path = f"{unit_path}/mtd1.txt"

        if not path.exists(file1_path):
            f1 = open(file1_path, "x")
        else:
            f1 = open(file1_path, "w")

        f1.write(f"<hiSkyId>{unitSnumber.replace(' ', '')}</hiSkyId><macaddr>{macad}</macaddr>")

        f1.close()

        if not path.exists(file2_path):
            f2 = open(file2_path, "x")
        else:
            f2 = open(file2_path, "w")
        f2.write(f"<p>admin123</p><s>{unitSnumber}WF</s>")
        f2.close()

    def activate(self, fpArgs):
        # print(datetime.now())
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


        # props = self.get_RH_props(unitSnumber) #[all_headlines, data_from_RHexcel]
        # # New condition for adding MAC Address:
        # print("this is the props:" + str(props))
        # if 'digital board name' in props[0]:
        #     # print(all_manu_data[0].index('digital board name'))
        #     digPNindex = props[0].index('digital board name')
        #     print(props[1][digPNindex])
        #     if '108' not in props[1][digPNindex]:
        #         print("applying MAC address...")
        #         im.logger.log(logging.INFO, "applying MAC address...")
        #         if self.my_mac.checkIfSNExist(unitSnumber) is None: # check if in db has this mac already, if exist return None
        #             self.my_mac.add_mac(unitSnumber) #check in db for mac address not taken and change it to taken and save it in MAC_ADDRESSess excel
        #             self.my_mac.save_spread_sheet()
        #
        # print(f"props are: {props}")
        # im.logger.log(logging.INFO, f"props saved in excel...")

        # for item in range(len(props[0])):
        #     print(f"props are: {item}")
        #     print(f"props are: {props[0][item]}")
        #     if props[0][item] == "system name":
        #         if props[1][item].lower() == "static":
        #             self.IsUnitStaticXL = True
        #         else:
        #             self.IsUnitStaticXL = False
        #
        # # update mac address to static units:
        # if self.stOrDy == 1:
        #     im.logger.log(logging.INFO, "applying MAC address...")
        #     if self.my_mac.checkIfSNExist(unitSnumber) is None:
        #         self.my_mac.add_mac(unitSnumber)
        #         self.my_mac.save_spread_sheet()
        #
        # self.parameters["cells"][0]["general_parameters"]["unit_serial_number"] = unitSnumber
        # self.ws1.append(props[0])  # headline
        # self.ws1.append(props[1])  # data from ws
        # self.ws1.append([""])
        # # add RH raw data to mongodb:
        # excel_RH_Data_dict = {"_id": id_general}
        # for i in range(len(props[0])):
        #     excel_RH_Data_dict[props[0][i]] = props[1][i]
        # im.logger.log(logging.INFO, "saving to DB...")
        # col_name = self.collection_names[2]
        # mycol = self.mydb[col_name]
        # print(f'excel_RH_Data_dict is {excel_RH_Data_dict} and col_name is {col_name} and id is {id_general}')
        # mycol.insert_one(excel_RH_Data_dict)
        #
        # # if self.stOrDy == 1:  # 1 means static
        # self.ws1.append(["SN", "MAC address", "test type", "tester name", "product_type"])
        # self.ws1.append([unitSnumber, self.my_mac.get_mac(), testType, testerName, product_type])
        # self.txt_files_burn(unitSnumber, self.my_mac.get_mac())
        # # db
        # gui_textbx_dict = {"date": datetime.now(),"_id": id_general, "SN": str(unitSnumber), "MAC address": self.my_mac.get_mac(),
        #                    "test_type": testType, "tester_name": testerName, "product_type": product_type}
        # im.logger.log(logging.INFO, "saving to DB...")
        # col_name = self.collection_names[3]
        # mycol = self.mydb[col_name]
        # mycol.insert_one(gui_textbx_dict)
        # else:
        #     self.ws1.append(["SN", "test type", "tester name", "product_type"])
        #     self.ws1.append([unitSnumber, testType, testerName, product_type])
        #     self.txt_files_burn(unitSnumber, "")
        #     # db
        #     gui_textbx_dict = {"_id": id_general, "SN": str(unitSnumber),
        #                        "test_type": testType, "tester_name": testerName, "product_type": product_type}
        #     im.logger.log(logging.INFO, "saving to DB...")
        #     col_name = self.collection_names[3]
        #     mycol = self.mydb[col_name]
        #     mycol.insert_one(gui_textbx_dict)
        # self.ws1.append([])

        # im.logger.log(logging.INFO, "reset the unit and look at the colors of the LED: (press ENTER)")
        # # input("reset the unit and look at the colors of the LED: (press ENTER)")
        # ()
        # im.logger.log(logging.INFO, "Do you see red color when restarted (if yes - press OK)?")
        # # redStatus = input("Do you see red color when restarted (if yes - press OK)?")
        # w = appu.popupWindow(self.master, 'Do you see red color when restarted?')
        # while not w.value:
        #     time.sleep(0.01)
        # redStatus = w.value
        # self.ws1.append(["redStatus", "result"])
        # self.ws1.append(["", redStatus])
        # print("wait for wifi... ")
        # im.logger.log(logging.INFO, "wait for wifi... ")
        # checkWifi() #checks if connected to wifi by sending ping, if not connected its trying to connect and ping via wifi
        # im.logger.log(logging.INFO,
        #               "Check color: blue (green will be checked later, with Link) !\n Enter OK if blue apeared !")
        # print("Check color: blue (green will be checked later, with Link) !\n Enter OK if blue apeared !")
        # ()
        # w = appu.popupWindow(self.master, 'Do you see blue color when restarted?')
        # self.master.wait_window(w.top)
        # blueStatus = w.value  # 'OK'
        # self.ws1.append(["blueStatus", "result"])
        # self.ws1.append(["", blueStatus])
        #
        # #db
        # led_status_dict = {"_id": id_general, "red": str(redStatus), "blue": str(blueStatus)}
        # im.logger.log(logging.INFO, "saving to DB...")
        # col_name = self.collection_names[4]
        # mycol = self.mydb[col_name]
        # mycol.insert_one(led_status_dict)

        # im.logger.log(logging.INFO, "What is the ambient temperature ?")
        # w = appu.popupWindow(self.master)
        # self.master.wait_window(w.top)

        # self.ambTemp = w.value
        # pcs = PcSensor()
        # pcs.check_pc_sensor()
        # time.sleep(1)
        # pcs.close_temp()
        # self.ambTemp = pcs.read_temp()
        # pcs.delete_file()
        # print(f"ambTemp is {self.ambTemp}")
        #
        # self.ws1.append(["ambient temp", "result"])
        # self.ws1.append(["", self.ambTemp])
        #
        # # db
        # ambient_temp_dict = {"date": datetime.now(),"_id": id_general, "ambient_temp": self.ambTemp}
        # im.logger.log(logging.INFO, "saving to DB...")
        # col_name = self.collection_names[0]
        # mycol = self.mydb[col_name]
        # mycol.insert_one(ambient_temp_dict)

        #  reboot was canceled in order to reduce time. not needed.
        # self.ws1.append(["time start rebooting...", datetime.now()])
        # print("rebooting...")
        # im.logger.log(logging.INFO, "rebooting...")
        # # self.sendReboot()  # OK - SSH
        # send_reboot()
        # print("unit is waking up ...")
        # im.logger.log(logging.INFO, "unit is waking up ...")
        # time.sleep(80)
        # self.rcvD.send_receive_order()
        # connect to unit wifi:
        print("Try to connect to terminal wifi")
        im.logger.log(logging.INFO, "Try to connect to terminal wifi")
        # checkWifi()
        print("Terminal wifi network connected")
        im.logger.log(logging.INFO, "Terminal wifi network connected")
        # self.ws1.append(["time reboot finished", datetime.now()])
        round_ping = -1
        round_ping_eth = -1
        ping = CheckPingAllAngles(self.parameters["cells"][0]["general_parameters"]["unit_wifi_ip"], 5)  # returns -1 if no ping
        self.ws1.append(["", "pingStatus"])
        if ping != -1:
            round_ping = round(ping * 1000, 5)
        self.ws1.append(["", round_ping, "msec"])
        ping_eth = CheckPingAllAngles(self.parameters["cells"][0]["general_parameters"]["unit_ip"], 5)  # returns -1 if no ping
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

        # print("current Consumption Test...")
        # im.logger.log(logging.INFO, "current Consumption Test...")
        # test_started_time = datetime.now()
        # self.ws1.append(["time", test_started_time])
        # self.ws1.append(["", "current_Consumption_Test"])
        # cct =
        # self.currentConsumptionTest() # pass/fail for current consumption test
        # self.ws1.append(["current Consumption Test result:", cct])

        # db
        # cur_dict = {
        #     "date": datetime.now(),
        #     "_id": id_general,
        #     "start_time": test_started_time,
        #     "current_consumption_test":
        #         {
        #             "bat_status":
        #                 {
        #                     "valtage": self.volt_arr,
        #                     "current": self.curr_arr,
        #                     "runtime2empty": self.runtime2empty,
        #                     "avgtime2full": self.avgtime2full,
        #                     "batprecent": self.bat_precent,
        #                     "battemp": self.bat_temp,
        #                     "digitaltemp": self.digital_temp,
        #                     "rftemp": self.rf_temp
        #                 },
        #             # "Temp Test result": cct
        #         },
        #     "end_time": datetime.now()
        # }
        # im.logger.log(logging.INFO, "saving to DB...")
        # col_name = self.collection_names[1]
        # mycol = self.mydb[col_name]
        # mycol.insert_one(cur_dict)

        # if self.stOrDy != 1 and self.hw_version == "V1":   # and product_type == "Ka"
        # print("temp test...")
        # im.logger.log(logging.INFO, "temp test...")
        # test_started_time = datetime.now()
        # self.ws1.append(["time", test_started_time])
        # self.ws1.append(["", "temp_test"])
        #
        # self.volt_arr.clear()
        # self.curr_arr.clear()
        # self.runtime2empty.clear()
        # self.avgtime2full.clear()
        # self.bat_precent.clear()
        # self.bat_temp.clear()
        # self.digital_temp.clear()
        # self.rf_temp.clear()
        #
        # tempt = self.temptest()
        # self.ws1.append(["temp test result: ", tempt])
        # # db
        # temp_dict = {
        #     "date": datetime.now(),
        #     "_id": id_general,
        #     "start_time": test_started_time,
        #     "temp_test":
        #         {
        #             "bat_status":
        #                 {
        #                     "valtage": self.volt_arr,
        #                     "current": self.curr_arr,
        #                     "runtime2empty": self.runtime2empty,
        #                     "avgtime2full": self.avgtime2full,
        #                     "batprecent": self.bat_precent,
        #                     "battemp": self.bat_temp,
        #                     "digitaltemp": self.digital_temp,
        #                     "rftemp": self.rf_temp
        #                 },
        #             "Temp Test result": tempt
        #         },
        #     "end_time": datetime.now()
        # }
        # im.logger.log(logging.INFO, "saving to DB...")
        # col_name = self.collection_names[9]
        # mycol = self.mydb[col_name]
        # mycol.insert_one(temp_dict)
        #
        # self.ws1.append(["time", datetime.now()])
        # print(datetime.now())
        # im.logger.log(logging.INFO, datetime.now())
        #
        # self.ws1.append(["", "temperature changes:"])
        # print(f"temp change is: {self.temp_change}")
        # im.logger.log(logging.INFO, f"temp change is: {self.temp_change}")
        # # db
        # temp_changes_dict = {
        #     "date": datetime.now(),
        #     "_id": id_general,
        #     "after current consumption test": {
        #         "bat temp": 0,
        #         "dig temp": 0,
        #         "Rf temp": 0
        #     },
        #     "after temperature test": {
        #         "bat temp": 0,
        #         "dig temp": 0,
        #         "Rf temp": 0
        #     }
        # }
        #
        # # if self.stOrDy != 1 and product_type == "Ka" and len(self.temp_change) > 3:
        # self.ws1.append(["after current consumption test:", "", "", "after temperature test:", "", ""])
        # self.ws1.append(["bat temp", "dig temp", "Rf temp", "bat temp", "dig temp", "Rf temp"])
        # # db
        # temp_changes_dict['after current consumption test']['bat temp'] = self.temp_change[0]
        # temp_changes_dict['after current consumption test']['dig temp'] = self.temp_change[1]
        # temp_changes_dict['after current consumption test']['Rf temp'] = self.temp_change[2]
        # temp_changes_dict['after temperature test']['bat temp'] = self.temp_change[3]
        # temp_changes_dict['after temperature test']['dig temp'] = self.temp_change[4]
        # temp_changes_dict['after temperature test']['Rf temp'] = self.temp_change[5]
        # # else:
        # #     self.ws1.append(["after current consumption test:", ])
        # #     self.ws1.append(["bat temp", "dig temp", "Rf temp"])
        # #     # db
        # #     temp_changes_dict['after current consumption test']['bat temp'] = self.temp_change[0]
        # #     temp_changes_dict['after current consumption test']['dig temp'] = self.temp_change[1]
        # #     temp_changes_dict['after current consumption test']['Rf temp'] = self.temp_change[2]
        # self.ws1.append(self.temp_change)
        #
        # im.logger.log(logging.INFO, "saving temp changes to DB...")
        # col_name = self.collection_names[10]
        # mycol = self.mydb[col_name]
        # mycol.insert_one(temp_changes_dict)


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

        pic_regs_from_params = get_params_file()["cells"][0]["general_parameters"]["pic_regs_info"]
        # check sw version match
        if pic_regs_from_params['sw_ver'] == self.unitVer_Adr0:
            self.status.append(self.unitVer_Adr0)
            print("SW ver match")
            im.logger.log(logging.INFO, "SW ver match")
        else:
            print(f"SW ver not match, terminal sw ver is {self.unitVer_Adr0}, sw ver from params is {pic_regs_from_params['sw_ver']}")
            im.logger.log(logging.INFO, f"SW ver not match, terminal sw ver is {self.unitVer_Adr0}, sw ver from params is {pic_regs_from_params['sw_ver']}")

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



        # stOrD = ""
        # print(f"this is the self.stOdy_Adr1: {self.stOdy_Adr1}")
        # if self.stOdy_Adr1 == 0:
        #     stOrD = "Static"
        #     self.ws1.append(["Pic Version", "static or dynamic", "pa In Volt", "pa Out Volt"])
        # elif self.stOdy_Adr1 == 1:
        #     stOrD = "Dynamic_ka"
        #     self.ws1.append(["Pic Version", "static or dynamic"])
        # elif self.stOdy_Adr1 == 2:
        #     stOrD = "Dynamic_ku"
        #     self.ws1.append(["Pic Version", "static or dynamic"])
        #
        # if self.stOrDy == 1: # user reports Static unit is under test
        #     if self.stOdy_Adr1 != 0:
        #         tkinter.messagebox.showwarning(title="Automation Wrning",
        #                                        message="User reported static in GUI , but unit reports Dynamic !")
        # else:
        #     if self.stOdy_Adr1 == 0:
        #         tkinter.messagebox.showwarning(title="Automation Wrning",
        #                                        message="User reported Dynamic in GUI , but unit reports Static !")
        #
        # if self.IsUnitStaticXL:
        #     if stOrD != "Static":
        #         self.status.append(f"unit in excel is static, but in PIC reg 1: {self.stOdy_Adr1} is not compatible")
        # else:
        #     if stOrD == "Static":
        #         self.status.append(f"unit in excel is dynamic, but in PIC reg 1: {self.stOdy_Adr1} is not compatible")
        #
        # im.logger.log(logging.INFO, f"unit identefied as ver {self.unitVer_Adr0}, type {self.stOdy_Adr1}")
        # print(logging.INFO, f"unit identefied as ver {self.unitVer_Adr0}, type {self.stOdy_Adr1}")
        # if product_type == "Ka":
        #     if self.unitVer_Adr0 != 2 and self.unitVer_Adr0 != 3:
        #         self.status.append("PIC version error (Ka, not 2 or 3) !")
        #         im.logger.log(logging.INFO, "PIC version error (Ka, not 2 or 3) !")
        #         raise PicVresionError(f"PIC version error Ka {self.unitVer_Adr0}")
        # elif product_type == "Ku":
        #     if self.hw_version == "V1":
        #         if self.unitVer_Adr0 != 3:
        #             self.status.append("PIC version error (Ku, not 3) !")
        #             im.logger.log(logging.INFO, "PIC version error (Ku, not 3) !")
        #             raise PicVresionError(f"PIC version error Ku {self.unitVer_Adr0}")
        #     elif self.hw_version == "V2":
        #         if self.unitVer_Adr0 != 0:
        #             self.status.append("PIC version error (Ku ver2, not 0) !")
        #             im.logger.log(logging.INFO, "PIC version error (Ku ver2, not 0) !")
        #             raise PicVresionError(f"PIC version error Ku ver2 {self.unitVer_Adr0} {self.stOdy_Adr1}")
        #         if self.stOdy_Adr1 != 3:
        #             self.status.append("PIC version error (Ku ver2, not 3) !")
        #             im.logger.log(logging.INFO, "PIC version error (Ku ver2, not 3) !")
        #             raise PicVresionError(f"PIC version error Ku ver2 {self.unitVer_Adr0} {self.stOdy_Adr1}")

        # if self.stOdy_Adr1 == 0:
        #     turn_tx_on()
        #     print(f"time before self.paInVolt_Adr2, self.paOutVolt_Adr3 {datetime.now()}")
        #     self.read_pa_voltages()
        #     print(f"time after self.paInVolt_Adr2, self.paOutVolt_Adr3 {datetime.now()}")
        #     self.ws1.append([self.unitVer_Adr0, stOrD, self.paInVolt_Adr2, self.paOutVolt_Adr3])
        #     turn_tx_off()
            # db
        #     pic_read_dict = {
        #         "date": datetime.now(),
        #         "_id": id_general,
        #         "version": self.unitVer_Adr0,
        #         "static or dynamic": stOrD,
        #         "pa_in_volt": self.paInVolt_Adr2,
        #         "pa out volt": self.paOutVolt_Adr3
        #     }
        # elif self.stOdy_Adr1 == 1:
        #     self.ws1.append([self.unitVer_Adr0, stOrD])
        #     # db
        #     pic_read_dict = {
        #         "date": datetime.now(),
        #         "_id": id_general,
        #         "version": self.unitVer_Adr0,
        #         "static or dynamic": stOrD
        #     }
        # else:  # version V2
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
        #
        # with open(self.tester_params_path, 'w') as json_file:
        #     json.dump(self.parameters, json_file, indent=4)
        #
        set_product_type(product_type)
        self.me.saveTheWorkBookWithtimestamp()
        # self.updateTpcjson(unitSnumber)

        print('Done first prep !')
        im.logger.log(logging.INFO, 'Done first prep !')

if __name__ == "__main__":
    d = firstPrep()
    d.currentConsumptionTest()