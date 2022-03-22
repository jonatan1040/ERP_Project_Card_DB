import socket
import time
from Drivers.Terminal.terminalStrucks import *
from Drivers.Terminal.buildBuf import *


class Send_Data:
    def __init__(self, host_ip=None):
        from Tests.commFunctions import get_params_file
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # For UDP
        self.udp_host = host_ip or get_params_file()["cells"][0]["general_parameters"]["hub_ip"]
        self.udp_port = 8888  # specified port to connect
        all_strck = icd_strucks()
        all_strck.setRxFreqMsg["rxFreq"] = 1400 * 1000000
        self.myB = BufBuilder("setRxFreqMsg", all_strck.setRxFreqMsg)
        self.Buf = self.myB.build_buffer()

    def send_the_message(self, msgName, msgStruct):
        self.myB.msgStruct = msgStruct
        self.myB.struct_name = msgName
        self.Buf = self.myB.build_buffer()
        #print(self.Buf)
        self.sock.sendto(bytearray(self.Buf), (self.udp_host, self.udp_port))


if __name__ == "__main__":
    iCD = Drivers.Terminal.iCDs
    all_strck = icd_strucks()
    sm = Send_Data()
    '''all_strck.setRxFreqMsg["rxFreq"] = 3098 * 1000000
    sm.send_the_message("setRxFreqMsg", all_strck.setRxFreqMsg)
    time.sleep(1)

    all_strck.setTxFreqMsg["txFreq"] = 1522 * 1000000
    sm.send_the_message("setTxFreqMsg", all_strck.setTxFreqMsg)
    time.sleep(1)'''

    all_strck.setTxGainMsg["txGain"] = float(63.5)
    sm.send_the_message("setTxGainMsg", all_strck.setTxGainMsg)



