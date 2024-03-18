from pywifi import PyWiFi, Profile
from datetime import *
import time
import json
from pywifi import const



class Wifi_Connection:
    def __init__(self):
        from Tests.commFunctions import get_params_file
        self.wifi = PyWiFi()
        self.unit_net_name = ''
        self.unit_net_exist = False
        self.hub_net_name = ''
        self.hub_net_exist = False
        self.iface = ''
        self.parameters = get_params_file()
        self.pc_wifi = self.parameters["wifi_devices"]["hub_device_name"] # 'TP-Link Wireless'
        self.usb_device_wifi = self.parameters["wifi_devices"]["terminal_device_name"] # 'Realtek'

    def find_ifaces(self):
        #print(f"there are {len(self.wifi.interfaces())} wifi interfaces")

        #print(f"the names are {self.wifi.interfaces()} of the wifi interfaces")
        #for n in self.wifi.interfaces():
        #    print(n.name())

        return len(self.wifi.interfaces())

    def find_terminal(self, SN="1"):
        if self.find_ifaces() > 1:
            for n in self.wifi.interfaces():
                if self.usb_device_wifi in n.name():
                    self.iface = n
            print(f"connected with {self.wifi.interfaces()[1].name()}")
        else:
            self.iface = self.wifi.interfaces()[0]
            print(f"connected with {self.wifi.interfaces()[0].name()}")
        self.iface.scan()
        time.sleep(10)
        for n in self.iface.scan_results():
            print(f"ssid - {n.ssid} key - {n.key} cipher - {n.cipher}")
            if SN in n.ssid or "".join(SN.split()) in n.ssid:  # "Static" in n.ssid //.lower() or
                self.unit_net_name = n.ssid
                self.unit_net_exist = True
                break

    def wifi_connect_to_terminal(self, SN="1"):
        '''
        checks if Static ro Dynamic terminal wifi exist and try to connect.
        :return:
        '''
        self.find_terminal(SN)
        print("self.iface " + str(self.iface))
        if self.unit_net_exist:
            if self.find_ifaces() > 1:
                for n_face in self.wifi.interfaces():
                    n_face.disconnect()
                    #print(f"disconnect all wifi-s from {n_face.name()}")
            self.iface.disconnect()
            time.sleep(1)
            #print(self.iface.status())

            '''assert self.iface.status() in \
                   [const.IFACE_DISCONNECTED, const.IFACE_INACTIVE]'''

            profile = Profile()
            profile.ssid = self.unit_net_name  # 'Hisky_Static_Terminal_2'
            profile.auth = const.AUTH_ALG_OPEN
            from Tests.commFunctions import get_is_sau
            if not get_is_sau():
                profile.akm.append(const.AKM_TYPE_WPA2PSK)
                profile.cipher = const.CIPHER_TYPE_CCMP
                profile.key = 'admin123'  # 'admin123'
            self.iface.remove_all_network_profiles()
            tmp_profile = self.iface.add_network_profile(profile)
            self.iface.connect(tmp_profile)
            #print("self.iface.status()" + self.iface.status())
            time.sleep(10)
            # assert self.iface.status() == const.IFACE_CONNECTED
            if self.unit_net_exist:
                return self.unit_net_name
        else:
            print("Terminal wifi with name searched wasn't found.")

    def wifi_disconnect_from_terminal(self):
        self.iface.disconnect()

    def find_hub(self):
        if self.find_ifaces() > 1:
            for n in self.wifi.interfaces():
                if self.pc_wifi in n.name():
                    self.iface = n
        else:
            self.iface = self.wifi.interfaces()[0]  # Realtech wifi interface
        self.iface.scan()
        time.sleep(10)
        for n in self.iface.scan_results():
            # print(f"ssid - {n.ssid} key - {n.key} cipher - {n.cipher}")
            if "debug" in n.ssid:  # "Static" in n.ssid or
                self.hub_net_name = n.ssid
                self.hub_net_exist = True
                break

    def wifi_connect_to_hub(self):
        '''
        checks if debugRF hub wifi exist and try to connect.
        :return:
        '''
        self.find_hub()
        if self.hub_net_exist:
            '''if self.find_ifaces() > 1:
                self.iface = self.wifi.interfaces()[0]
                self.iface.disconnect()'''
                    #  print(f"disconnect all wifi-s from {n_face.name()}")

            time.sleep(1)
            # print(self.iface.status())
            '''
            assert self.iface.status() in \
                   [const.IFACE_DISCONNECTED, const.IFACE_INACTIVE]
            '''
            profile = Profile()
            profile.ssid = self.hub_net_name  # 'debugRF'
            profile.auth = const.AUTH_ALG_OPEN
            profile.akm.append(const.AKM_TYPE_WPA2PSK)
            profile.cipher = const.CIPHER_TYPE_CCMP
            profile.key = 'admin123'  # open

            self.iface.remove_all_network_profiles()
            tmp_profile = self.iface.add_network_profile(profile)

            self.iface.connect(tmp_profile)
            time.sleep(10)
            # print(self.iface.status())
            assert self.iface.status() == const.IFACE_CONNECTED
            if self.hub_net_exist:
                return self.hub_net_name
        else:
            print("hub wifi with name searched wasn't found.")


if __name__=="__main__":
    init_time = datetime.now()
    print(init_time)
    myWifi = Wifi_Connection()

    try:
        net = myWifi.wifi_connect_to_terminal("29300000000075")
    except AssertionError:
        print("AssertionError")
       # net = myWifi.wifi_connect_to_terminal()
    #print(f"connected to {net} with iface {myWifi.iface.name()}")

    #net = myWifi.wifi_connect_to_hub()
    #print(f"connected to {net} with iface {myWifi.iface.name()}")

    end_time = datetime.now()
    print(end_time)
    print(f"sum ot time is: {end_time - init_time}")
    print("Done !")

