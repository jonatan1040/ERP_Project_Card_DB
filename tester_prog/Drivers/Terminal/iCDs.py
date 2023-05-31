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

TPC_VEC_KU = [  # Modem 0x71 / PIC 0x4 ALL CURRENTS ARE FOR 25 VOLTS VOLTAGE
    [0x2DF3, 0x9EC], # I1 - 1.050A , I2 - 1.050A , sum= 2.1
    [0x28ea, 0x9EC], # I1 - 1.050A , I2 - 1.050A , sum= 2.1
    [0x246f, 0x9EC], # I1 - 1.047A , I2 - 1.047A , sum= 2.094
    [0x2071, 0x9EC], # I1 - 1.042A , I2 - 1.045A , sum= 2.0869999999999997
    [0x1ce3, 0x9EC], # I1 - 1.040A , I2 - 1.038A , sum= 2.0780000000000003
    [0x19b9, 0x9EC], # I1 - 1.034A , I2 - 1.034A , sum= 2.068
    [0x16e8, 0x9EC], # I1 - 1.029A , I2 - 1.029A , sum= 2.058
    [0x1466, 0x9EC], # I1 - 1.024A , I2 - 1.023A , sum= 2.0469999999999997
    [0x122a, 0x9EC], # I1 - 1.015A , I2 - 1.015A , sum= 2.03
    [0x122a, 0x884], # I1 - 1.004A , I2 - 1.004A , sum= 2.008
    [0x122a, 0x80C], # I1 - 0.992A , I2 - 0.992A , sum= 1.984
    [0x122a, 0x7D0], # I1 - 0.982A , I2 - 0.982A , sum= 1.964
    [0x122a, 0x794], # I1 - 0.972A , I2 - 0.972A , sum= 1.944
    [0x122a, 0x758], # I1 - 0.963A , I2 - 0.963A , sum= 1.926
    [0x122a, 0x71C], # I1 - 0.951A , I2 - 0.951A , sum= 1.902
    [0x122a, 0x6E0], # I1 - 0.939A , I2 - 0.939A , sum= 1.878
    [0x122a, 0x6A4], # I1 - 0.930A , I2 - 0.930A , sum= 1.86
    [0x122a, 0x668], # I1 - 0.917A , I2 - 0.917A , sum= 1.834
    [0x122a, 0x62C], # I1 - 0.909A , I2 - 0.908A , sum= 1.8170000000000002
    [0x122a, 0x5F0], # I1 - 0.898A , I2 - 0.898A , sum= 1.796
    [0x122a, 0x5B4], # I1 - 0.889A , I2 - 0.889A , sum= 1.778
    [0x122a, 0x578], # I1 - 0.880A , I2 - 0.880A , sum= 1.76
    [0x122a, 0x53C], # I1 - 0.873A , I2 - 0.873A , sum= 1.746
    [0x122a, 0x500], # I1 - 0.867A , I2 - 0.867A , sum= 1.734
    [0x122a, 0x4C4], # I1 - 0.859A , I2 - 0.859A , sum= 1.718
    [0x122a, 0x488], # I1 - 0.855A , I2 - 0.855A , sum= 1.71
    [0x122a, 0x44C], # I1 - 0.847A , I2 - 0.847A , sum= 1.694
    [0x122a, 0x410], # I1 - 0.843A , I2 - 0.843A , sum= 1.686
    [0x122a, 0x3D4], # I1 - 0.839A , I2 - 0.839A , sum= 1.678
    [0x122a, 0x398], # I1 - 0.835A , I2 - 0.835A , sum= 1.67
    [0x122a, 0x35c], # 30 I1 - 0.832A , I2 - 0.833A , sum= 1.665
    [0x122a, 0x30c], # I1 - 0.836A , I2 - 0.836A , sum= 1.672
    [0x122a, 0x2a8], # I1 - 0.835A , I2 - 0.835A , sum= 1.67
    [0x102d, 0x2a8], # I1 - 0.832A , I2 - 0.832A , sum= 1.664
    [0xe67, 0x2a8], # I1 - 0.831A , I2 - 0.831A , sum= 1.662
    [0xcd3, 0x2a8], # I1 - 0.830A , I2 - 0.829A , sum= 1.6589999999999998
    [0xb6b, 0x2a8], # I1 - 0.829A , I2 - 0.829A , sum= 1.658
    [0xa2b, 0x2a8], # I1 - 0.828A , I2 - 0.828A , sum= 1.656
    [0x90e, 0x2a8], # I1 - 0.828A , I2 - 0.828A , sum= 1.656
    [0x810, 0x2a8], # I1 - 0.827A , I2 - 0.827A , sum= 1.654
    [0x72e, 0x2a8], # I1 - 0.828A , I2 - 0.828A , sum= 1.656
    [0x665, 0x2a8], # I1 - 0.829A , I2 - 0.829A , sum= 1.658
    [0x5b2, 0x2a8], # I1 - 0.827A , I2 - 0.827A , sum= 1.654
    [0x512, 0x2a8], # I1 - 0.827A , I2 - 0.827A , sum= 1.654
    [0x484, 0x2a8], # I1 - 0.826A , I2 - 0.826A , sum= 1.652
    [0x405, 0x2a8], # I1 - 0.828A , I2 - 0.829A , sum= 1.657
    [0x394, 0x2a8], # I1 - 0.826A , I2 - 0.826A , sum= 1.652
    [0x330, 0x2a8], # I1 - 0.828A , I2 - 0.828A , sum= 1.656
    [0x2d7, 0x2a8], # I1 - 0.826A , I2 - 0.826A , sum= 1.652
    [0x287, 0x2a8], # I1 - 0.826A , I2 - 0.827A , sum= 1.653
    [0x240, 0x2a8], # I1 - 0.827A , I2 - 0.827A , sum= 1.654
    [0x201, 0x2a8], # I1 - 0.828A , I2 - 0.828A , sum= 1.656
    [0x1c9, 0x2a8], # I1 - 0.826A , I2 - 0.826A , sum= 1.652
    [0x197, 0x2a8], # I1 - 0.831A , I2 - 0.826A , sum= 1.657
    [0x16a, 0x2a8], # I1 - 0.826A , I2 - 0.826A , sum= 1.652
    [0x142, 0x2a8], # I1 - 0.826A , I2 - 0.826A , sum= 1.652
    [0x11f, 0x2a8] # I1 - 0.826A , I2 - 0.826A , sum= 1.652
]


