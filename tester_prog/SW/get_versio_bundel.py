from Tests.all_init import *
from Tests.commFunctions import get_params_file


class GetVersion(allInitDefinitions):
    def __init__(self):
        # self.rcvD = ReceiveData()

        self.stop_thread = False
        self.time_to_test = get_params_file()["cells"][2]["tests"][0]["firstPrep"]["time_to_test"]
        super().__init__()

    def rcv_the_packets(self):
        print("thread rcv started...")
        try:
            for [data, addr] in self.rcvD.start_receiving():
                print(f"data {data} addr {addr}")
                self.rcvD.updateFeildsFromInputMsg()
                self.updatePicRegs()
                if self.stop_thread:
                    break
        except socket.timeout:
            print(f"timed out, trying again ...")
            # checkWifi()
            time.sleep(0.1)
            self.rcv_the_packets()
        except ValueError:
            print("trying to connect to uut again...", ValueError)
            im.logger.log(logging.WARNING, "trying to connect to uut again...", ValueError)
            # checkWifi()
            time.sleep(0.1)
            self.rcv_the_packets()
        except:
            im.logger.log(logging.WARNING, "trying to connect to uut again...")
            # checkWifi()
            time.sleep(0.1)
            self.rcv_the_packets()

    def updatePicRegs(self):
        if self.rcvD.all_strck.bundelVersion["data"] != 0:
            self.version = self.rcvD.all_strck.bundelVersion["data"]
            print(f"self.version:{self.version}")

    def send_packets(self):
        time_to_wait = 0.5
        while True:
            self.rcvD.send_receive_order()
            self.all_strck.bundelVersion["opcode"] = self.all_strck.iCD.READ_BUNDEL_VERSION
            self.all_strck.bundelVersion["cmd"] = self.all_strck.iCD.SPI_READ
            self.all_strck.bundelVersion["addr"] = 0x3D
            self.all_strck.bundelVersion["data"] = 0
            self.sdm.send_the_message("bundelVersion", self.all_strck.bundelVersion)
            time.sleep(time_to_wait)


# if __name__ == "__main__":
#     # rcvD = ReceiveData()
#     # rcvD.send_receive_order()
#     # time.sleep(2)
#     # rcvD = ReceiveHubData()
#     # rcvD.send_hub_receive_order()
#     # rcvD.send_receive_order()
#     d = GetVersion()
#     t1 = threading.Thread(target=d.rcv_the_packets, daemon=True)
#     t1.start()
#     t2 = threading.Thread(target=d.send_packets, daemon=True)
#     t2.start()
