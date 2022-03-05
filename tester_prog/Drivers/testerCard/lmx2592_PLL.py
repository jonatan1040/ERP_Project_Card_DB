'''
 * LMX2592_PLL.py
 *
 *  Created on: Sep 30, 2020
 *  Author: orenw
 *
'''
import time,serial

class ref_osc:
    input_freq_hz   = 40*1e6        # [5*1e6 ÷ 1400*1e6]
    doubler         = 2             # val = [1:2]       ; input[5*1e6 ÷ 200*1e6] ; output [10*1e6 ÷ 400*1e6]
    pre_div         = 1             # val = [1:1:128]   ; input[10*1e6 ÷ 1400*1e6] ; output [5*1e6 ÷ 700*1e6]
    mult            = 1             # val = [1:1:6]     ; input[40*1e6 ÷ 70*1e6] ; output [180*1e6 ÷ 250*1e6]
    post_div        = 1             # val = [1:1:128]   ; input[5*1e6 ÷ 250*1e6] ; output [0.25*1e6 ÷ 125*1e6]
    pfd_input_hz    = 0             #                   ; input[0.25*1e6 ÷ 400*1e6]
class vco:
    min_freq_hz     = 3550*1e6
    max_freq_hz     = 7100*1e6
    doubler         = 1
    doubler_reg     = 0x1e
class pll:
    min_freq_hz     = 20*1e6
    max_freq_hz     = 9800*1e6
    # ndiv = 30; osc doubler = 2 ; fnum=0 ; fden=1 ; vco doubler=1; N prescaler=2 ; fout = 4800MHz
    lmx_init     = [[  0x46,  0x45,  0x44,  0x40,  0x3E,  0x3D,  0x3B,  0x30,  0x2F,  0x2E,  0x2D,  0x2C,  0x2B,  0x2A,  0x29,  0x28,  0x27,  0x26,  0x25,  0x24,  0x23,  0x22,  0x21,  0x20,  0x1F,  0x1E,  0x1D,  0x1C,  0x19,  0x18,  0x17,  0x16,  0x14,  0x13,  0x0E,  0x0D,  0x0C,  0x0B,  0x0A,  0x09,  0x08,  0x07,  0x04,  0x02,  0x01,  0x00],
                    [0x0000,0x0000,0x0089,0x0177,0x0000,0x0001,0x0000,0x03FC,0x08CF,0x3CA3,0x0000,0x0000,0x0000,0x0000,0x0001,0x0000,0x8204,0x003C,0x4000,0x0011,0x021F,0xC3EA,0x2A0A,0x210A,0x0001,0x0034,0x0084,0x2924,0x0000,0x0509,0x8842,0x2300,0x012C,0x0965,0x3ff,0x4000,0x7001,0x0018,0x10D8,0x0B02,0x1084,0x28B2,0x1943,0x0500,0x0808,0x221C]]
    ndiv_reg        = 0x26
    fnum_msb_reg    = 0x2c
    fnum_lsb_reg    = 0x2d
    fden_msb_reg    = 0x28
    fden_lsb_reg    = 0x29
    N_PREscaler_reg = 0x25
    output_port_reg = 0x2e
    port_A          = 0x80
    port_B          = 0x40
    port_AB         = 0
    port_none       = 0xc0


