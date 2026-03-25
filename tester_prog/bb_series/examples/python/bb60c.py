import pathlib
import pdb
import time
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from bb_series.examples.python.bbdevice import bb_api
from Tests.commFunctions import get_base_dir, get_params_file, get_serial_number, get_file_debugger

sns.set()  # styling


class bb60c_scpi2():
    def __init__(self,test_name):
        self.freqs = None
        self.trace_max = None
        self.trace_max_raw = None
        self.max_trace_index = None
        self.max_trace_index_raw = None
        self.bin_size = None
        self.start = None
        self.trace_len = None
        self.query = None
        self.handle = None
        self.err = ''
        self.test_name = test_name

        # if main unit directory doesn't exist
        self.dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
        self.filename = pathlib.Path(get_base_dir(), get_params_file()["paths"]["plotAchart"])
        self.filename = str(self.filename).replace('{sn}', get_serial_number())
        self.filename = str(self.filename).replace('{dt}', datetime.now().strftime('%d-%m-%Y'))
        self.filename = pathlib.Path(self.filename,'sa_plots',self.test_name+self.dt)
        print(f'path:{self.filename}')
        # get_file_debugger().debug(f'path:{self.filename}')
        self.filename.mkdir(exist_ok=True,parents=True)

    def open_device(self):
        # Open device
        self.handle = bb_api.bb_open_device()["handle"]
        print(f'error:{self.get_err()}')
        # get_file_debugger().debug(f'error:{self.get_err()}')

    def device_configure(self, center=3.0 * 1e9, span=0.2 * 1e6, ref_level=-40.0, rbw=0.1 * 1e3, vbw=0.1 * 1e3,
                         sweep_time=1*1e-03):
        # Configure device
        print(f'center:{center}')
        # get_file_debugger().debug(f'center:{center}')
        print(f'span:{span}')
        # get_file_debugger().debug(f'span:{span}')
        print(f'ref_level:{ref_level}')
        # get_file_debugger().debug(f'ref_level:{ref_level}')
        print(f'rbw:{rbw}')
        # get_file_debugger().debug(f'rbw:{rbw}')
        print(f'vbw:{vbw}')
        # get_file_debugger().debug(f'vbw:{vbw}')
        print(f'sweep_time:{sweep_time}')
        # get_file_debugger().debug(f'sweep_time:{sweep_time}')

        bb_api.bb_configure_ref_level(self.handle, float(ref_level))
        bb_api.bb_configure_center_span(self.handle, float(center), float(span))
        bb_api.bb_configure_sweep_coupling(self.handle, float(rbw), float(vbw), float(sweep_time), bb_api.BB_RBW_SHAPE_FLATTOP,
                                           bb_api.BB_NO_SPUR_REJECT)
        bb_api.bb_configure_acquisition(self.handle, bb_api.BB_AVERAGE, bb_api.BB_LOG_SCALE) #bb_api.BB_LOG_FULL_SCALE
        self.device_initialize()

    def device_initialize(self):
        # Initialize
        bb_api.bb_initiate(self.handle, bb_api.BB_SWEEPING, 0)
        self.query = bb_api.bb_query_trace_info(self.handle)
        print(f'query:{self.query}')
        # get_file_debugger().debug(f'query:{self.query}')
        self.trace_len = self.query["trace_len"]
        self.start = self.query["start"]
        self.bin_size = self.query["bin_size"]

    def peak_search(self):
        # Get sweep
        self.fetchtrace = bb_api.bb_fetch_trace_32f(self.handle, self.trace_len)
        print(f'self.fetchtrace: {self.fetchtrace}')
        # get_file_debugger().debug(f'self.fetchtrace: {self.fetchtrace}')
        self.trace_max_raw = self.fetchtrace["trace_max"]
        print(f'pout from sa:{self.trace_max_raw}')
        # get_file_debugger().debug(f'pout from sa:{self.trace_max_raw}')
        print(f'len(self.trace_max_raw):{len(self.trace_max_raw)}')
        # get_file_debugger().debug(f'len(self.trace_max_raw):{len(self.trace_max_raw)}')
        # for i in range(len(self.trace_max_raw)):
        #     if self.trace_max_raw[i] == max(self.trace_max_raw):
        #         self.max_trace_index_raw = i
        import numpy as np
        self.max_trace_index_raw = np.argmax(self.trace_max_raw)
        print(f'self.max_trace_index_raw:{self.max_trace_index_raw}')
        # get_file_debugger().debug(f'self.max_trace_index_raw:{self.max_trace_index_raw}')
        print(f'max(self.trace_max_raw):{max(self.trace_max_raw)}')
        # get_file_debugger().debug(f'max(self.trace_max_raw):{max(self.trace_max_raw)}')
        print(f'min(self.trace_max_raw):{min(self.trace_max_raw)}')
        # get_file_debugger().debug(f'min(self.trace_max_raw):{min(self.trace_max_raw)}')
        self.freqs = [self.start + i * self.bin_size for i in range(self.trace_len)]
        print(f'self.freqs:{self.freqs}')
        # get_file_debugger().debug(f'self.freqs:{self.freqs}')
        center_freq_index = min(range(len(self.freqs)), key=lambda i: abs(self.freqs[i] - 3000000000.0))
        print(f'center_freq_index:{center_freq_index}')
        # get_file_debugger().debug(f'center_freq_index:{center_freq_index}')
        print(f'self.trace_max_raw[center_freq_index]:{self.trace_max_raw[center_freq_index]}')
        # get_file_debugger().debug(f'self.trace_max_raw[center_freq_index]:{self.trace_max_raw[center_freq_index]}')
        print(f'freq from sa:{self.freqs[self.max_trace_index_raw]}')
        # get_file_debugger().debug(f'freq from sa:{self.freqs[self.max_trace_index_raw]}')
        # self.plot(self.freqs,self.trace_max_raw)
        print(f'query:{self.query}')
        # get_file_debugger().debug(f'query:{self.query}')
        print(f'res3:{self.trace_max_raw[center_freq_index]}')
        # get_file_debugger().debug(f'res3:{self.trace_max_raw[center_freq_index]}')
        self.max_trace_index = int(self.max_trace_index_raw)
        self.trace_max = self.trace_max_raw.tolist()
        return [
            float(self.freqs[self.max_trace_index]),
            float(max(self.trace_max)),
            float(min(self.trace_max)),
            float(self.trace_max[center_freq_index]),
            [float(x) for x in self.trace_max],
            [float(x) for x in self.freqs]
        ]

    def plot(self, name):
        # Plot
        name = f'{name},self.trace_max is {str(max(self.trace_max))}.png'
        plt.plot(self.freqs, self.trace_max)
        name2 = pathlib.Path(self.filename, name).as_posix()
        print(f'name2:{name2}')
        # get_file_debugger().debug(f'name2:{name2}')

        plt.savefig(name2)
        plt.clf()

    def close_device(self):
        # Device no longer needed, close it
        bb_api.bbAbort(self.handle)
        bb_api.bb_close_device(self.handle)
        print(f'close_device:{self.get_err()}')
        # get_file_debugger().debug(f'close_device:{self.get_err()}')

    def check(self):
        bb_api.bbAbort()
        bb_api.bb_configure_IO(self.handle, bb_api.BB_PORT1_EXT_REF_IN, bb_api.BB_PORT2_OUT_LOGIC_LOW)

    def get_err(self):
        self.err = bb_api.bb_get_error_string(self.handle)
        print(f'self.err:{self.err}')
        # get_file_debugger().debug(f'self.err:{self.err}')
        return bb_api.bb_get_error_string('bbReferenceLevelErr')

    def abort(self):
        bb_api.bb_abort(self.handle)

    def fullpreset(self):
        bb_api.bb_preset_full(self.handle)

    def get_filename(self):
        return self.filename


