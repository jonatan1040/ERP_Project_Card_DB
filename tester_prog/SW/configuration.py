# import logging
import pathlib
from configparser import ConfigParser
from Tests.commFunctions import get_params_file, get_base_dir


class Configuration:
    # def __init__(self, config_file :str):
    def __init__(self):
        self.config = ConfigParser()
        # self.config.read(config_file)
        try:
            self.target_ip_addr = get_params_file()["ips"]["unit_ip"]
            print(f'self.target_ip_addr:{self.target_ip_addr}')
            # self.target_ip_addr = self.config.get('general_params','target_ip_addr')
        except Exception as e:
            raise Exception(f'Cant find target_ip_addr in DB')
        try:
            # self.logging_level = self.config.get('general_params','logging_level')
            self.logging_level = "DEBUG"
        except Exception as e:
            raise Exception(f'Cant find logging_level in {self.logging_level}')
            # raise Exception(f'Cant find logging_level in {config_file}')

        try:
            self.download_sw_file = pathlib.Path(get_base_dir(),get_params_file()['paths']['swu_download']+'.zip').as_posix()
            print(f"this is self.download_sw_file:{self.download_sw_file}") # D:\PycharmProjects\mvp\ERP_Project_Card_DB\burn_versions\download\KU9992.zip
            # self.download_sw_file = self.config.get('release_params','sw_app_file')
        except Exception as e:
            raise Exception(f'Cant find sw_app_file in folder {self.download_sw_file}')

        print(self.target_ip_addr)
        print(self.download_sw_file)
        print(self.logging_level)


if __name__ == '__main__':
    try:
        conf = Configuration()
        # conf = Configuration('c:/temp/sw_download.ini')
    except Exception as e:
        print(e)





