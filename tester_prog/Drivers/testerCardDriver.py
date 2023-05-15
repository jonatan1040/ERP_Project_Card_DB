import serial
import time

from Tests.commFunctions import reset_tester_card, reset_hub_card

from Drivers.testerCard.lmx2592_PLL import *
from Drivers.testerCard.admv1014_ka_rx_mix import *
from tkinter import messagebox



class chip:
    LMX2592downConv_en = 'ff250001'  # Dwn_PLL_CE - DIG37
    LMX2592downConv_dis = 'ff250000'
    LMX2592downConv_cs = '24'  # chip select - DIG36

    LMX2592upConv_en = 'ff270001'  # Up_PLL_CE - DIG39
    LMX2592upConv_dis = 'ff270000'
    LMX2592upConv_cs = '26'  # chip select - DIG38

    ADMV1014mixerRST_en = 'ff280000'  # Ka_MIX_RST - DIG41
    ADMV1014mixerRST_dis = 'ff280001'
    ADMV1014mixer_cs = '29'  # chip select - DIG40

    ADRF6780_pwdn_en = 'ff2C0001'  # TX_PWDN - DIG 44
    ADRF6780_pwdn_dis = 'ff2C0000'
    ADRF6780_rst_dis = 'ff2D0001'  # TX_RST - DIG 45
    ADRF6780_rst_en = 'ff2D0000'
    ADRF6780_cs = '2B'  # TX_SEN - DIG 43

    ADRF5720_ATT1_LE_en = 'ff2f0001'  # Upconverter RF_ATT1 - DIG 47
    ADRF5720_ATT1_LE_dis = 'ff2f0000'
    ADRF5720_ATT1_cs = '2F'

    ADRF5720_ATT2_LE_en = 'ff2e0001'  # Upconverter RF_ATT1 - DIG 46
    ADRF5720_ATT2_LE_dis = 'ff2e0000'
    ADRF5720_ATT2_cs = '2E'

    mixDwn_Band_Sel_ka = 'ff220001'  # mixDwn_Band_Sel - DIG34
    mixDwn_Band_Sel_ku = 'ff220000'

    mixDwn_ku_en = 'ff2a0001'  # Ku_MIX_EN - DIG42
    mixDwn_ku_dis = 'ff2a0000'

    SA_Amp_On = 'ff230001'  # SA_Amp_On_Byps - DIG35
    SA_Amp_Bypss = 'ff230000'

    GPS_Amp_On = 'ff200001'  # GPS_Amp_On_Byps - DIG32
    GPS_Amp_Bypss = 'ff200000'

    lmx2592_init_7070MHz = ['460000', '450000', '440089', '400177', '3E0000', '3D0001', '3B0000', '3003FC', '2F08CF',
                            '2E3CA3', '2D24F8', '2C0001', '2B0000', '2A0000', '291A80', '280006', '278204', '260058',
                            '254000', '240011', '23021F', '22C3EA', '212A0A', '20210A', '1F0001', '1E0034', '1D0084',
                            '1C2924', '190000', '180509', '178842', '162300', '14012C', '130965', '0E0FFE', '0D4000',
                            '0C7001', '0B0018', '0A10D8', '090B02', '081084', '0728B2', '041943', '020500', '010808',
                            '00221C']
    lmx2592_init_9800MHz = ['460000', '450000', '440089', '400077', '3E0000', '3D0001', '3B0000',
                            '3003FC', '2F08CF', '2E0FA3', '2DF424', '2C0000', '2B0000', '2A0000',
                            '2986A0', '280001', '278204', '26003C', '255000', '240011', '23021F',
                            '22C3EA', '212A0A', '20210A', '1F0401', '1E0035', '1D0084', '1C2924',
                            '190000', '180509', '178842', '162300', '14012C', '130965', '0E018C',
                            '0D4000', '0C7001', '0B0018', '0A10D8', '090B02', '081084', '0728B2',
                            '041943', '020500', '010808', '00221C']
    lmx2592_init_8500MHz = ['460000', '450000', '440089', '400077', '3E0000', '3D0001', '3B0000',
                            '3003FC', '2F08CF', '2E3CA3', '2D0233', '2C0000', '2B0000', '2A0000',
                            '2903E8', '280000', '278204', '260034', '255000', '240048', '23119F',
                            '22C3EA', '212A0A', '20210A', '1F0401', '1E0035', '1D0084', '1C2924',
                            '190000', '180509', '178842', '162300', '14012C', '130965', '0E018C',
                            '0D4000', '0C7001', '0B0018', '0A10D8', '090B02', '081084', '0728B2',
                            '041943', '020500', '010808', '00221C']
    lmx2592_init_7800MHz = ['460000', '450000', '440089', '400077', '3E0000', '3D0001', '3B0000',
                            '3003FC', '2F08CF', '2E3CA3', '2D927C', '2C0000', '2B0000', '2A0000',
                            '2986A0', '280001', '278204', '260030', '255000', '240011', '23021F',
                            '22C3EA', '212A0A', '20210A', '1F0401', '1E0035', '1D0084', '1C2924',
                            '190000', '180509', '178842', '162300', '14012C', '130965', '0E018C',
                            '0D4000', '0C7001', '0B0018', '0A10D8', '090B02', '081084', '0728B2',
                            '041943', '020500', '010808', '00221C']
    lmx2592_init_9001MHz = ['460000', '450000', '440089', '400077', '3E0000', '3D0001', '3B0000',
                            '3003FC', '2F08CF', '2E3CA3', '2D0029', '2C0000', '2B0000', '2A0000',
                            '2900A0', '280000', '278204', '260070', '255000', '240048', '23119F',
                            '22C3EA', '212A0A', '20210A', '1F0401', '1E0035', '1D0084', '1C2924',
                            '190000', '180509', '178842', '162300', '14012C', '130965', '0E018C',
                            '0D4000', '0C7001', '0B0018', '0A10D8', '090302', '081084', '0728B2',
                            '041943', '020500', '010808', '00221C']
    adrf6780_init_Ka = ['0602d6']  # LO MIXER X2 - reg 0x3-0x16b<<1 (03016b<<1 = 0602d6)
    adrf6780_init_Ku = ['0602ce']  # LO MIXER X1 - reg 0x3-0x16b<<1 (03016b<<1 = 0602d6)


