import logging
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
        print("init ...")
        # self.rcvD = ReceiveData()
        self.rcvD.send_receive_order()

    def get_packets(self):
        print("receiving ...")
        for [data, addr] in self.rcvD.start_receiving():
            logging.debug(f"data {data[0]} addr {addr}")
            print(f"data {data} addr {addr}")
            # logging.info(f"{data[0]}")
            self.rcvD.updateFeildsFromInputMsg()


if __name__ == "__main__":
    l = get_terminal_packets()
    l.get_packets()