import pathlib

from Drivers.Terminal.ReadEthData import *
from Drivers.Terminal.ReadEth import *
from TesterGUI.TesterHiSGui import BASE_DIR


class both_socks:
    # ------------------------------------------------
    # -----From Here will be in main :
    # all wanted structs will be available by demand.
    # ------------------------------------------------
    stop_t_thread = False
    stop_hub_thread = False
    from Tests.commFunctions import get_params_path,get_base_dir
    dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
    filename = pathlib.Path(get_base_dir(),get_params_path()['paths']['comm_functions'])
    filename.parent.mkdir(exist_ok=True)
    filename = str(filename).replace('{dt}', dt)
    log = logging.getLogger('start_receiving')
    logging.basicConfig(filename=filename, level=logging.DEBUG)

    def rcv_the_packets(self):
        FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
        # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
        print("receiving ...")
        for [data, addr] in rcvD.start_receiving():
            logging.debug(f"data {data} addr {addr}")
            print(f"data {data} addr {addr}")
            logging.info(f"{data[0]}")
            rcvD.updateFeildsFromInputMsg()
            if self.stop_t_thread:
                break

    def send_packets(self):
        time_to_wait = 2
        while True:
            print("sending ...")
            rcvD.send_receive_order()
            iCD = Drivers.Terminal.iCDs
            all_strck = icd_strucks()
            all_strck.PICReadWriteMsg["cmd"] = iCD.SPI_READ
            all_strck.PICReadWriteMsg["data"] = 0
            sdm = Send_The_Data()
            sdm.send_the_message("PICReadWriteMsg", all_strck.PICReadWriteMsg)
            all_strck.modemRegCommandMsg["opcode"] = iCD.MODEM_REGISTER
            all_strck.modemRegCommandMsg["cmd"] = iCD.SPI_READ
            all_strck.modemRegCommandMsg["addr"] = 15  # 14 (DEC) = 0xE (HEX)
            sdm.send_the_message("modemRegCommandMsg", all_strck.modemRegCommandMsg)
            time.sleep(time_to_wait)

    def rcv_the_packets_hub(self):
        FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
        # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
        print("receiving ...")
        for [data, addr] in rcvDH.start_receiving():
            logging.debug(f"data {data} addr {addr}")
            print(f"data {data} addr {addr}")
            logging.info(f"{data[0]}")
            rcvDH.updateFeildsFromInputMsg()
            if self.stop_hub_thread:
                break

    def send_packets_hub(self):
        time_to_wait = 2
        while True:
            print("sending ...")
            rcvDH.send_hub_receive_order()
            rcvDH.send_receive_order()
            iCD = Drivers.Terminal.iCDs
            all_strck = icd_strucks()
            all_strck.PICReadWriteMsg["cmd"] = iCD.SPI_READ
            all_strck.PICReadWriteMsg["data"] = 0
            sdm = Send_The_Data()
            sdm.send_the_message("PICReadWriteMsg", all_strck.PICReadWriteMsg)
            all_strck.modemRegCommandMsg["opcode"] = iCD.MODEM_REGISTER
            all_strck.modemRegCommandMsg["cmd"] = iCD.SPI_READ
            all_strck.modemRegCommandMsg["addr"] = 15  # 14 (DEC) = 0xE (HEX)
            sdm.send_the_message("modemRegCommandMsg", all_strck.modemRegCommandMsg)
            time.sleep(time_to_wait)


