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
TPC_VEC_KU_DYNAMIC = [
    [0x2DF3, 0x9EC],
    [0x28ea, 0x9EC],
    [0x246f, 0x9EC],
    [0x2071, 0x9EC],
    [0x1ce3, 0x9EC],
    [0x19b9, 0x9EC],
    [0x16e8, 0x9EC],
    [0x1466, 0x9EC],
    [0x122a, 0x9EC],
    [0x122a, 0x884],
    [0x122a, 0x80C],
    [0x122a, 0x7D0],
    [0x122a, 0x794],
    [0x122a, 0x758],
    [0x122a, 0x71C],
    [0x122a, 0x6E0],
    [0x122a, 0x6A4],
    [0x122a, 0x668],
    [0x122a, 0x62C],
    [0x122a, 0x5F0],
    [0x122a, 0x5B4],
    [0x122a, 0x578],
    [0x122a, 0x53C],
    [0x122a, 0x500],
    [0x122a, 0x4C4],
    [0x122a, 0x488],
    [0x122a, 0x44C],
    [0x122a, 0x410],
    [0x122a, 0x3D4],
    [0x122a, 0x398],
    [0x122a, 0x35c],
    [0x122a, 0x30c],
    [0x122a, 0x2a8],
    [0x102d, 0x2a8],
    [0xe67, 0x2a8],
    [0xcd3, 0x2a8],
    [0xb6b, 0x2a8],
    [0xa2b, 0x2a8],
    [0x90e, 0x2a8],
    [0x810, 0x2a8],
    [0x72e, 0x2a8],
    [0x665, 0x2a8],
    [0x5b2, 0x2a8],
    [0x512, 0x2a8],
    [0x484, 0x2a8],
    [0x405, 0x2a8],
    [0x394, 0x2a8],
    [0x330, 0x2a8],
    [0x2d7, 0x2a8],
    [0x287, 0x2a8],
    [0x240, 0x2a8],
    [0x201, 0x2a8],
    [0x1c9, 0x2a8],
    [0x197, 0x2a8],
    [0x16a, 0x2a8],
    [0x142, 0x2a8],
    [0x11f, 0x2a8]
]


TPC_VEC_KU_STATIC = [
    [0x2f84,0x9ec],
    [0x2cdb,0x9cf],
    [0x2a59,0x92d],
    [0x1c76,0x92d],
    [0x2825,0x8f8],
    [0x158e,0x8cf],
    [0x1370,0x88c],
    [0x11b6,0x864],
    [0x1075,0x82e],
    [0xf47, 0x813],
    [0xe1a, 0x813],
    [0xd29, 0x7f8],
    [0xb97, 0x7f8],
    [0xace, 0x7d0],
    [0x98d, 0x7d0],
    [0x8ec, 0x79a],
    [0x874, 0x780],
    [0x7e7, 0x757],
    [0x75b, 0x72f],
    [0x6e2, 0x707],
    [0x67e, 0x6ec],
    [0x619, 0x6c4],
    [0x5b5, 0x69b],
    [0x564, 0x673],
    [0x514, 0x64b],
    [0x4c4, 0x630],
    [0x473, 0x608],
    [0x437, 0x5d2],
    [0x3fb, 0x5b7],
    [0x3bf, 0x58f],
    [0x382, 0x566],
    [0x346, 0x531],
    [0x31e, 0x516],
    [0x2e2, 0x4ed],
    [0x2b9, 0x4b8],
    [0x291, 0x48f],
    [0x269, 0x475],
    [0x241, 0x43f],
    [0x219, 0x409],
    [0x1f1, 0x3d3],
    [0x1c8, 0x3b9],
    [0x1b4, 0x390],
    [0x18c, 0x35b],
    [0x164, 0x332],
    [0x150, 0x30a],
    [0x13c, 0x2c7],
    [0x128, 0x276],
    [0x100, 0x50]
]


