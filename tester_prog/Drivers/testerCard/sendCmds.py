# 1. Frequency plan:
#   1.1 ADRF6780 UpConverter [TX Ku 10 ÷ 13 GHz, Ka 17 ÷ 21 GHz]
#       1.1.1 IF input frequency range: 0.8 ÷ 3.5 GHz
#       1.1.2 LO input frequency range: 5.4 ÷ 14 GHz (+internal x1/x2 multiplier)
#       1.1.3 LO doubler for up to 28 GHz
#       1.1.4 LO AMPLITUDE RANGE −6 ÷ +6 dBm
#       1.1.5 RF output frequency range: 5.9 ÷ 23.6 GHz
#   1.2 ADMV1014 DownConverter  [RX Ka 27 ÷ 31GHz]
#       1.2.1
#       1.2.2
#   1.3 LTC5549 DownConverter   [RX Ku 13 ÷ 14.5 GHz]
#       1.3.1 RF port range: 2 ÷ 14 GHz
#       1.3.2 IF port range: 500MHz ÷ 6GHz
#       1.3.3 LO frequencies from 1GHz to 12GHz
#       1.3.4 Integrated LO Buffer: 0dBm LO Drive
#       1.3.5 An internal LO frequency doubler (controlable)
#       1.3.6 8.0dB Conversion Loss at 5.8GHz
#   PCB130 Ka UpConverter (ADRF6780):
#       IF_IN (from Catalina) = 3.2 GHz, LO (from lmx2592) = ((17 ÷ 21 - 3.2)/2) = 6.9 ÷ 8.9 GHz, RF_OUT = 17÷21GHz (ADRF6780 LO douler)
#   PCB130 Ku UpConverter (ADRF6780):
#       IF_IN (from Catalina) = 3.2 GHz, LO (from lmx2592) = (10 ÷ 13 - 3.2) = 6.8 ÷ 9.8 GHz, RF_OUT = 10÷13GHz     (ADRF6780 no LO doubler)
#   PCB130 Ka DownConverter (ADMV1014):
#       RF_IN = 27 ÷ 31GHz, LO (from lmx2592) = ((27 ÷ 31 - 3.2)/4) = 5.95 ÷ 6.95 GHz, IF_OUT = 3.2GHz              (ADMV1014 has internal LOx4)
#   PCB130 Ku DownConverter (LTC5549):
#       RF_IN = 13 ÷ 14.5GHz, LO (from lmx2592) = (13 ÷ 14.5 - 3.2)/2 = 4.9 ÷ 5.65 GHz, IF_OUT = 3.2GHz             (LTX5549 LO doubler enabled)


import serial
import time
from Drivers.testerCard.lmx2592_PLL import *
from Drivers.testerCard.admv1014_ka_rx_mix import *