def check_pfd_input_freq_valid():
    if (ref_osc.doubler < 1 or ref_osc.doubler > 2):
        print ('error !!! reference oscillator doubler setting beyond boundaries')
        return -1
    if (ref_osc.pre_div < 1 or ref_osc.pre_div > 128):
        print ('error !!! reference oscillator pre divider setting beyond boundaries')
        return -1
    if (ref_osc.mult < 1 or ref_osc.mult > 6):
        print ('error !!! reference oscillator multiplier setting beyond boundaries')
        return -1
    if (ref_osc.post_div < 1 or ref_osc.post_div > 128):
        print ('error !!! reference oscillator post divider setting beyond boundaries')
        return -1

    doubler_input_hz    = ref_osc.input_freq_hz                 # input[5*1e6 ÷ 200*1e6]
    doubler_output_hz   = doubler_input_hz * ref_osc.doubler    # output [10*1e6 ÷ 400*1e6]
    pre_div_input_hz    = doubler_output_hz                     # input[10*1e6 ÷ 1400*1e6]
    pre_div_output_hz   = pre_div_input_hz / ref_osc.pre_div    # output [5*1e6 ÷ 700*1e6]
    mult_input_hz       = pre_div_output_hz                     # input[40*1e6 ÷ 70*1e6]
    mult_output_hz      = mult_input_hz * ref_osc.mult          # output [180*1e6 ÷ 250*1e6]
    post_div_input_hz   = mult_output_hz                        # input[5*1e6 ÷ 250*1e6]
    post_div_output_hz  = post_div_input_hz / ref_osc.post_div  # output [0.25*1e6 ÷ 125*1e6]
    ref_osc.pfd_input_hz        = post_div_output_hz                    # input[0.25*1e6 ÷ 400*1e6]

    if (ref_osc.input_freq_hz<5*1e6 or ref_osc.input_freq_hz>1400*1e6):
        print (str(ref_osc.input_freq_hz) + ' reference oscillator frequency beyond boundaries 5 ÷ 1400MHz')
        return -1
    if (ref_osc.doubler != 1and (doubler_input_hz<5*1e6 or doubler_input_hz>200*1e6)):
        print ('error !!! ' + str(doubler_input_hz) + ' doubler input frequency beyond bounaries 5 ÷ 200MHz')
        return -1
    if (ref_osc.doubler != 1and (doubler_output_hz<10*1e6 or doubler_output_hz>400*1e6)):
        print(str('error !!! ' + doubler_output_hz) + ' doubler output frequency beyond bounaries 10 ÷ 400MHz')
        return -1
    if (ref_osc.pre_div!=1 and (pre_div_input_hz <10*1e6 or pre_div_input_hz>1400*1e6)):
        print('error !!! ' + str(pre_div_input_hz) + ' pre-divider input frequency beyond bounaries 10 ÷ 1400MHz')
        return -1
    if (ref_osc.pre_div!=1 and (pre_div_output_hz <5*1e6 or pre_div_output_hz>700*1e6)):
        print('error !!! ' + str(pre_div_output_hz) + ' pre-divider output frequency beyond bounaries 5 ÷ 700MHz')
        return -1
    if (ref_osc.mult!=1 and (mult_input_hz<40*1e6 or mult_input_hz>70*1e6)):
        print('error !!! ' + str(mult_input_hz) + ' multiplier input frequency beyond bounaries 40 ÷ 70MHz')
        return -1
    if (ref_osc.mult!=1 and (mult_output_hz<180*1e6 or mult_output_hz>250*1e6)):
        print('error !!! ' + str(mult_output_hz) + ' multiplier output frequency beyond bounaries 180 ÷ 250MHz')
        return -1
    if (ref_osc.post_div!=1 and (post_div_input_hz < 5 * 1e6 or post_div_input_hz > 250 * 1e6)):
        print('error !!! ' + str(post_div_input_hz) + ' post_div input frequency beyond bounaries 5 ÷ 250MHz')
        return -1
    if (ref_osc.post_div!=1 and (post_div_output_hz < 0.25 * 1e6 or post_div_output_hz > 125 * 1e6)):
        print('error !!! ' + str(post_div_output_hz) + ' post_div output frequency beyond bounaries 0.25 ÷ 125MHz')
        return -1
    if (ref_osc.pfd_input_hz < 0.25*1e6 or ref_osc.pfd_input_hz>400*1e6):
        print ('error !!! ' + str(ref_osc.pfd_input_hz)+' pfd input frequency beyond bounaries 0.25 ÷ 400MHz')
        return -1
    else:
        print('pfd input freq is correct and equals: ' + str(ref_osc.pfd_input_hz) + ' Hz')
def lmx2592_calc_freq(rfFreq):
    # Fvco = Fpd × PLL_N_PRE × (PLL_N + PLL_NUM / PLL_DEN)
    # Minimum output frequency step = Fpd × PLL_N_PRE / PLL_DEN / [Channel divider value]
    # The recommended sequence for changing frequencies is as follows:
    # 1. Set the new N divider value (write R38[12:1])
    # 2. Set the new PLL numerator (R45 and R44) and denominator (R41 and R40)
    # 3. Frequency calibrate (write R0[3] = 1)
    if (rfFreq == 0 or rfFreq>pll.max_freq_hz or rfFreq<vco.min_freq_hz):
        print('error !!! ' + str(rfFreq) + ' is not supported')
        return -1
    print('pfd input freq : ' + str(ref_osc.pfd_input_hz) + ' Hz')
    if (rfFreq>=vco.min_freq_hz and rfFreq<=vco.max_freq_hz):
        vco_doubler     = 1 # x1 or x2
        PLL_N_PREscaler = 2 # 2 or 4
    if (rfFreq>=vco.max_freq_hz and rfFreq<=pll.max_freq_hz):
        vco_doubler     = 2 # x1 or x2
        PLL_N_PREscaler = 4 # 2 or 4
        rfFreq = rfFreq/2
    TOTAL_Ndiv      = vco_doubler * rfFreq/(ref_osc.pfd_input_hz*PLL_N_PREscaler)
    int_Ndiv_val    = int(TOTAL_Ndiv)
    Fractional_Ndiv = TOTAL_Ndiv - int_Ndiv_val
    if (Fractional_Ndiv>0):
        [Fnum,Fden] = (Fractional_Ndiv).as_integer_ratio()
        if (Fden>=2**32):   # casting fraction to max resolution 32-bit
            Fnum = round((2**32-1)*Fnum/Fden)
            Fden = (2**32-1)
        fnum_msb_val = Fnum>>16
        fnum_lsb_val = Fnum & 0xffff
        fden_msb_val = Fden>>16
        fden_lsb_val = Fden & 0xffff
    else :
        Fnum = 0
        Fden = 1
        fnum_msb_val = 0
        fnum_lsb_val = Fnum
        fden_msb_val = 0
        fden_lsb_val = Fden
        #
    print('integer divider : ' + str(int_Ndiv_val) + ' [dec] ,reg0x26_bits[1:12] : '+ str(hex(int_Ndiv_val)) )
    print('numerator       : ' + str(Fnum) + ' [dec] ,' + str(hex(Fnum)) + ' [hex] ,reg 0x2c fnum_msb : ' + str(hex(fnum_msb_val)) + ',reg 0x2d fnum_lsb : ' + hex(fnum_lsb_val))
    print('denumerator     : ' + str(Fden) + ' [dec] ,' + str(hex(Fden)) + ' [hex] ,reg 0x28 fden_msb : ' + str(hex(fden_msb_val)) + ',reg 0x29 fden_lsb : ' + hex(fden_lsb_val))
    print('Actual frequency to lock is : ' + str(ref_osc.pfd_input_hz * PLL_N_PREscaler * (int_Ndiv_val + Fnum / Fden)))
    return int_Ndiv_val,fnum_msb_val,fnum_lsb_val,fden_msb_val,fden_lsb_val,vco_doubler,PLL_N_PREscaler