class for_terminal:
    # ------------------------------------------------
    # -----From Here will be in main :
    # all wanted structs will be available by demand.
    # ------------------------------------------------
    stop_t_thread = False

    from Tests.commFunctions import get_params_path, get_base_dir
    log = logging.getLogger('start_receiving')
    dt = datetime.now().strftime('%d-%m-%Y')
    filename = pathlib.Path(get_base_dir(), get_params_path()['paths']['two_servers'])
    filename = str(filename).replace('{dt}', dt)
    filename = pathlib.Path(filename)
    filename.parent.mkdir(exist_ok=True, parents=True)
    logging.basicConfig(filename=filename, level=logging.DEBUG)

    def rcv_the_packets(self):
        FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
        # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
        print("receiving ...")
        for [data, addr] in rcvD.start_receiving():
            logging.debug(f"data {data} addr {addr}")
            print(f"data {data} addr {addr}")
            logging.info(f"{data[0]}")
            rcvD.updateFeildsFromInputMsg()
            if self.stop_t_thread:
                break

    def send_packets(self):
        time_to_wait = 2
        while True:
            print("sending ...")
            rcvD.send_receive_order()
            iCD = Drivers.Terminal.iCDs
            all_strck = icd_strucks()
            all_strck.PICReadWriteMsg["cmd"] = iCD.SPI_READ
            all_strck.PICReadWriteMsg["data"] = 0
            sdm = Send_The_Data()
            sdm.send_the_message("PICReadWriteMsg", all_strck.PICReadWriteMsg)
            all_strck.modemRegCommandMsg["opcode"] = iCD.MODEM_REGISTER
            all_strck.modemRegCommandMsg["cmd"] = iCD.SPI_READ
            all_strck.modemRegCommandMsg["addr"] = 15  # 14 (DEC) = 0xE (HEX)
            sdm.send_the_message("modemRegCommandMsg", all_strck.modemRegCommandMsg)
            time.sleep(time_to_wait)


class for_hub:
    # ------------------------------------------------
    # -----From Here will be in main :
    # all wanted structs will be available by demand.
    # ------------------------------------------------
    stop_hub_thread = False
    from Tests.commFunctions import get_params_path,get_base_dir
    dt = datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
    filename = pathlib.Path(get_base_dir(),get_params_path()['paths']['two_servers'])
    filename.parent.mkdir(exist_ok=True)
    filename = str(filename).replace('{dt}', dt)
    logging.basicConfig(filename=filename, level=logging.DEBUG)

    def rcv_the_packets(self):
        FORMAT_CONS = '%(asctime)s %(name)-12s %(levelname)8s\t%(message)s'
        # logging.basicConfig(level=logging.DEBUG, format=FORMAT_CONS)
        print("receiving ...")
        for [data, addr] in rcvDH.start_receiving():
            logging.debug(f"data {data} addr {addr}")
            print(f"data {data} addr {addr}")
            logging.info(f"{data[0]}")
            rcvDH.updateFeildsFromInputMsg()
            if self.stop_hub_thread:
                break

    def send_packets(self):
        time_to_wait = 2
        while True:
            print("sending ...")
            rcvDH.send_hub_receive_order()
            rcvDH.send_receive_order()
            iCD = Drivers.Terminal.iCDs
            all_strck = icd_strucks()
            all_strck.PICReadWriteMsg["cmd"] = iCD.SPI_READ
            all_strck.PICReadWriteMsg["data"] = 0
            sdm = Send_The_Data()
            sdm.send_the_message("PICReadWriteMsg", all_strck.PICReadWriteMsg)
            all_strck.modemRegCommandMsg["opcode"] = iCD.MODEM_REGISTER
            all_strck.modemRegCommandMsg["cmd"] = iCD.SPI_READ
            all_strck.modemRegCommandMsg["addr"] = 15  # 14 (DEC) = 0xE (HEX)
            sdm.send_the_message("modemRegCommandMsg", all_strck.modemRegCommandMsg)
            time.sleep(time_to_wait)




if __name__ == "__main__":
    fm = both_socks()

    fm1 = for_terminal()
    rcvD = ReceiveData()
    rcvD.send_receive_order()

    fm2 = for_hub()
    rcvDH = ReceiveHubData()
    rcvDH.send_hub_receive_order()
    rcvDH.send_receive_order()

    print("terminal part: ")

    t1 = threading.Thread(target=fm.rcv_the_packets)
    t1.start()
    time.sleep(3)
    fm.stop_t_thread = True
    t1.join()

    # print("hub part: ")
    #
    #
    # t2 = threading.Thread(target=fm.rcv_the_packets_hub, daemon=True)
    # t2.start()
    #t2 = threading.Thread(target=fm.send_packets_hub, daemon=True)
    #t2.start()
    time.sleep(3)



