# import logging
import pathlib
from configparser import ConfigParser
from Tests.commFunctions import get_params_file, get_base_dir


class Configuration:
    def __init__(self):
        self.config = ConfigParser()
        try:
            self.target_ip_addr = get_params_file()["ips"]["unit_ip"]
            print(f'self.target_ip_addr:{self.target_ip_addr}')
        except Exception as e:
            raise Exception(f'Cant find target_ip_addr in DB')
        try:
            self.logging_level = "DEBUG"
        except Exception as e:
            raise Exception(f'Cant find logging_level in {self.logging_level}')
        print(self.target_ip_addr)
        print(self.logging_level)


if __name__ == '__main__':
    try:
        conf = Configuration()
        # conf = Configuration('c:/temp/sw_download.ini')
    except Exception as e:
        print(e)





