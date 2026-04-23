# -*- coding: utf-8 -*-
import datetime
import pdb

from bb_series.examples.python.bbdevice.bb_api import *
from scipy.signal import get_window, lfilter
import matplotlib.pyplot as plt
import seaborn as sns; sns.set()
import numpy as np
import math

from Tests.commFunctions import *
from Tests.all_init import *
import TesterGUI.init_gui as im

# -------------------------
# User settings
SAMPLES_PER_CAPTURE = 131072
NUM_CAPTURES = 5
CENTER_FREQ = 3.1e9        # 3.1 GHz
SYMBOL_RATE = 1e6          # 1 MS/s BPSK
INITIAL_DECIMATION = 4      # 40 MS/s / 4 = 10 MS/s
IQ_BANDWIDTH = 3e6          # >= 2 x SYMBOL_RATE
REF_LEVEL_DBM = -20.0       # Starting reference level
TARGET_AMPLITUDE = 0.1      # Minimum magnitude of IQ for valid signal
MAX_REF_LEVEL_DBM = 0.0
MIN_REF_LEVEL_DBM = -60.0
# -------------------------

# -------------------------
# DSP functions
# -------------------------
def root_raised_cosine_filter(num_taps=101, beta=0.3, sps=10):
    t = np.arange(-num_taps//2, num_taps//2 + 1)
    h = np.zeros_like(t, dtype=float)
    for i in range(len(t)):
        ti = t[i] / sps
        if ti == 0.0:
            h[i] = 1.0 - beta + 4*beta/np.pi
        elif abs(ti) == 1/(4*beta):
            h[i] = (beta/np.sqrt(2))*((1 + 2/np.pi)*np.sin(np.pi/(4*beta)) + (1 - 2/np.pi)*np.cos(np.pi/(4*beta)))
        else:
            h[i] = (np.sin(np.pi*ti*(1-beta)) + 4*beta*ti*np.cos(np.pi*ti*(1+beta))) / (np.pi*ti*(1-(4*beta*ti)**2))
    return h / np.sqrt(np.sum(h**2))

def gardner_timing_recovery(iq, sps, mu=0.0, gain=0.01):
    out = []
    i = sps
    while i < len(iq)-sps:
        s0 = iq[int(i)]
        s1 = iq[int(i)+sps]
        s_minus = iq[int(i)-sps]
        err = np.real(s0)*(np.real(s1)-np.real(s_minus)) + np.imag(s0)*(np.imag(s1)-np.imag(s_minus))
        mu += gain*err
        i += sps + mu
        out.append(s0)
    return np.array(out)

def costas_loop_bpsk(iq, beta=0.01, alpha=0.001):
    phase = 0.0
    freq = 0.0
    out = np.zeros_like(iq, dtype=complex)
    for n, x in enumerate(iq):
        rotated = x*np.exp(-1j*phase)
        out[n] = rotated
        err = np.sign(rotated.real) * rotated.imag
        freq += beta*err
        phase += freq + alpha*err
    return out

def slicer_bpsk(symbols):
    return np.sign(symbols.real) + 0j

def evm_metrics(measured, ideal):
    error = measured - ideal
    evm_rms = np.sqrt(np.mean(np.abs(error)**2)) * 100
    evm_peak = np.max(np.abs(error)) * 100
    mer = 10*np.log10(np.mean(np.abs(ideal)**2)/np.mean(np.abs(error)**2))
    phase_err = np.mean(np.angle(measured/ideal))
    amp_err = np.mean(np.abs(measured)-np.abs(ideal))
    return evm_rms, evm_peak, mer, phase_err, amp_err

def plot_iq_scatter(iq_data, sps):
    plt.figure(figsize=(5,5))
    plt.scatter(iq_data.real[::sps], iq_data.imag[::sps], s=2)
    plt.title("IQ Scatter Plot (downsampled for clarity)")
    plt.xlabel("I")
    plt.ylabel("Q")
    plt.grid(True)
    plt.show()

# -------------------------
# BB60C setup + auto-calibration
# -------------------------
def auto_calibrate_bb(handle):
    ref_level = REF_LEVEL_DBM
    for _ in range(10):
        bb_configure_ref_level(handle, ref_level)
        bb_configure_IQ_center(handle, CENTER_FREQ)
        bb_configure_IQ(handle, INITIAL_DECIMATION, IQ_BANDWIDTH)
        bb_initiate(handle, BB_STREAMING, BB_STREAM_IQ)
        iq_test = bb_get_IQ_unpacked(handle, 8192, BB_FALSE)["iq"]
        magnitude = np.mean(np.abs(iq_test))
        bb_abort(handle)
        if magnitude < TARGET_AMPLITUDE and ref_level < MAX_REF_LEVEL_DBM:
            ref_level += 5.0
        elif magnitude > 0.9 and ref_level > MIN_REF_LEVEL_DBM:
            ref_level -= 5.0
        else:
            break
    print(f"Calibrated reference level: {ref_level} dBm")
    return ref_level

# -------------------------
# Main streaming + EVM
# -------------------------
def stream_iq_and_compute_evm():
    handle = bb_open_device()["handle"]
    ref_level = auto_calibrate_bb(handle)
    bb_configure_ref_level(handle, ref_level)
    bb_configure_IQ_center(handle, CENTER_FREQ)
    bb_configure_IQ(handle, INITIAL_DECIMATION, IQ_BANDWIDTH)
    bb_initiate(handle, BB_STREAMING, BB_STREAM_IQ)

    print("Streaming and computing BPSK EVM...\n")
    sps = int(40e6 / SYMBOL_RATE / INITIAL_DECIMATION)

    try:
        for i in range(NUM_CAPTURES):
            iq_raw = bb_get_IQ_unpacked(handle, SAMPLES_PER_CAPTURE, BB_FALSE)["iq"]
            print(f'i/q raw is: {iq_raw}')
            if np.all(iq_raw == 0):
                print(f"Capture {i+1}: No signal detected")
                continue

            if i == 0:
                plot_iq_scatter(iq_raw, sps)

            # Matched filter
            rrc = root_raised_cosine_filter(num_taps=101, beta=0.3, sps=sps)
            iq_filtered = lfilter(rrc, 1.0, iq_raw)

            # Symbol timing recovery
            symbols = gardner_timing_recovery(iq_filtered, sps)

            # Carrier recovery
            symbols_corr = costas_loop_bpsk(symbols)

            # Ideal symbols
            ideal = slicer_bpsk(symbols_corr)

            # EVM
            evm_rms, evm_peak, mer, phase_err, amp_err = evm_metrics(symbols_corr, ideal)
            print(f"Capture {i+1}: EVM RMS={evm_rms:.2f}% | Peak={evm_peak:.2f}% | "
                  f"MER={mer:.2f} dB | PhaseErr={phase_err:.3f} rad | AmpErr={amp_err:.2f}")

    except KeyboardInterrupt:
        print("Stopped by user.")

    bb_abort(handle)
    bb_close_device(handle)
    print("BB60C closed.")


class downlink_evm(allInitDefinitions):
    def __init__(self, rcvDH, rcvC, rcvD, freq, all_strck, evm, downlink_evmStatus, downlink_evmLbl, downlink_hub_att_calculated):
        self.modemSnr_arr = []
        self.init_time = datetime.now()
        self.downlink_evmStatus = downlink_evmStatus
        self.downlink_evmLbl = downlink_evmLbl
        self.downlink_hub_att_calculated = downlink_hub_att_calculated
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.freq = freq
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.parameters = get_params_file()
        self.modemSnr = -1
        self.modemEstFreq = 0
        self.modemSync = 0
        self.modemEnN0Rem = 0
        self.get_terminal_ebno_res = 0
        self.id_general = get_id_for_db_doc()
        self.end_time = 0
        self.test_duration = 0
        self.full_link_DL_toTerminal_dynamic = {}
        self.downlink_evm_status = []
        self.downlink_evm_stat = ''
        self.pre_modemSnr = 0
        self.downlink_hub_att = 0
        self.max_modemSnr = 0

        self.downlink_evm_test_results_obj = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "status": "null",
            "max_modemSnr": 0,
            "pre_max_modemSnr": 0,
            "modemSnr_arr": {},
            "downlink_att": 0,
            "downlink_evm_att": 0,
            'details': []
        }

    def destract_terminal_ebno_res(self):
        if self.get_terminal_ebno_res == -1:
            self.modemSnr = None
            self.modemEstFreq = None
            self.modemSync = None
            self.modemEnN0Rem = None
            print(f"self.get_terminal_ebno_res == -1:{self.get_terminal_ebno_res}")
            get_file_debugger().debug(f"self.get_terminal_ebno_res == -1:{self.get_terminal_ebno_res}")
        else:
            self.modemSnr = self.get_terminal_ebno_res[1]
            self.modemEstFreq = self.get_terminal_ebno_res[2]
            self.modemSync = self.get_terminal_ebno_res[3]
            self.modemEnN0Rem = self.get_terminal_ebno_res[4]
            print(f"self.modemSnr:{self.modemSnr}")
            print(f"self.modemEstFreq:{self.modemEstFreq}")
            print(f"self.modemSync:{self.modemSync}")
            print(f"self.modemEnN0Rem:{self.modemEnN0Rem}")
            get_file_debugger().debug(f"self.modemSnr:{self.modemSnr},"
            f"self.modemEstFreq:{self.modemEstFreq}, "
            f"self.modemSync:{self.modemSync}, "
            f"self.modemEnN0Rem:{self.modemEnN0Rem}, ")

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))
        self.init_time = datetime.now()

    def closest_quarter(self,value: float) -> float:
        return math.copysign(
            math.floor(abs(value) * 4 + 0.5) / 4,
            value
        )

    def activate_downlink_evm_test(self):
        get_file_debugger().debug(f"downlink evm Test Started at {datetime.now()}! for freq: {self.freq}")
        print(f"downlink evm Test Started at {datetime.now()}! for freq: {self.freq}")
        im.logger.log(logging.INFO, f"downlink evm Test Started at {datetime.now()}! for freq: {self.freq}")

        # play_text('up link Test Started')

        self.downlink_evmStatus.set("Execution")
        self.downlink_evmLbl.config(bg="gold2")

        self.rcvDH.disconnect_reconnect()
        self.downlink_hub_att_calculated = self.closest_quarter(self.downlink_hub_att_calculated)
        ConfigHubTxAtt(self.rcvC, self.all_strck, float(self.downlink_hub_att_calculated))
        get_file_debugger().debug(f"freq is: {self.freq}, downlink_evm self.downlink_hub_att_calculated is {self.downlink_hub_att_calculated}")
        print(f"freq is: {self.freq}, downlink_evm self.downlink_hub_att_calculated is {self.downlink_hub_att_calculated}")
        self.rcvD.disconnect_reconnect()
        self.get_terminal_ebno_res = self.rcvD.get_terminal_ebno()
        self.destract_terminal_ebno_res()
        get_file_debugger().debug(f"freq is: {self.freq}, downlink_evm self.modemSync is {self.modemSync} and self.modemSnr is: {self.modemSnr}")
        print(f"freq is: {self.freq}, downlink_evm self.modemSync is {self.modemSync} and self.modemSnr is: {self.modemSnr}")
        if self.modemSync == 1 and -0.5 < self.modemSnr < 0.5:
            self.pre_modemSnr = self.modemSnr
            self.rcvD.disconnect_reconnect()
            self.downlink_hub_att = self.downlink_hub_att_calculated
            get_file_debugger().debug(f"freq is: {self.freq}, downlink_evm self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
            print(f"freq is: {self.freq}, downlink_evm self.modemSync is {self.modemSync} and self.modemSnr is: {self.modemSnr}")
            ConfigHubTxAtt(self.rcvC, self.all_strck, float(self.downlink_hub_att))
            self.rcvD.disconnect_reconnect()
            self.get_terminal_ebno_res = self.rcvD.get_terminal_ebno()
            self.destract_terminal_ebno_res()
            get_file_debugger().debug(f"freq is: {self.freq}, downlink_evm2 self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
            print(f"freq is: {self.freq}, downlink_evm2 self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
            self.modemSnr_arr.append({
                "att": float(self.downlink_hub_att),
                "snr": float(self.modemSnr)
            })
            while self.downlink_hub_att != float(0):
                # self.avg_modemSnr = []
                self.pre_modemSnr = self.modemSnr
                self.downlink_hub_att = self.downlink_hub_att - 0.25
                get_file_debugger().debug(f"freq is: {self.freq}, downlink_evm3 self.downlink_hub_att is {self.downlink_hub_att}")
                print(f"freq is: {self.freq}, downlink_evm3 self.downlink_hub_att is {self.downlink_hub_att}")
                ConfigHubTxAtt(self.rcvC, self.all_strck, float(self.downlink_hub_att))
                self.rcvD.disconnect_reconnect()
                self.get_terminal_ebno_res = self.rcvD.get_terminal_ebno()
                self.destract_terminal_ebno_res()
                # for i in range(5):
                #     self.rcvD.disconnect_reconnect()
                #     self.get_terminal_ebno_res = self.rcvD.get_terminal_ebno()
                #     self.destract_terminal_ebno_res()
                #     self.avg_modemSnr.append(self.modemSnr)
                # self.modemSnr = max(self.avg_modemSnr, key=abs)
                get_file_debugger().debug(f"downlink_evm4 self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
                print(f"freq is: {self.freq}, downlink_evm4 self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
                self.modemSnr_arr.append({
                    "att": float(self.downlink_hub_att),
                    "snr": float(self.modemSnr)
                })
            max_obj = max(self.modemSnr_arr, key=lambda x: x["snr"])
            self.downlink_hub_att = max_obj['att']
            self.max_modemSnr = max_obj['snr']
            if self.parameters["tests"][14]["evm"]["downlink_evm"]["downlink_max_evm"] >= abs(self.max_modemSnr) >= self.parameters["tests"][14]["evm"]["downlink_evm"]["downlink_min_evm"]:
                get_file_debugger().debug(
                    f"freq is: {self.freq}, downlink_evm5 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
                print(
                    f"freq is: {self.freq}, downlink_evm5 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
                self.downlink_evm_test_results_obj["status"] = 'Pass'
                get_file_debugger().debug(f"downlink evm Test pass for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                print(f"downlink evm Test pass for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                im.logger.log(logging.INFO,f"downlink evm Test pass for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                self.downlink_evm_stat = 'pass'
            else:
                set_has_test_failed(True)
                get_file_debugger().debug(f"freq is: {self.freq}, downlink_evm6 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
                print(f"freq is: {self.freq}, downlink_evm6 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
                self.downlink_evm_status.append(f'freq is: {self.freq}, downlink evm test has failed because downlink evm Snr is {abs(self.max_modemSnr)} and not in range {str(self.parameters["tests"][14]["evm"]["downlink_evm"]["downlink_max_evm"])}-{str(self.parameters["tests"][14]["evm"]["downlink_evm"]["downlink_min_evm"])}')
                self.downlink_evm_test_results_obj["status"] = 'Fail'
                get_file_debugger().debug(f"downlink evm Test fail for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                print(f"downlink evm Test fail for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                im.logger.log(logging.INFO,f"downlink evm Test fail for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                self.downlink_evm_stat = 'fail'
        else:
            set_has_test_failed(True)
            get_file_debugger().debug(
                f"freq is: {self.freq}, downlink_evm7 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
            print(
                f"freq is: {self.freq}, downlink_evm7 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.downlink_hub_att is:{self.downlink_hub_att},self.downlink_hub_att_calculated is:{self.downlink_hub_att_calculated}")
            self.downlink_evm_status.append(f'freq is: {self.freq}, the terminal is not in sync although all downlink configuration applaid, modemSync should be 1 but its:{self.modemSync} and modemSnr should be around 0.5 but its:{self.modemSnr}')
            self.downlink_evm_test_results_obj["status"] = 'Fail'
            get_file_debugger().debug(f"downlink evm Test fail for {self.freq}")
            print(f"downlink evm Test fail for {self.freq}")
            im.logger.log(logging.INFO,f"downlink evm Test fail for {self.freq}")
            self.downlink_evm_stat = 'fail'

        self.create_test_duration()
        self.downlink_evm_test_results_obj["max_modemSnr"] = self.max_modemSnr
        self.downlink_evm_test_results_obj["pre_max_modemSnr"] = self.pre_modemSnr
        self.downlink_evm_test_results_obj["modemSnr_arr"] = self.modemSnr_arr
        self.downlink_evm_test_results_obj["downlink_att"] = str(self.downlink_hub_att_calculated)
        self.downlink_evm_test_results_obj["downlink_evm_att"] = self.downlink_hub_att
        self.downlink_evm_test_results_obj["start_date"] = self.init_time
        self.downlink_evm_test_results_obj["end_date"] = self.end_time
        self.downlink_evm_test_results_obj["duration"] = self.test_duration
        self.downlink_evm_test_results_obj["details"].append(self.downlink_evm_status)
        self.downlink_evm_test_results_obj["status"] = self.downlink_evm_stat

        get_file_debugger().debug(f"downlink evm for {self.freq} ended at {self.end_time}")
        print(f"downlink evm for {self.freq} test duration: {self.test_duration}")
        get_file_debugger().debug(f"downlink evm for {self.freq} test duration: {self.test_duration}")
        # self.rcvD.disconnect()
        # play_text('evm Test finished')
        print(f"downlink evm for {self.freq} test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"downlink evm for {self.freq} test finished at {datetime.now()} !")
        get_file_debugger().debug(f"downlink evm for {self.freq} test finished at {datetime.now()} !")

        # if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 1:
        #     self.evmStatus.set("Pass")
        #     set_has_test_failed(False)
        #     set_real_test_status('downlink_evmStatus', self.evmStatus)
        # else:
        #     if self.evm_stat == "fail" or self.evm_stat == '':
        #         self.evmStatus.set("Fail")
        #     else:
        #         self.evmStatus.set("Pass")
        return self.downlink_evm_test_results_obj.copy()


class uplink_evm(allInitDefinitions):
    def __init__(self, rcvDH, rcvC, myAtt, rcvD, freq, all_strck, evm, uplink_evmStatus, uplink_evmLbl, uplink_digital_att_calculated):
        self.modemSnr_arr = []
        self.init_time = datetime.now()
        self.uplink_evmStatus = uplink_evmStatus
        self.uplink_evmLbl = uplink_evmLbl
        self.uplink_digital_att_calculated = uplink_digital_att_calculated
        self.rcvDH = rcvDH
        self.rcvC = rcvC
        self.all_strck = all_strck
        self.rcvD = rcvD
        self.freq = freq
        self.collection_names = get_db_collection_names()
        self.db_col = get_db_col()
        self.parameters = get_params_file()
        self.myAtt = myAtt
        self.modemSnr = -1
        self.modemEstFreq = 0
        self.modemSync = 0
        self.modemEnN0Rem = 0
        self.get_hub_ebno_res = 0
        self.id_general = get_id_for_db_doc()
        self.end_time = 0
        self.test_duration = 0
        self.full_link_DL_toTerminal_dynamic = {}
        self.uplink_evm_status = []
        self.uplink_evm_stat = ''
        self.pre_modemSnr = 0
        self.uplink_digital_att = 0
        self.max_modemSnr = 0

        self.uplink_evm_test_results_obj = {
            "_id": self.id_general,
            "location": get_tester_db_name(),
            "SN": get_serial_number(),
            "start_date": self.init_time,
            "end_date": '',
            "duration": '',
            "status": "null",
            "max_modemSnr": 0,
            "pre_max_modemSnr": 0,
            "modemSnr_arr": {},
            "uplink_att": 0,
            "uplink_evm_att": 0,
            'details': []
        }

    def destract_hub_ebno_res(self):
        if self.get_hub_ebno_res == -1:
            self.modemSnr = None
            self.modemEstFreq = None
            self.modemSync = None
            self.modemEnN0Rem = None
            print(f"self.get_hub_ebno_res == -1:{self.get_hub_ebno_res}")
            get_file_debugger().debug(f"self.get_hub_ebno_res == -1:{self.get_hub_ebno_res}")
        else:
            self.modemSnr = self.get_hub_ebno_res[1]
            self.modemEstFreq = self.get_hub_ebno_res[2]
            self.modemSync = self.get_hub_ebno_res[3]
            self.modemEnN0Rem = self.get_hub_ebno_res[4]
            print(f"self.modemSnr:{self.modemSnr}")
            print(f"self.modemEstFreq:{self.modemEstFreq}")
            print(f"self.modemSync:{self.modemSync}")
            print(f"self.modemEnN0Rem:{self.modemEnN0Rem}")
            get_file_debugger().debug(f"self.modemSnr:{self.modemSnr},"
            f"self.modemEstFreq:{self.modemEstFreq}, "
            f"self.modemSync:{self.modemSync}, "
            f"self.modemEnN0Rem:{self.modemEnN0Rem}, ")

    def create_test_duration(self):
        self.end_time = datetime.now()
        hours, remainder = divmod((self.end_time - self.init_time).total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.test_duration = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))
        self.init_time = datetime.now()

    def closest_quarter(self,value: float) -> float:
        return math.copysign(
            math.floor(abs(value) * 4 + 0.5) / 4,
            value
        )

    def activate_uplink_evm_test(self):
        get_file_debugger().debug(f"uplink evm Test Started at {datetime.now()}! for freq: {self.freq}")
        print(f"uplink evm Test Started at {datetime.now()}! for freq: {self.freq}")
        im.logger.log(logging.INFO, f"uplink evm Test Started at {datetime.now()}! for freq: {self.freq}")

        # play_text('up link Test Started')

        self.uplink_evmStatus.set("Execution")
        self.uplink_evmLbl.config(bg="gold2")

        self.rcvD.disconnect_reconnect()
        self.myAtt.reconnect()

        self.uplink_digital_att_calculated = self.closest_quarter(self.uplink_digital_att_calculated)
        self.myAtt.set_attenuation(float(self.uplink_digital_att_calculated))
        get_file_debugger().debug(f"freq is: {self.freq}, uplink_evm self.uplink_digital_att_calculated is {self.uplink_digital_att_calculated}")
        print(f"freq is: {self.freq}, uplink_evm self.uplink_digital_att_calculated is {self.uplink_digital_att_calculated}")
        self.rcvDH.disconnect_reconnect()
        self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
        self.destract_hub_ebno_res()
        get_file_debugger().debug(f"freq is: {self.freq}, uplink_evm self.modemSync is {self.modemSync} and self.modemSnr is: {self.modemSnr}")
        print(f"freq is: {self.freq}, uplink_evm self.modemSync is {self.modemSync} and self.modemSnr is: {self.modemSnr}")
        if self.modemSync == 1 and -0.5 < self.modemSnr < 0.5:
            self.pre_modemSnr = self.modemSnr
            self.rcvDH.disconnect_reconnect()
            self.uplink_digital_att = self.uplink_digital_att_calculated
            get_file_debugger().debug(f"freq is: {self.freq}, uplink_evm self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
            print(f"freq is: {self.freq}, uplink_evm self.modemSync is {self.modemSync} and self.modemSnr is: {self.modemSnr}")
            self.myAtt.reconnect()
            self.myAtt.set_attenuation(float(self.uplink_digital_att))
            self.rcvDH.disconnect_reconnect()
            self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
            self.destract_hub_ebno_res()
            get_file_debugger().debug(f"freq is: {self.freq}, uplink_evm2 self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
            print(f"freq is: {self.freq}, uplink_evm2 self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
            self.modemSnr_arr.append({
                "att": float(self.uplink_digital_att),
                "snr": float(self.modemSnr)
            })
            while self.uplink_digital_att != float(0):
                # self.avg_modemSnr = []
                self.pre_modemSnr = self.modemSnr
                self.uplink_digital_att = self.uplink_digital_att - 0.25
                get_file_debugger().debug(f"freq is: {self.freq}, uplink_evm3 self.uplink_digital_att is {self.uplink_digital_att}")
                print(f"freq is: {self.freq}, uplink_evm3 self.uplink_digital_att is {self.uplink_digital_att}")
                self.myAtt.reconnect()
                self.myAtt.set_attenuation(float(self.uplink_digital_att))
                self.rcvDH.disconnect_reconnect()
                self.get_hub_ebno_res = self.rcvDH.get_terminal_ebno()
                self.destract_hub_ebno_res()
                # for i in range(5):
                #     self.rcvD.disconnect_reconnect()
                #     self.get_hub_ebno_res = self.rcvDH.get_hub_ebno()
                #     self.destract_hub_ebno_res()
                #     self.avg_modemSnr.append(self.modemSnr)
                # self.modemSnr = max(self.avg_modemSnr, key=abs)
                get_file_debugger().debug(f"uplink_evm4 self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
                print(f"freq is: {self.freq}, uplink_evm4 self.modemSync is {self.modemSync},self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
                self.modemSnr_arr.append({
                    "att": float(self.uplink_digital_att),
                    "snr": float(self.modemSnr)
                })
            max_obj = max(self.modemSnr_arr, key=lambda x: x["snr"])
            self.uplink_digital_att = max_obj['att']
            self.max_modemSnr = max_obj['snr']
            if self.parameters["tests"][14]["evm"]["uplink_evm"]["uplink_max_evm"] >= abs(self.max_modemSnr) >= self.parameters["tests"][14]["evm"]["uplink_evm"]["uplink_min_evm"]:
                get_file_debugger().debug(
                    f"freq is: {self.freq}, uplink_evm5 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
                print(
                    f"freq is: {self.freq}, uplink_evm5 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
                self.uplink_evm_test_results_obj["status"] = 'Pass'
                get_file_debugger().debug(f"uplink evm Test pass for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                print(f"uplink evm Test pass for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                im.logger.log(logging.INFO,f"uplink evm Test pass for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                self.uplink_evm_stat = 'pass'
            else:
                set_has_test_failed(True)
                get_file_debugger().debug(f"freq is: {self.freq}, uplink_evm6 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
                print(f"freq is: {self.freq}, uplink_evm6 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
                self.uplink_evm_status.append(f'freq is: {self.freq}, uplink evm test has failed because uplink evm Snr is {abs(self.max_modemSnr)} and not in range {str(self.parameters["tests"][14]["evm"]["uplink_evm"]["uplink_max_evm"])}-{str(self.parameters["tests"][14]["evm"]["uplink_evm"]["uplink_min_evm"])}')
                self.uplink_evm_test_results_obj["status"] = 'Fail'
                get_file_debugger().debug(f"uplink evm Test fail for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                print(f"uplink evm Test fail for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                im.logger.log(logging.INFO,f"uplink evm Test fail for {self.freq} with self.modemSnr: {abs(self.max_modemSnr)}")
                self.uplink_evm_stat = 'fail'
        else:
            set_has_test_failed(True)
            get_file_debugger().debug(
                f"freq is: {self.freq}, uplink_evm7 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
            print(
                f"freq is: {self.freq}, uplink_evm7 self.modemSync is {self.modemSync},abs(self.max_modemSnr) is:{abs(self.max_modemSnr)}, self.modemSnr is: {self.modemSnr},self.pre_modemSnr is:{self.pre_modemSnr},self.uplink_digital_att is:{self.uplink_digital_att},self.uplink_digital_att_calculated is:{self.uplink_digital_att_calculated}")
            self.uplink_evm_status.append(f'freq is: {self.freq}, the terminal is not in sync although all uplink configuration applaid, modemSync should be 1 but its:{self.modemSync} and modemSnr should be around 0.5 but its:{self.modemSnr}')
            self.uplink_evm_test_results_obj["status"] = 'Fail'
            get_file_debugger().debug(f"uplink evm Test fail for {self.freq}")
            print(f"uplink evm Test fail for {self.freq}")
            im.logger.log(logging.INFO,f"uplink evm Test fail for {self.freq}")
            self.uplink_evm_stat = 'fail'

        self.create_test_duration()
        self.uplink_evm_test_results_obj["max_modemSnr"] = self.max_modemSnr
        self.uplink_evm_test_results_obj["pre_max_modemSnr"] = self.pre_modemSnr
        self.uplink_evm_test_results_obj["modemSnr_arr"] = self.modemSnr_arr
        self.uplink_evm_test_results_obj["uplink_att"] = str(self.uplink_digital_att_calculated)
        self.uplink_evm_test_results_obj["uplink_evm_att"] = self.uplink_digital_att
        self.uplink_evm_test_results_obj["start_date"] = self.init_time
        self.uplink_evm_test_results_obj["end_date"] = self.end_time
        self.uplink_evm_test_results_obj["duration"] = self.test_duration
        self.uplink_evm_test_results_obj["details"].append(self.uplink_evm_status)
        self.uplink_evm_test_results_obj["status"] = self.uplink_evm_stat

        get_file_debugger().debug(f"uplink evm for {self.freq} ended at {self.end_time}")
        print(f"uplink evm for {self.freq} test duration: {self.test_duration}")
        get_file_debugger().debug(f"uplink evm for {self.freq} test duration: {self.test_duration}")
        # self.rcvD.disconnect()
        # play_text('evm Test finished')
        print(f"uplink evm for {self.freq} test finished at {datetime.now()} !")
        im.logger.log(logging.INFO, f"uplink evm for {self.freq} test finished at {datetime.now()} !")
        get_file_debugger().debug(f"uplink evm for {self.freq} test finished at {datetime.now()} !")

        # if self.parameters["tester_config"]["without_checking_pass_fail_carteira"] == 1:
        #     self.evmStatus.set("Pass")
        #     set_has_test_failed(False)
        #     set_real_test_status('uplink_evmStatus', self.evmStatus)
        # else:
        #     if self.evm_stat == "fail" or self.evm_stat == '':
        #         self.evmStatus.set("Fail")
        #     else:
        #         self.evmStatus.set("Pass")
        return self.uplink_evm_test_results_obj.copy()

# -------------------------
if __name__ == "__main__":
    evm = downlink_evm()
    evm.activate_downlink_evm_test()
    # stream_iq_and_compute_evm()