TPC_VEC_KU_STATIC = [  # Modem 0x71 / PIC 0x4 ALL CURRENTS ARE FOR 25 VOLTS VOLTAGE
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


TPC_VEC_KA = [  # Modem 0x71 / PIC 0x4 ALL CURRENTS ARE FOR  VOLTS VOLTAGE
    [0x2DF3, 0x9EC], #
    [0x28ea, 0x9EC], #
    [0x246f, 0x9EC], #
    [0x2071, 0x9EC], #
    [0x1ce3, 0x9EC], #
    [0x19b9, 0x9EC], #
    [0x16e8, 0x9EC], #
    [0x1466, 0x9EC], #
    [0x122a, 0x9EC], #
    [0x122a, 0x884], #
    [0x122a, 0x80C], #
    [0x122a, 0x7D0], #
    [0x122a, 0x794], #
    [0x122a, 0x758], #
    [0x122a, 0x71C], #
    [0x122a, 0x6E0], #
    [0x122a, 0x6A4], #
    [0x122a, 0x668], #
    [0x122a, 0x62C], #
    [0x122a, 0x5F0], #
    [0x122a, 0x5B4], #
    [0x122a, 0x578], #
    [0x122a, 0x53C], #
    [0x122a, 0x500], #
    [0x122a, 0x4C4], #
    [0x122a, 0x488], #
    [0x122a, 0x44C], #
    [0x122a, 0x410], #
    [0x122a, 0x3D4], #
    [0x122a, 0x398], #
    [0x122a, 0x35c], #
    [0x122a, 0x30c], #
    [0x122a, 0x2a8], #
    [0x102d, 0x2a8], #
    [0xe67, 0x2a8], #
    [0xcd3, 0x2a8], #
    [0xb6b, 0x2a8], #
    [0xa2b, 0x2a8], #
    [0x90e, 0x2a8], #
    [0x810, 0x2a8], #
    [0x72e, 0x2a8], #
    [0x665, 0x2a8], #
    [0x5b2, 0x2a8], #
    [0x512, 0x2a8], #
    [0x484, 0x2a8], #
    [0x405, 0x2a8], #
    [0x394, 0x2a8], #
    [0x330, 0x2a8], #
    [0x287, 0x2a8], #
    [0x240, 0x2a8], #
    [0x201, 0x2a8], #
    [0x1c9, 0x2a8], #
    [0x197, 0x2a8], #
    [0x16a, 0x2a8], #
    [0x142, 0x2a8], #
    [0x11f, 0x2a8] #
]


TPC_VEC_KA_STATIC = [  # Modem 0x71 / PIC 0x4 ALL CURRENTS ARE FOR  VOLTS VOLTAGE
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