if __name__ == "__main__":
    # bb60c = bb60c_scpi2()
    # pdb.set_trace()
    # genrator = KeysightDevice("192.168.1.95")
    # genrator.connect2device()
    # genrator.set_tx_frequency(3e9)
    # genrator.set_tx_power(-65)
    # print(f'genrator.get_tx_power():{genrator.get_tx_power()}')
    # genrator.set_rf_on()
    # genrator.set_rf_off()
    # no need to do commands together except after configure must use initilize
    # 10 Mhz operation
    bb60c = bb60c_scpi2()
    bb60c.open_device()
    bb60c.device_configure(center=3.0 * 1e9,span=1 * 1e9,ref_level=float(-30.0),rbw=1 * 1e6, vbw=1 * 1e6,sweep_time=0.001)
    res = bb60c.peak_search()
    bb60c.plot(f'first ')
    bb60c.close_device()
    # bb60c.open_device()
    # i=0
    # bb60c.device_configure(center=3.0 * 1e9,span=100 * 1e6,ref_level=float(-50.0),rbw=3 * 1e6, vbw=3 * 1e6,sweep_time=0.001)
    # while(i<5):
    #     time.sleep(0.1)
        # print(f'genrator.get_tx_power():{genrator.get_tx_power()}')
        # for j in range(5):
        #     print(f'peak_searcg:{j}')
        #     bb60c.peak_search()
        # res = bb60c.peak_search()
        # bb60c.plot(f'{i}')

        # pdb.set_trace()
        # if abs(abs(res[1]) - abs(res[2])) < 18:
        #     print(f'change ref level,delta is:{abs(abs(res[1]) - abs(res[2]))}')
        # print(f'delta is:{abs(abs(res[1]) - abs(res[2]))}')
        # genrator.set_tx_power(float(genrator.get_tx_power())+5)
        # i+=1
        # print(f'ERROR:{bb60c.get_err()}')
    # bb60c.close_device()
    # bb60c.open_device()
    # bb60c.check()
    # bb60c.device_configure()
    # bb60c.peak_search()
    # bb60c.plot('with 10Mhz')
    # bb60c.close_device()
    # print('done')
