# -*- coding: utf-8 -*-
import datetime
from bb_series.examples.python.bbdevice.bb_api import *
from scipy.signal import get_window, lfilter
import matplotlib.pyplot as plt
import seaborn as sns; sns.set()
import numpy as np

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

# -------------------------
if __name__ == "__main__":
    stream_iq_and_compute_evm()
