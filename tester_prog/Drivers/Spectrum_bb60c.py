# from bbdevice.bb_api import *
import pdb

import pyvisa
import time
import logging
import matplotlib.pyplot as plt
import TesterGUI.init_gui as im
import tkinter.messagebox


# import seaborn as sns;
# sns.set() # styling

# this class isn't working with pyinstaller:
# class My_bb60c_sa:
#     def __init__(self):
#         # Open device
#         self.handle = bb_open_device()["handle"]
#         self.params = [3050000000.0, 30000000.0, -30.0, 1e6, 1e4]
#         try:
#             if bb_get_serial_number(self.handle)['serial'] == 0:
#                 raise Exception("Sorry, no spectrum is connected")
#         except:
#             tkinter.messagebox.showwarning(title="Automation", message="unplug Spectrum BB60c and press ENTER.")
#         self.sweep_size = 0
#         self.start_freq = 0
#         self.bin_size = 0
#
#     def configure_mydevice(self):
#         # Configure device
#         bb_configure_gain(self.handle, BB_AUTO_GAIN)
#         bb_configure_acquisition(self.handle, BB_MIN_AND_MAX, BB_LOG_SCALE)
#         bb_configure_proc_units(self.handle, BB_POWER)
#
#     # freq, span, rbw, vbw, reflvl, peak_search
#     def freq(self, center_freq=3000000000.0):
#         span = self.params[1]
#         self.params[0] = center_freq
#         bb_configure_center_span(self.handle, center_freq, span)
#
#     def span(self, span=50000000.0):
#         center_freq = self.params[0]
#         self.params[1] = span
#         bb_configure_center_span(self.handle, center_freq, span)
#
#     def ref_lvl(self, ref_level=-30.0):
#         self.params[2] = ref_level
#         bb_configure_level(self.handle, ref_level, BB_AUTO_ATTEN)
#
#     def rbw(self, rbw=1e6):
#         self.params[3] = rbw
#         vbw = self.params[4]
#         sweep_time = 0.001
#         bb_configure_sweep_coupling(self.handle, rbw, vbw, sweep_time, BB_RBW_SHAPE_FLATTOP, BB_NO_SPUR_REJECT)
#
#     def vbw(self, vbw=1e4):
#         self.params[4] = vbw
#         rbw = self.params[3]
#         sweep_time = 0.001
#         bb_configure_sweep_coupling(self.handle, rbw, vbw, sweep_time, BB_RBW_SHAPE_FLATTOP, BB_NO_SPUR_REJECT)
#
#     def peak_search(self):
#         result = []
#         freqs = [self.start_freq + i * self.bin_size for i in range(self.sweep_size)]
#         result.append(self.get_freq_peak())
#         result.append(self.get_sweep().max())
#         return result
#
#     def configure_device(self, center_freq=1.0e9, span=100.0e6, ref_level=-30.0, rbw=10.0e3, vbw=10.0e3, sweep_time=0.001):
#         # Configure device
#         bb_configure_center_span(self.handle, center_freq, span)
#         bb_configure_level(self.handle, ref_level, BB_AUTO_ATTEN)
#         bb_configure_gain(self.handle, BB_AUTO_GAIN)
#         bb_configure_sweep_coupling(self.handle, rbw, vbw, sweep_time, BB_RBW_SHAPE_FLATTOP, BB_NO_SPUR_REJECT)
#         bb_configure_acquisition(self.handle, BB_MIN_AND_MAX, BB_LOG_SCALE)
#         bb_configure_proc_units(self.handle, BB_POWER)
#
#     def change_ref_lvl(self, ref_level=-30.0):
#         bb_configure_level(self.handle, ref_level, BB_AUTO_ATTEN)
#
#     def change_freq_span_hz(self, center_freq, span):
#         bb_configure_center_span(self.handle, center_freq, span)
#
#     def change_ref_level(self, ref_level):
#         bb_configure_level(self.handle, ref_level, BB_AUTO_ATTEN)
#
#     def change_rbw_vbw_span_sweept(self, rbw=10.0e3, vbw=10.0e3, sweep_time=0.001):
#         bb_configure_sweep_coupling(self.handle, rbw, vbw, sweep_time, BB_RBW_SHAPE_FLATTOP, BB_NO_SPUR_REJECT)
#
#     def get_trace_info(self):
#         # Initialize
#         bb_initiate(self.handle, 0, 0) # BB_SWEEPING
#         query = bb_query_trace_info(self.handle)
#         self.sweep_size = query["sweep_size"]
#         self.start_freq = query["start_freq"]
#         self.bin_size = query["bin_size"]
#
#     def get_sweep_status(self):
#         self.sweep_max_stat = bb_fetch_trace_32f(self.handle, self.sweep_size)["status"]
#         return self.sweep_max_stat
#
#     def get_sweep(self):
#         self.sweep_max = bb_fetch_trace_32f(self.handle, self.sweep_size)["max"]
#         return self.sweep_max
#
#     def get_freqs(self):
#         freqs = [self.start_freq + i * self.bin_size for i in range(self.sweep_size)]
#         i = self.sweep_max.argmax()
#         print(f"freq is :{freqs[i]}")
#         return freqs
#
#     def get_freq_peak(self):
#         freqs = [self.start_freq + i * self.bin_size for i in range(self.sweep_size)]
#         self.get_sweep()
#         i = self.sweep_max.argmax()
#         return freqs[i]
#
#     def close_device(self):
#         ''' Device no longer needed, close it'''
#         bb_close_device(self.handle)


