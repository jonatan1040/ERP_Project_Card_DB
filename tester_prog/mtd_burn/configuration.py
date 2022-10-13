import logging
from Tests.commFunctions import get_params_path
from mtd_burn.icd_gui import IcdGui_Req_filetype


class Configuration:
    def __init__(self,download_file_type, download_sw_file):
        try:
            self.target_ip_addr = '192.168.1.5' # get_params_path()['ips']['unit_ip']
        except Exception as e:
            raise Exception(f'Cant find target_ip_addr {e}')
        try:
            self.target_ip_port: int = int(8889)
        except Exception as e:
            raise Exception(f'Cant find target_ip_port in {e}')
        try:
            self.logging_level = "DEBUG"
        except Exception as e:
            raise Exception(f'Cant find logging_level in {e}')

        try:
            self.download_file_type = download_file_type # 1,2,3
            if int(self.download_file_type) >= IcdGui_Req_filetype.MAX.value :
                raise Exception
        except Exception as e:
            raise Exception(f'Cant find file_type in {e}')
        try:
            self.download_sw_file = download_sw_file
        except Exception as e:
            raise Exception(f'Cant find file_name in {e}')

        print(f'Target:    {self.target_ip_addr}:{self.target_ip_port}')
        print(f'File:      {self.download_sw_file} type:{self.download_file_type}')
        print(f'Log level: {self.logging_level}')


if __name__ == '__main__':
    try:
        conf = Configuration()
    except Exception as e:
        print(e)





