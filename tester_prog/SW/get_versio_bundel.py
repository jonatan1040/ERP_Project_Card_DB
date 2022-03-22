from Tests.all_init import *


class GetVersion(allInitDefinitions):
    def __init__(self):
        self.stop_thread = False
        self.temp_change = []
        # self.firstPrepStatus = firstprepStatus
        # self.firstPrepLabl = firstPrepLbl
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

        self.time_to_test = get_params_file()["cells"][2]["tests"][0]["firstPrep"]["time_to_test"]
        super().__init__()

        self.version = []
        self.stop_thread = False

    def rcv_the_packets(self):
        print("thread rcv started...")
        try:
            for [data, addr] in rcvD.start_receiving():
                print(f"data {data} addr {addr}")
                rcvD.updateFeildsFromInputMsg()
                self.updatePicRegs()
                if self.stop_thread:
                    break
        except struct.error:
            print(f"we have an issue")

    def updatePicRegs(self):
        if rcvD.all_strck.bundelVersion["data"] != 0:
            self.version = rcvD.all_strck.bundelVersion["data"]

    def send_packets(self):
        time_to_wait = 0.5
        while True:
            rcvD.send_receive_order()
            all_strck.bundelVersion["opcode"] = all_strck.iCD.READ_BUNDEL_VERSION
            all_strck.bundelVersion["cmd"] = all_strck.iCD.SPI_READ
            all_strck.bundelVersion["addr"] = 0x3D
            all_strck.bundelVersion["data"] = 0
            sdm.send_the_message("bundelVersion", all_strck.bundelVersion)
            time.sleep(time_to_wait)


if __name__ == "__main__":
    # rcvD = ReceiveData()
    # rcvD.send_receive_order()
    # time.sleep(2)
    # rcvD = ReceiveHubData()
    # rcvD.send_hub_receive_order()
    # rcvD.send_receive_order()
    d = GetVersion()
    t1 = threading.Thread(target=d.rcv_the_packets, daemon=True)
    t1.start()
    t2 = threading.Thread(target=d.send_packets, daemon=True)
    t2.start()