class chip:
    LMX2592downConv_en      = 'ff250001'    # Dwn_PLL_CE - DIG37
    LMX2592downConv_dis     = 'ff250000'
    LMX2592downConv_cs      = '24'          # chip select - DIG36

    LMX2592upConv_en        = 'ff270001'    # Up_PLL_CE - DIG39
    LMX2592upConv_dis       = 'ff270000'
    LMX2592upConv_cs        = '26'          # chip select - DIG38

    ADMV1014mixerRST_en     = 'ff280000'    # Ka_MIX_RST - DIG41
    ADMV1014mixerRST_dis    = 'ff280001'
    ADMV1014mixer_cs        = '29'          # chip select - DIG40

    ADRF6780_pwdn_en        = 'ff2C0001' # TX_PWDN - DIG 44
    ADRF6780_pwdn_dis       = 'ff2C0000'
    ADRF6780_rst_dis        = 'ff2D0001' # TX_RST - DIG 45
    ADRF6780_rst_en         = 'ff2D0000'
    ADRF6780_cs             = '2B'       # TX_SEN - DIG 43

    ADRF5720_ATT1_LE_en     = 'ff2f0001' # Upconverter RF_ATT1 - DIG 47
    ADRF5720_ATT1_LE_dis    = 'ff2f0000'
    ADRF5720_ATT1_cs        = '2F'

    ADRF5720_ATT2_LE_en     = 'ff2e0001' # Upconverter RF_ATT1 - DIG 46
    ADRF5720_ATT2_LE_dis    = 'ff2e0000'
    ADRF5720_ATT2_cs        = '2E'

    mixDwn_Band_Sel_ka      = 'ff220001'    # mixDwn_Band_Sel - DIG34
    mixDwn_Band_Sel_ku      = 'ff220000'

    mixDwn_ku_en            = 'ff2a0001'    # Ku_MIX_EN - DIG42
    mixDwn_ku_dis           = 'ff2a0000'

    SA_Amp_On               = 'ff230001'    # SA_Amp_On_Byps - DIG35
    SA_Amp_Bypss            = 'ff230000'

    GPS_Amp_On              = 'ff200001'    # GPS_Amp_On_Byps - DIG32
    GPS_Amp_Bypss           = 'ff200000'

    lmx2592_init_7070MHz =  ['460000','450000','440089','400177','3E0000','3D0001','3B0000','3003FC','2F08CF',
                            '2E3CA3','2D24F8','2C0001','2B0000','2A0000','291A80','280006','278204','260058',
                            '254000','240011','23021F','22C3EA','212A0A','20210A','1F0001','1E0034','1D0084',
                            '1C2924','190000','180509','178842','162300','14012C','130965','0E0FFE','0D4000',
                            '0C7001','0B0018','0A10D8','090B02','081084','0728B2','041943','020500','010808','00221C']
    lmx2592_init_9800MHz =  ['460000','450000','440089','400077','3E0000','3D0001','3B0000',
                            '3003FC','2F08CF','2E0FA3','2DF424','2C0000','2B0000','2A0000',
                            '2986A0','280001','278204','26003C','255000','240011','23021F',
                            '22C3EA','212A0A','20210A','1F0401','1E0035','1D0084','1C2924',
                            '190000','180509','178842','162300','14012C','130965','0E018C',
                            '0D4000','0C7001','0B0018','0A10D8','090B02','081084','0728B2',
                            '041943','020500','010808','00221C']
    lmx2592_init_8500MHz =  ['460000','450000','440089','400077','3E0000','3D0001','3B0000',
                            '3003FC','2F08CF','2E3CA3','2D0233','2C0000','2B0000','2A0000',
                            '2903E8','280000','278204','260034','255000','240048','23119F',
                            '22C3EA','212A0A','20210A','1F0401','1E0035','1D0084','1C2924',
                            '190000','180509','178842','162300','14012C','130965','0E018C',
                            '0D4000','0C7001','0B0018','0A10D8','090B02','081084','0728B2',
                            '041943','020500','010808','00221C']
    lmx2592_init_7800MHz =  ['460000', '450000', '440089', '400077', '3E0000', '3D0001', '3B0000',
                             '3003FC', '2F08CF', '2E3CA3', '2D927C', '2C0000', '2B0000', '2A0000',
                             '2986A0', '280001', '278204', '260030', '255000', '240011', '23021F',
                             '22C3EA', '212A0A', '20210A', '1F0401', '1E0035', '1D0084', '1C2924',
                             '190000', '180509', '178842', '162300', '14012C', '130965', '0E018C',
                             '0D4000', '0C7001', '0B0018', '0A10D8', '090B02', '081084', '0728B2',
                             '041943', '020500', '010808', '00221C']
    lmx2592_init_9001MHz =  ['460000', '450000', '440089', '400077', '3E0000', '3D0001', '3B0000',
                             '3003FC', '2F08CF', '2E3CA3', '2D0029', '2C0000', '2B0000', '2A0000',
                             '2900A0', '280000', '278204', '260070', '255000', '240048', '23119F',
                             '22C3EA', '212A0A', '20210A', '1F0401', '1E0035', '1D0084', '1C2924',
                             '190000', '180509', '178842', '162300', '14012C', '130965', '0E018C',
                             '0D4000', '0C7001', '0B0018', '0A10D8', '090302', '081084', '0728B2',
                             '041943', '020500', '010808', '00221C']
    adrf6780_init_Ka     = ['0602d6']   # LO MIXER X2 - reg 0x3-0x16b<<1 (03016b<<1 = 0602d6)
    adrf6780_init_Ku     = ['0602ce']   # LO MIXER X1 - reg 0x3-0x16b<<1 (03016b<<1 = 0602d6)