class bb60c_scpi:
    def __init__(self):
        self.check_spike()
        self.params = [3000000000.0, 50000000.0, -30.0, 1e6, 1e4]
        self.rm = pyvisa.ResourceManager()
        try:
            self.BB60C = self.rm.open_resource('TCPIP0::localhost::5025::SOCKET', write_termination='\n')
        except:
            self.close_spike()
            self.recover()
        self.BB60C.read_termination = '\n'
        print('spike 1')

    def freq(self, freq=3000000000.0):
        print('spike 4')
        try:
            self.params[0] = freq
            self.BB60C.write(f':FREQuency:CENTer {freq}')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()

    def span(self, span=50000000.0):
        print('spike 5')
        try:
            self.params[1] = span
            self.BB60C.write(f':FREQuency:SPAN {span}')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()

    def ref_lvl(self, ref=-30.0):
        print('spike 6')
        try:
            self.params[2] = ref
            self.BB60C.write(f':POWer:RF:RLEVel {ref}DBM')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()

    def rbw_auto(self):
        try:
            self.BB60C.write(f':BANDwidth:RESolution:AUTO ON')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()

    def rbw(self, rbw=1e6):
        print('spike 7')
        try:
            self.params[3] = rbw
            self.BB60C.write(f':BANDwidth:RESolution {rbw}')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()

    def vbw_auto(self):
        try:
            self.BB60C.write(f':BANDwidth:VIDeo:AUTO ON')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()

    def vbw(self, vbw=1e4):
        try:
            self.params[4] = vbw
            self.BB60C.write(f':BANDwidth:VIDeo {vbw}')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()

    def cont1_sngle0(self, con):
        try:
            if con == 0:
                self.BB60C.write(f':INITiate:CONTinuous OFF')
            elif con == 1:
                self.BB60C.write(f':INITiate:CONTinuous ON')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()

    def mark_to_freq(self, freq):
        try:
            self.BB60C.write(f':CALCulate:MARKer:X {freq}')
        except:
            self.close_device()
            time.sleep(3)
            self.recover()
            self.mark_to_freq(freq)

    def sys_preset(self):
        try:
            print('spike benny')
            self.BB60C.write(f':SYSTem: PRESet')
            time.sleep(4)
        except:
            self.close_device()
            time.sleep(3)
            print('spike benny1')
            self.recover()
            self.sys_preset()

    def peak_search(self):
        print('spike 2')
        result = []
        try:
            self.BB60C.write(':CALCulate:MARKer:MAXimum')
            time.sleep(0.1)
            temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:X?')
            freq_max = temp_values[0]
            result.append(freq_max)
            temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:Y?')
            real_max = temp_values[0]
            result.append(real_max)

            if len(result) > 1:
                return result
            elif result is None:
                time.sleep(3)
                self.peak_search()
            else:
                self.peak_search()
        except:
            self.close_device()
            time.sleep(3)
            self.recover()
            self.peak_search()

    def read_ref_lvl(self):
        try:
            self.BB60C.write(':POWer:RF:RLEVel?')
            return self.BB60C.read_bytes(3).decode()
        except:
            self.close_spike()
            time.sleep(3)
            self.recover()
            self.read_ref_lvl()

    def recover(self):
        print('spike 3')
        self.close_spike()
        self.check_spike()
        self.rm = pyvisa.ResourceManager()
        time.sleep(0.1)
        try:
            self.BB60C = self.rm.open_resource('TCPIP0::localhost::5025::SOCKET', write_termination='\n')
            print('rm has done')
        except:
            print('spike recover except  ')
            self.recover()
        self.BB60C.read_termination = '\n'
        time.sleep(0.5)
        self.sys_preset()
        time.sleep(0.5)
        self.freq(self.params[0])
        time.sleep(0.1)
        self.span(self.params[1])
        time.sleep(0.1)
        self.ref_lvl(self.params[2])
        time.sleep(0.1)
        self.rbw(self.params[3])
        time.sleep(0.1)
        self.vbw(self.params[4])
        time.sleep(0.1)
        self.BB60C.write(f':CALCulate:MARKer:X {self.params[0]}')

    def get_peak_search(self, freq=3050000000.0, span=10000000.0, ref=-1):
        result = []
        self.BB60C.write(f':FREQuency:CENTer {freq}')
        time.sleep(0.1)
        self.BB60C.write(f':FREQuency:SPAN {span}')
        time.sleep(0.1)
        if ref != -1:
            self.BB60C.write(f':POWer:RLEVel:OFFSet {ref}')
        self.BB60C.write(f':BANDwidth:RESolution:AUTO ON')
        time.sleep(0.1)
        self.BB60C.write(f':BANDwidth:VIDeo:AUTO ON')
        time.sleep(0.1)
        self.BB60C.write(f':INITiate:CONTinuous OFF')
        time.sleep(0.1)
        self.BB60C.write(f':CALCulate:MARKer:X {freq}')
        time.sleep(0.1)
        self.BB60C.write(':CALCulate:MARKer:MAXimum')
        time.sleep(0.1)
        temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:X?')
        freq_max = temp_values[0]
        result.append(freq_max)
        temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:Y?')
        real_max = temp_values[0]
        result.append(real_max)
        self.BB60C.write(f':INITiate:CONTinuous ON')
        return result

    def get_peak_search_rbw_vbw(self, freq=3000000000.0, span=10000000.0, ref=-30, rbw=1e6, vbw=1e4):
        result = []
        self.BB60C.write(f':FREQuency:CENTer {freq}')
        time.sleep(0.1)
        self.BB60C.write(f':FREQuency:SPAN {span}')
        time.sleep(0.1)
        self.BB60C.write(f':BANDwidth:RESolution {rbw}')
        time.sleep(0.1)
        self.BB60C.write(f':BANDwidth:VIDeo {vbw}')
        time.sleep(0.1)
        self.BB60C.write(f':INITiate:CONTinuous OFF')
        time.sleep(0.1)
        self.BB60C.write(f':CALCulate:MARKer:X {freq}')
        time.sleep(0.1)
        self.BB60C.write(':CALCulate:MARKer:MAXimum')
        time.sleep(0.1)
        temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:X?')
        freq_max = temp_values[0]
        result.append(freq_max)
        temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:Y?')
        real_max = temp_values[0]
        result.append(real_max)
        self.BB60C.write(f':INITiate:CONTinuous ON')
        return result

    def get_power_in_freq(self, freq=3000000000.0, span=20000000.0, ref=-1):
        result = []
        self.BB60C.write(f':FREQuency:CENTer {freq}')
        time.sleep(0.1)
        self.BB60C.write(f':FREQuency:SPAN {span}')
        time.sleep(0.1)
        self.BB60C.write(f':CALCulate:MARKer:X {freq}')
        time.sleep(0.1)
        if ref != -1:
            self.BB60C.write(f':POWer:RLEVel:OFFSet {ref}')
        self.BB60C.write(f':BANDwidth:RESolution:AUTO ON')
        time.sleep(0.1)
        self.BB60C.write(f':BANDwidth:VIDeo:AUTO ON')
        time.sleep(0.1)
        temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:X?')
        freq = temp_values[0]
        result.append(freq)
        temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:Y?')
        real = temp_values[0]
        result.append(real)
        return result

    def get_power_in_freq_rbw_vbw(self, freq=3000000000.0, span=20000000.0, rbw=1e6, vbw=1e4):
        result = []
        self.BB60C.write(f':FREQuency:CENTer {freq}')
        time.sleep(0.1)
        self.BB60C.write(f':FREQuency:SPAN {span}')
        time.sleep(0.1)
        self.BB60C.write(f':BANDwidth:RESolution {rbw}')
        time.sleep(0.1)
        self.BB60C.write(f':BANDwidth:VIDeo {vbw}')
        time.sleep(0.1)
        self.BB60C.write(f':CALCulate:MARKer:X {freq}')
        time.sleep(0.1)
        temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:X?')
        freq = temp_values[0]
        result.append(freq)
        temp_values = self.BB60C.query_ascii_values(':CALCulate:MARKer:Y?')
        real = temp_values[0]
        result.append(real)
        return result

    def oc_bw(self, freq=3000000000.0, span=20000000.0):
        '''gets freq and span
        returns : center freq, ocbw power, occupied bw'''
        result = []
        self.BB60C.write(f':FREQuency:CENTer {freq}')
        time.sleep(0.1)
        self.BB60C.write(f':FREQuency:SPAN {span}')
        time.sleep(0.1)
        self.BB60C.write(f':OBWidth:STATe ON')
        time.sleep(0.1)
        self.BB60C.write(f':OBWidth:PERC 99')
        time.sleep(0.1)
        temp_values = self.BB60C.query_ascii_values(':OBWidth:CENTer?')
        freq_center = temp_values[0]
        result.append(freq_center)
        temp_values = self.BB60C.query_ascii_values(':OBWidth:POWer?')
        power_ocbw = temp_values[0]
        result.append(power_ocbw)
        temp_values = self.BB60C.query_ascii_values(':OBWidth:OBWidth?')
        ocbw = temp_values[0]
        result.append(ocbw)
        print(result)
        return result

    def chPwrSwp(self, freq=3000000000.0, span=50000000.0):
        self.BB60C.write(f':CHPower:STATe ON')
        self.BB60C.write(f':FREQuency:CENTer {freq}')
        self.BB60C.write(f':FREQuency:SPAN {span}')
        self.BB60C.write(f':CHANnel: WIDth 20MHz')

    def read_chpwr(self):
        chpwr_value = self.BB60C.query_ascii_values(f'CHP:CHP?')
        return chpwr_value[0]

    def get_evm(self, freq_ghz=3, RfLev_dbm=-20, sym_rate_mhz=2.24):
        '''
        This func returns RMS EVM avg%(1), Freq Err avg as Hz(9), Rf Pwr avg as dBm(12)
        SNR avg as dB(13)
        '''
        result = ''
        self.BB60C.write("INSTRUMENT:SELECT DDEMOD")
        self.BB60C.write("INIT:CONT ON")
        self.BB60C.write(f"DDEMOD:FREQ:CENT {freq_ghz}GHz")
        self.BB60C.write(f"DDEMOD:POW:RF:RLEV {RfLev_dbm}DBM")
        self.BB60C.write(f"DDEMOD:SRAT {sym_rate_mhz}MHz")
        self.BB60C.write("DDEMOD:MOD QPSK")
        self.BB60C.write("DDEMOD:RLEN 64")
        time.sleep(3)
        self.BB60C.write("INIT:CONT OFF")
        # BB60C.query_ascii_values(':FORMat:TRACe:DATA?', converter='s')
        time.sleep(3)  # reading data
        old_timeotut = BB60C.timeout
        # print(BB60C.query(":SYSTem:DEVice:ACTive?"))
        self.BB60C.timeout = 6000
        self.BB60C.write(":FETCH:DDEMOD? 1")
        result1 = self.BB60C.read_bytes(6)
        result += result1.decode()
        self.BB60C.write(":FETCH:DDEMOD? 9")
        result1 = self.BB60C.read_bytes(10)
        result += result1.decode()
        self.BB60C.write(":FETCH:DDEMOD? 12")
        result2 = self.BB60C.read_bytes(6)
        result += result2.decode()
        self.BB60C.write(":FETCH:DDEMOD? 13")
        result3 = self.BB60C.read_bytes(6)
        evm_sum = result1.decode()
        result += result3.decode()

        self.BB60C.timeout = old_timeotut
        self.BB60C.read_termination = '\n'
        return result

    def read_errors(self):
        self.BB60C.write(':SYSTem:ERRor?')
        return self.BB60C.read_bytes(10).decode()

    def check_spike(self):
        import os
        import psutil
        import time

        if not ("Spike.exe" in (p.name() for p in psutil.process_iter())):
            os.startfile("C:/Program Files/Signal Hound/Spike/Spike.exe")
            time.sleep(6)

    def close_spike(self):
        import os
        import psutil
        import time
        print('spike 7')
        if "vmware.exe" in (p.name() for p in psutil.process_iter()):
            os.system("taskkill /f /im vmware.exe")
            time.sleep(1)

        if "Spike.exe" in (p.name() for p in psutil.process_iter()):
            os.system("taskkill /f /im Spike.exe")
            time.sleep(1)

    def close_device(self):
        ''' Device no longer needed, close it'''
        # bb_close_device(self.handle)
        self.BB60C.close()
        self.rm.close()