TPC_VEC_KA_DYNAMIC = [
    [0x24EF, 0x5dc],
    [0x1ec8, 0x5b9],
    [0x17c0, 0x59b],
    [0x1473, 0x57d],
    [0x125c, 0x55a],
    [0x10c7, 0x53c],
    [0xf96, 0x51e],
    [0xe9c, 0x500],
    [0xd8e, 0x4e2],
    [0xcd5, 0x4c4],
    [0xc2b, 0x4b5],
    [0xb90, 0x4a6],
    [0xaff, 0x497],
    [0xa7d, 0x488],
    [0xa00, 0x479],
    [0x992, 0x46a],
    [0x929, 0x45b],
    [0x8c5, 0x45b],
    [0x86b, 0x44c],
    [0x86b, 0x43d],
    [0x811, 0x42e],
    [0x7bc, 0x424],
    [0x76c, 0x410],
    [0x721, 0x3f2],
    [0x6d6, 0x3d4],
    [0x690, 0x3b6],
    [0x64a, 0x398],
    [0x604, 0x37a],
    [0x5c3, 0x35c],
    [0x582, 0x352],
    [0x546, 0x33e],
    [0x50f, 0x32f],
    [0x4d3, 0x311],
    [0x4a1, 0x2f3],
    [0x46a, 0x2d5],
    [0x438, 0x2b7],
    [0x406, 0x299],
    [0x3d9, 0x27b],
    [0x3ac, 0x24e],
    [0x384, 0x221],
    [0x35c, 0x1f4],
    [0x334, 0x1d1],
    [0x311, 0x19a],
    [0x2ee, 0x168],
    [0x2cb, 0x122],
    [0x28f, 0xd7],
    [0x271, 0x1],
]


TPC_VEC_KA_STATIC = [
    [0x3EE8, 0x6B6],
    [0x343B, 0x69C],
    [0x24EF, 0x683],
    [0x1EC8, 0x66A],
    [0x17C0, 0x651],
    [0x1473, 0x637],
    [0x125C, 0x61E],
    [0x10C7, 0x605],
    [0xF96, 0x5DC],
    [0xE9C, 0x5B9],
    [0xD8E, 0x59B],
    [0xCD5, 0x57D],
    [0xC2B, 0x55A],
    [0xB90, 0x53C],
    [0xAFF, 0x51E],
    [0xA7D, 0x500],
    [0xA00, 0x4E2],
    [0x992, 0x4C4],
    [0x929, 0x4B5],
    [0x8C5, 0x4A6],
    [0x86B, 0x497],
    [0x86B, 0x488],
    [0x811, 0x479],
    [0x7BC, 0x46A],
    [0x76C, 0x45B],
    [0x721, 0x45B],
    [0x6D6, 0x44C],
    [0x690, 0x43D],
    [0x64A, 0x42E],
    [0x604, 0x424],
    [0x5C3, 0x410],
    [0x582, 0x3F2],
    [0x546, 0x3D4],
    [0x50F, 0x3B6],
    [0x4D3, 0x398],
    [0x4A1, 0x37A],
    [0x46A, 0x35C],
    [0x438, 0x352],
    [0x406, 0x33E],
    [0x3D9, 0x32F],
    [0x3AC, 0x311],
    [0x384, 0x2F3],
    [0x35C, 0x2D5],
    [0x334, 0x2B7],
    [0x311, 0x299],
    [0x2EE, 0x27B],
    [0x2CB, 0x24E],
    [0x28F, 0x221],
    [0x271, 0x1F4],
    [0x271, 0x1D1],
    [0x271, 0x19A],
    [0x271, 0x168],
    [0x271, 0x122],
    [0x271, 0xD7],
    [0x271, 0x1]
]
# ====================END OF CONSTANTS======================


if __name__ == "__main__":
    print(len(TPC_VEC_KU_DYNAMIC))
    print(len(TPC_VEC_KU_DYNAMIC))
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

