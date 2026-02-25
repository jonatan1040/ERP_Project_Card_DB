import Drivers.Terminal.iCDs


class icd_strucks:
    def __init__(self):
        self.iCD = Drivers.Terminal.iCDs

        self.strFormats = {
            "setTxFreqMsg": '=BQQ',
            "setRxFreqMsg": '=BQQQ',
            "setTxGainMsg": '=Bf',
            "setLmxTxFreqMsg": '=BBd',
            "getReportMsg": '=BB',
            "modemConfigMsg": '=Bifii',
            "modemConfigMsg_v2": '=ifiiB', # =ifii/=BifiiB
            "hub_modemConfigMsg_v2": '=BifiiB', # =ifii/=BifiiB
            "Admv4420FreqMsg": '=Bdf',
            "ADMV4420RegMsg": '=BBHB',
            "MAX2112RegMsg": '=BBBB',
            "antPwrCtrlMsg": '=BB',
            "sauantPwrCtrlMsg": '=BB',
            "sauSelectRadioDeviceMsg": '=BB',
            "clkDacMsg": '=BH',
            "Lmx2592FreqMsg": '=Bd',
            "regReadWriteMsg": '=BBBI',
            "ADMV1013RegMsg": '=BBBH',
            "phaseSetDynamicMsg": '=BdddB',
            "PICReadWriteMsg": '=BBH',
            "MxFEAxiRegMsg": '=BII',
            "modemRegCommandMsg": '=BBBI',
            "modemParamMsg": '=BffBf',
            "dataStatusRepMsg": '=BIIIIIBHI',
            "batParamRep": '=BHHhhHHHHHHHHHHHHH',
            "sbatParamRep": '=BHHhhHHHHHHHHHHHHHHH',
            "gpsMsgMsg": '=BBBBBBBBBBBBB',  # '=BIBBBBBBBBBBB'
            "gpsGgaMsg": '=BBBdcdcdI',
            "sdynPointParamMsg": '=BffffffBdcdcdffffBfff',
            "dynPointParamMsg": '=BffffffBdBdBdffffBfffBiiiiiiiiiiiiffffiiiff',
            "PointAntStruct": '=BffffffbffBfiiiff',
            "PointAntStruct_mvp": '=BffffffbffBfiii',
            "ad9364OpRepMsg": '=cBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBffffffffffffiiBBBdddBBBBBBBBBBBBBBBBBBBBBffdddBBBBBBBBBBfffIBB',
            "setTpcCalibStat": '=i',
            "setLoCalibStat": '=i',
            "setFnPllCalib": '=i',
            "sendReboot": '=B',
            "dynamicAnokiPwr": '=Biiiiiiiiiiiiiiiiii',  # enum in c is 32 bit (4 byte like int)
            "dynamicAnokiTemp": '=Bii',
            "CTRLDynamic_t": '=BBI',
            "tpcToMB": '=Biiiiiiiiiiiiiiiiiiiiiffffffffff',
            "dynSoftRegMsg": "=BBH",
            "set_tpc_point": "=BBB",
            "get_ver_status": "=B",
            "polygon_update_search": '=Bi',
            "write_enable_status": '=Bi'
        }

        self.strFormats_for_read = {
            "setTxFreqMsg": '=BQQ',
            "setRxFreqMsg": '=BQQQ',
            "setTxGainMsg": '=Bf',
            "setLmxTxFreqMsg": '=BBd',
            "getReportMsg": '=BB',
            "modemConfigMsg": '=Bifii',
            "modemConfigMsg_v2": '=BifiiB',
            "Admv4420FreqMsg": '=BBdf',
            "ADMV4420RegMsg": '=BBHB',
            "MAX2112RegMsg": '=BBBB',
            "antPwrCtrlMsg": '=BBB',
            "sauantPwrCtrlMsg": '=BBB',
            "sauSelectRadioDeviceMsg": '=BBB',
            "clkDacMsg": '=BH',
            "Lmx2592FreqMsg": '=BBd',
            "regReadWriteMsg": '=BBBI',
            "ADMV1013RegMsg": '=BBBH',
            "phaseSetDynamicMsg": '=BBdddB',
            "PICReadWriteMsg": '=BBBH',
            "MxFEAxiRegMsg": '=BBII',
            "modemRegCommandMsg": '=BBBI',
            "modemParamMsg": '=BffBf',
            "dataStatusRepMsg": '=BIIIIIBHI',
            "batParamRep": '=BHHhhHHHHHHHHHHHHH',
            "sbatParamRep": '=BHHhhHHHHHHHHHHHHHHH',
            "gpsMsgMsg": '=BBBBBBBBBBBBB',  # '=BIBBBBBBBBBBB'
            "gpsGgaMsg": '=BBBdcdcdBf', # '=BBBdcdcdBf', use this for version 1.6.0 of terminal version '=BBBdcdBff'
            "sdynPointParamMsg": '=BffffffBdcdcdffffBfff',
            "dynPointParamMsg": '=BffffffBdBdBdffffBfffBiiiiiiiiiiiiffffiiiff',
            "PointAntStruct": '=BffffffbffBfiiiff',
            "PointAntStruct_mvp": '=BffffffbffBfiii',
            "ad9364OpRepMsg": '=cBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBffffffffffffiiBBBdddBBBBBBBBBBBBBBBBBBBBBffdddBBBBBBBBBBfffIBB',
            "setTpcCalibStat": '=Bi',
            "setLoCalibStat": '=Bi',
            "setFnPllCalib": '=Bi',
            "sendReboot": '=B',
            "dynamicAnokiPwr": '=Biiiiiiiiiiiiiiiiii',  # enum in c is 32 bit (4 byte like int)
            "dynamicAnokiTemp": '=Bii',
            "CTRLDynamic_t": '=BBI',
            "tpcToMB": '=Biiiiiiiiiiiiiiiiiiiiiffffffffff',
            "dynSoftRegMsg": "=BBH",
            "set_tpc_point": "=BBB",
            "get_ver_status": "=BBBBBBBBBBBBB",
            "polygon_update_search": '=Bi',
            "write_enable_status": '=Bi'
        }

        # old units structs-------------------------------------------------
        self.setTxFreqMsg = {
            "opcode": 2,
            "rfBandWith": 15000000,
            "txFreq": 3000000000
        }

        self.setRxFreqMsg = {
            "opcode": 3,
            "rfBandWith": 15 * 1000000,
            "sampleRate": int(self.iCD.RX_CATALINA_SAMPLE_RATE * self.iCD.MHZ),
            "rxFreq": 1400 * 1000000
        }

        self.setTxGainMsg = {
            "opcode": 4,
            "txGain": 0
        }

        # new units --------------------------------------------------------
        self.setLmxTxFreqMsg = {
            "opcode": 160,
            "cmnd": 0,
            "txFreq": 14000 #29098
        }

        self.getReportMsg = {
            "opcode": 0x63,
            "reqMsgOpcode": 0xff
        }

        self.modemConfigMsg = {
            "opcode": self.iCD.IOT_MODEM_CONFIG_TX,  # 119 (IOT_MODEM_CONFIG) is for Rx, 138 is for Tx
            "modType": self.iCD.MOD_OQPSK,
            "symRate": 40,
            "spreadFact": 56,
            "preIntrvl": 50
        }

        self.modemConfigMsg_v2 = {
            "opcode": self.iCD.IOT_MODEM_CONFIG_TX,  # 119 (IOT_MODEM_CONFIG) is for Rx, 138 is for Tx
            "modType": self.iCD.MOD_OQPSK,
            "symRate": 40,
            "spreadFact": 56,
            "preIntrvl": 50,
            "codeRate": 0  # 0: 1/3, 1: 5/12, 2: 1/2, 3: 2/3
        }

        self.hub_modemConfigMsg_v2 = {
            "opcode": self.iCD.IOT_MODEM_CONFIG_TX,  # 119 (IOT_MODEM_CONFIG) is for Rx, 138 is for Tx
            "modType": self.iCD.MOD_OQPSK,
            "symRate": 40,
            "spreadFact": 56,
            "preIntrvl": 50,
            "codeRate": 0  # 0: 1/3, 1: 5/12, 2: 1/2, 3: 2/3
        }
        # ----------- for KU unit: --------------------------------------------------
        self.CTRLDynamic_t = {
            "opcode": self.iCD.CPLD_CTRL_GPIO,
            "rtx": 1,  # Tx = 1, Rx = 0
            "controlWord": 0
            # tx - [5] = pic_reset, [4] = pll_ce, [3] = driver_en, [2] = admv / adrf_reset, [1] = anoki_main_en,
            # [0] = rf_en
            # rx - [19] = mixer_en_ku, [18] = lna_control_ku, [17] = lmx_ce_ku, [16] = anoki_main_en, [15..0] = rf_en
        }

        # ------------------GENERAL----------------------------
        ##------------------RX Configuration - LBand-----------
        self.ad9364OpRepMsg = {
            "opcode": 0,
            "ensm_mode1": 0,
            "ensm_mode2": 0,
            "ensm_mode3": 0,
            "ensm_mode4": 0,
            "ensm_mode5": 0,
            "ensm_mode6": 0,
            "ensm_mode7": 0,
            "ensm_mode8": 0,
            "ensm_mode9": 0,
            "ensm_mode10": 0,
            "ensm_mode11": 0,
            "ensm_mode12": 0,
            "ensm_mode13": 0,
            "ensm_mode14": 0,
            "ensm_mode15": 0,
            "ensm_mode16": 0,
            "ensm_mode17": 0,
            "calib_mode1": 0,
            "calib_mode2": 0,
            "calib_mode3": 0,
            "calib_mode4": 0,
            "calib_mode5": 0,
            "calib_mode6": 0,
            "calib_mode7": 0,
            "calib_mode8": 0,
            "calib_mode9": 0,
            "calib_mode10": 0,
            "calib_mode11": 0,
            "calib_mode12": 0,
            "calib_mode13": 0,
            "calib_mode14": 0,
            "calib_mode15": 0,
            "calib_mode16": 0,
            "calib_mode17": 0,
            "calib_mode18": 0,
            "calib_mode19": 0,
            "calib_mode20": 0,
            "calib_mode21": 0,
            "calib_mode22": 0,
            "rateGoverner1": 0,
            "rateGoverner1": 0,
            "rateGoverner2": 0,
            "rateGoverner3": 0,
            "rateGoverner4": 0,
            "rateGoverner5": 0,
            "rateGoverner6": 0,
            "rateGoverner7": 0,
            "rateGoverner8": 0,
            "rateGoverner9": 0,
            "rateGoverner10": 0,
            "rateGoverner11": 0,
            "rateGoverner12": 0,
            "rxRates1": 0,
            "rxRates2": 0,
            "rxRates3": 0,
            "rxRates4": 0,
            "rxRates5": 0,
            "rxRates6": 0,
            "txRates1": 0,
            "txRates2": 0,
            "txRates3": 0,
            "txRates4": 0,
            "txRates5": 0,
            "txRates6": 0,
            "dcxoFine": 0,
            "dcxoCoarse": 0,
            "txFirEn": 0,
            "rxFirEn": 0,
            "txRxFirEn": 0,
            "rxRfBandwith": 0,
            "rxSamplFreq": 0,
            "rxLofreq": 0,
            "rxGainCtrl1": 0,
            "rxGainCtrl2": 0,
            "rxGainCtrl3": 0,
            "rxGainCtrl4": 0,
            "rxGainCtrl5": 0,
            "rxGainCtrl6": 0,
            "rxGainCtrl7": 0,
            "rxGainCtrl8": 0,
            "rxGainCtrl9": 0,
            "rxGainCtrl10": 0,
            "rxGainCtrl11": 0,
            "rxRfPort1": 0,
            "rxRfPort2": 0,
            "rxRfPort3": 0,
            "rxRfPort4": 0,
            "rxRfPort5": 0,
            "rxRfPort6": 0,
            "rxRfPort7": 0,
            "rxRfPort8": 0,
            "rxRfPort9": 0,
            "rxRfPort10": 0,
            "rxGain": 0,
            "rssi": 0,
            "txRfBandwith": 0,
            "txSamplFreq": 0,
            "txLofreq": 0,
            "txRfPort1": 0,
            "txRfPort2": 0,
            "txRfPort3": 0,
            "txRfPort4": 0,
            "txRfPort5": 0,
            "txRfPort6": 0,
            "txRfPort7": 0,
            "txRfPort8": 0,
            "txRfPort9": 0,
            "txRfPort10": 0,
            "txGain": 0,
            "modemSnr": 0,
            "modemEstFreq": 0,
            "modemRegData": 0,
            "ver": 0,
            "rev": 0
        }
        ## -----------------REGISTERS--------------------------
        self.modemRegCommandMsg = {
            "opcode": self.iCD.ARM_REGISTER,  # option B: MODEM_REGISTER
            "cmd": self.iCD.WRITE,  # for READ is READ
            "addr": 255,  # 0xff
            "data": 65535  # 0xffff for READ this is 0
        }

        self.modemParamMsg = {
            "opcode": 0,  # 0x26
            "modemSnr": 0,  # EbN0 = modemSnr / 16
            "modemEstFreq": 0,
            "modemSync": 0,  # if == 1 unit is synced
            "modemEnN0Rem": 0  # freq offset = ((modemParamMsg.modemEstFreq / (Math.Pow(2, 16))) * 40000).ToString("N2")
        }

        self.dataStatusRepMsg = {
            "opcode": 0,
            "sentMsgCnt": 0,
            "rcvMsgCnt": 0,
            "crcErrCnt": 0,
            "properPackCnt": 0,
            "dropPackCnt": 0,
            "function": 0,
            "regDataRead": 0,
            "rcvBytesCnt": 0
        }

        self.batParamRep = {
            "opcode": 0,
            "tempK": 0,
            "voltage": 0,
            "current": 0,
            "avgCurrent": 0,
            "remainingCapacity": 0,
            "fullChargeCapacity": 0,
            "runTimeToEmpty": 0,
            "avgTimeToEmpty": 0,
            "avgTimeToFull": 0,
            # 0...65534 - remain predicted time to full charged, 65535 - battery is not being charged.
            "chargingCurrent": 0,
            "chargingVoltage": 0,
            "batteryStatus": 0,  # See bq20z95_tech_manual.pdf page 80.
            "designCapacity": 0,  # // Design capacity in units of mAh.
            # ------Calculated individual cell voltages, in mV. -------
            "cellVoltage3": 0,
            "cellVoltage2": 0,
            "cellVoltage1": 0,
            "digTemp": 0  # this is needed for digital temp
        }

        self.batParamRep = {
            "opcode": 0,
            "tempK": 0,
            "voltage": 0,
            "current": 0,
            "avgCurrent": 0,
            "remainingCapacity": 0,
            "fullChargeCapacity": 0,
            "runTimeToEmpty": 0,
            "avgTimeToEmpty": 0,
            "avgTimeToFull": 0,
            # 0...65534 - remain predicted time to full charged, 65535 - battery is not being charged.
            "chargingCurrent": 0,
            "chargingVoltage": 0,
            "batteryStatus": 0,  # See bq20z95_tech_manual.pdf page 80.
            "designCapacity": 0,  # // Design capacity in units of mAh.
            # ------Calculated individual cell voltages, in mV. -------
            "cellVoltage3": 0,
            "cellVoltage2": 0,
            "cellVoltage1": 0,
            "digTemp": 0,  # this is needed for digital temp
            "dummy1": 0,
            "dummy2": 0
        }

        # ---------------------------New Calibrations: -------------------------------
        # ----------------------------------------------------------------------------
        self.setTpcCalibStat = {
            "opcode": self.iCD.SET_TPC_CALIB,
            "data": 1  # tpc calib : 1 - yes, 0 - no
        }

        self.setLoCalibStat = {
            "opcode": self.iCD.SET_LO_CALIB,
            "data": 1  # LO calib : 1 - yes, 0 - no
        }

        self.setFnPllCalib = {
            "opcode": self.iCD.SET_FN_PLL_CALIB,
            "data": 1  # FN PLL calib : 1 - yes, 0 - no
        }
        self.sendReboot = {
            "opcode": self.iCD.SENDING_REBOOT
        }

        self.dynamicAnokiPwr = {
            "opcode": self.iCD.GET_ANOKI_PWR,  # 184
            "dynamicAntType": 0,  # Tx ant = 4, Rx ant = 0
            "pwr1": 0,
            "pwr2": 0,
            "pwr3": 0,
            "pwr4": 0,
            "pwr5": 0,
            "pwr6": 0,
            "pwr7": 0,
            "pwr8": 0,
            "pwr9": 0,
            "pwr10": 0,
            "pwr11": 0,
            "pwr12": 0,
            "pwr13": 0,
            "pwr14": 0,
            "pwr15": 0,
            "pwr16": 0,
            "pwrAnokiAvg": 0
        }

        self.dynamicAnokiTemp = {
            "opcode": self.iCD.GET_ANOKI_TEMP,  # 185
            "dynamicAntType": 0,  # Tx ant = 4, Rx ant = 0
            "tempAnoki": 0
        }

        self.tpcToMB = {
            "opcode": self.iCD.SET_TPC_TABLE,
            "temp_total": 0,
            "tpc_total": 0,
            "freq_total": 0,
            "tpc_p1dB_1": 0,
            "tpc_p1dB_2": 0,
            "tpc_p1dB_3": 0,
            "tpc_p1dB_4": 0,
            "tpc_p1dB_5": 0,
            "tpc_p1dB_6": 0,
            "tpc_p1dB_7": 0,
            "tpc_p1dB_8": 0,
            "tpc_p1dB_9": 0,
            "temp_p1dB_1": 0,
            "temp_p1dB_2": 0,
            "temp_p1dB_3": 0,
            "temp_p1dB_4": 0,
            "temp_p1dB_5": 0,
            "temp_p1dB_6": 0,
            "temp_p1dB_7": 0,
            "temp_p1dB_8": 0,
            "temp_p1dB_9": 0,
            "freq_1": 0,
            "freq_2": 0,
            "freq_3": 0,
            "freq_4": 0,
            "freq_5": 0,
            "freq_6": 0,
            "freq_7": 0,
            "freq_8": 0,
            "freq_9": 0,
            "slope": 0.25
        }

        self.set_tpc_point = {
            "opcode": self.iCD.SET_TPC_POINT,
            "modemTpcNum": 0,
            "picTpcNum": 0
        }

        # ------------------ANTENNA POINTING----------------------------
        ##--------------------------GPS SENSOR--------------------------
        self.gpsMsgMsg = {
            "opcode": self.iCD.GPS_MSG,
            "gpsTypeMsg": 0,
            "totalMsg": 0,
            "currentMsg": 0,
            "satInView": 0,
            "satPos1": 0,
            "satPos2": 0,
            "satPos3": 0,
            "satPos4": 0,
            "satSnr1": 0,
            "satSnr2": 0,
            "satSnr3": 0,
            "satSnr4": 0
        }

        self.gpsGgaMsg = {
            "opcode": self.iCD.GPS_MSG,
            "gpsTypeMsg": 0,
            "status": 0,  # // 0 - fix not available, 1 - GPS fix, 2 - Differential GPS fix
            "latitude": 0,
            "nsIndicator": 0,  # // North/South Indicator.
            "longitude": 0,
            "ewIndicator": 0,  # // East/West Indicator.
            # "altitude": 0,
            "utc": 0,
             "Satellite_in_use": 0,
             "hdop": 0
        }

        self.dynPointParamMsg = {
            "opcode": 0,  # OPCODE 0xCE
            "intYaw": 0,
            "intPitch": 0,
            "intRoll": 0,
            "extYaw": 0,
            "extPitch": 0,
            "extRoll": 0,
            "status": 0,  # 0 - fix not available, 1 - GPS fix, 2 - Differential GPS fix
            "latitude": 0,
            "nsIndicator": 0,  # North/South Indicator.
            "longitude": 0,
            "ewIndicator": 0,  # East/West Indicator.
            "altitude": 0,
            # === Belong to  DynamicMT\ATENNA POINTING folder ===
            "angHor": 0,
            "angVer": 0,
            "angEl": 0,
            "angAz": 0,
            # # ===================================================
            "trackStat": 0,
            "rssiAzOff": 0,
            "rssiElOff": 0,
            "northYawOff": 0,
            "record_cmd": 0,  # 0=nop 1=start recording 2=stop recording
            "MOTION_SENSOR_acc_0": 0,
            "MOTION_SENSOR_gyr_0": 0,
            "MOTION_SENSOR_acc_1": 0,
            "MOTION_SENSOR_gyr_1": 0,
            "intRoll_1": 0,
            "intPitch_1": 0,
            "intYaw_1": 0,
            "Imu_heading": 0,
            "Mag_value_x": 0,
            "Mag_value_y": 0,
            "Mag_value_z": 0,
            "GPS_speed": 0,
            "Tracking_heading": 0

        }

        self.sdynPointParamMsg = {
            "opcode": 0,  # OPCODE 0xCE
            "intYaw": 0,
            "intPitch": 0,
            "intRoll": 0,
            "extYaw": 0,
            "extPitch": 0,
            "extRoll": 0,
            "status": 0,  # 0 - fix not available, 1 - GPS fix, 2 - Differential GPS fix
            "latitude": 0,
            "nsIndicator": 0,  # North/South Indicator.
            "longitude": 0,
            "ewIndicator": 0,  # East/West Indicator.
            "altitude": 0,
            # === Belong to  DynamicMT\ATENNA POINTING folder ===
            "angHor": 0,
            "angVer": 0,
            "angEl": 0,
            "angAz": 0,
            "trackStat": 0,
            "rssiAzOff": 0,
            "rssiElOff": 0,
            "northYawOff": 0
        }

        ##-------------IMU SENSORS - ROLL, PITCH, YAW ------------------
        self.PointAntStruct = {
            "opcode": 0,  # OPCODE 0xC9
            "imuRoll": 0,
            "imuPitch": 0,
            "imuYaw": 0,
            "Longitude": 0,
            "Latitude": 0,
            "Altitude": 0,
            "gpsStatus": 0,
            "mta_hor": 0,
            "mta_ver": 0,
            "memsCalib": 0,
            "heading": 0,
            "mag_X": 0,
            "mag_Y": 0,
            "mag_Z": 0,
            # "EbNo": 0,
            # "FreqEst": 0
        }
        self.PointAntStruct_mvp = {
            "opcode": 0,  # OPCODE 0xC9
            "imuRoll": 0,
            "imuPitch": 0,
            "imuYaw": 0,
            "Longitude": 0,
            "Latitude": 0,
            "Altitude": 0,
            "gpsStatus": 0,
            "mta_hor": 0,
            "mta_ver": 0,
            "memsCalib": 0,
            "heading": 0,
            "mag_X": 0,
            "mag_Y": 0,
            "mag_Z": 0,
            # "EbNo": 0,
            # "FreqEst": 0
        }
        # ------------------------DynamicMT------------------------------
        ##--------------------------ATENNA POINTING-----------------------
        '''See dynPointParamMsg in ANTENNA POINTING SECTION . '''

        # ------------------Gen2------------------------
        ##--------------------RX STATIC----------------
        ###---------------------ADMV4420---------------
        self.Admv4420FreqMsg = {
            "opcode": self.iCD.ADMV4420_FREQ_SET,
            "cmnd": self.iCD.TX_SPI_WRITE,
            "rfFreq": 20346.5,
            "ifFreq": 2226
        }

        self.ADMV4420RegMsg = {
            "opcode": self.iCD.ADMV4420_REG_SET_GET,
            "cmd": self.iCD.TX_SPI_WRITE,  # for reading use TX_SPI_READ
            "addr": 65535,  # 0xffff
            "data": 255  # 0xff
        }

        ###---------------------MAX2112---------------
        self.MAX2112RegMsg = {
            "opcde": self.iCD.MAX2112_REG_SET_GET,
            "cmd": self.iCD.TX_SPI_WRITE,  # for reading use TX_SPI_READ
            "addr": 255,  # 0xff
            "data": 255  # 0xff
        }

        ##--------------------PWR MODE----------------
        self.antPwrCtrlMsg = {
            "opcode": self.iCD.ANTENNA_PWR_CTRL,
            "antType": 0,  # 0 is for RX, 4 is for TX
            "pwrMode": 0,  # 0 is for OFF, 1 is SAVE, 2 is ON
        }

        self.sauantPwrCtrlMsg = {
            "opcode": self.iCD.SAU_ANTENNA_PWR_CTRL,
            "antType": 0,  # 0 is for RX, 4 is for TX
            "pwrMode": 0,  # 0 is for OFF, 1 is SAVE, 2 is ON
        }

        self.sauSelectRadioDeviceMsg = {
            "opcode": self.iCD.SAU_RADIO_DEVICE,
            "cmd": 1,  # 0 is for RX, 4 is for TX
            "device": 1,  # 0 is for OFF, 1 is SAVE, 2 is ON
        }

        ##--------------------CLOCK VOLTAGE DAC----------------
        self.clkDacMsg = {
            "opcode": self.iCD.CLK_DAC_SET,
            "val": 65535  # 0xffff
        }

        ##--------------------TX STATIC----------------
        ###---------------------LMX2592----------------
        self.Lmx2592FreqMsg = {
            "opcode": self.iCD.LMX2592_FREQ_SET,
            "cmnd": self.iCD.TX_SPI_WRITE,
            "val": 29098
        }
        self.regReadWriteMsg = {
            "opcode": self.iCD.LMX2592_REG_SET_GET,
            "cmd": self.iCD.TX_SPI_WRITE,
            "addr": 255,  # 0xff
            "data": 65535  # 0xffff
        }

        ###---------------------ADMV1013----------------
        self.ADMV1013RegMsg = {
            "opcode": self.iCD.ADMV1013_REG_SET_GET,
            "cmd": self.iCD.TX_SPI_WRITE,  # for reading use TX_SPI_READ
            "addr": 255,  # 0xff
            "data": 65535  # 0xffff
        }

        ###---------------------DYNAMIC ANTENNA----------------
        self.phaseSetDynamicMsg = {
            "opcode": self.iCD.PHASE_DYNAMIC_SET,
            "rtx": 0,  # 0 is for RX, 1 is for TX
            "freqRf": 29098,
            "verShift": 0,
            "horShift": 0,
            "leftRight": 0  # 0 is for RIGHT, 1 is for LEFT
        }
        ###---------------------PIC-------------------------
        self.PICReadWriteMsg = {
            "opcode": self.iCD.PIC_REG_SET_GET,
            "cmd": self.iCD.TX_SPI_WRITE,
            "addr": 255,  # 0xff
            "data": 255  # 0xffff
        }

        ##--------------------PA Turn OFF/ON----------------
        self.MxFEAxiRegMsg = {
            "opcode": self.iCD.MICROBLAZE_REGFILE_SET,
            "cmd": self.iCD.TX_SPI_WRITE,
            "addr": 0x17,
            "data": 0x7  # 0x7 is ON, 0x3 is OFF
        }

        ##--------------------Search dynamic Turn OFF/ON----------------
        self.dynSoftRegMsg = {
            "opcode": self.iCD.READ_SOFT_REG,  # WRITE_SOFT_REG = 142 , READ_SOFT_REG = 143
            "addr": 0x1d,
            "data": 0x1  # 0x0 is ON, 0x1 is OFF
        }

        # -----------------------------------------------------------------------

        self.get_ver_status = {
            "opcode": self.iCD.GET_VER_STATUS,  # “Get version status – Opcode 61 (0x3D)
            "data": 0

            # -----------------------------------------------------------------------

        }
        self.polygon_update_search = {
            "opcode": self.iCD.POLYGON_SEARCH_UPDATE,  # Polygon search update status – Opcode 55 (0x37)
            "data": 1   # 0 is on, 1 is off.

            # -----------------------------------------------------------------------

        }

        self.write_enable_status = {
            "opcode": self.iCD.WRITE_ENABLE_STATUS,  # Write Enable Status – Opcode 91 (0x5B)
            "data": 0  # 0 is enabled, 1 is disabled.

            # -----------------------------------------------------------------------

        }