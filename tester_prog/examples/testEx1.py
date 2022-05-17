from Tests.commFunctions import *


change_tx_state(2)
open_Tx_pic() # only for static uut
gap_between_tx_cal()
# calib to default -> off
turn_tpc_calib(0)
turn_lo_calib(1)


set_cw()
set_i_q(4000, 0)

print("Done.")