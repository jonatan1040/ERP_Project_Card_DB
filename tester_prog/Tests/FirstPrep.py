import pdb

from Drivers.PcSensor import PcSensor
from Drivers.conSSH import *
from Tests.all_init import *
import tkinter.messagebox
from ecos.create_and_compare_ecos import *
from mtd_burn.burn_mtd_file_to_terminal import burn_mtd_file


class firstPrep(allInitDefinitions):
    def __init__(self, firstprepStatus, product_type, firstPrepLbl,all_strck,rcvD):
        # self.master = win
        # self.stop_thread = False
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.digTemp = 0
        self.temp_change = []
        self.firstPrepStatus = firstprepStatus
        self.firstPrepLabl = firstPrepLbl
        self.status = []
        self.curTest = False
        self.TempTest = False
        self.tx_unitVer_Adr0 = 1
        self.tx_stOdy_Adr1 = 1
        self.rx_unitVer_Adr0 = 1
        self.rx_stOdy_Adr1 = 1
        self.sw_version = ''
        # self.get_sw_pic_reg = False
        # self.get_hw_pic_reg = False
        # self.get_sw_version = False
        self.get_cpld_version = False
        self.cpld_reg_val = 0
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
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.parameters = get_params_file()
        # self.time_to_test = self.parameters["cells"][2]["tests"][0]["firstPrep"]["time_to_test"]

        self.ambiant_temp_low = get_params_file()["ambaint_temp"][0]
        self.ambiant_temp_high = get_params_file()["ambaint_temp"][1]
        self.tpc_slope = self.parameters["tests"][4]["p1db"]["tpc_slope"]
        super().__init__()

        self.pic_read_dict = {
            "location": get_tester_db_name(),
            "date": datetime.now(),
            "SN": get_serial_number(),
            "_id": get_id_for_db_doc(),
            "tx_version_sw": 100,
            "tx_version_hw": 101,
            "rx_version_sw": 0,
            "rx_version_hw": 0,
            # "cpld_reg": 0
        }

        self.cpld_dict = {
            "location": get_tester_db_name(),
            "date": datetime.now(),
            "SN": get_serial_number(),
            "_id": get_id_for_db_doc(),
            "cpld_reg": 0
        }

    # def rcv_the_packets(self):
    #     ctime = time.time()
    #     print("thread rcv started...")
    #     im.logger.log(logging.INFO, "thread rcv started...")
    #     count = 0
    #     try:
    #         for [data, addr] in self.rcvD.start_receiving():
    #             # logging.debug(f"data {data} addr {addr}")
    #             # print(f"(data, addr) is {data} , {addr}")
    #             self.rcvD.updateFeildsFromInputMsg()
    #             if self.get_sw_pic_reg:
    #                 if count == 0:
    #                     self.rcvD.send_receive_order()
    #                     self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #                     self.all_strck.PICReadWriteMsg["addr"] = 0
    #                     self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #                     count = count + 1
    #                 # time.sleep(time_to_wait)
    #                 # read static / dynamic - 0x0-static, 0x1-dynamic_ka, 0x2-dynamic_ku
    #                 else:
    #                     self.update_sw_pic_reg()
    #             elif self.get_hw_pic_reg:
    #                 if count == 0:
    #                     self.rcvD.send_receive_order()
    #                     self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #                     self.all_strck.PICReadWriteMsg["addr"] = 1
    #                     self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #                     count = count + 1
    #                 else:
    #                     self.update_hw_pic_reg()
    #             elif self.get_sw_version:
    #                 if count == 0:
    #                     self.rcvD.send_receive_order()
    #                     self.rcvD.send_the_message('get_ver_status', self.all_strck.get_ver_status)
    #                     print(f"version is: {self.all_strck.get_ver_status['data']}")
    #                     count = count + 1
    #                 else:
    #                     self.update_sw_version()
    #             elif self.get_cpld_version:
    #                 if count == 0:
    #                     self.rcvD.send_receive_order()
    #                     self.all_strck.MAX2112RegMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #                     self.all_strck.MAX2112RegMsg["addr"] = 0
    #                     self.rcvD.send_the_message("MAX2112RegMsg", self.all_strck.MAX2112RegMsg)
    #                     count = count + 1
    #                 else:
    #                     self.check_cpld_ver()
    #             # if time.time() - ctime > 10:
    #             #     self.update_batstat_excel()
    #             #     ctime = time.time()
    #             if self.stop_thread:
    #                 break
    #     except struct.error:
    #         im.logger.log(logging.INFO, f"restarting rcv_the_packets {struct.error}")
    #         # tkinter.messagebox.showerror(title="Automation",
    #         #                              message="wrong version in SD card ! stop and start again.")

    # def update_sw_pic_reg(self):
    #     if self.tx_unitVer_Adr0 != 1 and self.get_sw_pic_reg:
    #         self.stop_thread = True
    #     elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 0 and self.get_sw_pic_reg:  # tx_sw
    #         self.tx_unitVer_Adr0 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #         self.tx_unitVer_Adr0 = int(hex(self.tx_unitVer_Adr0).split('0x')[1])
    #         print(f'updatePicRegs self.tx_unitVer_Adr0:{self.tx_unitVer_Adr0}')
    #         print(f'updatePicRegs type self.tx_unitVer_Adr0:{type(self.tx_unitVer_Adr0)}')
    #
    # def update_hw_pic_reg(self):
    #     if self.tx_stOdy_Adr1 != 1 and self.get_hw_pic_reg:
    #         self.stop_thread = True
    #     elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 1 and self.get_hw_pic_reg:  # tx_hw
    #         self.tx_stOdy_Adr1 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #         self.tx_stOdy_Adr1 = int(hex(self.tx_stOdy_Adr1).split('0x')[1])
    #         print(f'updatePicRegs self.tx_stOdy_Adr1:{self.tx_stOdy_Adr1}')
    #         print(f'updatePicRegs type self.tx_stOdy_Adr1:{type(self.tx_stOdy_Adr1)}')

    # def updatePicRegs(self):
    #     if self.tx_stOdy_Adr1 != 1 and self.tx_stOdy_Adr1 != 1 and self.get_pic_regs:
    #         self.stop_thread = True
    #     elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 0 and self.get_pic_regs:  # tx_sw
    #         self.tx_unitVer_Adr0 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #         self.tx_unitVer_Adr0 = int(hex(self.tx_unitVer_Adr0).split('0x')[1])
    #         print(f'updatePicRegs self.tx_unitVer_Adr0:{self.tx_unitVer_Adr0}')
    #         print(f'updatePicRegs type self.tx_unitVer_Adr0:{type(self.tx_unitVer_Adr0)}')
    #     elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 1 and self.get_pic_regs:  # tx_hw
    #         self.tx_stOdy_Adr1 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #         self.tx_stOdy_Adr1 = int(hex(self.tx_stOdy_Adr1).split('0x')[1])
    #         print(f'updatePicRegs self.tx_stOdy_Adr1:{self.tx_stOdy_Adr1}')
    #         print(f'updatePicRegs type self.tx_stOdy_Adr1:{type(self.tx_stOdy_Adr1)}')
    # elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 2:  # rx_sw
    #     self.tx_unitVer_Adr0 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    # elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 1:  # rx_hw
    #     self.tx_stOdy_Adr1 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    # elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 2:
    #     self.paInVolt_Adr2 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    # elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 3:
    #     self.paOutVolt_Adr3 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    # elif self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8:
    #     self.RfTemp_Adr8 = self.rcvD.all_strck.PICReadWriteMsg["data"]

    # def update_sw_version(self):
    #     print(f"self.sw_version6: {self.rcvD.all_strck.get_ver_status['data']}")
    #     if self.rcvD.all_strck.get_ver_status["data"] != 0 and self.get_sw_version:
    #         self.sw_version = self.rcvD.all_strck.get_ver_status["data"]
    #         print(f"self.sw_version5:{self.rcvD.all_strck.get_ver_status['data']}")
    #         print(f"self.sw_version4:{self.sw_version}")
    #         self.stop_thread = True
    #         print(f"end time of thread is:{datetime.now().strftime('%H%M%S')}")

    # def update_batstat_excel(self):
    #     batTemp = []
    #     if self.rcvD.all_strck.batParamRep["voltage"] != 0:
    #         remainingCapacity = self.rcvD.all_strck.batParamRep["remainingCapacity"]
    #         fullChargeCapacity = self.rcvD.all_strck.batParamRep["fullChargeCapacity"]
    #         BatCapacityInPercent = (float(remainingCapacity / 1000) * 100) / (float(fullChargeCapacity / 1000))
    #         tempBat = self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15
    #         batCurrent = self.rcvD.all_strck.batParamRep["current"] / 1000
    #
    #         if self.curTest:
    #             if self.pwrCntr > 2:
    #                 raise LowpwrCurr("Current in unit with battery is too low.")
    #             if batCurrent < -0.5:
    #                 self.pwrCntr += 1
    #                 tkinter.messagebox.showwarning(title="Automation",
    #                                                message="Please check unit is properly connected to power connector.")
    #             if self.hw_version != "V2":
    #                 if tempBat > 40:
    #                     batCurrent = round(batCurrent)
    #                     if batCurrent != 0:
    #                         self.status.append(f"bat current {batCurrent} != 0")
    #                 else:
    #                     if batCurrent > 1 or batCurrent < 0:
    #                         self.status.append(
    #                             f"bat Current {batCurrent} is out of range (although temp of bat {tempBat} <= 40)")
    #
    #         #  -------------  Temp tolerance checks for current test : ---------
    #         if self.curTest:
    #             if self.rcvD.all_strck.PICReadWriteMsg["addr"] == 8:
    #                 self.RfTemp_Adr8 = self.rcvD.all_strck.PICReadWriteMsg["data"]
    #             if self.rcvD.all_strck.batParamRep["digTemp"] > 62 or self.rcvD.all_strck.batParamRep["digTemp"] < 20:
    #                 self.status.append(f"curTest dig Temp {self.rcvD.all_strck.batParamRep['digTemp']} out of range")
    #             if (
    #                     self.RfTemp_Adr8 > 65 or self.RfTemp_Adr8 < 20) and self.RfTemp_Adr8 != 255 and self.RfTemp_Adr8 != 0:
    #                 self.status.append(f"curTest RF Temp {self.RfTemp_Adr8} out of range")
    #             if self.hw_version != "V2":
    #                 if tempBat > 50 or tempBat < 20:
    #                     self.status.append(f"curTest temp Bat {tempBat} out of range")
    #
    #             # --- battery voltage tollerance ----
    #             if self.hw_version != "V2":
    #                 if self.rcvD.all_strck.batParamRep["voltage"] / 1000 < 10 or self.rcvD.all_strck.batParamRep[
    #                     "voltage"] / 1000 > 12.8:
    #                     self.status.append(
    #                         f"battery voltage {self.rcvD.all_strck.batParamRep['voltage'] / 1000} is out of range")
    #
    #             #  -------------  Temp tolerance checks for temperatur test : ---------
    #             if self.rcvD.all_strck.batParamRep["digTemp"] > 80 or self.rcvD.all_strck.batParamRep["digTemp"] < 20:
    #                 self.status.append(f"TempTest dig Temp {self.rcvD.all_strck.batParamRep['digTemp']} out of range")
    #             if (
    #                     self.RfTemp_Adr8 > 80 or self.RfTemp_Adr8 < 20) and self.RfTemp_Adr8 != 255 and self.RfTemp_Adr8 != 0:
    #                 self.status.append(f"TempTest RF Temp {self.RfTemp_Adr8} out of range")
    #             if self.hw_version != "V2":
    #                 if batCurrent < -3.7:
    #                     self.status.append(f"TempTest bat Current {batCurrent} out of range")
    #
    #             # --- battery voltage tollerance ----
    #             if self.hw_version != "V2":
    #                 if self.rcvD.all_strck.batParamRep["voltage"] / 1000 > 12.8:
    #                     self.status.append(
    #                         f"TempTest battery voltage {self.rcvD.all_strck.batParamRep['voltage'] / 1000} "
    #                         f"is out of range")
    #
    #         if self.TempTest:
    #             batTemp.append(self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15)
    #             if batCurrent < 0:
    #                 self.cur_negative_test = True
    #
    #             if self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15 > min(batTemp):
    #                 self.temp_rais_test = True
    #
    #         # add data to arrays:
    #         self.volt_arr.append(self.rcvD.all_strck.batParamRep["voltage"] / 1000)
    #         self.curr_arr.append(batCurrent)
    #         self.runtime2empty.append(self.rcvD.all_strck.batParamRep["runTimeToEmpty"])
    #         self.avgtime2full.append(self.rcvD.all_strck.batParamRep["avgTimeToFull"])
    #         self.bat_precent.append(BatCapacityInPercent)
    #         self.bat_temp.append(self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15)
    #         self.digital_temp.append(self.rcvD.all_strck.batParamRep["digTemp"])
    #         self.rf_temp.append(self.RfTemp_Adr8)
    #
    #         self.ws1.append([self.rcvD.all_strck.batParamRep["voltage"] / 1000, batCurrent,
    #                          self.rcvD.all_strck.batParamRep["runTimeToEmpty"],
    #                          self.rcvD.all_strck.batParamRep["avgTimeToFull"],
    #                          BatCapacityInPercent, self.rcvD.all_strck.batParamRep["tempK"] / 10 - 273.15,
    #                          self.rcvD.all_strck.batParamRep["digTemp"], self.RfTemp_Adr8])
    #
    # def send_packets(self):
    #     time_to_wait = 0.5
    #     while True:
    #         self.rcvD.send_receive_order()
    #         # read rf temp
    #         if self.get_pic_regs:
    #             self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #             self.all_strck.PICReadWriteMsg["addr"] = 8
    #             self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             time.sleep(time_to_wait)
    #             # read SW VER
    #             self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #             self.all_strck.PICReadWriteMsg["addr"] = 0
    #             self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             time.sleep(time_to_wait)
    #             # read static / dynamic - 0x0-static, 0x1-dynamic_ka, 0x2-dynamic_ku
    #             self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #             self.all_strck.PICReadWriteMsg["addr"] = 1
    #             self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             time.sleep(time_to_wait)
    #             # read A2D pa sense in
    #             self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #             self.all_strck.PICReadWriteMsg["addr"] = 2
    #             self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             time.sleep(time_to_wait)
    #             # read A2D pa sense out
    #             self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #             self.all_strck.PICReadWriteMsg["addr"] = 3
    #             self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             time.sleep(time_to_wait)
    #             antPwrCtrl()  # make sure tx is SAVE mode and pic is responding
    #             antPwrCtrl()
    #             time.sleep(time_to_wait)
    #             self.all_strck.MAX2112RegMsg["cmd"] = self.all_strck.iCD.TX_SPI_READ
    #             self.all_strck.MAX2112RegMsg["addr"] = 0
    #             self.rcvD.send_the_message("MAX2112RegMsg", self.all_strck.MAX2112RegMsg)
    #             time.sleep(time_to_wait)
    #             # self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.RX_SPI_READ
    #             # self.all_strck.PICReadWriteMsg["addr"] = 0
    #             # self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             # time.sleep(time_to_wait)
    #             # self.all_strck.PICReadWriteMsg["cmd"] = self.all_strck.iCD.RX_SPI_READ
    #             # self.all_strck.PICReadWriteMsg["addr"] = 1
    #             # self.rcvD.send_the_message("PICReadWriteMsg", self.all_strck.PICReadWriteMsg)
    #             # time.sleep(time_to_wait)
    #
    #             if self.stop_thread:
    #                 break
    #         # read get version from terminal
    #         elif self.get_sw_version:
    #             self.rcvD.send_the_message('get_ver_status', self.rcvD.all_strck.get_ver_status)
    #             time.sleep(time_to_wait)
    #             print(f"version is: {self.rcvD.all_strck.get_ver_status['data']}")
    #             if self.stop_thread:
    #                 break

    def get_temp_sens_temp(self):
        pcs = PcSensor()
        # pdb.set_trace()
        pcs.check_pc_sensor()
        time.sleep(2)
        pcs.close_temp()
        self.ambTemp = pcs.read_temp()
        pcs.delete_file()
        print(f"ambTemp is {self.ambTemp}")

    def check_cpld_ver(self):
        print(f"self.rcvD.all_strck.MAX2112RegMsg['data']2:{self.rcvD.all_strck.MAX2112RegMsg['data']}")
        print(f"self.rcvD.all_strck.MAX2112RegMsg['data']3:{type(self.rcvD.all_strck.MAX2112RegMsg['data'])}")
        if self.rcvD.all_strck.MAX2112RegMsg['data'] != 255 and self.get_cpld_version:
            self.cpld_reg_val = self.rcvD.all_strck.MAX2112RegMsg['data']
            print(f"self.rcvD.all_strck.MAX2112RegMsg['data']:{self.rcvD.all_strck.MAX2112RegMsg['data']}")
            print(f"self.cpld_reg_val:{self.cpld_reg_val}")
            self.stop_thread = True

    # def sendReboot(self):
    #
    #     unit_ip = get_params_file()["ips"]["unit_ip"]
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
    #     change_tx_state(1)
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
    #     change_tx_state(2)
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
    #     change_tx_state(1)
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

    def activate(self, firstprepStatus, testTypeVar, testerNameVar, unitSnum, product_type,
                 stOrDy, last_id_in_col, firstPrepLbl, hw_version):
        im.logger.log(logging.INFO, f"First Prep Test Started at {datetime.now()}! ")
        self.firstPrepStatus.set("Execution")
        self.firstPrepLabl.config(bg="gold2")
        # print(f"fpArgs in firstprep is {fpArgs}")
        testType = testTypeVar
        testerName = testerNameVar
        unitSnumber = unitSnum
        product_type = product_type
        self.stOrDy = stOrDy
        id_general = last_id_in_col
        self.hw_version = firstPrepLbl
        # self.pic_read_dict["_id"] = id_general
        # self.cpld_dict["_id"] = id_general

        # self.IsUnitStaticXL = True
        # self.me.setSerialno(unitSnumber)
        print("Hello unit number:  ", unitSnumber)
        im.logger.log(logging.INFO, f"Hello unit number: {unitSnumber} ")
        # get terminal SW version
        # self.stop_thread = False
        # t1 = threading.Thread(target=self.rcvD.rcv_the_packets)
        # t1.start()
        # t2 = threading.Thread(target=self.rcvD.send_get_version)
        # t2.start()
        # print("waiting for getting SW VERSION")
        # im.logger.log(logging.INFO, "waiting for getting SW VERSION")
        # time.sleep(self.time_to_test)  # here should wait 1 minutes
        # print("finished waiting.")
        # im.logger.log(logging.INFO, "finished waiting.")
        # time.sleep(30)
        # self.stop_thread = True
        # self.stop_thread = False

        # print(f"self.all_strck.get_ver_status['data'] :{self.all_strck.get_ver_status['data']}")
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
        # from Drivers.test import create_check_sw_hw_pic_regs_class
        # create_check_sw_hw_pic_regs_class()

        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()

        # ping to terminal eth
        ping_eth = CheckPingAllAngles(get_params_file()["ips"]["unit_ip"], 5)  # returns -1 if no ping
        # self.ws1.append(["", "pingEthStatus"])
        if ping_eth != -1:
            round_ping_eth = round(ping_eth * 1000, 5)
        else:
            round_ping_eth = ping_eth
            self.status.append("ping to eth failed")
            print("ping to eth failed")
            im.logger.log(logging.ERROR, "ping to eth failed")
        # self.ws1.append(["", round_ping_eth, "msec"])

        # changing mtd0 file
        from mtd_burn.upload_download_mtd_to_mongo import MongoConn_mtd
        mtd_to_burn = "0"
        extention_type = get_params_file()["paths"]["mtd0_extention"]
        db = MongoConn_mtd(mtd_to_burn, extention_type)
        db.upload_mtd_file_to_mongo()
        db.download_mtd_file_to_mongo()
        kwargs = {"hiskyid": "hiSkyId"}
        db.change_mtd0_file(**kwargs)

        # burn mtd0 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            self.me.saveMtdFile(file_location)
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            print('mtd0 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd0 was changed and burn to terminal")
        except:
            self.status.append("burn mtd0 failed")
            print("burn mtd0 failed")
            im.logger.log(logging.ERROR, "burn mtd0 failed")

        # pdb.set_trace()
        # changing mtd1 file
        mtd_to_burn = "1"
        extention_type = get_params_file()["paths"]["mtd1_extention"]
        db1 = MongoConn_mtd(mtd_to_burn, extention_type)
        db1.upload_mtd_file_to_mongo()
        db1.download_mtd_file_to_mongo()
        kwargs = {'password': 'p', 'ssid': 's', 'b': 'b', 'version': 'v', 'udp_rx': 'udprx', 'udp_tx': 'udptx'
            , 'i': 'i','i_val':'1305', 'gps_lat': 'gpslat', 'gps_long': 'gpslong', 'gps_alt': 'gpsalt', 'fms': 'fms'
            , 'fms_gpspeed': 'fms-gpspeed'}
        db1.change_mtd1_file(**kwargs)

        # burn mtd1 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            self.me.saveMtdFile(file_location)
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            print('mtd1 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd1 was changed and burn to terminal")
        except:
            self.status.append("burn mtd1 failed")
            print("burn mtd1 failed")
            im.logger.log(logging.ERROR, "burn mtd1 failed")

        # reboot after mtd file burn
        print(f"rebooting terminal after mtd1 burn")
        im.logger.log(logging.INFO, "rebooting terminal after mtd1 burn")
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        # time.sleep(30)
        # time.sleep(10)
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # from Drivers.test import create_check_sw_hw_pic_regs_class
        # create_check_sw_hw_pic_regs_class()
        # pdb.set_trace()

        self.rcvD.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_hub_receive_order()
        # time.sleep(0.5)

        # connect wifi and ping to wifi
        print("Try to connect to terminal wifi")
        im.logger.log(logging.INFO, "Try to connect to terminal wifi")
        myWifi_arr = checkWifi()
        myWifi = myWifi_arr[1]
        print("Terminal wifi network connected")
        im.logger.log(logging.INFO, "Terminal wifi network connected")
        # round_ping_eth = -1
        ping_wifi = CheckPingAllAngles(get_params_file()["ips"]["unit_wifi_ip"], 5)  # returns -1 if no ping
        # self.ws1.append(["", "pingStatus"])
        if ping_wifi != -1:
            round_ping_wifi = round(ping_wifi * 1000, 5)
        else:
            round_ping_wifi = ping_wifi
            self.status.append("ping to wifi failed")
            print("ping to wifi failed")
            im.logger.log(logging.ERROR, "ping to wifi failed")
        # self.ws1.append(["", round_ping_wifi, "msec"])

        status = "Pass"
        if round_ping_eth == -1 or round_ping_wifi == -1:
            status = "Fail"

        myWifi.wifi_disconnect_from_terminal()
        # save ping to db
        ping_stat_dict = {
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            'date': datetime.now(),
            "_id": id_general,
            "status": status,
            "pingWifiStatus_msec": round_ping_eth,
            "pingEthStatus_msec": round_ping_wifi
        }
        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[6]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(ping_stat_dict)

        # get temp sensor ambient temp
        # pdb.set_trace()
        self.get_temp_sens_temp()
        # pdb.set_trace()
        # self.ws1.append(["ambient temp", "result"])
        # self.ws1.append(["", self.ambTemp[0]])

        print(f"self.ambTemp: {self.ambTemp}")
        print(f"self.ambTemp[0]: {self.ambTemp[0]}")
        print(f"type(self.ambTemp[0]): {type(self.ambTemp[0])}")
        print(f"self.ambiant_temp_low: {self.ambiant_temp_low}")
        print(f"self.ambiant_temp_high: {self.ambiant_temp_high}")
        status = "Pass"
        if self.ambiant_temp_low > float(self.ambTemp[0]) > self.ambiant_temp_high:
            status = "Fail"
            self.status.append(
                f"ambiant temp is not in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")
            print(f"ambiant temp is not in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")
            im.logger.log(logging.ERROR,
                          f"ambiant temp is not in the specified range {self.ambiant_temp_low}-{self.ambiant_temp_high}")

        # db
        ambient_temp_dict = {"_id": id_general,
                             "location": get_tester_db_name(),
                             "date": datetime.now(),
                             "SN": get_serial_number(),
                             "status": status,
                             "average_ambient_temp": self.ambTemp[0],
                             "ambient_temp": self.ambTemp[1]
                             }
        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[0]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(ambient_temp_dict)

        # checking NMS sw version from terminal
        # print('start_here')
        # self.rcvD.connect2device()
        # self.rcvD.disable_calib()
        # self.rcvD.get_ver(self.rcvD,"0")  # sw
        # self.rcvD.get_ver(self.rcvD,"1")  # fpga
        # import pdb
        # pdb.set_trace()
        # turn_ps_on(0)
        # turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # self.rcvD.disconnect()
        # self.rcvD.connect2device()
        # self.rcvD.send_receive_order()
        # self.rcvD.poly_searchmode_calib()
        self.sw_version = self.rcvD.get_ver("0")  # sw
        # self.rcvD.get_ver(self.rcvD,"1")  # fpga
        # pdb.set_trace()
        # self.rcvD.all_strck.get_ver_status['data'] = 0
        # self.stop_thread = False
        # print("checking SW version")
        # im.logger.log(logging.INFO, "checking SW version")
        # self.get_sw_version = True
        # # pdb.set_trace()
        # t1 = threading.Thread(target=self.rcv_the_packets)
        # t1.start()
        # # t2 = threading.Thread(target=self.send_packets)
        # # t2.start()
        # # time.sleep(10)  # here should wait 1 minutes
        # t1.join()
        # self.get_sw_version = False
        # t2.join()
        # pdb.set_trace()

        # burnning NMS sw version to terminal
        # self.sw_version=-1
        print(f"before burnning sw_version: {self.sw_version}")
        print(f"get_params_file()['paths']['sw_version']10: {get_params_file()['paths']['sw_version']}")
        # pdb.set_trace()
        if get_params_file()['paths']['sw_version'] != self.sw_version:
            from SW.burn_version_to_terminal import MongoConn
            from SW.main import BurnSwVersion
            print('start burnning version')
            swu_init = MongoConn()
            swu_init.upload_terminal_version_file_to_mongo()
            # pdb.set_trace()
            swu_init.download_terminal_version_file_to_mongo()
            # pdb.set_trace()
            try:
                b = BurnSwVersion(self.rcvD)
                b.burn_sw_version()
            except:
                self.status.append("sw version burnning process failed!")
                print("sw version burnning process failed!")
                im.logger.log(logging.ERROR, "sw version burnning process failed!")
            # checking NMS sw version from terminal
            # self.stop_thread = False
            # print("checking SW version")
            # im.logger.log(logging.INFO, "checking SW version")
            # self.get_sw_version = True
            # pdb.set_trace()
            # t3 = threading.Thread(target=self.rcv_the_packets)
            # t3.start()
            # t3.join()
            # # t4 = threading.Thread(target=self.send_packets)
            # # t4.start()
            # # time.sleep(10)  # here should wait 1 minutes
            # self.get_sw_version = False
            # pdb.set_trace()
            self.rcvD.disconnect()
            self.rcvD.connect2device()
            self.rcvD.send_receive_order()
            self.rcvD.poly_searchmode_calib()
            # self.all_strck.PICReadWriteMsg["cmd"] = 1
            # self.all_strck.PICReadWriteMsg["addr"] = 0
            # self.all_strck.PICReadWriteMsg["data"] = 0
            # self.tx_unitVer_Adr0 = self.rcvD.get_PICReadWriteMsg()[3]
            # print(f'self.tx_unitVer_Adr0fffff:{self.tx_unitVer_Adr0}')
            # pdb.set_trace()
            self.sw_version = self.rcvD.get_ver("0")  # sw
            print(f'burnning process finished successfully. current version is: {self.sw_version}')
            im.logger.log(logging.INFO,
                          f'burnning process finished successfully. current version is: {self.sw_version}')
            print(f"last version install: {self.sw_version}")
            print('finish burnning version')
            # pdb.set_trace()
            if get_params_file()['paths']['sw_version'] != self.sw_version:
                self.status.append(
                    f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {get_params_file()['paths']['sw_version']}")
                print(
                    f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {get_params_file()['paths']['sw_version']}")
                im.logger.log(logging.ERROR,
                              f"sw version is not match to db,current sw version in terminal is: {self.sw_version} and sw version from db is: {get_params_file()['paths']['sw_version']}")
            else:
                print(f"sw version is matched to db,current sw version in terminal is: {self.sw_version}")
                im.logger.log(logging.ERROR,
                              f"sw version is matched to db,current sw version in terminal is: {self.sw_version}")

        sw_version_burned_dict = {
            "location": get_tester_db_name(),
            "date": datetime.now(),
            "SN": get_serial_number(),
            "_id": id_general,
            "sw_version_burned": self.sw_version,
        }
        # ----------------db-------------------
        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[32]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(sw_version_burned_dict)

        # getting tx pic regs 0
        self.all_strck.PICReadWriteMsg["cmd"] = 1
        self.all_strck.PICReadWriteMsg["addr"] = 0
        self.all_strck.PICReadWriteMsg["data"] = 0
        self.tx_unitVer_Adr0 = self.rcvD.get_PICReadWriteMsg()[3]
        # self.stop_thread = False
        # print("waiting for getting PICreg 0")
        # im.logger.log(logging.INFO, "waiting for getting PICreg 0")
        # self.get_sw_pic_reg = True
        # t1 = threading.Thread(target=self.rcv_the_packets)
        # t1.start()
        # t1.join()
        # self.get_sw_pic_reg = False

        # getting tx pic regs 1
        self.all_strck.PICReadWriteMsg["cmd"] = 1
        self.all_strck.PICReadWriteMsg["addr"] = 1
        self.all_strck.PICReadWriteMsg["data"] = 0
        self.tx_stOdy_Adr1 = self.rcvD.get_PICReadWriteMsg()[3]
        # self.stop_thread = False
        # print("waiting for getting PICreg 1")
        # im.logger.log(logging.INFO, "waiting for getting PICreg 1")
        # self.get_hw_pic_reg = True
        # t2 = threading.Thread(target=self.rcv_the_packets)
        # t2.start()
        # t2.join()
        # self.get_hw_pic_reg = False
        # pdb.set_trace()

        pic_regs_from_params = self.parameters["pic_regs_info"]
        # check tx sw version match
        if pic_regs_from_params['tx_sw_ver'] != self.tx_unitVer_Adr0:
            self.status.append(
                f"tx SW ver not match, sw version of terminal is:{self.tx_unitVer_Adr0} it should be {pic_regs_from_params['tx_sw_ver']} according to db")
            print(
                f"tx SW ver not match, sw version of terminal is:{self.tx_unitVer_Adr0} it should be {pic_regs_from_params['tx_sw_ver']} according to db")
            im.logger.log(logging.INFO,
                          f"tx SW ver not match, sw version of terminal is:{self.tx_unitVer_Adr0} it should be {pic_regs_from_params['tx_sw_ver']} according to db")
        else:
            print(
                f"tx SW ver match, terminal sw ver is {self.tx_unitVer_Adr0}")
            im.logger.log(logging.INFO,
                          f"txSW ver match, terminal sw ver is {self.tx_unitVer_Adr0}")

        # check hw version match
        if pic_regs_from_params['tx_hw_ver'] != self.tx_stOdy_Adr1:
            self.status.append(
                f"tx HW ver not match, hw version of terminal is:{self.tx_stOdy_Adr1} it should be {pic_regs_from_params['tx_hw_ver']} according to db")
            print(
                f"tx HW ver not match, hw version of terminal is:{self.tx_stOdy_Adr1} it should be {pic_regs_from_params['tx_hw_ver']} according to db")
            im.logger.log(logging.INFO,
                          f"tx HW ver not match, hw version of terminal is:{self.tx_stOdy_Adr1} it should be {pic_regs_from_params['tx_hw_ver']} according to db")
        else:
            print(
                f"tx HW ver match, terminal hw ver is {self.tx_stOdy_Adr1}")
            im.logger.log(logging.INFO,
                          f"tx HW ver match, terminal hw ver is {self.tx_stOdy_Adr1}")

        print(f"self.tx_unitVer_Adr0, {self.tx_unitVer_Adr0}")
        print(f"self.tx_stOdy_Adr1, {self.tx_stOdy_Adr1}")
        # self.stop_thread = True
        # pdb.set_trace()

        if get_hw_version().lower() == 'v2' and get_static_or_dynamic().lower() == 'static' and get_product_type().lower() == 'ku':
            # getting rx pic regs 0
            self.all_strck.PICReadWriteMsg["cmd"] = 3
            self.all_strck.PICReadWriteMsg["addr"] = 0
            self.all_strck.PICReadWriteMsg["data"] = 0
            self.rx_unitVer_Adr0 = self.rcvD.get_PICReadWriteMsg()[3]

            # getting rx pic regs 1
            self.all_strck.PICReadWriteMsg["cmd"] = 3
            self.all_strck.PICReadWriteMsg["addr"] = 1
            self.all_strck.PICReadWriteMsg["data"] = 0
            self.rx_stOdy_Adr1 = self.rcvD.get_PICReadWriteMsg()[3]

            # pic_regs_from_params = self.parameters["pic_regs_info"]
            # check rx sw version match
            if pic_regs_from_params['rx_sw_ver'] != self.rx_unitVer_Adr0:
                self.status.append(
                    f"rx SW ver not match, sw version of terminal is:{self.rx_unitVer_Adr0} it should be {pic_regs_from_params['rx_sw_ver']} according to db")
                print(
                    f"rx SW ver not match, sw version of terminal is:{self.rx_unitVer_Adr0} it should be {pic_regs_from_params['rx_sw_ver']} according to db")
                im.logger.log(logging.INFO,
                              f"rx SW ver not match, sw version of terminal is:{self.rx_unitVer_Adr0} it should be {pic_regs_from_params['rx_sw_ver']} according to db")
            else:
                print(
                    f"rx SW ver match, terminal sw ver is {self.rx_unitVer_Adr0}")
                im.logger.log(logging.INFO,
                              f"rx SW ver match, terminal sw ver is {self.rx_unitVer_Adr0}")

            # check rx hw version match
            if pic_regs_from_params['rx_hw_ver'] != self.rx_stOdy_Adr1:
                self.status.append(
                    f"rx HW ver not match, hw version of terminal is:{self.rx_stOdy_Adr1} it should be {pic_regs_from_params['rx_hw_ver']} according to db")
                print(
                    f"rx HW ver not match, hw version of terminal is:{self.rx_stOdy_Adr1} it should be {pic_regs_from_params['rx_hw_ver']} according to db")
                im.logger.log(logging.INFO,
                              f"rx HW ver not match, hw version of terminal is:{self.rx_stOdy_Adr1} it should be {pic_regs_from_params['rx_hw_ver']} according to db")
            else:
                print(
                    f"rx HW ver match, terminal hw ver is {self.rx_stOdy_Adr1}")
                im.logger.log(logging.INFO,
                              f"rx HW ver match, terminal hw ver is {self.rx_stOdy_Adr1}")

        print(f"self.rx_unitVer_Adr0, {self.rx_unitVer_Adr0}")
        print(f"self.rx_stOdy_Adr1, {self.rx_stOdy_Adr1}")
        # check cpld version
        if get_hw_version().lower() == 'v2' and get_static_or_dynamic().lower() == 'dynamic' and get_product_type().lower() == 'ku':
            self.cpld_reg_val = self.rcvD.get_cpld()[3]
            # self.stop_thread = False
            # print("waiting for getting cpld version")
            # im.logger.log(logging.INFO, "waiting for getting cpld version")
            # self.get_cpld_version = True
            # t2 = threading.Thread(target=self.rcv_the_packets)
            # t2.start()
            # t2.join()
            # self.get_cpld_version = False
            # self.digTemp
            # self.check_cpld_ver()
            # checking MAX2112 reg is 80 in hex = 128 in decimal
            print(f'self.cpld_reg_val:{self.cpld_reg_val}')
            if self.cpld_reg_val != 128:
                self.status.append(f"MAX2112 Register value is: {self.cpld_reg_val}, should be 80")
            else:
                print(f"MAX2112 Register value is: {self.cpld_reg_val}, CPLD is OK")
                im.logger.log(logging.INFO, f"MAX2112 Register value is: {self.cpld_reg_val}, CPLD is OK")
            self.cpld_dict['cpld_reg'] = self.cpld_reg_val
        else:
            del self.cpld_dict['cpld_reg']

        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[36]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.cpld_dict)

        self.all_strck.PICReadWriteMsg["cmd"] = 1
        self.all_strck.PICReadWriteMsg["addr"] = 8
        self.all_strck.PICReadWriteMsg["data"] = 0
        self.RfTemp_Adr8 = self.rcvD.get_PICReadWriteMsg()[3]
        print(f"self.RfTemp_Adr8: {self.RfTemp_Adr8}")
        self.digTemp = self.rcvD.get_register_222()[17]
        print(f"self.digTemp: {self.digTemp}")
        # change params in mtd2 file
        mtd_to_burn = "2"
        extention_type = get_params_file()["paths"]["mtd2_extention"]
        db3 = MongoConn_mtd(mtd_to_burn, extention_type)
        # db3.upload_mtd_file_to_mongo()
        # db3.download_mtd_file_to_mongo()
        kwargs = {"system_sn": get_serial_number(), "ambient": self.ambTemp[0], "slope": self.tpc_slope,
                  "RFtemp": self.RfTemp_Adr8,
                  "digital": self.digTemp}
        db3.change_mtd2_file(**kwargs)

        # burn mtd2 file to terminal
        file_name = get_params_file()["paths"]["mtd_download"].split('\\')[-1]
        file_name = str(file_name).replace('{num}', mtd_to_burn)
        download_file_path_object = pathlib.Path(base_dir, get_params_file()["paths"]["mtd_download"])
        file_location = pathlib.Path(download_file_path_object.parent, file_name + extention_type).as_posix()
        try:
            self.me.saveMtdFile(file_location)
            burn_mtd_file(str(int(mtd_to_burn) + 1), file_location,self.rcvD)
            print('mtd2 was changed and burn to terminal')
            im.logger.log(logging.INFO, "mtd2 was changed and burn to terminal")
        except:
            self.status.append("burn mtd2 failed")
            print("burn mtd2 failed")
            im.logger.log(logging.ERROR, "burn mtd1 failed")
        print(f"rebooting terminal after mtd2 burn")
        im.logger.log(logging.INFO, "rebooting terminal after mtd2 burn")
        # turn_ps_on(0)
        # time.sleep(2)
        # turn_ps_on()
        # time.sleep(30)
        # time.sleep(10)
        # from Drivers.test import create_check_sw_hw_pic_regs_class
        # create_check_sw_hw_pic_regs_class()
        # from Drivers.test import CheckSwHwPicRegs
        # CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        # CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        # pdb.set_trace()
        self.rcvD.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_receive_order()
        # time.sleep(0.5)
        # self.rcvDH.send_hub_receive_order()
        # time.sleep(0.5)

        # self.ws1.append(["version_sw", "version_hw"])
        # self.ws1.append([self.tx_unitVer_Adr0, self.tx_stOdy_Adr1])
        # saving pic regs to db
        # ----------------db-------------------
        im.logger.log(logging.INFO, "saving to DB...")
        col_name = self.collection_names[5]
        mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
        mycol.insert_one(self.pic_read_dict)
        # # -------------------------------------
        print(f"self.tx_unitVer_Adr0, {self.tx_unitVer_Adr0}")
        print(f"self.tx_stOdy_Adr1, {self.tx_stOdy_Adr1}")
        print(f"self.rx_unitVer_Adr0, {self.rx_unitVer_Adr0}")
        print(f"self.rx_stOdy_Adr1, {self.rx_stOdy_Adr1}")
        print(f"len(self.status) {len(self.status)}")
        self.pic_read_dict['tx_version_sw'] = self.tx_unitVer_Adr0
        self.pic_read_dict['tx_version_hw'] = self.tx_stOdy_Adr1
        self.pic_read_dict['rx_version_sw'] = self.rx_unitVer_Adr0
        self.pic_read_dict['rx_version_hw'] = self.rx_stOdy_Adr1

        if len(self.status) > 0:
            self.firstPrepStatus.set("Fail")
            self.firstPrepLabl.config(bg="tomato")
            # self.ws1.append(["", "test status is"])
            # self.ws1.append(self.status)
            # db
            status_dict = {
                "location": get_tester_db_name(),
                "SN": get_serial_number(),
                "date": datetime.now(),
                "_id": id_general,
                "status": "Fail",
                "details": self.status
            }
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[8]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(status_dict)

            # add test results to general_tester_data
            myquery = {"_id": get_id_for_db_doc()}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {
                'firstprep_test_result': {'ping_result': ping_stat_dict, 'ambient_result': ambient_temp_dict,
                                          'sw_version_result': sw_version_burned_dict, 'rx_communication': self.cpld_dict,'pic_result': self.pic_read_dict,
                                          'status_result': status_dict}}}
            mycol.update_one(myquery, newvalues)
            # turn_ps_on(0)
            # time.sleep(2)
            # tkinter.messagebox.showwarning(title="Automation",
            #                                message="first prep faild. system is not good send terminal to debug")
            set_has_test_failed(True)
        else:
            self.firstPrepStatus.set("Pass")
            self.firstPrepLabl.config(bg="pale green")
            # self.ws1.append(["", "test status is"])
            # self.ws1.append(["", "Pass"])
            # db
            status_dict = {
                "location": get_tester_db_name(),
                "SN": get_serial_number(),
                "date": datetime.now(),
                "_id": id_general,
                "status": "Pass",
                "details": self.status
            }
            im.logger.log(logging.INFO, "saving to DB...")
            col_name = self.collection_names[8]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            mycol.insert_one(status_dict)

            # add test results to general_tester_data
            myquery = {"_id": get_id_for_db_doc()}
            col_name = self.collection_names[14]
            mycol = self.db_col.change_to_another_db_and_col(get_tester_db_name(), col_name)
            newvalues = {"$set": {
                'firstprep_test_result': {'ping_result': ping_stat_dict, 'ambient_result': ambient_temp_dict,
                                          'sw_version_result': sw_version_burned_dict, 'rx_communication': self.cpld_dict,'pic_result': self.pic_read_dict,
                                          'status_result': status_dict}}}
            mycol.update_one(myquery, newvalues)

            # myquery = {"_id": get_id_for_db_doc()}
            # col_name = self.db_col.change_to_another_db_and_col(get_tester_db_name(),col_name)
            # mycol = self.mydb[col_name]
        #     newvalues = {"$set": {'imu_test_result': {'status':self.ping_stat_dict["status"],
        #                                               'first_prep_ambient_temp':self.imu_status_dict["imu_yaw_ang"],
        #                                               'first_prep_ping_stat':self.imu_status_dict["imu_pitch_ang"],
        #                                               'first_prep_pic_version':self.imu_status_dict["imu_roll_ang"],
        #                                               'sw_version_burned':self.imu_status_dict["imu_error_set"],
        #                                               'details':self.status_dict["details"]}}}
        #     mycol.update_one(myquery,newvalues)
        #
        # ping_stat_dict = {
        #     "location": get_tester_db_name(),
        #     "SN": get_serial_number(),
        #     'date': datetime.now(),
        #     "_id": id_general,
        #     "status": status,
        #     "pingStatus_msec": round_ping_eth,
        #     "pingEthStatus_msec": round_ping_wifi

        set_product_type(product_type)
        # self.me.saveTheWorkBookWithtimestamp()

        print(f'Done first prep Test At {datetime.now()}!')
        im.logger.log(logging.INFO, f'Done first prep Test At {datetime.now()}!')
        return self.sw_version
# if __name__ == "__main__":
#
#     from bs4 import BeautifulSoup
#     with open("D:\PycharmProjects\mvp\ERP_Project_Card_DB222\mtd_burn\download\mtd0") as f:
#         soup = BeautifulSoup(f.read(),"lxml")
#
#     old_tag = soup.hiskyid
#     new_tag = soup.new_tag("hiskyid")
#     new_tag.string = "jonatan"
#     old_tag.replace_with(new_tag)
#     print(soup)
#     with open("D:\PycharmProjects\mvp\ERP_Project_Card_DB222\mtd_burn\download\mtd0",'w') as f:
#         f.write(str(soup))
# d = firstPrep()
# d.currentConsumptionTest()