def testing_the_bb60c():
    mybb60csa = My_bb60c_sa()
    mybb60csa.configure_device()
    mybb60csa.get_trace_info()
    print(mybb60csa.get_sweep())
    print("===================")
    print(mybb60csa.get_freqs())
    print("===================")
    print(mybb60csa.get_sweep().max())
    mybb60csa.close_device()
    print('Done')


def testing_demod_with_scpi():
    mybb60csa = bb60c_scpi()
    mybb60csa.get_evm()


def testing_the_timeout():
    rm = pyvisa.ResourceManager()
    BB60C = rm.open_resource('TCPIP0::localhost::5025::SOCKET', write_termination='\n')
    print(BB60C.timeout)
    BB60C.timeout = 5000
    print(BB60C.timeout)
    print(BB60C.read_termination)
    BB60C.write('*IDN?')
    print(BB60C.read_bytes(30))


def test_peak_search():
    mybb60csa = bb60c_scpi()
    mybb60csa.freq()
    mybb60csa.span()
    mybb60csa.ref_lvl()
    mybb60csa.rbw()
    mybb60csa.vbw()
    print(mybb60csa.peak_search())
    mybb60csa.close_device()


def check_spike():
    import os
    import psutil
    import time
    # import pygetwindow as gw

    if not ("Spike.exe" in (p.name() for p in psutil.process_iter())):
        os.startfile("C:/Program Files/Signal Hound/Spike/Spike.exe")
        time.sleep(5)
        # spike = gw.getWindowsWithTitle('Spike')
        # print(skipe)
        # for item in spike:
        #    item.minimize()