def substring_after(s, delim):
    return s.partition(delim)[2]


class TestCard:
    def __init__(self):
        from Tests.commFunctions import get_params_file
        try:
            self.ser = serial.Serial(get_params_file()['com_ports']['hub_test_card'], 9600, timeout=1) #get_params_file()['com_ports']['hub_test_card']
            #self.ser = serial.Serial('COM4', 9600, timeout=1)
            # self.ser = serial.Serial('COM7', 9600, timeout=1)
            if not self.ser.isOpen():
                self.ser.open()
        except serial.serialutil.SerialException as exp1:
            print(f"Couldn't connect to com port, check if taken : {str(exp1)}")
            # print('COM10 is vacant:', self.ser.isOpen())
            # messagebox.showwarning(title="tester Card Warning !",
            #                        message=f"Couldn't connect to com port, check if taken : {str(exp1)}\n "
            #                                f"COM10 is vacant: {self.ser.isOpen()}")
            time.sleep(2)
            self.recover_connection()

        time.sleep(2)

        self.chip_enable()

    def recover_connection(self):
        try:
            if not self.ser.isOpen():
                self.ser.open()
        except serial.serialutil.SerialException as exp1:
            print(f"Couldn't connect to com port, check if taken : {str(exp1)}")
            print('COM10 is vacant:', self.ser.isOpen())
            return exit(-1)
        except AttributeError:
            print(f"Attribute error: {AttributeError.args}")
            exit(-1)

    def chip_enable(self):
        self.ser.write(chip.LMX2592upConv_dis.encode())
        time.sleep(0.1)
        self.ser.write(chip.LMX2592upConv_en.encode())

        self.ser.write(chip.mixDwn_ku_dis.encode())
        time.sleep(0.1)
        self.ser.write(chip.mixDwn_ku_en.encode())

    def turn_on_amp_to_sa(self):
        self.ser.write(chip.SA_Amp_On.encode())
        time.sleep(0.4)

    def turn_off_amp_to_sa(self):
        self.ser.write(chip.SA_Amp_Bypss.encode())
        time.sleep(0.4)

    def reset_downConverterMIXER_ADMV1014(self):
        self.ser.write(chip.ADMV1014mixerRST_en.encode())
        time.sleep(1)
        self.ser.write(chip.ADMV1014mixerRST_dis.encode())

    def init_ka_downConverterMIXER_ADMV1014(self):
        for x in admv1014.reset:
            self.ser.write((chip.ADMV1014mixer_cs + x).encode())
            # print("##################")
            # print(str(chip.ADMV1014mixer_cs + x))
            time.sleep(0.1)
        for x in admv1014.start_up:
            self.ser.write((chip.ADMV1014mixer_cs + x).encode())
            # print("##################")
            # print(str(chip.ADMV1014mixer_cs + x))
            time.sleep(0.1)
        for x in admv1014.init_reg_lo_5400_to_7000_mhz:
            self.ser.write((chip.ADMV1014mixer_cs + x).encode())
            # print("##################")
            # print(str(chip.ADMV1014mixer_cs + x))
            time.sleep(0.1)

    def init_downConverterPLL(self, freqHz=5950 * 1e6, port=0x00): # Supports 3550 - 9800MHz
        lmx2592_regs = lmx2592_string_to_send(freqHz, port)
        for x in lmx2592_regs:
            self.ser.write((chip.LMX2592downConv_cs + x).encode())
            # print((chip.LMX2592downConv_cs+x).encode())
            time.sleep(0.05)

    def config_ka_downconverter(self, rfFreq=29000*1e6, ifFreq=3200*1e6):
        self.reset_downConverterMIXER_ADMV1014()
        self.init_ka_downConverterMIXER_ADMV1014()
        self.ser.write(chip.LMX2592downConv_en.encode())
        self.ser.write(chip.mixDwn_Band_Sel_ka.encode())
        self.init_downConverterPLL((rfFreq - ifFreq) / 4, 0x40)
        time.sleep(0.5)

    def config_ku_downconverter(self, rfFreq=14000*1e6, ifFreq=3200*1e6):
        # self.ser.write(chip.LMX2592upConv_dis.encode())
        time.sleep(0.2)
        self.ser.write(chip.LMX2592downConv_en.encode())
        self.ser.write(chip.mixDwn_Band_Sel_ku.encode())
       # if  (rfFreq>=14000*1e6):
       #  self.init_downConverterPLL((rfFreq - (ifFreq+(22*32*1.5*1000))) / 2, 0x80) # ifFreq+(simbole rate * spread factor * constatnt * meghz to gigahez is the 1000 )
        # else:
        self.init_downConverterPLL((rfFreq - ifFreq ) / 2, 0x80) # only in dynamic ku and in tcxo for all type of systems

    def init_upConverterMIXER_ADRF6780(self, band='ku'):
        self.ser.write(chip.ADRF6780_rst_en.encode())
        self.ser.write(chip.ADRF6780_rst_dis.encode())
        if (band == 'ku'):
            for x in chip.adrf6780_init_Ku:
                self.ser.write((chip.ADRF6780_cs + x).encode())
        if (band == 'ka'):
            for x in chip.adrf6780_init_Ka:
                self.ser.write((chip.ADRF6780_cs + x).encode())

    def init_upConverterPLL(self, freqHz=6900 * 1e6,port=0x00): # Supports 3550 - 9800MHz
        lmx2592_regs = lmx2592_string_to_send(freqHz, port)
        for x in lmx2592_regs:
            self.ser.write((chip.LMX2592upConv_cs + x).encode())
            # print(str(x))
            time.sleep(0.05)

    def config_upconverter(self, rfFreq=19000*1e6, ifFreq=1521*1e6):
        # self.ser.write(chip.mixDwn_ku_dis.encode())
        self.ser.write(chip.LMX2592upConv_en.encode())
        if (rfFreq > 15000 * 1e6):  # Ka
            self.init_upConverterMIXER_ADRF6780(band='ka')  # LO x2 applied
            pll_freq = (rfFreq - ifFreq) / 2
        if (rfFreq < 15000 * 1e6):  # Ku
            self.init_upConverterMIXER_ADRF6780(band='ku')  # LO x1 applied
            pll_freq = rfFreq - ifFreq
        port = 0x80
        self.init_upConverterPLL(pll_freq, port)

    def set_upConverterATT1(self, att_dB): # max 31.5dB resolution 0.5dB
        att_word_float  = float(att_dB) / 0.5
        att_word_str    = str(hex(int(att_word_float)))
        att_6bit        = att_word_str[2:]
        while len(att_6bit) < 6:
            att_6bit = '0' + att_6bit
        self.ser.write((chip.ADRF5720_ATT1_cs + att_6bit).encode())
        time.sleep(0.1)
        self.ser.write((chip.ADRF5720_ATT1_cs + att_6bit).encode())

    def set_upConverterATT2(self, att_dB): # max 31.5dB resolution 0.5dB
        att_word_float  = float(att_dB) / 0.5
        att_word_str    = str(hex(int(att_word_float)))
        att_6bit        = att_word_str[2:]
        while len(att_6bit) < 6:
            att_6bit = '0' + att_6bit
        self.ser.write((chip.ADRF5720_ATT2_cs + att_6bit).encode())
        time.sleep(0.1)
        self.ser.write((chip.ADRF5720_ATT2_cs + att_6bit).encode())

    def turn_gps(self, status=1):
        if status == 1:
            self.ser.write(chip.GPS_Amp_On.encode())
        elif status == 0:
            self.ser.write(chip.GPS_Amp_Bypss.encode())

    def read_tmp101(self):
        # TMP101 addresses : 0x48 (ADD0 0), 0x49(ADD0 Float), 0x4A (ADD0 1)
        # 1001000b = 0x48 I2C 7bit address of TMP101

        TMP_ADDRESS_1 = 0x48
        TMP_ADDRESS_2 = 0x4A

        self.ser.write(str(0x00).encode())
        self.ser.write(str(0x91).encode())

        tempArr = []

        for i in range(50):
            self.ser.write(str(0x00).encode())
            self.ser.write(str(0x91).encode())

            while self.ser.inWaiting() == 0:
                pass

            arduinoString = self.ser.readline().decode("utf-8")
            if 'x1' in arduinoString:
                tempArr.append(substring_after(arduinoString, 'x1: ').replace('\r\n', ""))
            # print(arduinoString)

            time.sleep(0.1)

        sumTemps = 0
        for i in range(len(tempArr)):
            sumTemps += float(tempArr[i])

        print(tempArr)
        return sumTemps / len(tempArr)

    # set_upConverterATT1(0)
    # time.sleep(0.5)
    # set_upConverterATT2(0)
    # time.sleep(0.5)
    # config_upconverter(rfFreq=11000 * 1e6, ifFreq=1370 * 1e6)