def lmx2592_set_Ndiv(ndiv):
    for i in range (len(pll.lmx_init[0])):
        if (pll.lmx_init[0][i] == pll.ndiv_reg):
            pll.lmx_init[1][i] = (pll.lmx_init[1][i] & 0xe001) + ndiv<<1
            print('Ndiv of ' + str(ndiv) + ' was updated in reg ' + str(hex(pll.lmx_init[0][i])) + ' to : ' + str(hex(pll.lmx_init[1][i])))
def lmx2592_set_frac(fnum_msb_val,fnum_lsb_val,fden_msb_val,fden_lsb_val):
    for i in range (len(pll.lmx_init[0])):
        if (pll.lmx_init[0][i] == pll.fnum_msb_reg):
            pll.lmx_init[1][i] = fnum_msb_val
        if (pll.lmx_init[0][i] == pll.fnum_lsb_reg):
            pll.lmx_init[1][i] = fnum_lsb_val
        if (pll.lmx_init[0][i] == pll.fden_msb_reg):
            pll.lmx_init[1][i] = fden_msb_val
        if (pll.lmx_init[0][i] == pll.fden_lsb_reg):
            pll.lmx_init[1][i] = fden_lsb_val
def lmx2592_set_vco_doubler(vco_doubler):
    for i in range (len(pll.lmx_init[0])):
        if (pll.lmx_init[0][i] == vco.doubler_reg):
            pll.lmx_init[1][i] = (pll.lmx_init[1][i] & 0xfffe) + (vco_doubler-1)
def lmx2592_set_pre_n(PLL_N_PREscaler):
    for i in range (len(pll.lmx_init[0])):
        if (pll.lmx_init[0][i] == pll.N_PREscaler_reg):
            pll.lmx_init[1][i] = (pll.lmx_init[1][i] & 0xefff) + 0x1000*int(PLL_N_PREscaler/2-1)
def lmx2592_set_ouput_port(port):
    for i in range (len(pll.lmx_init[0])):
        if (pll.lmx_init[0][i] == pll.output_port_reg):
            pll.lmx_init[1][i] = (pll.lmx_init[1][i] & 0xeff3f) + port

def lmx2592_string_to_send (rfFreqHz,port):
    check_pfd_input_freq_valid()
    [int_Ndiv_val, fnum_msb_val, fnum_lsb_val, fden_msb_val, fden_lsb_val, vco_doubler,
     PLL_N_PREscaler] = lmx2592_calc_freq(rfFreqHz)
    lmx2592_set_vco_doubler(vco_doubler)
    lmx2592_set_pre_n(PLL_N_PREscaler)
    lmx2592_set_Ndiv(ndiv=int_Ndiv_val)
    lmx2592_set_frac(fnum_msb_val, fnum_lsb_val, fden_msb_val, fden_lsb_val)
    lmx2592_set_ouput_port(port)
    lmx2592_to_send = []
    # generate string to send
    for i in range (len(pll.lmx_init[0])):
        reg = str(hex(pll.lmx_init[0][i]))
        reg_no_0x = reg[2:]
        while len(reg_no_0x)<2:
            reg_no_0x = '0'+reg_no_0x
        val = str(hex(pll.lmx_init[1][i]))
        val_no_0x = val[2:]
        while len(val_no_0x)<4:
            val_no_0x = '0'+val_no_0x
        lmx2592_to_send.append (reg_no_0x+val_no_0x)
    return lmx2592_to_send

