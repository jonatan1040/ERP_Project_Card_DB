import logging
import pdb
import socket
import time
import threading
from datetime import datetime
from Drivers.Terminal.terminalStrucks import *
from Drivers.Terminal.SendDataMsg import *
from Tests.commFunctions import check_ping_exist


class ReceiveHubData:
    def __init__(self,all_strck,host_ip='192.168.1.35'):
        from Tests.commFunctions import get_params_file
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # For UDP
        self.udp_host = host_ip or get_params_file()["ips"]["hub_ip"]
        self.udp_port = 8889  # specified port to connect
        # all_strck = icd_strucks()
        self.all_strck = all_strck
        self.all_strck.setLmxTxFreqMsg["txFreq"] = 28000
        self.myDatB = DataBufBuilder("setLmxTxFreqMsg", self.all_strck.setLmxTxFreqMsg)
        self.Buf = self.myDatB.build_data_buffer()

    def hub_connect_socket(self, ip, port):
        self.ip = ip
        self.port = port
        try:
            # check_ping_exist(self.ip)
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock.settimeout(1)
            self.sock.connect((self.ip, self.port))
            print("Connected to " + self.ip)
            time.sleep(0.5)
        except socket.error as error:
            print(f'error.errno:{error.errno}')
            print(
                "No connection could be made because the target machine actively refused it , please check TCPIP Socket port and IP")
            self.disconnect()
            self.hub_connect_socket()
            return -1

    def hub_send_receive_order(self, demandOpcodeNum=0xff):  # hub/arm
        from Tests.commFunctions import get_params_file, checkWifi
        # self.ip = get_params_file()["ips"]["hub_ip"]  # Host IP
        self.myDatB = DataBufBuilder("getReportMsg", self.all_strck.getReportMsg)
        self.all_strck.getReportMsg["reqMsgOpcode"] = demandOpcodeNum
        self.Buf = self.myDatB.build_data_buffer()
        logging.info(self.Buf)
        try:
            self.sock.sendto(bytearray(self.Buf), (self.ip, self.port))
        except:
            # checkWifi()
            self.hub_send_receive_order()

    def send_the_message(self, msgName, msgStruct):
        self.myDatB.msgStruct = msgStruct
        self.myDatB.struct_name = msgName
        print(f"senddatamsg self.myDatB.msgStruct: {self.myDatB.msgStruct}")
        print(f"senddatamsg self.myDatB.struct_name: {self.myDatB.struct_name}")
        self.Buf = self.myDatB.build_data_buffer()
        logging.info(self.Buf)
        print(f"senddatamsg self.Buf: {self.Buf}")
        self.sock.sendto(bytearray(self.Buf), (self.udp_host, self.udp_port))

    def get_opcode(self, opcode):
        try:
            res = self.sock.recv(1000)
            res_str = str(res.hex())
            counter = 0
            print(f'get_opcode2:{res}')
            print(f'res_str2:{res_str}')
            while not (res_str[0] == opcode[0] and res_str[1] == opcode[1]):
                res = self.sock.recv(1000)
                res_str = str(res.hex())
                counter = counter + 1
                print(f'get_opcode3:{res}')
                print(f'res_str3:{res_str}')
                # if counter > opcode_counter:
                #     return -1
                # res_str = str(res)
                # print(f'res_str4:{res_str}')
            print(f'res_str5:{res_str}')
            print(f'res:{res}')
            return res
        except Exception as e:
            # from Tests.commFunctions import get_params_file
            print(f'get opcode error:{e, e.args}')
            # self.connect2device(str(get_params_file()["ips"]['unit_ip']),8889)
            # self.get_opcode(opcode)
            # print(f'get_opcode5:{res}')
            return -1

    def get_hub_ebno(self):
        res = self.get_opcode("26")
        res = unpack(self.all_strck.strFormats_for_read['modemParamMsg'], res)
        opcode = res[0]
        modemSnr = res[1]
        modemEstFreq = res[2]
        modemSync = res[3]
        modemEnN0Rem = res[4]
        # pdb.set_trace()
        res = [
            opcode,
            modemSnr / 16,
            modemEstFreq,
            modemSync,
            modemEnN0Rem,
        ]
        # import pdb
        # pdb.set_trace()
        print(f'get_terminal_ebno:{res}')
        return res

    def get_hub_data_packets_status(self):
        res = self.get_opcode("5a")
        res = unpack(self.all_strck.strFormats_for_read['dataStatusRepMsg'], res)
        opcode = res[0],
        sentMsgCnt = res[1],
        rcvMsgCnt = res[2],
        crcErrCnt = res[3],
        properPackCnt = res[4],
        dropPackCnt = res[5],
        function = res[6],
        regDataRead = res[7],
        rcvBytesCnt = res[8]
        # pdb.set_trace()
        res = [
            opcode[0],
            sentMsgCnt[0],
            rcvMsgCnt[0],
            crcErrCnt[0],
            properPackCnt[0],
            dropPackCnt[0],
            function[0],
            regDataRead[0],
            rcvBytesCnt
        ]
        # pdb.set_trace()
        print(f'get_data_packets_status:{res}')
        return res

    def disconnect(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
            self.sock.close()
            print('connection is off')
        except:
            return -1
        return 1


from Drivers.Terminal.buildBuf import *


class ReceiveCatlainaData:
    def __init__(self,all_strck):
        from Tests.commFunctions import get_params_file
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # For UDP
        self.udp_host = get_params_file()["ips"]["hub_ip"]
        self.udp_port = 8888  # specified port to connect
        # all_strck = icd_strucks()
        # all_strck.setRxFreqMsg["rxFreq"] = 1400 * 1000000
        self.myB = BufBuilder("setRxFreqMsg", all_strck.setRxFreqMsg)
        self.Buf = self.myB.build_buffer()

    # def connect2deviceCatalina(self):
    #     from Tests.commFunctions import check_ping_exist
    #     try:
    #         check_ping_exist(self.udp_host)
    #         self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #         self.sock.settimeout(1)
    #         self.sock.connect((self.udp_host, self.udp_port))
    #         print("Connected to " + self.udp_host)
    #         time.sleep(0.5)
    #     except socket.error as error:
    #         print(f'error.errno:{error.errno}')
    #         print(
    #             "No connection could be made because the target machine actively refused it , please check TCPIP Socket port and IP")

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


class for_main:
    # ------------------------------------------------
    # -----From Here will be in main :
    # all wanted structs will be available by demand.
    # ------------------------------------------------

    # my_date = datetime.now().date()
    # t = time.localtime()
    # current_time = time.strftime("%H_%M_%S", t)
    # log = logging.getLogger('start_receiving')
    # logging.basicConfig(
    #     filename=f"C:/Users/3265883/Desktop/jonatan/latest project/ERP_Project_Card_DB222/TesterLogs/TesterLogs_{my_date}_{current_time}.txt",
    #     level=logging.DEBUG)

    def rcv_the_packets(self):
        import pdb
        FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
        # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
        print("receiving ...")
        pdb.set_trace()
        for [data, addr] in rcvD.start_receiving():
            # logging.debug(f"data {data} addr {addr}")
            print(f"data {data} addr {addr}")
            # logging.info(f"{data[0]}")
            # rcvD.updateFeildsFromInputMsg()

    def send_packets(self):
        time_to_wait = 2
        while True:
            print("sending ...")
            rcvD.send_hub_receive_order()
            rcvD.send_receive_order()
            iCD = Drivers.Terminal.iCDs
            all_strck = icd_strucks()
            all_strck.PICReadWriteMsg["cmd"] = iCD.TX_SPI_READ
            all_strck.PICReadWriteMsg["data"] = 0
            sdm = Send_The_Data()
            sdm.send_the_message("PICReadWriteMsg", all_strck.PICReadWriteMsg)
            all_strck.modemRegCommandMsg["opcode"] = iCD.MODEM_REGISTER
            all_strck.modemRegCommandMsg["cmd"] = iCD.TX_SPI_READ
            all_strck.modemRegCommandMsg["addr"] = 15  # 14 (DEC) = 0xE (HEX)
            sdm.send_the_message("modemRegCommandMsg", all_strck.modemRegCommandMsg)
            time.sleep(time_to_wait)


if __name__ == "__main__":
    import pdb
    # fm = for_main()
    from Drivers.Terminal.terminalStrucks import icd_strucks
    from Tests.commFunctions import ConfigHubTxAtt
    all_strck = icd_strucks()
    rcvDH = ReceiveHubData(all_strck,'192.168.1.35')
    # rcvC = ReceiveCatlainaData(all_strck)
    rcvDH.hub_connect_socket('192.168.1.35',8889)  # catlina
    rcvDH.hub_send_receive_order()  # arm
    # rcvC.catalina_connect_socket('192.168.1.35',8888)
    # rcvC.catalina_send_receive_order()
    # all_strck.setTxGainMsg["txGain"] = float(50)
    # rcvC.send_the_message("setTxGainMsg", all_strck.setTxGainMsg)
    from Tests.commFunctions import *
    # ConfigHubTxAtt(rcvC, all_strck, float(30))
    # sm = Send_Data()
    # ConfigHubTxFreq(sm,all_strck)
    # ConfigHubRxFreq(sm,all_strck)
    # all_strck.setRxFreqMsg["rxFreq"] = 1000
    # rcvDH.send_the_message("setRxFreqMsg", {
    #         "opcode": 3,
    #         "rfBandWith": 15 * 1000000,
    #         "sampleRate": int(40.0 * 1000000.00),
    #         "rxFreq": 1700 * 1000000
    #     })
    # all_strck.setTxFreqMsg["txFreq"] = 2000
    # rcvDH.send_the_message("setTxFreqMsg", {
    #         "opcode": 2,
    #         "rfBandWith": 15000000,
    #         "txFreq": 3000000000
    #     })
    all_strck.modemConfigMsg_v2["modType"] = all_strck.iCD.MOD_BPSK
    all_strck.modemConfigMsg_v2["symRate"] = 22
    all_strck.modemConfigMsg_v2["spreadFact"] = 32
    all_strck.modemConfigMsg_v2["preIntrvl"] = 50
    all_strck.modemConfigMsg_v2["codeRate"] = 0
    all_strck.modemConfigMsg_v2["opcode"] = all_strck.iCD.IOT_MODEM_CONFIG_TX
    rcvDH.send_the_message("modemConfigMsg_v2", all_strck.modemConfigMsg_v2)
    # print('stop')
    # rcvDH.get_hub_ebno()
    # rcvDH.get_hub_data_packets_status()

    # def rcv_the_packets():
    #     FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
    #     # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
    #     print("receiving ...")
    #     for [data, addr] in rcvdH.start_receiving():
    #         logging.debug(f"data {data} addr {addr}")
    #         print(f"data {data} addr {addr}")
    #         logging.info(f"{data[0]}")
    #         rcvdH.updateFeildsFromInputMsg()
    #
    # rcv_the_packets()

    # t1 = threading.Thread(target=fm.rcv_the_packets, daemon=True)
    # t1.start()
#     t2 = threading.Thread(target=fm.send_packets, daemon=True)
#     t2.start()
#     time.sleep(3)
