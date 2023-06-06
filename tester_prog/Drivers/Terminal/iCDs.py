# ------------START OF OPCODE------------------
REG_REPLY_OPC = 2
IOT_MODEM_CONFIG = 119
SENDING_REBOOT = 121
SAVE_RX_PARAMETERS = 123
SAVE_TX_PARAMETERS = 124
SAVE_RX_CATALINA_PARAMETERS = 125
SAVE_TX_CATALINA_PARAMETERS = 126
SET_MANUAL_GPS_COORDINATES = 129
SET_MANUAL_SAT_GPS = 130
SET_HUB_IOT_TDD_DEF = 131
SET_MT_IOT_TDD_DEF = 134
IOT_MODEM_CONFIG_TX = 138
READ_MODEM_CONFIG_RX = 139
READ_MODEM_CONFIG_TX = 141
WRITE_SOFT_REG = 142
READ_SOFT_REG = 143
SET_SENSOR_RCV_PORT = 145
ARM_REGISTER = 153
MODEM_REGISTER = 39
MxFE_AXI_REGISTER = 155
MxFE_SPI_REGISTER = 156
ADMV4420_FREQ_SET = 157
MICROBLAZE_REGFILE_SET = 159
LMX2592_FREQ_SET = 160
LMX2592_REG_SET_GET = 161
MAX2112_REG_SET_GET = 162
ADMV1013_REG_SET_GET = 163
PHASE_DYNAMIC_SET = 166
ANTENNA_PWR_CTRL = 167
ADMV4420_REG_SET_GET = 168
CPLD_CTRL_GPIO = 169
PIC_REG_SET_GET = 170
GPS_MSG = 173
CLK_DAC_SET = 176
SET_TPC_TABLE = 177
SET_TPC_CALIB = 178
SET_TPC_POINT = 179
SET_FN_PLL_CALIB = 182
SET_LO_CALIB = 183
GET_ANOKI_PWR = 184
GET_ANOKI_TEMP = 185
GET_VER_STATUS = 61
POLYGON_SEARCH_UPDATE = 55
WRITE_ENABLE_STATUS = 91
# ------------END OF OPCODE------------------

# ---------MODEM TYPES-----------------------
MOD_BPSK = 0
MOD_OQPSK = 1
MOD_QPSK = 2
MOD_PI_4_QPSK = 3
# -------------------------------------------

# ---------GPS MSG TYPES-----------------------
GPS_MSG_UNDEFINED = 0
GPS_MSG_GGA = 1
GPS_MSG_GSV = 2
GPS_MSG_LAST = 3
# -------------------------------------------

# ------------------Constants-------------------

sizeOfYawCoardinates = 400;
y_axisOfYawCoardCenter = 250;
x_axisOfYawCoardCenter = 255;
radiusOfYawCoardinates = sizeOfYawCoardinates / 2;

pitch_x_start = 0;
pitch_x_end = 150;
length_line = 202;
sat_x_start = 255;
sat_y_start = 250;

x_start_pitch = 50;
x_stop_pitch = 50;
y_start_pitch = 452;
y_stop_pitch = 452;
earthRadius = 6371000;  ## 6, 371

# ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** **

# ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** **

MODEM_OSC_FREQUENCY = 40;
MHZ = 1000000.00;
GHZ = 1000000000.00;
PREAMBLE = 0xDEADBEEF;
RX_CATALINA_SAMPLE_RATE = 40.0;

INT_LOW = 0x200;
INT_HIGH = 0x201;
FRAC_LOW = 0x202;
FRAC_MID = 0x203;
FRAC_HIGH = 0x204;
MOD_LOW = 0x208;
MOD_MID = 0x209;
MOD_HIGH = 0x20A;
LMX2594_FRAC_LOW = 0x2B;
LMX2594_FRAC_HIGH = 0x2A;
LMX2594_MODE_LOW = 0x27;
LMX2594_MODE_HIGH = 0x26;
LMX2594_INT_LOW = 0x24;
LMX2594_INT_HIGH = 0x22;
MT_IF_RX = 1400000000;  ## 1.4
MT_PLL_OUT = 13000000000;  ## 13

# ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** **

# ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** **
DateEn = 0x80000000;
TimeEn = 0x40000000;
Ebn0En = 0x20000000;
RemEbn0En = 0x10000000;
FreqEstEn = 0x08000000;
ModemSyncEn = 0x04000000;
GoodPackEn = 0x02000000;
CrcErrPackEn = 0x01000000;
DropPackEn = 0x00800000;
AppEvenEn = 0x00400000;
BruttoThrEn = 0x00200000;
VoiceThrEn = 0x00100000;
SipThr0En = 0x00080000;
ChatThrEn = 0x00040000;
RegEventEn = 0x00020000;
TrackStatEn = 0x00010000;
IntYawEn = 0x00008000;
IntPitchEn = 0x00004000;
IntRollEn = 0x00002000;
ExtYawEn = 0x00001000;
ExtPitchEn = 0x00000800;
ExtRollEn = 0x00000400;
GpsLatEn = 0x00000200;
GpsLonEn = 0x00000100;
GpsAltEn = 0x00000080;
VerAngEn = 0x00000040;
HorAngEn = 0x00000020;
AntPitchEn = 0x00000010;
AntAzEn = 0x00000008;
rssiAzOffsetEn = 0x00000004;
rssiElOffsetEn = 0x00000002;
northOffsetEn = 0x00000001;
batteryRepEn = 0x100000000;
DEFAULT_COLUMNS = 0x1ffbfffff;  ## 0xFFBCE000;
MOBILE_TERMNAL = 1;
HUB = 2;
WRITE = 0;
READ = 1;
TX_SPI_WRITE = 0;
TX_SPI_READ = 1;
RX_SPI_WRITE = 2;
RX_SPI_READ = 3;
SPI_READ_ALL = 2;
SPI_REG_AMOUNT = 65;

# TPC values:
TPC_VEC = [  # Modem 0x71 / PIC 0x4
    [0x246f, 0x708],
    [0x2071, 0x708],
    [0x1ce3, 0x708],
    [0x19b9, 0x708],
    [0x16e8, 0x708],
    [0x1466, 0x708],
    [0x122a, 0x708],
    [0x122a, 0x6b5],
    [0x122a, 0x6aa],
    [0x122a, 0x658],
    [0x122a, 0x5EE],
    [0x122a, 0x5C6],
    [0x122a, 0x59F],
    [0x122a, 0x580],
    [0x122a, 0x561],
    [0x122a, 0x548],
    [0x122a, 0x530],
    [0x122a, 0x517],
    [0x122a, 0x4fe],
    [0x122a, 0x4e1],
    [0x122a, 0x4c6],
    [0x122a, 0x4ac],
    [0x122a, 0x48e],
    [0x122a, 0x471],
    [0x122a, 0x450],
    [0x122a, 0x433],
    [0x122a, 0x411],
    [0x122a, 0x3f2],
    [0x122a, 0x3da],
    [0x122a, 0x3bd],
    [0x122a, 0x3a2],
    [0x122a, 0x38e],
    [0x122a, 0x37d],
    [0x122a, 0x36c],
    [0x122a, 0x353],
    [0x122a, 0x33d],
    [0x122a, 0x328],
    [0x122a, 0x30e],
    [0x122a, 0x2f1],
    [0x122a, 0x2d0],
    [0x122a, 0x2a4],
    [0x122a, 0x271],
    [0x122a, 0x230],
    [0x122a, 0x1de],
    [0x122a, 0x15d],
    [0x122a, 0x64],
    [0x102d, 0x64],
    [0xe67, 0x64],
    [0xcd3, 0x64],
    [0xb6b, 0x64],
    [0xa2b, 0x64],
    [0x90e, 0x64],
    [0x810, 0x64],
    [0x72e, 0x64],
    [0x665, 0x64],
    [0x52b, 0x64],
    [0x512, 0x64],
    [0x484, 0x64],
    [0x405, 0x64],
    [0x394, 0x64],
    [0x330, 0x64],
    [0x2d7, 0x64],
    [0x287, 0x64],
    [0x240, 0x64],
    [0x201, 0x64],
    [0x1c9, 0x64],
    [0x197, 0x64],
    [0x16a, 0x64],
    [0x142, 0x64],
    [0x11f, 0x64],
    [0x100, 0x64]]


