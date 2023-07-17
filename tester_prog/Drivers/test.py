from Tests.all_init import allInitDefinitions
from Tests.commFunctions import get_params_file, check_ping_exist


class CheckSwHwPicRegs(allInitDefinitions):
    def __init__(self,rcvD):
        self.rcvD = rcvD

    def create_check_sw_hw_pic_regs_class(self):
        check_ping_exist(get_params_file()["ips"]["unit_ip"])
        self.rcvD.disconnect_reconnect()
        print(f'connection to terminal established')


# if __name__ == "__main__":
#     create_check_sw_hw_pic_regs_class()
    # from Tests.full_link import full_link
    # fl = full_link()
    # print(f'11111111{fl.config_tester_card_downlink}')
    # print(f'22222222{type(fl.config_tester_card_downlink)}')
    # l = get_terminal_packets(fl.config_tester_card_downlink)
    # l = get_terminal_packets()
    # l.get_packets()