try:
    ser = serial.Serial('COM10', 9600, timeout=1)
except serial.serialutil.SerialException as exp1:
    print(str(exp1))
time.sleep(2)

# chip enable:

ser.write(chip.LMX2592upConv_dis.encode())
time.sleep(0.1)
ser.write(chip.LMX2592upConv_en.encode())

ser.write(chip.mixDwn_ku_dis.encode())
time.sleep(0.1)
ser.write(chip.mixDwn_ku_en.encode())


def init_upConverterPLL(freqHz=6900 * 1e6, port=0x00): # Supports 3550 - 9800MHz
    lmx2592_regs = lmx2592_string_to_send(freqHz,port)
    for x in lmx2592_regs:
        ser.write((chip.LMX2592upConv_cs + x).encode())
        #print(str(x))
        time.sleep(0.05)


def init_downConverterPLL(freqHz=5950 * 1e6,port=0x00): # Supports 3550 - 9800MHz
    lmx2592_regs = lmx2592_string_to_send(freqHz,port)
    for x in lmx2592_regs:
        ser.write((chip.LMX2592downConv_cs + x).encode())
        #print((chip.LMX2592downConv_cs+x).encode())
        time.sleep(0.05)


def init_upConverterMIXER_ADRF6780(band='ku'):
    ser.write(chip.ADRF6780_rst_en.encode())
    ser.write(chip.ADRF6780_rst_dis.encode())
    if (band=='ku'):
        for x in chip.adrf6780_init_Ku:
            ser.write((chip.ADRF6780_cs+x).encode())
    if (band=='ka'):
        for x in chip.adrf6780_init_Ka:
            ser.write((chip.ADRF6780_cs+x).encode())


def set_upConverterATT1(att_6bit):
    ser.write((chip.ADRF5720_ATT1_cs + att_6bit).encode())
    time.sleep(0.1)
    ser.write((chip.ADRF5720_ATT1_cs + att_6bit).encode())


def set_upConverterATT2(att_6bit):
    ser.write((chip.ADRF5720_ATT2_cs + att_6bit).encode())
    time.sleep(0.1)
    ser.write((chip.ADRF5720_ATT2_cs + att_6bit).encode())


def init_ka_downConverterMIXER_ADMV1014():
        for x in admv1014.init_reg_lo_5400_to_7000_mhz:
            ser.write((chip.ADMV1014mixer_cs + x).encode())
            # print(str(chip.ADMV1014mixer_cs + x))
            time.sleep(0.1)


def reset_downConverterMIXER_ADMV1014():
    ser.write(chip.ADMV1014mixerRST_en.encode())
    time.sleep(1)
    ser.write(chip.ADMV1014mixerRST_dis.encode())


def tester_config_ku_downconverter(rfFreq = 14000*1e6,ifFreq = 3200*1e6):
    ser.write(chip.LMX2592upConv_dis.encode())
    time.sleep(0.05)
    ser.write(chip.LMX2592downConv_en.encode())
    ser.write(chip.mixDwn_Band_Sel_ku.encode())
    init_downConverterPLL((rfFreq-ifFreq)/2,0x80)
    # ser.write((chip.SA_Amp_On).encode())


