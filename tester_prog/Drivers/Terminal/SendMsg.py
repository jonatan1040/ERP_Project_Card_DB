import pdb
import socket
import time


from Drivers.Terminal.terminalStrucks import *
from Drivers.Terminal.buildBuf import *

#for catlina
class Send_Data:
    def __init__(self, host_ip='192.168.1.35'):
        from Tests.commFunctions import get_params_file
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # For UDP
        self.udp_host = host_ip or get_params_file()["ips"]["hub_ip"]
        self.udp_port = 8888  # specified port to connect
        all_strck = icd_strucks()
        all_strck.setRxFreqMsg["rxFreq"] = 1400 * 1000000
        self.myB = BufBuilder("setRxFreqMsg", all_strck.setRxFreqMsg)
        self.Buf = self.myB.build_buffer()

    def connect2deviceH(self):
        from Tests.commFunctions import check_ping_exist
        try:
            check_ping_exist(self.udp_host)
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock.settimeout(1)
            self.sock.connect((self.udp_host, self.udp_port))
            print("Connected to " + self.udp_host)
            time.sleep(0.5)
        except socket.error as error:
            print(f'error.errno:{error.errno}')
            print(
                "No connection could be made because the target machine actively refused it , please check TCPIP Socket port and IP")

    def send_the_message(self, msgName, msgStruct):
        self.myB.msgStruct = msgStruct
        self.myB.struct_name = msgName
        self.Buf = self.myB.build_buffer()
        print(self.Buf)
        self.sock.sendto(bytearray(self.Buf), (self.udp_host, self.udp_port))

    def disconnect(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
            self.sock.close()
            print('connection is off')
        except:
            return -1
        return 1

if __name__ == "__main__":
    import pdb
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
    # sm.send_the_message("setTxGainMsg", all_strck.setTxGainMsg)

    # pdb.set_trace()
    from Tests.commFunctions import ConfigHubTxAtt
    ConfigHubTxAtt(sm,all_strck,float(30))
    time.sleep(1)
    sm.send_the_message("setTxFreqMsg", all_strck.setTxFreqMsg)
    time.sleep(1)
    sm.send_the_message("setRxFreqMsg", all_strck.setRxFreqMsg)
    time.sleep(0.5)

    # sm.disconnect()
    # sm.connect2deviceH()
    # all_strck.setTxGainMsg["txGain"] = float(75.25)
    # sm.send_the_message("setTxGainMsg", all_strck.setTxGainMsg)
    # pdb.set_trace()