TPC_VEC_KU = [  # Modem 0x71 / PIC 0x4 ALL CURRENTS ARE FOR 25 VOLTS VOLTAGE (in the future will be 15),tcxo , not tcxo
    [0x2DF3, 0x9EC], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 1.010A , I2 - 1.010A , sum= 2.02
    [0x28ea, 0x9EC], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 1.010A , I2 - 1.010A , sum= 2.02
    [0x246f, 0x9EC], # I1 - 0.794A , I2 - 0.796A , sum= 1.590 | I1 - 1.008A , I2 - 1.008A , sum= 2.016
    [0x2071, 0x9EC], # I1 - 0.795A , I2 - 0.794A , sum= 1.589 | I1 - 1.006A , I2 - 1.006A , sum= 2.012
    [0x1ce3, 0x9EC], # I1 - 0.795A , I2 - 0.794A , sum= 1.589 | I1 - 1.003A , I2 - 1.002A , sum= 2.005
    [0x19b9, 0x9EC], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.998A , I2 - 0.999A , sum= 1.997
    [0x16e8, 0x9EC], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 0.992A , I2 - 0.992A , sum= 1.984
    [0x1466, 0x9EC], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.984A , I2 - 0.984A , sum= 1.968
    [0x122a, 0x9EC], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 0.976A , I2 - 0.979A , sum= 1.955
    [0x122a, 0x884], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 0.963A , I2 - 0.963A , sum= 1.926
    [0x122a, 0x80C], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.945A , I2 - 0.945A , sum= 1.89
    [0x122a, 0x7D0], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.936A , I2 - 0.933A , sum= 1.869
    [0x122a, 0x794], # I1 - 0.795A , I2 - 0.795A , sum= 1.590 | I1 - 0.922A , I2 - 0.922A , sum= 1.844
    [0x122a, 0x758], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.909A , I2 - 0.909A , sum= 1.818
    [0x122a, 0x71C], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.896A , I2 - 0.896A , sum= 1.792
    [0x122a, 0x6E0], # I1 - 0.795A , I2 - 0.793A , sum= 1.588 | I1 - 0.885A , I2 - 0.885A , sum= 1.77
    [0x122a, 0x6A4], # I1 - 0.793A , I2 - 0.792A , sum= 1.585 | I1 - 0.875A , I2 - 0.875A , sum= 1.75
    [0x122a, 0x668], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.868A , I2 - 0.868A , sum= 1.736
    [0x122a, 0x62C], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.859A , I2 - 0.859A , sum= 1.718
    [0x122a, 0x5F0], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.851A , I2 - 0.851A , sum= 1.702
    [0x122a, 0x5B4], # I1 - 0.792A , I2 - 0.793A , sum= 1.585 | I1 - 0.845A , I2 - 0.845A , sum= 1.69
    [0x122a, 0x578], # I1 - 0.793A , I2 - 0.794A , sum= 1.587 | I1 - 0.839A , I2 - 0.839A , sum= 1.678
    [0x122a, 0x53C], # I1 - 0.798A , I2 - 0.798A , sum= 1.596 | I1 - 0.836A , I2 - 0.836A , sum= 1.672
    [0x122a, 0x500], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.829A , I2 - 0.830A , sum= 1.659
    [0x122a, 0x4C4], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.828A , I2 - 0.828A , sum= 1.656
    [0x122a, 0x488], # I1 - 0.793A , I2 - 0.792A , sum= 1.585 | I1 - 0.821A , I2 - 0.821A , sum= 1.642
    [0x122a, 0x44C], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.817A , I2 - 0.817A , sum= 1.634
    [0x122a, 0x410], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 0.814A , I2 - 0.814A , sum= 1.628
    [0x122a, 0x3D4], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.810A , I2 - 0.810A , sum= 1.62
    [0x122a, 0x398], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.807A , I2 - 0.807A , sum= 1.614
    [0x122a, 0x35c], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.807A , I2 - 0.807A , sum= 1.614
    [0x122a, 0x30c], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.804A , I2 - 0.804A , sum= 1.608
    [0x122a, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.803A , I2 - 0.803A , sum= 1.606
    [0x102d, 0x2a8], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.806A , I2 - 0.802A , sum= 1.608
    [0xe67, 0x2a8], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.800A , I2 - 0.801A , sum= 1.601
    [0xcd3, 0x2a8], # I1 - 0.794A , I2 - 0.792A , sum= 1.586 | I1 - 0.800A , I2 - 0.800A , sum= 1.6
    [0xb6b, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.798A , I2 - 0.798A , sum= 1.596
    [0xa2b, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.797A , I2 - 0.797A , sum= 1.594
    [0x90e, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.797A , I2 - 0.797A , sum= 1.594
    [0x810, 0x2a8], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.797A , I2 - 0.797A , sum= 1.594
    [0x72e, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.796A , I2 - 0.796A , sum= 1.592
    [0x665, 0x2a8], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 0.796A , I2 - 0.796A , sum= 1.592
    [0x5b2, 0x2a8], # I1 - 0.793A , I2 - 0.793A , sum= 1.586 | I1 - 0.797A , I2 - 0.797A , sum= 1.594
    [0x512, 0x2a8], # I1 - 0.795A , I2 - 0.795A , sum= 1.590 | I1 - 0.798A , I2 - 0.798A , sum= 1.596
    [0x484, 0x2a8], # I1 - 0.791A , I2 - 0.792A , sum= 1.583 | I1 - 0.796A , I2 - 0.796A , sum= 1.592
    [0x405, 0x2a8], # I1 - 0.792A , I2 - 0.794A , sum= 1.586 | I1 - 0.798A , I2 - 0.798A , sum= 1.596
    [0x394, 0x2a8], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 0.796A , I2 - 0.796A , sum= 1.592
    [0x330, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.795A , I2 - 0.795A , sum= 1.59
    [0x2d7, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.800A , I2 - 0.802A , sum= 1.602
    [0x287, 0x2a8], # I1 - 0.794A , I2 - 0.794A , sum= 1.588 | I1 - 0.796A , I2 - 0.796A , sum= 1.592
    [0x240, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.797A , I2 - 0.797A , sum= 1.594
    [0x201, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.795A , I2 - 0.795A , sum= 1.59
    [0x1c9, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.796A , I2 - 0.795A , sum= 1.591
    [0x197, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.796A , I2 - 0.796A , sum= 1.592
    [0x16a, 0x2a8], # I1 - 0.791A , I2 - 0.792A , sum= 1.583 | I1 - 0.797A , I2 - 0.797A , sum= 1.594
    [0x142, 0x2a8], # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.795A , I2 - 0.795A , sum= 1.59
    [0x11f, 0x2a8]  # I1 - 0.792A , I2 - 0.792A , sum= 1.584 | I1 - 0.796A , I2 - 0.795A , sum= 1.591
]


TPC_VEC_KU_STATIC = [  # Modem 0x71 / PIC 0x4 ALL CURRENTS ARE FOR 25 VOLTS VOLTAGE, white POE tcxo, white POE not tcxo
    [0x1dc4, 0x950], # I1 - 0.717A , I2 - 0.717A , sum= 1.434 | I1 - 0.879A , I2 - 0.879A , sum= 1.758
    [0x193c, 0x8d4], # I1 - 0.716A , I2 - 0.716A , sum= 1.432 | I1 - 0.857A , I2 - 0.857A , sum= 1.714
    [0x1653, 0x889], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.825A , I2 - 0.825A , sum= 1.65
    [0x143c, 0x84d], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.799A , I2 - 0.799A , sum= 1.598
    [0x12a2, 0x820], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.776A , I2 - 0.776A , sum= 1.552
    [0x113a, 0x7f3], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.756A , I2 - 0.756A , sum= 1.512
    [0x100e, 0x7c6], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.734A , I2 - 0.734A , sum= 1.468
    [0xf00, 0x799], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.727A , I2 - 0.727A , sum= 1.454
    [0xe0b, 0x76c], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.719A , I2 - 0.719A , sum= 1.438
    [0xd2f, 0x73f], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.717A , I2 - 0.717A , sum= 1.434
    [0xc67, 0x712], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.717A , I2 - 0.717A , sum= 1.434
    [0xbae, 0x6e5], # I1 - 0.715A , I2 - 0.715A , sum= 1.43 | I1 - 0.717A , I2 - 0.717A , sum= 1.434
    [0xafa, 0x6c7], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.719A , I2 - 0.719A , sum= 1.438
    [0xa5a, 0x69a], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x9c4, 0x66d], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x933, 0x640], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.717A , I2 - 0.717A , sum= 1.434
    [0x8b1, 0x613], # I1 - 0.717A , I2 - 0.717A , sum= 1.434 | I1 - 0.722A , I2 - 0.722A , sum= 1.444
    [0x834, 0x604], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.719A , I2 - 0.719A , sum= 1.438
    [0x7bc, 0x5e6], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.720A , I2 - 0.720A , sum= 1.44
    [0x74e, 0x5b9], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.719A , I2 - 0.719A , sum= 1.438
    [0x6e5, 0x58c], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.716A , I2 - 0.719A , sum= 1.435
    [0x681, 0x55a], # I1 - 0.718A , I2 - 0.718A , sum= 1.436 | I1 - 0.717A , I2 - 0.717A , sum= 1.434
    [0x622, 0x52d], # I1 - 0.717A , I2 - 0.717A , sum= 1.434 | I1 - 0.719A , I2 - 0.719A , sum= 1.438
    [0x5c8, 0x4f1], # I1 - 0.718A , I2 - 0.718A , sum= 1.436 | I1 - 0.719A , I2 - 0.717A , sum= 1.436
    [0x578, 0x4c4], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.717A , I2 - 0.717A , sum= 1.434
    [0x52d, 0x497], # I1 - 0.715A , I2 - 0.713A , sum= 1.428 | I1 - 0.716A , I2 - 0.717A , sum= 1.433
    [0x4e7, 0x46a], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x4a1, 0x43d], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.718A , I2 - 0.719A , sum= 1.437
    [0x460, 0x410], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.719A , I2 - 0.719A , sum= 1.438
    [0x41f, 0x3e3], # I1 - 0.715A , I2 - 0.714A , sum= 1.429 | I1 - 0.720A , I2 - 0.716A , sum= 1.436
    [0x3e8, 0x3b6], # I1 - 0.714A , I2 - 0.717A , sum= 1.431 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x3b1, 0x389], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x37a, 0x35c], # I1 - 0.713A , I2 - 0.713A , sum= 1.426 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x348, 0x32f], # I1 - 0.714A , I2 - 0.714A , sum= 1.428 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x31b, 0x302], # I1 - 0.718A , I2 - 0.718A , sum= 1.436 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x2ee, 0x2c6], # I1 - 0.720A , I2 - 0.720A , sum= 1.44 | I1 - 0.716A , I2 - 0.716A , sum= 1.432
    [0x2c6, 0x28a] # I1 - 0.718A , I2 - 0.717A , sum= 1.435 | I1 - 0.716A , I2 - 0.715A , sum= 1.431
]


TPC_VEC_KA = [  # Modem 0x71 / PIC 0x4 ALL CURRENTS ARE FOR 25 VOLTS VOLTAGE (in the future will be 15), not tcxo , tcxo
    [0x24EF, 0x5dc], #
    [0x1ec8, 0x5b9], #
    [0x17c0, 0x59b], #
    [0x1473, 0x57d], #
    [0x125c, 0x55a], #
    [0x10c7, 0x53c], #
    [0xf96, 0x51e], #
    [0xe9c, 0x500], #
    [0xd8e, 0x4e2], #
    [0xcd5, 0x4c4], #
    [0xc2b, 0x4b5], #
    [0xb90, 0x4a6], #
    [0xaff, 0x497], #
    [0xa7d, 0x488], #
    [0xa00, 0x479], #
    [0x992, 0x46a], #
    [0x929, 0x45b], #
    [0x8c5, 0x45b], #
    [0x86b, 0x44c], #
    [0x86b, 0x43d], #
    [0x811, 0x42e], #
    [0x7bc, 0x424], #
    [0x76c, 0x410], #
    [0x721, 0x3f2], #
    [0x6d6, 0x3d4], #
    [0x690, 0x3b6], #
    [0x64a, 0x398], #
    [0x604, 0x37a], #
    [0x5c3, 0x35c], #
    [0x582, 0x352], #
    [0x546, 0x33e], #
    [0x50f, 0x32f], #
    [0x4d3, 0x311], #
    [0x4a1, 0x2f3], #
    [0x46a, 0x2d5], #
    [0x438, 0x2b7], #
    [0x406, 0x299], #
    [0x3d9, 0x27b], #
    [0x3ac, 0x24e], #
    [0x384, 0x221], #
    [0x35c, 0x1f4], #
    [0x334, 0x1d1], #
    [0x311, 0x19a], #
    [0x2ee, 0x168], #
    [0x2cb, 0x122], #
    [0x28f, 0xd7], #
    [0x271, 0x1], #
]


TPC_VEC_KA_STATIC = [  # Modem 0x71 / PIC 0x4 ALL CURRENTS ARE FOR 25 VOLTS VOLTAGE
    [0x1500,0x950], #
    [0x1483,0x914], #
    [0x1406,0x8D8], #
    [0x1389,0x89C], #
    [0x130C,0x860], #
    [0x128F,0x824], #
    [0x1212,0x7E8], #
    [0x1195,0x7AC], #
    [0x1118,0x770], #
    [0x109B,0x734], #
    [0x101E,0x6F8], #
    [0xFA1,0x6BC], #
    [0xF24,0x680], #
    [0xEA7,0x644], #
    [0xE2A,0x608], #
    [0xDAD,0x5CC], #
    [0xD30,0x590], #
    [0xCB3,0x554], #
    [0xC36,0x518], #
    [0xBB9,0x4DC], #
    [0xB3C,0x4A0], #
    [0xABF,0x464], #
    [0xA42,0x428], #
    [0x9C5,0x3EC], #
    [0x948,0x3B0], #
    [0x8CB,0x374], #
    [0x84E,0x338], #
    [0x7D1,0x2FC], #
    [0x754,0x2C0], #
    [0x6D7,0x284], #
    [0x65A,0x248], #
    [0x5DD,0x20C], #
    [0x560,0x1D0], #
    [0x4E3,0x194], #
    [0x466,0x158], #
    [0x3E9,0x11C], #
]
# ====================END OF CONSTANTS======================


if __name__ == "__main__":
    print(len(TPC_VEC))
    print(len(TPC_VEC_KU))
    a = [-23.767997741699205, -0.8488922119140909, -0.8158340454100994, 0.03302001953119316, -1.6767044067382955,
         -1.2234344482422017, -1.3232574462890057, -1.3422470092774006, -1.4550018310547017, -1.4352874755858949,
         -1.517593383789098, -1.4338722229002983, -1.3307495117187997, -1.5419387817383026, -1.5431556701660014,
         -1.0098953247069957, -1.4773788452149006, -0.9005355834961009, -0.852794647216804, -1.1286773681639986,
         -1.1570816040038991, -1.0809402465821023, -1.017147064208899, -1.5333709716796946, -1.5955734252930043,
         -1.2077064514160014, -1.6487121582030966, -1.7811851501464986, -1.3856353759766051, -1.4234809875487997,
         -1.8266944885253977, -1.1962318420410014, -0.9705963134766051, -0.8486747741698935, -0.8032646179198935,
         -0.7899017333985086, -0.7536449432372905, -0.15893936157220878, -0.06762123107910156, -0.015470504760799031,
         0.01667594909670811, 0.013690948486299703, -0.001485824584904094, -0.00954246521000357, -0.6731414794922017,
         -0.6068611145018963, -0.550174713134794, -0.4698772430420064, -0.425722122192397, -0.35002708435060015]
    print(len(a))

