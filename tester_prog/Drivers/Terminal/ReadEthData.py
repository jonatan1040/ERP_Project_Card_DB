import json
import logging
import socket
import time
import struct
import threading
import tkinter.messagebox
from datetime import datetime
from Drivers.Terminal.terminalStrucks import *
from Drivers.Terminal.SendDataMsg import *


class ReceiveData:
    def __init__(self):
        from Tests.commFunctions import get_params_file
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # print(self.sock.getsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST))
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)  # SO_BROADCAST  SO_REUSEADDR
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 100)
        self.sock.settimeout(10)
        self.all_strck = icd_strucks()
        self.strFormats = self.all_strck.strFormats
        self.packet_size = 1500
        self.host = ''
        self.port = 10088
        self.bind_all()
        self.myDatB = DataBufBuilder("setLmxTxFreqMsg", self.all_strck.setLmxTxFreqMsg)
        self.Buf = self.myDatB.build_data_buffer()
        self.parameters = get_params_file()
        # self.udp_host = get_params_file()["ips"]["unit_ip"]  # Host IP
        self.udp_host = '192.168.1.5'  # Host IP
        self.udp_port = 8889  # specified port to connect
        self.connected = True

    def bind_all(self):
        try:
            self.sock.bind((self.host, self.port))
        except OSError:
            tkinter.messagebox.showwarning(title="Automation", message="turn off Gui and press OK...")
            self.bind_all()

    # def reconnect(self):
    #     self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    #     # print(self.sock.getsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST))
    #     self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)  # SO_BROADCAST  SO_REUSEADDR
    #     self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 25)
    #     self.sock.settimeout(10)
    #     self.all_strck = icd_strucks()
    #     self.strFormats = self.all_strck.strFormats
    #     self.packet_size = 1500
    #     self.host = ''
    #     self.port = 10088
    #     self.bind_all()
    #     self.myDatB = DataBufBuilder("setLmxTxFreqMsg", self.all_strck.setLmxTxFreqMsg)
    #     self.Buf = self.myDatB.build_data_buffer()
    #     self.parameters = get_params_file()
    #     self.udp_host = '192.168.1.5'  # Host IP
    #     self.udp_port = 8889  # specified port to connect
    #     self.connected = True

    def send_receive_order(self, demandOpcodeNum=0xff):
        from Tests.commFunctions import checkWifi
        self.myDatB = DataBufBuilder("getReportMsg", self.all_strck.getReportMsg)
        self.all_strck.getReportMsg["reqMsgOpcode"] = demandOpcodeNum
        self.Buf = self.myDatB.build_data_buffer()
        logging.info(self.Buf)
        try:
            self.sock.sendto(bytearray(self.Buf), (self.udp_host, self.udp_port))
        except:
            # checkWifi()
            self.send_receive_order()
        # except socket.error:
        #     self.connected = False
        #     clientSocket = socket.socket()
        #     print("connection lost... reconnecting")
        #     while not self.connected:
        #         # attempt to reconnect, otherwise sleep for 2 seconds
        #         try:
        #             clientSocket.connect((self.host, self.port))
        #             self.connected = True
        #             print("re-connection successful")
        #         except socket.error:
        #             time.sleep(2)

                    # def send_get_version(self, demandOpcodeNum=0x3d):
    #     self.myDatB = DataBufBuilder("get_ver_status", self.all_strck.get_ver_status)
    #     self.all_strck.get_ver_status["get_ver_status"] = demandOpcodeNum
    #     self.Buf = self.myDatB.build_data_buffer()
    #     logging.info(self.Buf)
    #     try:
    #         self.sock.sendto(bytearray(self.Buf), (self.udp_host, self.udp_port))
    #     except:
    #         self.send_get_version()

    # def rcv_the_packets(self):
    #     FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
    #     # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
    #     print("receiving ...")
    #     for [data, addr] in rcvD.start_receiving():
    #         logging.debug(f"data {data} addr {addr}")
    #         print(f"data {data} addr {addr}")
    #         logging.info(f"{data[0]}")
    #         rcvD.updateFeildsFromInputMsg()

    def send_hub_receive_order(self, demandOpcodeNum=0xff):
        from Tests.commFunctions import BufBuilder, checkWifi
        from Tests.commFunctions import get_params_file
        self.udp_hub_host = get_params_file()["ips"]["hub_ip"]  # Host IP
        self.udp_hub_port = 8888  # specified port to connect
        self.myhubDatB = BufBuilder("getReportMsg", self.all_strck.getReportMsg)
        self.all_strck.getReportMsg["reqMsgOpcode"] = demandOpcodeNum
        self.HubBuf = self.myhubDatB.build_buffer()
        logging.info(self.HubBuf)
        try:
            self.sock.sendto(bytearray(self.HubBuf), (self.udp_hub_host, self.udp_hub_port))
        except:
            # checkWifi()
            self.send_receive_order()

    def send_the_message(self, msgName, msgStruct):
        self.myDatB.msgStruct = msgStruct
        self.myDatB.struct_name = msgName
        print(f"readethdata self.myDatB.msgStruct: {self.myDatB.msgStruct}")
        print(f"readethdata self.myDatB.struct_name: {self.myDatB.struct_name}")
        self.Buf = self.myDatB.build_data_buffer()
        logging.info(self.Buf)
        print(f"readethdata self.Buf: {self.Buf}")
        self.sock.sendto(bytearray(self.Buf), (self.udp_host, self.udp_port))

    def start_receiving(self):
        from Tests.commFunctions import checkWifi
        logging.info("Listening on udp %s:%s" % (self.host, self.port))
        # print("Listening on udp %s:%s" % (self.host, self.port))
        try:
            while True:
                (self.data, addr) = self.sock.recvfrom(self.packet_size)
                print(f"(self.data, addr) is {self.data} , {addr}")
                time.sleep(0.005)
                yield [self.data, addr]
        except socket.timeout:
            print(f"timed out, trying again ...")
            # checkWifi()
            time.sleep(0.01)
            self.start_receiving()
        except Exception:
            print(f"Exception was {Exception.args} trying again ...")
            # checkWifi()
            time.sleep(0.01)
            self.start_receiving()
        except:
            # checkWifi()
            time.sleep(0.01)
            self.start_receiving()

    def shutdownSock(self):
        self.sock.shutdown(1)
        print('shutdown')

    def closeSock(self):
        self.sock.close()
        print('close')

    def packet_into_strct(self, msgName):
        return unpack(self.strFormats[msgName], self.data)

    def updateFeildsFromInputMsg(self):
        print(f"self.data: {self.data}")
        print(f"self.data[0]: {self.data[0]}")
        # try:
        if self.data[0] == 1:
            logging.info(f"registrationReqMsg length is {len(self.data)}")
        elif self.data[0] == 38:
            print(f'38 modemParamMsg - {self.data}')
            logging.info(f"modemParamMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["modemParamMsg"], self.data)
            print(f'38 modemParamMsg - {params_var}')
            self.all_strck.modemParamMsg["opcode"] = params_var[0]
            self.all_strck.modemParamMsg["modemSnr"] = params_var[1] / 16  # --- textBox_EbN0_Graph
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

        elif self.data[0] == 61:
            print(f"self.data[0] 61: {self.data[0]}")
            logging.info(f"software_version length is {len(self.data)}")
            x = self.data.decode()
            print(f"software_version:{x}")
            software_version = x.replace("=", "")
            self.all_strck.get_ver_status["data"] = software_version
            print(f"software_version2:{software_version}")

        elif self.data[0] == 80:
            logging.info(f"ad9364OpRepMsg length is {len(self.data)}")

        elif self.data[0] == 90:
            print(f'90 dataStatusRepMsg - {self.data}')
            logging.info(f"dataStatusRepMsg length is {len(self.data)}")
            if (len(self.data) == 28):
                params_var = unpack(self.strFormats["dataStatusRepMsg"], self.data)
                print(f'90 dataStatusRepMsg - {params_var}')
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
            else:
                print(f"! ----- dataStatusRepMsg was not in the right size {len(self.data)}. ----------- !")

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
            print(f'170 self.data - {self.data}')
            logging.info(f"PICReadWriteMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["PICReadWriteMsg"], self.data)
            print(f'170 PICReadWriteMsg - {params_var}')
            self.all_strck.PICReadWriteMsg = {
                "opcode": params_var[0],
                "cmd": params_var[1],
                "addr": params_var[2],
                "data": params_var[3],  # 0x7 is ON, 0x3 is OFF
            }
            print(f'decimal: {params_var[3]}')
            print(f'hexxxx: {hex(params_var[3])}')
            logging.info(self.all_strck.PICReadWriteMsg)

        elif self.data[0] == 173:
            logging.info(f"gpsMsgMsg length is {len(self.data)}")
            # print(f"gpsMsgMsg length is {len(self.data)}")
            print(f"173 - self.data: {self.data}")
            if self.data[1] == self.all_strck.iCD.GPS_MSG_GSV:  # size 16
                params_var = unpack(self.strFormats["gpsMsgMsg"], self.data)
                self.all_strck.gpsMsgMsg = {
                    "opcode": params_var[0],
                    "gpsTypeMsg": params_var[1],
                    "totalMsg": params_var[2],
                    "currentMsg": params_var[3],
                    "satInView": params_var[4],
                    "satPos1": params_var[5],
                    "satPos2": params_var[6],
                    "satPos3": params_var[7],
                    "satPos4": params_var[8],
                    "satSnr1": params_var[9],
                    "satSnr2": params_var[10],
                    "satSnr3": params_var[11],
                    "satSnr4": params_var[12]
                }
                logging.info(self.all_strck.gpsMsgMsg)
                # print(self.all_strck.gpsMsgMsg)
            elif self.data[1] == self.all_strck.iCD.GPS_MSG_GGA:  # size 29
                # print("GPS_MSG_GGA")
                params_var = unpack(self.strFormats["gpsGgaMsg"], self.data)
                print(f"gpsGgaMsg: {params_var}")
                self.all_strck.gpsGgaMsg = {
                    "opcode": params_var[0],
                    "gpsTypeMsg": params_var[1],
                    "status": params_var[2],  # // 0 - fix not available, 1 - GPS fix, 2 - Differential GPS fix
                    "latitude": params_var[3],
                    "nsIndicator": params_var[4],  # // North/South Indicator.
                    "longitude": params_var[5],
                    "ewIndicator": params_var[6],  # // East/West Indicator.
                    "altitude": params_var[7]
                }
                logging.info(self.all_strck.gpsGgaMsg)
                # print(self.all_strck.gpsGgaMsg)

        elif self.data[0] == 184:
            print(f"184-self.data[0]: {self.data[0]}")
            logging.info(f"dynamicAnokiPwr length is {len(self.data)}")
            # print(f"dynamicAnokiPwr length is {len(self.data)}")
            params_var = unpack(self.strFormats["dynamicAnokiPwr"], self.data)
            print(f"184-params_var: {params_var}")
            self.all_strck.dynamicAnokiPwr = {
                "opcode": params_var[0],  # self.iCD.GET_ANOKI_PWR,
                "dynamicAntType": params_var[1],  # Tx ant = 4, Rx ant = 0
                "pwr1": params_var[2],
                "pwr2": params_var[3],
                "pwr3": params_var[4],
                "pwr4": params_var[5],
                "pwr5": params_var[6],
                "pwr6": params_var[7],
                "pwr7": params_var[8],
                "pwr8": params_var[9],
                "pwr9": params_var[10],
                "pwr10": params_var[11],
                "pwr11": params_var[12],
                "pwr12": params_var[13],
                "pwr13": params_var[14],
                "pwr14": params_var[15],
                "pwr15": params_var[16],
                "pwr16": params_var[17],
                "pwrAnokiAvg": params_var[18]
            }
            logging.info(self.all_strck.dynamicAnokiPwr)

        elif self.data[0] == 185:
            logging.info(f"dynamicAnokiTemp length is {len(self.data)}")
            # print(f"dynamicAnokiTemp length is {len(self.data)}")
            params_var = unpack(self.strFormats["dynamicAnokiTemp"], self.data)
            self.all_strck.dynamicAnokiTemp = {
                "opcode": params_var[0],  # self.iCD.GET_ANOKI_TEMP,
                "dynamicAntType": params_var[1],  # Tx ant = 4, Rx ant = 0
                "tempAnoki": params_var[2]
            }
            logging.info(self.all_strck.dynamicAnokiTemp)

        elif self.data[0] == 201:
            logging.info(f"pointAntMsg length is {len(self.data)}")
            # print(f"pointAntMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["PointAntStruct_mvp"], self.data)
            print(f"params_var 201: {params_var}")
            print(f"self.data[0] 201: {self.data[0]}")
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
                # "heading": params_var[11],
                # "mag_X": params_var[12],
                # "mag_Y": params_var[13],
                # "mag_Z": params_var[14],
                # "EbNo": (params_var[15]) / 16,
                # "FreqEst": params_var[16]
            }
            logging.info(self.all_strck.PointAntStruct)

        elif self.data[0] == 206:
            print(f'self.data:{self.data}')
            logging.info(f"dynPointParamMsg length is {len(self.data)}")
            params_var = unpack(self.strFormats["dynPointParamMsg"], self.data)
            print(f'params_var 206:{params_var}')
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
                # === Belong to  DynamicMT\ATENNA POINTING folder ===
                "angHor": params_var[13],
                "angVer": params_var[14],
                "angEl": params_var[15],
                "angAz": params_var[16],
                # # ===================================================
                "trackStat": params_var[17],
                "rssiAzOff": params_var[18],
                "rssiElOff": params_var[19],
                "northYawOff": params_var[20],
                "record_cmd": params_var[21],
                "MOTION_SENSOR_acc_0": params_var[22],
                "MOTION_SENSOR_gyr_0": params_var[23],
                "MOTION_SENSOR_acc_1": params_var[24],
                "MOTION_SENSOR_gyr_1": params_var[25],
                "intRoll_1": params_var[26],
                "intPitch_1": params_var[27],
                "intYaw_1": params_var[28],
                "Imu_heading": params_var[29],
                "Mag_value_x": params_var[30],
                "Mag_value_y": params_var[31],
                "Mag_value_z": params_var[32],
                "GPS_speed": params_var[33],
                "Tracking_heading": params_var[34]
            }
            logging.info(self.all_strck.dynPointParamMsg)
            # print(self.all_strck.dynPointParamMsg)trck.dynPointParamMsg)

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
            params_var = unpack(self.strFormats["batParamRep"], self.data)
            logging.info(params_var)

            self.all_strck.batParamRep = {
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
                "digTemp": params_var[17]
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

        # except struct.error:
        #     print(self.data)
        #     tkinter.messagebox.showerror(title="Automation",
        #                                  message=f"wrong version in SD card ! "
        #                                          f"stop and start again.\n\n "
        #                                          f"wrong struct of opcodes !")
        # except:
        #     tkinter.messagebox.showwarning(title="Automation warning", message="change version !")


class for_main:
    #     #------------------------------------------------
    #     #-----From Here will be in main :
    #     # all wanted structs will be available by demand.
    #     #------------------------------------------------
    #     import pathlib
    #     from Tests.commFunctions import get_base_dir, get_params_file
    #     my_date = datetime.now().date()
    #     t = time.localtime()
    #     current_time = time.strftime("%H_%M_%S", t)
    #     log = logging.getLogger('start_receiving')
    #     dt = datetime.now().strftime('%d-%m-%Y')
    #     filename = pathlib.Path(get_base_dir(), get_params_file()['paths']['init_main'])
    #     filename = str(filename).replace('{dt}', dt)
    #     filename = pathlib.Path(filename)
    #     filename.parent.mkdir(exist_ok=True, parents=True)
    #     logging.basicConfig(filename=filename, level=logging.DEBUG)

    def rcv_the_packets(self):
        FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
        # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
        print("receiving ...")
        for [data, addr] in self.rcvD.start_receiving():
            logging.debug(f"data {data} addr {addr}")
            print(f"data {data} addr {addr}")
            logging.info(f"{data[0]}")
            self.rcvD.updateFeildsFromInputMsg()

    def send_packets(self):
        time_to_wait = 4
        while True:
            print("sending ...")
            self.rcvD.send_receive_order()
            iCD = Drivers.Terminal.iCDs
            all_strck = icd_strucks()
            all_strck.PICReadWriteMsg["cmd"] = iCD.TX_SPI_READ
            all_strck.PICReadWriteMsg["data"] = 0
            sdm = Send_The_Data()
            # sdm.send_the_message("PICReadWriteMsg", all_strck.PICReadWriteMsg)
            time.sleep(2)
            all_strck.modemRegCommandMsg["opcode"] = iCD.MODEM_REGISTER
            all_strck.modemRegCommandMsg["cmd"] = iCD.TX_SPI_READ
            all_strck.modemRegCommandMsg["addr"] = 15  # 14 (DEC) = 0xE (HEX)
            # sdm.send_the_message("modemRegCommandMsg", all_strck.modemRegCommandMsg)
            time.sleep(2)
            all_strck.dynamicAnokiPwr["dynamicAntType"] = 4
            sdm.send_the_message("dynamicAnokiPwr", all_strck.dynamicAnokiPwr)
            time.sleep(2)
            all_strck.dynamicAnokiTemp["dynamicAntType"] = 4
            sdm.send_the_message("dynamicAnokiTemp", all_strck.dynamicAnokiTemp)
            time.sleep(2)

            all_strck.PICReadWriteMsg["cmd"] = all_strck.iCD.TX_SPI_READ
            all_strck.PICReadWriteMsg["addr"] = 3
            sdm.send_the_message("PICReadWriteMsg", all_strck.PICReadWriteMsg)
            time.sleep(time_to_wait)


if __name__ == "__main__":
    # fm = for_main()
    rcvD = ReceiveData()
    # rcvD.udp_host = "192.168.1.5"
    rcvD.send_receive_order()
    rcvD.start_receiving()
    # rcvD.send_receive_order(demandOpcodeNum=0x3d)
    # fm.rcv_the_packets(wait_for_optcode=61)

    # fm = for_main()
    # rcvD = ReceiveData()
    # rcvD.udp_host = "192.168.0.1"
    # rcvD.send_receive_order()
    # time.sleep(2)

    # send_pwr_temp = 2
    # 0 - send only dynamicAnokiPwr
    # 1 - send only dynamicAnokiTemp
    # 2 - send both
    # 3 - testing wifi
    # other - send while background is reading

    # set_TPC(50)
    # t1 = threading.Thread(target=fm.rcv_the_packets, daemon=True)
    # t1.start()
    # t2 = threading.Thread(target=fm.send_packets, daemon=True)
    # t2.start()
    # from Tests.commFunctions import checkWifi
    # if send_pwr_temp == 0:
    #     rcvD.all_strck.dynamicAnokiPwr["dynamicAntType"] = 4
    #     sdm.send_the_message("dynamicAnokiPwr", rcvD.all_strck.dynamicAnokiPwr)
    #     time.sleep(1)
    # elif send_pwr_temp == 1:
    #     rcvD.all_strck.dynamicAnokiTemp["dynamicAntType"] = 4
    #     sdm.send_the_message("dynamicAnokiTemp", rcvD.all_strck.dynamicAnokiTemp)
    #     time.sleep(1)
    # elif send_pwr_temp == 2:
    #     print("sending")
    #     rcvD.all_strck.dynamicAnokiPwr["dynamicAntType"] = 4
    #     sdm.send_the_message("dynamicAnokiPwr", rcvD.all_strck.dynamicAnokiPwr)
    #     time.sleep(3)
    #     rcvD.all_strck.dynamicAnokiTemp["dynamicAntType"] = 4
    #     sdm.send_the_message("dynamicAnokiTemp", rcvD.all_strck.dynamicAnokiTemp)
    #     time.sleep(3)
    # elif send_pwr_temp == 3:
    #     checkWifi()

    # time.sleep(50)