# ok, example - tester_config_ku_downconverter(rfFreq = 14998*1e6,ifFreq = 3200*1e6)    # 13 ÷ 14.5GHz
    # ok, example - tester_config_ka_downconverter(rfFreq = 26000*1e6,ifFreq = 3201*1e6)    # 27÷31GHz
    # ok, example - tester_config_upconverter(rfFreq = 10112*1e6,ifFreq = 3200*1e6)         # 10÷13GHz / 17÷21GHz
    # ok, example - tester_config_upconverter(rfFreq = 17898*1e6,ifFreq = 3200*1e6)         # 10÷13 / 17÷21GHz


def upconvert(att1=0, att2=0):
    # testCard = TestCard()
    # testCard.config_upconverter(rfFreq=11000 * 1e6, ifFreq=1370 * 1e6)
    testCard.set_upConverterATT1(att1)
    time.sleep(0.5)
    testCard.set_upConverterATT2(att2)
    time.sleep(0.5)
    testCard.config_upconverter(rfFreq=11000 * 1e6, ifFreq=1370 * 1e6)
    print("attenuation...")


def downconvert():
    testCard.config_ku_downconverter(rfFreq=14000 * 1e6, ifFreq=3000 * 1e6)
    # testCard.config_ka_downconverter(rfFreq=29000 * 1e6, ifFreq=3100 * 1e6)
    time.sleep(3)


