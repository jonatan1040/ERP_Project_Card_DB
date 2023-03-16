import logging
import pdb
import socket
import time
import threading
from datetime import datetime
from Drivers.Terminal.terminalStrucks import *
from Drivers.Terminal.SendDataMsg import *


class ReceiveHubData1:
    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # print(self.sock.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR))
        # self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # SO_BROADCAST  SO_REUSEADDR
        # self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 100)
        self.sock.settimeout(1)
        self.all_strck = icd_strucks()
        self.strFormats = self.all_strck.strFormats
        self.packet_size = 1500
        self.host = '192.168.1.35'
        self.port = 59710  # 59710
        # self.sock.bind((self.host, self.port))
        self.myDatB = DataBufBuilder("setLmxTxFreqMsg", self.all_strck.setLmxTxFreqMsg)
        self.Buf = self.myDatB.build_data_buffer()

    def send_receive_order(self, demandOpcodeNum=0xff):
        from Tests.commFunctions import get_params_file, checkWifi
        # self.udp_host = get_params_file()["ips"]["hub_ip"]  # Host IP
        self.udp_host = '192.168.1.35'
        self.udp_port = 8889  # specified port to connect
        self.myDatB = DataBufBuilder("getReportMsg", self.all_strck.getReportMsg)
        self.all_strck.getReportMsg["reqMsgOpcode"] = demandOpcodeNum
        self.Buf = self.myDatB.build_data_buffer()
        logging.info(self.Buf)
        try:
            self.sock.sendto(bytearray(self.Buf), (self.udp_host, self.udp_port))
        except:
            # checkWifi()
            self.send_receive_order()

    def send_hub_receive_order(self, demandOpcodeNum=0xff):
        from Tests.commFunctions import get_params_file, BufBuilder, checkWifi
        # self.udp_hub_host = get_params_file()["ips"]["hub_ip"]  # Host IP
        self.udp_hub_host = '192.168.1.35'
        self.udp_hub_port = 8888  # specified port to connect
        self.myhubDatB = BufBuilder("getReportMsg", self.all_strck.getReportMsg)
        self.all_strck.getReportMsg["reqMsgOpcode"] = demandOpcodeNum
        self.Buf = self.myhubDatB.build_buffer()
        logging.info(self.Buf)
        try:
            self.sock.sendto(bytearray(self.Buf), (self.udp_hub_host, self.udp_hub_port))
        except:
            # checkWifi()
            self.send_receive_order()

    def send_the_message(self, msgName, msgStruct):
        self.myDatB.msgStruct = msgStruct
        self.myDatB.struct_name = msgName
        print(f"readeth self.myDatB.msgStruct: {self.myDatB.msgStruct}")
        print(f"readeth self.myDatB.struct_name: {self.myDatB.struct_name}")
        self.Buf = self.myDatB.build_data_buffer()
        logging.info(self.Buf)
        print(f"readeth self.Buf: {self.Buf}")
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

    def open_hub_socket(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # print(self.sock.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR))
        # self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # SO_BROADCAST  SO_REUSEADDR
        # self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 100)
        self.sock.settimeout(1)

    def disconnect(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
            self.sock.close()
            print('connection is off')
        except:
            return -1
        return 1

    def start_receiving(self):
        logging.info("Listening on udp %s:%s" % (self.host, self.port))
        # print("Listening on udp %s:%s" % (self.host, self.port))
        try:
            while True:
                (self.data, addr) = self.sock.recvfrom(self.packet_size)
                logging.debug(f"(self.data, addr) is {self.data} , {addr}")
                time.sleep(0.005)
                yield [self.data, addr]
        except:
            time.sleep(2)
            self.start_receiving()

    def packet_into_strct(self, msgName):
        return unpack(self.strFormats[msgName], self.data)

    def updateFeildsFromInputMsg(self):
        logging.info(self.data[0])
        if self.data[0] == 1:
            logging.info(f"registrationReqMsg length is {len(self.data)}")
        elif self.data[0] == 38:
            logging.info(f"modemParamMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["modemParamMsg"], self.data)
            self.all_strck.modemParamMsg["opcode"] = params_var[0]
            self.all_strck.modemParamMsg["modemSnr"] = params_var[1] / 16  # -------- textBox_EbN0_Graph
            self.all_strck.modemParamMsg["modemEstFreq"] = params_var[2]
            self.all_strck.modemParamMsg["modemSync"] = params_var[3]
            self.all_strck.modemParamMsg["modemEnN0Rem"] = params_var[4]
            logging.info(self.all_strck.modemParamMsg)

        elif self.data[0] == 39:
            logging.info(f"modemRegCommandMsg -39 length is {len(self.data)}")
            params_var = unpack(self.strFormats["modemRegCommandMsg"], self.data)
            self.all_strck.modemRegCommandMsg["opcode"] = params_var[0]
            self.all_strck.modemRegCommandMsg["cmd"] = params_var[1]
            self.all_strck.modemRegCommandMsg["addr"] = params_var[2]
            self.all_strck.modemRegCommandMsg["data"] = params_var[3]
            logging.info(self.all_strck.modemRegCommandMsg)

        elif self.data[0] == 40:
            logging.info(f"aplVoiceOutputMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["aplVoiceOutputMsg"], self.data)
            logging.info(params_var)

        elif self.data[0] == 41:
            logging.info(f"aplVoiceInMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["aplVoiceInMsg"], self.data)
            logging.info(params_var)

        elif self.data[0] == 42:
            logging.info(f"aplThroughputMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["aplThroughputMsg"], self.data)
            logging.info(params_var)

        elif self.data[0] == 43:
            logging.info(f"inputThroughputMsg length is {len(self.data)}")

        elif self.data[0] == 80:
            logging.info(f"ad9364OpRepMsg length is {len(self.data)}")

        elif self.data[0] == 90:
            logging.info(f"dataStatusRepMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["dataStatusRepMsg"], self.data)

            self.all_strck.dataStatusRepMsg = {
                "opcode": params_var[0],
                "sentMsgCnt": params_var[1],
                "rcvMsgCnt": params_var[2],
                "crcErrCnt": params_var[3],
                "properPackCnt": params_var[4],
                "dropPackCnt": params_var[5],
                "function": params_var[6],
                "regDataRead": params_var[7],
                "rcvBytesCnt": params_var[8]
            }
            logging.info(self.all_strck.dataStatusRepMsg)

        elif self.data[0] == 128:
            logging.info(f"ad9364OpRepMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["ad9364OpRepMsg"], self.data)

            self.all_strck.ad9364OpRepMsg = {
                "opcode": params_var[0],
                "ensm_mode1": params_var[1],
                "ensm_mode2": params_var[2],
                "ensm_mode3": params_var[3],
                "ensm_mode4": params_var[4],
                "ensm_mode5": params_var[5],
                "ensm_mode6": params_var[6],
                "ensm_mode7": params_var[7],
                "ensm_mode8": params_var[8],
                "ensm_mode9": params_var[9],
                "ensm_mode10": params_var[10],
                "ensm_mode11": params_var[11],
                "ensm_mode12": params_var[12],
                "ensm_mode13": params_var[13],
                "ensm_mode14": params_var[14],
                "ensm_mode15": params_var[15],
                "ensm_mode16": params_var[16],
                "ensm_mode17": params_var[17],
                "calib_mode1": params_var[18],
                "calib_mode2": params_var[19],
                "calib_mode3": params_var[20],
                "calib_mode4": params_var[21],
                "calib_mode5": params_var[22],
                "calib_mode6": params_var[23],
                "calib_mode7": params_var[24],
                "calib_mode8": params_var[25],
                "calib_mode9": params_var[26],
                "calib_mode10": params_var[27],
                "calib_mode11": params_var[28],
                "calib_mode12": params_var[29],
                "calib_mode13": params_var[30],
                "calib_mode14": params_var[31],
                "calib_mode15": params_var[32],
                "calib_mode16": params_var[33],
                "calib_mode17": params_var[34],
                "calib_mode18": params_var[35],
                "calib_mode19": params_var[36],
                "calib_mode20": params_var[37],
                "calib_mode21": params_var[38],
                "calib_mode22": params_var[39],
                "rateGoverner1": params_var[40],
                "rateGoverner1": params_var[41],
                "rateGoverner2": params_var[42],
                "rateGoverner3": params_var[43],
                "rateGoverner4": params_var[44],
                "rateGoverner5": params_var[45],
                "rateGoverner6": params_var[46],
                "rateGoverner7": params_var[47],
                "rateGoverner8": params_var[48],
                "rateGoverner9": params_var[49],
                "rateGoverner10": params_var[50],
                "rateGoverner11": params_var[51],
                "rateGoverner12": params_var[52],
                "rxRates1": params_var[53],
                "rxRates2": params_var[54],
                "rxRates3": params_var[55],
                "rxRates4": params_var[56],
                "rxRates5": params_var[57],
                "rxRates6": params_var[58],
                "txRates1": params_var[59],
                "txRates2": params_var[60],
                "txRates3": params_var[61],
                "txRates4": params_var[62],
                "txRates5": params_var[63],
                "txRates6": params_var[64],
                "dcxoFine": params_var[65],
                "dcxoCoarse": params_var[66],
                "txFirEn": params_var[67],
                "rxFirEn": params_var[68],
                "txRxFirEn": params_var[69],
                "rxRfBandwith": params_var[70],
                "rxSamplFreq": params_var[71],
                "rxLofreq": params_var[72],
                "rxGainCtrl1": params_var[73],
                "rxGainCtrl2": params_var[74],
                "rxGainCtrl3": params_var[75],
                "rxGainCtrl4": params_var[76],
                "rxGainCtrl5": params_var[77],
                "rxGainCtrl6": params_var[78],
                "rxGainCtrl7": params_var[79],
                "rxGainCtrl8": params_var[80],
                "rxGainCtrl9": params_var[81],
                "rxGainCtrl10": params_var[82],
                "rxGainCtrl11": params_var[83],
                "rxRfPort1": params_var[84],
                "rxRfPort2": params_var[85],
                "rxRfPort3": params_var[86],
                "rxRfPort4": params_var[87],
                "rxRfPort5": params_var[88],
                "rxRfPort6": params_var[89],
                "rxRfPort7": params_var[90],
                "rxRfPort8": params_var[91],
                "rxRfPort9": params_var[92],
                "rxRfPort10": params_var[93],
                "rxGain": params_var[94],
                "rssi": params_var[95],
                "txRfBandwith": params_var[96],
                "txSamplFreq": params_var[97],
                "txLofreq": params_var[98],
                "txRfPort1": params_var[99],
                "txRfPort2": params_var[100],
                "txRfPort3": params_var[101],
                "txRfPort4": params_var[102],
                "txRfPort5": params_var[103],
                "txRfPort6": params_var[104],
                "txRfPort7": params_var[105],
                "txRfPort8": params_var[106],
                "txRfPort9": params_var[107],
                "txRfPort10": params_var[108],
                "txGain": params_var[109],
                "modemSnr": params_var[110],
                "modemEstFreq": params_var[111],
                "modemRegData": params_var[112],
                "ver": params_var[113],
                # "rev": params_var[114]
            }
            logging.info(self.all_strck.ad9364OpRepMsg)

        elif self.data[0] == 129:
            logging.info(f"iotTDDMtMsg length is {len(self.data)}")

        elif self.data[0] == 143:
            logging.info(f"dynSoftRegMsg length is {len(self.data)}")

        elif self.data[0] == 153:
            logging.info(f"modemRegMsgReport - 153 length is {len(self.data)}")

        elif self.data[0] == 155:
            logging.info(f"MxFEAxiRegMsg length is {len(self.data)}")

        elif self.data[0] == 156:
            logging.info(f"MxFESpiRegMsg length is {len(self.data)}")

        elif self.data[0] == 159:
            logging.info(f"MxFESpiRegMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["MxFEAxiRegMsg"], self.data)

            self.all_strck.MxFEAxiRegMsg = {
                "opcode": params_var[0],
                "cmd": params_var[1],
                "addr": params_var[2],
                "data": params_var[3]  # 0x7 is ON, 0x3 is OFF
            }
            logging.info(self.all_strck.MxFEAxiRegMsg)

        elif self.data[0] == 161:
            logging.info(f"LMX2592RegWrReadMsg length is {len(self.data)}")

        elif self.data[0] == 162:
            logging.info(f"MAX2112RegMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["MAX2112RegMsg"], self.data)
            self.all_strck.MAX2112RegMsg = {
                "opcode": params_var[0],
                "cmd": params_var[1],
                "addr": params_var[2],
                "data": params_var[3]  # 0x7 is ON, 0x3 is OFF
            }
            logging.info(self.all_strck.MAX2112RegMsg)

        elif self.data[0] == 163:
            logging.info(f"ADMV1013RegMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["ADMV1013RegMsg"], self.data)
            self.all_strck.ADMV1013RegMsg = {
                "opcode": params_var[0],
                "cmd": params_var[1],
                "addr": params_var[2],
                "data": params_var[3]  # 0x7 is ON, 0x3 is OFF
            }
            logging.info(self.all_strck.ADMV1013RegMsg)

        elif self.data[0] == 168:
            logging.info(f"ADMV4420RegMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["ADMV4420RegMsg"], self.data)
            self.all_strck.ADMV4420RegMsg = {
                "opcode": params_var[0],
                "cmd": params_var[1],
                "addr": params_var[2],
                "data": params_var[3]  # 0x7 is ON, 0x3 is OFF
            }
            logging.info(self.all_strck.ADMV4420RegMsg)

        elif self.data[0] == 170:
            logging.info(f"PICReadWriteMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["PICReadWriteMsg"], self.data)
            print(f'170 - params_var: {params_var}')
            self.all_strck.PICReadWriteMsg = {
                "opcode": params_var[0],
                "cmd": params_var[1],
                "addr": params_var[2],
                "data": params_var[3]  # 0x7 is ON, 0x3 is OFF
            }
            logging.info(self.all_strck.PICReadWriteMsg)

        elif self.data[0] == 173:
            logging.info(f"gpsMsgMsg length is {len(self.data)}")

        elif self.data[0] == 201:
            logging.info(f"pointAntMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["PointAntStruct"], self.data)

            self.all_strck.PointAntStruct = {
                "opcode": params_var[0],  # OPCODE 0xC9
                "imuRoll": params_var[1],
                "imuPitch": params_var[2],
                "imuYaw": params_var[3],
                "Longitude": params_var[4],
                "Latitude": params_var[5],
                "Altitude": params_var[6],
                "gpsStatus": params_var[7],
                "mta_hor": params_var[8],
                "mta_ver": params_var[9],
                "memsCalib": params_var[10],
                "heading": params_var[11],
                "mag_X": params_var[12],
                "mag_Y": params_var[13],
                "mag_Z": params_var[14],
                "EbNo": params_var[15] / 16,
                "FreqEst": params_var[16]
            }
            logging.info(self.all_strck.PointAntStruct)

        elif self.data[0] == 206:
            logging.info(f"dynPointParamMsg length is {len(self.data)}")
            '''params_var = unpack(self.strFormats['dynPointParamMsg'], self.data)

            self.all_strck.dynPointParamMsg = {
                "opcode": params_var[0],  # OPCODE 0xCE
                "intYaw": params_var[1],
                "intPitch": params_var[2],
                "intRoll": params_var[3],
                "extYaw": params_var[4],
                "extPitch": params_var[5],
                "extRoll": params_var[6],
                "status": params_var[7],  # 0 - fix not available, 1 - GPS fix, 2 - Differential GPS fix
                "latitude": params_var[8],
                "nsIndicator": params_var[9],  # North/South Indicator.
                "longitude": params_var[10],
                "ewIndicator": params_var[11],  # East/West Indicator.
                "altitude": params_var[12],
                # === Belong to  DynamicMT ANTENNA POINTING folder ===
                "angHor": params_var[13],
                "angVer": params_var[14],
                "angEl": params_var[15],
                "angAz": params_var[16],
                # ===================================================
                "trackStat": params_var[17],
                "rssiAzOff": params_var[18],
                "rssiElOff": params_var[19],
                "northYawOff": params_var[20],
                "dummy1": params_var[21],
                "dummy2": params_var[22],
                "dummy3": params_var[23],
                "dummy4": params_var[24],
                "dummy5": params_var[25],
                "dummy6": params_var[26],
                "dummy7": params_var[27],
                "dummy8": params_var[28],
                "dummy9": params_var[29],
                "dummy10": params_var[30],
                "dummy11": params_var[31],
                "dummy12": params_var[32],
                "dummy13": params_var[33]
            }
            logging.info(self.all_strck.dynPointParamMsg)'''

        elif self.data[0] == 209:
            logging.info(f"iotRxAdmv4420RegRepMsg length is {len(self.data)}")
            # params_var = unpack(self.strFormats["iotRxAdmv4420RegRepMsg"], self.data)
            # logging.info(params_var)

        elif self.data[0] == 213:
            logging.info(f"iotRxAdmv4420RegRepMsg length is {len(self.data)}")
            # params_var = unpack(self.strFormats["iotRxAdmv4420RegRepMsg"], self.data)
            # logging.info(params_var)

        elif self.data[0] == 216:
            logging.info(f"iotRxAdmv4420RegRepMsg length is {len(self.data)}")
            # params_var = unpack(self.strFormats["iotRxAdmv4420RegRepMsg"], self.data)
            # logging.info(params_var)

        elif self.data[0] == 222:
            logging.info(f"batParamRep length is {len(self.data)}")
            params_var = unpack(self.strFormats["sbatParamRep"], self.data)
            logging.info(params_var)

            self.all_strck.sbatParamRep = {
                "opcode": params_var[0],
                "tempK": params_var[1],
                "voltage": params_var[2],
                "current": params_var[3],
                "avgCurrent": params_var[4],
                "remainingCapacity": params_var[5],
                "fullChargeCapacity": params_var[6],
                "runTimeToEmpty": params_var[7],
                "avgTimeToEmpty": params_var[8],
                "avgTimeToFull": params_var[9],
                # 0...65534 - remain predicted time to full charged, 65535 - battery is not being charged.
                "chargingCurrent": params_var[10],
                "chargingVoltage": params_var[11],
                "batteryStatus": params_var[12],  # See bq20z95_tech_manual.pdf page 80.
                "designCapacity": params_var[13],  # // Design capacity in units of mAh.
                # ------Calculated individual cell voltages, in mV. -------
                "cellVoltage3": params_var[14],
                "cellVoltage2": params_var[15],
                "cellVoltage1": params_var[16],
                "digTemp": params_var[17],
                "dummy1": params_var[18],
                "dummy2": params_var[19]
            }
            logging.info(self.all_strck.batParamRep)

        elif self.data[0] == 224:
            logging.info(f"dataConfigFileRepMsg length is {len(self.data)}")

        elif self.data[0] == 226:
            logging.info(f"iotTDDHubEventMsg length is {len(self.data)}")

        elif self.data[0] == 227:
            logging.info(f"modemRxConfigRepMsg length is {len(self.data)}")

        elif self.data[0] == 228:
            logging.info(f"modemRxConfigRepMsg length is {len(self.data)}")

        elif self.data[0] == 230:
            logging.info(f"modemToHubReportMsg length is {len(self.data)}")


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
    fm = for_main()
    rcvdH = ReceiveHubData1()
    rcvdH.send_hub_receive_order()  # catlina
    rcvdH.send_receive_order()  # arm
    rcvdH.get_hub_ebno()
    rcvdH.get_hub_data_packets_status()
    print('stop')
    rcvdH.disconnect()
    rcvdH.open_hub_socket()
    rcvdH.send_hub_receive_order()  # catlina
    rcvdH.send_receive_order()  # arm
    rcvdH.get_hub_ebno()
    rcvdH.get_hub_data_packets_status()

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