def close_spike():
    import os
    import psutil
    import time

    if "vmware.exe" in (p.name() for p in psutil.process_iter()):
        os.system("taskkill /f /im vmware.exe")
        time.sleep(1)

    if "Spike.exe" in (p.name() for p in psutil.process_iter()):
        os.system("taskkill /f /im Spike.exe")
        time.sleep(1)


def bb60c_scpi_test():
    mybb60csa = bb60c_scpi()
    mybb60csa.chPwrSwp()
    mybb60csa.rbw(3 * 1e6)
    time.sleep(0.001)
    print(mybb60csa.read_chpwr())
    mybb60csa.close_device()


def bb60c_api():
    mybb60c_api = My_bb60c_sa()
    # freq, span, rbw, vbw, reflvl, peak_search
    mybb60c_api.configure_mydevice()
    mybb60c_api.get_trace_info()
    mybb60c_api.freq()
    mybb60c_api.span()
    mybb60c_api.ref_lvl()
    mybb60c_api.rbw()
    mybb60c_api.vbw()
    res = mybb60c_api.peak_search()
    print(f"result is {res}")
    mybb60c_api.close_device()


if __name__ == "__main__":
    # !/usr/bin/python
    import sys
    import usb.core

    # find USB devices
    #dev = usb.core.find(find_all=True)
    # loop through devices, printing vendor and product ids in decimal and hex
    #for cfg in dev:
    #    sys.stdout.write('Decimal VendorID=' + str(cfg.idVendor) + ' & ProductID=' + str(cfg.idProduct) + '\n')
    #    sys.stdout.write('Hexadecimal VendorID=' + hex(cfg.idVendor) + ' & ProductID=' + hex(cfg.idProduct) + '\n\n')
    # import pdb
    while(1):
        print('start')
        mybb60c_api = bb60c_scpi()
        time.sleep(0.1)
        mybb60c_api.ref_lvl(-20)
        mybb60c_api.spi
        print('end')
    # # mybb60c_api.check_spike()
    # # mybb60c_api.close_spike()
    # # mybb60c_api.read_errors()
    #     print('\nDone')
    #     # time.sleep(3)