if __name__ == '__main__':
    testCard = TestCard()
    # testCard.turn_gps()
    # upconvert()
    # for EIRP p1db
    testCard.turn_on_amp_to_sa()
    # for uplink
    #########################
    # reset_hub_card()
    reset_tester_card()
    testCard.config_ku_downconverter(rfFreq=14000 * 1e6, ifFreq=3100 * 1e6 +(22*32*1.5*1000 ))
    #########################

    # for downlink
    #######################################################################################
    # reset_tester_card()
    # reset_hub_card()
    # testCard.set_upConverterATT1(0)
    # time.sleep(0.5)
    # testCard.set_upConverterATT2(0)
    # time.sleep(0.5)
    #testCard.config_upconverter(rfFreq=11000 * 1e6, ifFreq=1370 * 1e6)
    ########################################################################################
    # time.sleep(3)
    # testCard.config_upconverter
    # testCard.config_ka_downconverter(rfFreq=29000*1e6, ifFreq=3100*1e6)
    # time.sleep(3)
    # upconvert(10, 0)
    # testCard.config_upconverter(rfFreq=19000 * 1e6, ifFreq=1370 * 1e6)
    # downconvert()
    # testCard.set_upConverterATT1(30)
    # time.sleep(0.5)
    # testCard.set_upConverterATT2(5)


    # print(testCard.read_tmp101())
    print("Done !")

