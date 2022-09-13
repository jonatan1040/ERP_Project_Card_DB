import logging
from configparser import ConfigParser

class Configuration:
    def __init__(self, config_file :str):
        self.config = ConfigParser()
        self.config.read(config_file)
        try:
            self.target_ip_addr = self.config.get('general_params','target_ip_addr')
        except Exception as e:
            raise Exception(f'Cant find target_ip_addr in {config_file}')
        try:
            self.logging_level = self.config.get('general_params','logging_level')
        except Exception as e:
            raise Exception(f'Cant find logging_level in {config_file}')

        try:
            self.download_sw_file = self.config.get('release_params','sw_app_file')
        except Exception as e:
            raise Exception(f'Cant find sw_app_file in {config_file}')
        try:
            self.app_name = self.config.get('general_params','app_name')
        except Exception as e:
            raise Exception(f'Cant find app name in {config_file}')

        print(self.target_ip_addr)
        print(self.download_sw_file)
        print(self.logging_level)



if __name__ == '__main__':
    try:
        conf = Configuration('sw_download.ini')
    except Exception as e:
        print(e)

