# -*- coding: utf-8 -*-

# This example configures the receiver for a basic sweep and
# plots the sweep. The x-axis frequency is derived from the start_freq
# and bin_size values returned after configuring the device.
from Tests.all_init import allInitDefinitions
from bbdevice.bb_api import *
import matplotlib.pyplot as plt
import seaborn as sns; sns.set() # styling


class bb60c_scpi2(allInitDefinitions):
    def __init__(self):
        self.freqs = None
        self.trace_max = None
        self.max_trace_index = None
        self.bin_size = None
        self.start = None
        self.trace_len = None
        self.query = None
        self.handle = None

    def open_device(self):
        # Open device
        self.handle = bb_open_device()["handle"]

    def tcxo_configure(self,center=3.0 * 1e9,span=0.2 * 1e6,ref_level= -40.0,rbw=0.1 * 1e3, vbw=0.1 * 1e3,sweep_time=0.001):
        # Configure device
        # bb_configure_center_span(self.handle, 3.1 * 1e9, 100 * 1e6)
        # bb_configure_ref_level(self.handle, -20.0)
        print(f'center:{center}')
        print(f'span:{span}')
        print(f'ref_level:{ref_level}')
        print(f':rbw{rbw}')
        print(f':vbw{vbw}')
        print(f':sweep_time{sweep_time}')
        bb_configure_center_span(self.handle, center, span)
        bb_configure_ref_level(self.handle, ref_level)
        bb_configure_sweep_coupling(self.handle, rbw, vbw, sweep_time, BB_RBW_SHAPE_FLATTOP, BB_NO_SPUR_REJECT)

    def tcxo_initialize(self):
        # Initialize
        bb_initiate(self.handle, BB_SWEEPING, 0)
        self.query = bb_query_trace_info(self.handle)
        print(f'query:{self.query}')
        self.trace_len = self.query["trace_len"]
        self.start = self.query["start"]
        self.bin_size = self.query["bin_size"]

    def tcxo_peak_search(self):
        # Get sweep
        self.trace_max = bb_fetch_trace_32f(self.handle, self.trace_len)["trace_max"]
        print(f'trace_max:{self.trace_max}')
        for i in range(len(self.trace_max)):
            if self.trace_max[i] == max(self.trace_max):
                self.max_trace_index = i
        print(f'self.max_trace_index:{self.max_trace_index}')
        # print(f'index is:{self.trace_max.index(max(self.trace_max))}')
        print(f'self.trace_max2:{max(self.trace_max)}')
        self.freqs = [self.start + i * self.bin_size for i in range(self.trace_len)]
        # print(f'self.freqs:{self.freqs}')
        print(f'freq:{self.freqs[self.max_trace_index]}')
        self.plot(self.freqs,self.trace_max)
        return [self.freqs[self.max_trace_index],max(self.trace_max)]

    def plot(self,xAxis,yAxis):
        # Plot
        self.pltC.plotChart(xAxis, yAxis)
        self.pltC.saveTheChart(f"TCXO FROM API")
        self.pltC.refreshPlot()
        # plt.plot(self.freqs, self.trace_max)
        # plt.show()

    def close_device(self):
        # Device no longer needed, close it
        bb_close_device(self.handle)

    def check(self):
        bbAbort()
        bb_configure_IO(self.handle,BB_PORT1_EXT_REF_IN,)


if __name__ == "__main__":
    bb60c = bb60c_scpi2()
    bb60c.open_device()
    bb60c.tcxo_configure()
    bb60c.tcxo_initialize()
    bb60c.tcxo_peak_search()
    bb60c.plot()
    bb60c.close_device()