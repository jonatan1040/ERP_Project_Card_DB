from pywifi import PyWiFi, Profile
from datetime import *
import time
import json
from pywifi import const


class Wifi_Connection:
    def __init__(self):
        from Tests.commFunctions import get_params_file
        self.wifi = PyWiFi()
        self.iface = None
        self.parameters = get_params_file()
        self.usb_device_wifi = self.parameters['wifi_devices']['terminal_device_name']
        self.pc_wifi = self.parameters['wifi_devices']['hub_device_name']

    def find_ifaces(self):
        """Find available WiFi interfaces."""
        return self.wifi.interfaces()

    def select_interface(self):
        """Selects the Realtek USB WiFi adapter if available."""
        for iface in self.find_ifaces():
            if self.usb_device_wifi in iface.name():
                self.iface = iface
                print(f"Selected interface: {iface.name()}")
                return
        print("Realtek interface not found.")

    def disconnect_interface(self):
        """Disconnects the selected interface from a connected network."""
        if self.iface is None:
            print("No interface selected.")
            return

        if self.iface.status() == const.IFACE_CONNECTED:
            print(f"Disconnecting {self.iface.name()}...")
            self.iface.disconnect()
            time.sleep(2)
            print("Disconnected.")
        else:
            print("Interface is not connected to any network.")

    def connect_to_network(self, ssid, password):
        """Connects to a WiFi network using SSID & password."""
        if self.iface is None:
            print("No interface selected. Please run select_interface() first.")
            return

        self.disconnect_interface()  # Ensure it's disconnected

        profile = Profile()
        profile.ssid = ssid
        profile.auth = const.AUTH_ALG_OPEN
        profile.akm.append(const.AKM_TYPE_WPA2PSK)  # WPA2 authentication
        profile.cipher = const.CIPHER_TYPE_CCMP
        profile.key = password

        self.iface.remove_all_network_profiles()
        tmp_profile = self.iface.add_network_profile(profile)

        print(f"Connecting to {ssid}...")
        self.iface.connect(tmp_profile)
        time.sleep(10)  # Wait for connection

        if self.iface.status() == const.IFACE_CONNECTED:
            print(f"Connected to {ssid} successfully!")
            return True
        else:
            print(f"Failed to connect to {ssid}.")
            return None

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
    # Example Usage
    wifi_conn = Wifi_Connection()
    wifi_conn.select_interface()
    wifi_conn.connect_to_network("29600000000101", "admin123")
    time.sleep(10)
    wifi_conn.disconnect_interface()