def tester_config_ka_downconverter(rfFreq = 27000*1e6,ifFreq = 3200*1e6):
    reset_downConverterMIXER_ADMV1014()
    init_ka_downConverterMIXER_ADMV1014()
    # ----------------------------------------------------
    # ser.write(chip.ADRF6780_rst_en.encode())
    # ser.write(chip.LMX2592upConv_dis.encode())

    ser.write(chip.LMX2592downConv_en.encode())
    ser.write(chip.mixDwn_Band_Sel_ka.encode())
    init_downConverterPLL((rfFreq-ifFreq)/4, 0x40)
    # -------------------------------------------
    # ser.write(chip.mixDwn_ku_dis.encode())
    # ser.write(chip.LMX2592upConv_dis.encode())
    # init_ka_downConverterMIXER_ADMV1014()
    # init_downConverterPLL(5700*1e6)
    # ser.write(chip.mixDwn_Band_Sel_ka.encode())
    # ser.write(chip.mixDwn_Band_Sel_ka.encode())
    # ser.write((chip.SA_Amp_On).encode())


def tester_config_upconverter(rfFreq = 14000*1e6,ifFreq = 3200*1e6):
    ser.write(chip.mixDwn_ku_dis.encode())
    ser.write(chip.LMX2592upConv_en.encode())
    if (rfFreq > 15000*1e6): #Ka
        init_upConverterMIXER_ADRF6780(band='ka') # LO x2 applied
        pll_freq = (rfFreq-ifFreq)/2
    if (rfFreq < 15000 * 1e6):  # Ku
        init_upConverterMIXER_ADRF6780(band='ku') # LO x1 applied
        pll_freq = rfFreq-ifFreq
    port = 0x80
    init_upConverterPLL(pll_freq, port)
    set_upConverterATT1('00')
    set_upConverterATT2('00')


def tester_config_upconverter2(rfFreq=14000 * 1e6, ifFreq=3200 * 1e6):
    # ser.write(chip.mixDwn_ku_dis.encode())
    # ser.write(chip.LMX2592upConv_en.encode())
    if (rfFreq > 15000 * 1e6):  # Ka
        # init_upConverterMIXER_ADRF6780(band='ka')  # LO x2 applied
        pll_freq = (rfFreq - ifFreq) / 2
    if (rfFreq < 15000 * 1e6):  # Ku
        # init_upConverterMIXER_ADRF6780(band='ku')  # LO x1 applied
        pll_freq = rfFreq - ifFreq
    port = 0x80
    init_upConverterPLL(pll_freq, port)
    # set_upConverterATT1('00')
    # set_upConverterATT2('00')


if __name__ == '__main__':

    # ok, example - tester_config_ku_downconverter(rfFreq = 14998*1e6,ifFreq = 3200*1e6)    # 13 ÷ 14.5GHz
    # ok, example - tester_config_ka_downconverter(rfFreq = 26000*1e6,ifFreq = 3201*1e6)    # 27÷31GHz
    # ok, example - tester_config_upconverter(rfFreq = 10112*1e6,ifFreq = 3200*1e6)         # 10÷13GHz / 17÷21GHz
    # ok, example - tester_config_upconverter(rfFreq = 17898*1e6,ifFreq = 3200*1e6)         # 10÷13 / 17÷21GHz

    # ser.write(chip.SA_Amp_On.encode())
    # time.sleep(4)
    # tester_config_ku_downconverter(rfFreq=14137.75*1e6, ifFreq=3100*1e6)
    # time.sleep(4)
    tester_config_upconverter(rfFreq=11086.27 * 1e6, ifFreq=1370 * 1e6)
    time.sleep(4)
    # tester_config_upconverter2(rfFreq=19000 * 1e6, ifFreq=2800 * 1e6)
    # time.sleep(2)
    tester_config_ku_downconverter(rfFreq=29000 * 1e6, ifFreq=3100 * 1e6)
    # time.sleep(0.5)
    # ser.write(chip.SA_Amp_On.encode())

    set_upConverterATT1('00')
    time.sleep(1)
    set_upConverterATT2('00')

    # for i in range (0,64):
    #    att_set = str(hex(i))
    #    if i<16:
    #        att_set_val_to_send = '0'+ att_set[2:]
    #    else:
    #        att_set_val_to_send = att_set[2:]
    #    set_upConverterATT1(att_set_val_to_send)
    #    set_upConverterATT2(att_set_val_to_send)
    #    print(att_set_val_to_send)
    #    time.sleep(0.5)

    print('Done')
