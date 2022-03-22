# import logging
from configparser import ConfigParser
from Tests.commFunctions import get_params_file, get_params_path


class Configuration:
    # def __init__(self, config_file :str):
    def __init__(self):
        self.config = ConfigParser()
        # self.config.read(config_file)
        try:
            self.target_ip_addr = get_params_file()['cells'][0]['general_parameters']['unit_ip']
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
            self.download_sw_file = get_params_path()['paths']['swu_download']
            # self.download_sw_file = self.config.get('release_params','sw_app_file')
        except Exception as e:
            raise Exception(f'Cant find sw_app_file in DB')

        print(self.target_ip_addr)
        print(self.download_sw_file)
        print(self.logging_level)


if __name__ == '__main__':
    try:
        conf = Configuration()
        # conf = Configuration('c:/temp/sw_download.ini')
    except Exception as e:
        print(e)





