import random
import numpy as np
import math
import matplotlib.pyplot as plt
import scipy.signal as sig
from scipy.signal import butter, lfilter, resample
import adi
import time

from Tests.commFunctions import set_transmit_fsk


def generate_random_bits(n):
    return [random.randint(0, 1) for _ in range(n)]


def fsk_modulate(bits, f0, f1, fs, bit_rate):
    T = 1 / bit_rate  # Symbol duration
    t = np.linspace(0, T * len(bits), int(fs * T * len(bits)), endpoint=False)
    fsk_modulated_signal = np.zeros(len(t), dtype=complex)
    phase_offset = np.exp(1j * 2 * np.pi * f0 * T)
    for i, bit in enumerate(bits):
        if bit == 0:
            carrier = np.exp(1j * 2 * np.pi * f0 * t[i * int(T * fs): (i + 1) * int(T * fs)])
        else:
            carrier = np.exp(1j * 2 * np.pi * f1 * t[i * int(T * fs): (i + 1) * int(T * fs)])
        fsk_modulated_signal[i * int(T * fs): (i + 1) * int(T * fs)] = carrier
        phase_offset *= np.exp(1j * 2 * np.pi * (f0 - f1) * T)
    return fsk_modulated_signal


def first_fsk_demodulation(complex_signal, fs, bit_rate, tone1, tone2):
    rx_samples = complex_signal
    offset_frequency = (tone2 + tone1) / 2
    bb_lo = np.exp(1j * (2 * np.pi * (-offset_frequency / fs) * np.arange(0, len(rx_samples))))
    bb = rx_samples * bb_lo
    bb_dec_factor = 9
    dec_lp_filter = sig.butter(3, 1 / (bb_dec_factor * 2))
    bb = sig.filtfilt(*dec_lp_filter, bb)
    bb = bb[::bb_dec_factor]
    fs = fs / bb_dec_factor
    bb_angle_diff = np.angle(bb[:-1] * np.conj(bb[1:]))
    dem = bb_angle_diff - np.mean(bb_angle_diff)
    for i in range(len(dem)):
        if dem[i] < 0:
            dem[i] = -1
        else:
            dem[i] = 1
    nco_step_initial = bit_rate * 3 / fs
    nco_step = nco_step_initial
    nco_phase_acc = 0
    el_sample_queue = []
    nco_steps, el_errors, el_samples = [], [], []
    for i in range(len(dem)):
        el_error = 0
        if nco_phase_acc >= 1:
            nco_phase_acc -= 1
            alpha = nco_phase_acc / nco_step
            sample_value = (alpha * dem[i - 1] + (1 - alpha) * dem[i])
            el_sample_queue += [sample_value]
            if len(el_sample_queue) == 3:
                if el_sample_queue:
                    el_error = (el_sample_queue[2] - el_sample_queue[0]) / \
                               -el_sample_queue[1]
                el_error = np.clip(el_error, -10, 10)
                el_sample_queue = []
            elif len(el_sample_queue) == 2:
                el_samples += [(i - alpha, sample_value)]
        nco_step += el_error * 0.01
        nco_step = np.clip(nco_step, nco_step_initial * 0.7, nco_step_initial * 1.3)
        nco_phase_acc += nco_step + el_error * 0.3
        nco_steps += [nco_step]
        el_errors += [el_error]
        data = [item[1] for item in el_samples]
    for i in range(len(data)):
        if data[i] > 0:
            data[i] = 0
        else:
            data[i] = 1
    return data


def generate_sine_wave(frequency, sample_rate, duration):
    num_samples = int(sample_rate * duration)
    t = np.linspace(0, duration, num_samples, False)
    sine_wave = np.exp(1j * 2 * np.pi * frequency * t)
    return sine_wave


def find_index_of_max(numbers):
    max_index = 0
    max_value = numbers[0]
    for i in range(1, len(numbers)):
        if numbers[i] > max_value:
            max_index = i
            max_value = numbers[i]
    return max_index


def xor_bits(a, b):
    result = []
    for i in range(len(a)):
        result.append(a[i] ^ b[i])
    return result


def butter_lowpass(cutoff, fs, order=5):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return b, a


def apply_lowpass_filter(data, cutoff_frequency, sampling_frequency, filter_order=5):
    b, a = butter_lowpass(cutoff_frequency, sampling_frequency, filter_order)
    y = lfilter(b, a, data)
    return y


def configure_sdr(number_of_bits, bit_rate, sample_rate, tone1, tone2, center_frequency, sdr_ip, attenuation):
    sdr = adi.Pluto(sdr_ip)
    sdr.sample_rate = int(sample_rate)
    bits_vector = generate_random_bits(number_of_bits)
    signal = fsk_modulate(bits_vector, tone1, tone2, sample_rate, bit_rate)
    signal *= 2 ** 14
    signal = apply_lowpass_filter(signal, 4 * tone2, sample_rate, 3)
    sdr.rx_enabled = True
    sdr.tx_enabled = True
    sdr.sample_rate = int(sample_rate)
    sdr.tx_rf_bandwidth = int(sample_rate)
    sdr.tx_lo = int(center_frequency - (tone2 + tone1) / 2)
    sdr.tx_hardwaregain_chan0 = -attenuation  # -90 to 0 dB
    sdr.rx_lo = int(center_frequency - (tone2 + tone1) / 2)
    sdr.rx_rf_bandwidth = int(sample_rate)
    sdr.rx_buffer_size = int(len(signal) / 8)
    sdr.gain_control_mode_chan0 = 'manual'
    sdr.rx_hardwaregain_chan0 = 60
    sdr.tx_cyclic_buffer = True
    return [sdr, signal]


def transmit_fsk(sdr, signal, attenuation):
    sdr.tx(signal)
    print("transmitting")
    # set_transmit_fsk(True)
    time.sleep(3)  # ///// enter olegs tests here
    print("done")
    # sdr.tx_destroy_buffer()  # //// make sure this doesnt mess shit up
    return attenuation


def stop_transmit_fsk(sdr):
    sdr.tx_destroy_buffer()  # //// make sure this doesnt mess shit up


# parameters for 710
# self.rcvD.sauSelectRadioDeviceMsg(1,1)
# self.rcvD.change_tx_state(1)

# attenuation = 50
# sdr = ''
# while attenuation != 0:
#     print(f'attenuation:{attenuation}')
#     [sdr, signal] = configure_sdr(40960, 21.332e3, 1e6, 20e3, 10e3,400.849e6, "ip:192.168.2.1", attenuation)
#     transmit_fsk(sdr, signal, attenuation)
#     # stop_transmit_fsk(sdr)
#     attenuation = attenuation - 5
# stop_transmit_fsk(sdr)