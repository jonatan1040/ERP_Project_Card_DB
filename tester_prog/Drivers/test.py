import logging
import pdb
import time
from struct import unpack

from Drivers.Terminal.ReadEthData import ReceiveData
from Tests.all_init import allInitDefinitions


# def get_terminal_packets():
#     FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
#     # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
#     print("receiving ...")
#     rcvD = ReceiveData()
#     rcvD.send_receive_order()
#     for [data, addr] in rcvD.start_receiving():
#         logging.debug(f"data {data[0]} addr {addr}")
#         print(f"data {data} addr {addr}")
#         # logging.info(f"{data[0]}")
#         rcvD.updateFeildsFromInputMsg()
#
#
# if __name__ == "__main__":
#     get_terminal_packets()


class get_terminal_packets(allInitDefinitions):
    def __init__(self):
        self.timer = 10
        self.modemSync_count = 0
        self.modemSync = 0
        self.modemSnr = 0
        self.totPacksT = 0
        self.crcT = 0
        self.dropedT = 0
        self.rx_freq_offset = 0
        # self.config_tester_card_downlink = config_tester_card_downlink
        print("init ...")
        # self.rcvD = ReceiveData()
        self.rcvD.send_receive_order()

    def get_packets(self, timer=10):
        self.timer = timer
        print("receiving ...")
        self.modemSync_count = 0
        start = time.time()
        # self.config_tester_card_downlink()
        for [data, addr] in self.rcvD.start_receiving():
            logging.debug(f"data {data[0]} addr {addr}")
            print(f"data {data} addr {addr}")
            # logging.info(f"{data[0]}")
            # self.update_link_params_T()
            self.rcvD.updateFeildsFromInputMsg()
            if data[0] == 38:
                self.strFormats = self.all_strck.strFormats
                params_var = unpack(self.strFormats["modemParamMsg"], data)
                # print(f'38 modemParamMsg - {params_var}')
                # print(f'type(38 modemParamMsg) - {type(params_var)}')
                # self.all_strck.modemParamMsg["opcode"] = params_var[0]
                self.modemSnr = params_var[1] / 16  # --- textBox_EbN0_Graph
                self.rx_freq_offset = params_var[2]
                self.modemSync = params_var[3]
                # self.all_strck.modemParamMsg["modemEnN0Rem"] = params_var[4]
                print(f"self.modemSnr:{self.modemSnr}")
                print(f"self.modemSync:{self.modemSync}")
                print(f"self.rx_freq_offset:{self.rx_freq_offset}")
            # elif data[0] == 90:
            #     # if len(data) == 28:
            #     params_var = unpack(self.strFormats["dataStatusRepMsg"], data)
            #     print(f'90 dataStatusRepMsg - {params_var}')
            #     self.totPacksT += params_var[2]
            #     self.crcT += params_var[3]
            #     self.dropedT += params_var[5]
            #     print(f"self.totPacksT:{self.totPacksT}")
            #     print(f"self.crcT:{self.crcT}")
            #     print(f"self.dropedT:{self.dropedT}")
            # self.rcvD.all_strck.dataStatusRepMsg = {
            #     "rcvMsgCnt": params_var[2],
            #     "crcErrCnt": params_var[3],
            #     "dropPackCnt": params_var[5],
            # }
            # print(f"rcvMsgCnt:{self.all_strck.dataStatusRepMsg['rcvMsgCnt']}")
            # print(f"crcErrCnt:{self.all_strck.dataStatusRepMsg['crcErrCnt}']}")
            # print(f"dropPackCnt:{self.all_strck.dataStatusRepMsg['modemSync}']}")
            # else:
            #     print(f"! ----- dataStatusRepMsg was not in the right size {len(self.data)}. ----------- !")
            #     logging.info(f"! ----- dataStatusRepMsg was not in the right size {len(self.data)}. ----------- !")
            self.update_link_params_T()
            end = time.time()
            # if self.modemSync == 1 and -1<self.modemSnr<1 or end - start > float(self.timer):
            #     self.rx_freq_offset = self.rcvD.all_strck.modemParamMsg['modemEstFreq']
            #     print(f"self.modemSync_count: {self.modemSync_count}")
            #     break
            # elif self.modemSync == 1 and self.modemSync_count > 3:
            #     self.rx_freq_offset = self.rcvD.all_strck.modemParamMsg['modemEstFreq']
            #     print(f"self.modemSync_count: {self.modemSync_count}")
            #     break
            # elif self.modemSync == 1:
            #     self.modemSync_count += 1
            if end - start > float(self.timer):
                print(f"start:{start},end:{end},end-start:{end - start}")
                break
        self.terminal_sync_data = {'modemSync':self.modemSync,'modemSnr':self.modemSnr,
                                   'rx_freq_offset':self.rx_freq_offset,'totPacksT':self.totPacksT,
                                   'crcT':self.crcT,'dropedT':self.dropedT}
        # pdb.set_trace()
        return self.terminal_sync_data

    def update_link_params_T(self):
        print(f"update_link_params_T")

        self.totPacksT += self.rcvD.all_strck.dataStatusRepMsg["rcvMsgCnt"]
        if self.totPacksT > 65535:
            self.totPacksT = 0
        print(f"self.totPacksT:{self.totPacksT}")
        self.crcT += self.rcvD.all_strck.dataStatusRepMsg["crcErrCnt"]
        if self.crcT > 65535:
            self.crcT = 0
        self.dropedT += self.rcvD.all_strck.dataStatusRepMsg["dropPackCnt"]
        print(f"self.crcT:{self.crcT}")
        if self.dropedT > 65535:
            self.dropedT = 0
        print(f"self.dropedT:{self.dropedT}")
        print(f"self.totPacksT, self.crcT, self.dropedT : {self.totPacksT}, {self.crcT}, {self.dropedT}\n")

if __name__ == "__main__":
    # from Tests.full_link import full_link
    # fl = full_link()
    # print(f'11111111{fl.config_tester_card_downlink}')
    # print(f'22222222{type(fl.config_tester_card_downlink)}')
    # l = get_terminal_packets(fl.config_tester_card_downlink)
    l = get_terminal_packets()
    l.get_packets()