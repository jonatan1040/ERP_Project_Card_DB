import json
import logging
import pathlib
import pdb

import pymongo
import gridfs
from Drivers.mac_add_assign import mac_management

import TesterGUI.init_gui as im
from bs4 import BeautifulSoup
from Tests.commFunctions import get_serial_number


class MongoConn_mtd:
    def __init__(self, mtd_num, extention_type):
        self.my_mac = mac_management()
        from Tests.commFunctions import get_params_file, get_base_dir,get_db_col,get_db_collection_names
        self.extention_type = extention_type
        self.base_dir = get_base_dir()
        self.tester_params = get_params_file()
        self.file_name = self.tester_params["paths"]["mtd_download"].split('\\')[-1]
        self.file_name = str(self.file_name).replace('{num}', mtd_num)
        self.upload_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["mtd_upload"])
        self.download_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["mtd_download"])
        self.db_col = get_db_col()
        # self.collection_names = get_db_collection_names()
        try:
            # col_name = self.collection_names[14]
            self.mydb = self.db_col.change_to_another_db(self.file_name)
            # self.MONGO_DB_PASSWORD = "MG841752!"
            # self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
            # self.myclient = pymongo.MongoClient(self.con_str,tlsAllowInvalidCertificates=True)
            # self.col_name = self.file_name
            # self.mydb = self.myclient[self.col_name]
        except Exception as e:
            print("Error in mongo connection:", e)

    def upload_mtd_file_to_mongo(self):
        # pdb.set_trace()
        if self.mydb.fs.files.find_one({'filename': self.file_name}):
            print("File already exist")
        else:
            self.upload_file_path_object.parent.mkdir(parents=True, exist_ok=True)
            print(
                f"pathlib.Path(self.upload_file_path_object.parent, self.file_name):{pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type)}")
            print(
                f"pathlib.Path(self.upload_file_path_object.parent, self.file_name).is_file():{pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type).is_file()}")
            if pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type).is_file():
                print(f"file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
                im.logger.log(logging.INFO,
                              f"file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
                file_location = pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type)
                file_data = open(file_location, "rb")
                data = file_data.read()
                fs = gridfs.GridFS(self.mydb)
                fs.put(data, filename=self.file_name)
                print("Upload Completed")
            else:
                print(
                    f"make sure you put the mtd uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")
                im.logger.log(logging.INFO,
                              f"make sure you put the mtd uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")

    def download_mtd_file_to_mongo(self):
        if pathlib.Path(self.download_file_path_object.parent, self.file_name + self.extention_type).is_file():
            print(f"file to download already exist in folder {self.download_file_path_object.parent.as_posix()}")
            im.logger.log(logging.INFO,
                          f"file to download already exist in folder {self.download_file_path_object.parent.as_posix()}")
        else:
            self.download_file_path_object.parent.mkdir(parents=True, exist_ok=True)
            fs = gridfs.GridFS(self.mydb)
            data = self.mydb.fs.files.find_one({'filename': self.file_name})
            my_id = data['_id']
            outputdata = fs.get(my_id).read()
            download_location = pathlib.Path(self.download_file_path_object.parent,
                                             self.file_name + self.extention_type)
            output = open(download_location, "wb")
            output.write(outputdata)
            output.close()
            print(
                f"Download Completed - the mtd file is in dir path {self.download_file_path_object.parent.as_posix()}")
            im.logger.log(logging.INFO,
                          f"Download Completed - the mtd file is in dir path {self.download_file_path_object.parent.as_posix()}")

    def change_mtd0_file(self, hiskyid=None, macaddr=None):
        print(f"hiskyid:{hiskyid}")
        print(f"macaddr:{macaddr}")
        file = pathlib.Path(self.download_file_path_object.parent, self.file_name + self.extention_type)
        print(f"file:{file}")
        with open(file) as f:
            soup = BeautifulSoup(f.read(), "html.parser")
            # pdb.set_trace()
        if hiskyid is not None:
            # pdb.set_trace()
            old_tag = getattr(soup, hiskyid.lower())
            new_tag = soup.new_tag(hiskyid)
            new_tag.string = get_serial_number()
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            # pdb.set_trace()
            print(f"hiskyid in mtd0 file was changed to: {hiskyid}")
            im.logger.log(logging.INFO, f"hiskyid in mtd0 file was changed to: {hiskyid}")
        if macaddr is not None:
            old_tag = getattr(soup, 'macaddr')
            new_tag = soup.new_tag('macaddr')
            # terminal_new_mac = self.my_mac.add_mac()
            new_tag.string = macaddr
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            # pdb.set_trace()
            print(f"macaddr in mtd0 file was changed to: {macaddr}")
            im.logger.log(logging.INFO, f"macaddr in mtd0 file was changed to: {macaddr}")
        with open(file, 'w') as f:
            f.write(str(soup))
            # pdb.set_trace()

    def change_mtd1_file(self, password=None, ssid=None, b=None, version=None, udp_rx=None, udp_tx=None
                         , i=None, i_val='0', gps_lat=None, gps_long=None, gps_alt=None, fms=None, fms_gpspeed=None):
        file = pathlib.Path(self.download_file_path_object.parent, self.file_name + self.extention_type)
        with open(file) as f:
            soup = BeautifulSoup(f.read(), "html.parser")
        if password is not None:
            old_tag = getattr(soup, password)
            new_tag = soup.new_tag(password)
            new_tag.string = 'admin123'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            im.logger.log(logging.INFO, f"password in mtd1 file was changed to: {password}")
            print(f"password in mtd1 file was changed to: {password}")
        if ssid is not None:
            old_tag = getattr(soup, ssid)
            new_tag = soup.new_tag(ssid)
            new_tag.string = get_serial_number()
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"ssid in mtd1 file was changed to: {ssid}")
            im.logger.log(logging.INFO, f"ssid in mtd1 file was changed to: {ssid}")
        if b is not None:
            old_tag = getattr(soup, b)
            new_tag = soup.new_tag(b)
            new_tag.string = '000000000000'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"b in mtd1 file was changed to: {b}")
            im.logger.log(logging.INFO, f"b in mtd1 file was changed to: {b}")
        if version is not None:
            old_tag = getattr(soup, version)
            new_tag = soup.new_tag(version)
            new_tag.string = '0'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"version in mtd1 file was changed to: {version}")
            im.logger.log(logging.INFO, f"version in mtd1 file was changed to: {version}")
        # if version is not None:
        #     old_tag = getattr(soup, version)
        #     new_tag = soup.new_tag(version)
        #     new_tag.string = '0'
        #     old_tag.replace_with(new_tag)
        #     # with open(file, 'w') as f:
        #     #     f.write(str(soup))
        #     print(f"ssid in mtd1 file was changed to: {version}")
        #     im.logger.log(logging.INFO, f"ssid in mtd1 file was changed to: {version}")
        if udp_rx is not None:
            old_tag = getattr(soup, udp_rx)
            new_tag = soup.new_tag(udp_rx)
            new_tag.string = '8080'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"udp_rx in mtd1 file was changed to: {udp_rx}")
            im.logger.log(logging.INFO, f"udp_rx in mtd1 file was changed to: {udp_rx}")
        if udp_tx is not None:
            old_tag = getattr(soup, udp_tx)
            new_tag = soup.new_tag(udp_tx)
            new_tag.string = '8080'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"udp_tx in mtd1 file was changed to: {udp_tx}")
            im.logger.log(logging.INFO, f"udp_tx in mtd1 file was changed to: {udp_tx}")
        if i is not None:
            import pdb
            # pdb.set_trace()
            old_tag = getattr(soup, i)
            new_tag = soup.new_tag(i)
            # pdb.set_trace()
            new_tag.string = i_val
            old_tag.replace_with(new_tag)
            # pdb.set_trace()
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"i in mtd1 file was changed to: {i}")
            im.logger.log(logging.INFO, f"i in mtd1 file was changed to: {i}")
        if gps_lat is not None:
            old_tag = getattr(soup, gps_lat)
            new_tag = soup.new_tag(gps_lat)
            new_tag.string = '41.0306'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"gps_lat in mtd1 file was changed to: {gps_lat}")
            im.logger.log(logging.INFO, f"gps_lat in mtd1 file was changed to: {gps_lat}")
        if gps_long is not None:
            old_tag = getattr(soup, gps_long)
            new_tag = soup.new_tag(gps_long)
            new_tag.string = '14.2987'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"gps_long in mtd1 file was changed to: {gps_long}")
            im.logger.log(logging.INFO, f"gps_long in mtd1 file was changed to: {gps_long}")
        if gps_alt is not None:
            old_tag = getattr(soup, gps_alt)
            new_tag = soup.new_tag(gps_alt)
            new_tag.string = '0'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"gps_alt in mtd1 file was changed to: {gps_alt}")
            im.logger.log(logging.INFO, f"gps_alt in mtd1 file was changed to: {gps_alt}")
        if fms is not None:
            old_tag = getattr(soup, fms)
            new_tag = soup.new_tag(fms)
            new_tag.string = '10'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"fms in mtd1 file was changed to: {fms}")
            im.logger.log(logging.INFO, f"fms in mtd1 file was changed to: {fms}")
        if fms_gpspeed is not None:
            print(f"fms_gpsspeed:{fms_gpspeed}")
            old_tag = getattr(soup, fms_gpspeed)
            new_tag = soup.new_tag(fms_gpspeed)
            new_tag.string = '0'
            old_tag.replace_with(new_tag)
            # with open(file, 'w') as f:
            #     f.write(str(soup))
            print(f"fms_gpspeed in mtd1 file was changed to: {fms_gpspeed}")
            im.logger.log(logging.INFO, f"fms_gpspeed in mtd1 file was changed to: {fms_gpspeed}")
        with open(file, 'w') as f:
            f.write(str(soup))

    def change_mtd2_file(self, system_sn=None, mac_address=None, digital_serial_number=None, rf_rx_serial_number=None,
                         rf_tx_serial_number=None, rf_rx_hw_rev=None, rf_tx_hw_rev=None, dac_val=None,
                         rx_freq_offset=None, tx_offset_invert=None, ambient=None, slope=None, RFtemp=None, digital=None
                         , total_tpc=None, total_temps=None, total_freqs=None, tpc_num_p1db=None, temp_p1db=None
                         , freqs_pw_sa=None, freqs_pw_ad=None):
        file = pathlib.Path(self.download_file_path_object.parent, self.file_name + self.extention_type)
        with open(file) as f:
            mtd2 = json.load(f)
        if system_sn is not None:
            mtd2['cells'][0]['system info']['system_serial_number'] = int(system_sn)
            print(f"mtd2:{mtd2['cells'][0]['system info']['system_serial_number']}")
            im.logger.log(logging.INFO, f"system_serial_number in mtd2 file was changed to: {system_sn}")
            print(f"system_serial_number in mtd2 file was changed to: {system_sn}")
        if mac_address is not None:
            mtd2['cells'][0]['system info']['mac_address'] = str(mac_address)
            print(f"mtd2:{mtd2['cells'][0]['system info']['mac_address']}")
            im.logger.log(logging.INFO, f"mac_address in mtd2 file was changed to: {mac_address}")
            print(f"mac_address in mtd2 file was changed to: {mac_address}")
        if digital_serial_number is not None:
            mtd2['cells'][0]['system info']['digital_serial_number'] = str(digital_serial_number)
            print(f"mtd2:{mtd2['cells'][0]['system info']['digital_serial_number']}")
            im.logger.log(logging.INFO, f"digital_serial_number in mtd2 file was changed to: {digital_serial_number}")
            print(f"digital_serial_number in mtd2 file was changed to: {digital_serial_number}")
        if rf_rx_serial_number is not None:
            mtd2['cells'][0]['system info']['rf_rx_serial_number'] = str(rf_rx_serial_number)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rf_rx_serial_number']}")
            im.logger.log(logging.INFO, f"rf_rx_serial_number in mtd2 file was changed to: {rf_rx_serial_number}")
            print(f"rf_rx_serial_number in mtd2 file was changed to: {rf_rx_serial_number}")
        if rf_tx_serial_number is not None:
            mtd2['cells'][0]['system info']['rf_tx_serial_number'] = str(rf_tx_serial_number)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rf_tx_serial_number']}")
            im.logger.log(logging.INFO, f"rf_tx_serial_number in mtd2 file was changed to: {rf_tx_serial_number}")
            print(f"rf_tx_serial_number in mtd2 file was changed to: {rf_tx_serial_number}")
        if rf_rx_hw_rev is not None:
            mtd2['cells'][0]['system info']['rf_rx_hw_rev'] = str(rf_rx_hw_rev)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rf_rx_hw_rev']}")
            im.logger.log(logging.INFO, f"rf_rx_hw_rev in mtd2 file was changed to: {rf_rx_hw_rev}")
            print(f"rf_rx_hw_rev in mtd2 file was changed to: {rf_rx_hw_rev}")
        if rf_tx_hw_rev is not None:
            mtd2['cells'][0]['system info']['rf_tx_hw_rev'] = str(rf_tx_hw_rev)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rf_tx_hw_rev']}")
            im.logger.log(logging.INFO, f"rf_tx_hw_rev in mtd2 file was changed to: {rf_tx_hw_rev}")
            print(f"rf_tx_hw_rev in mtd2 file was changed to: {rf_tx_hw_rev}")
        if dac_val is not None:
            mtd2['cells'][0]['system info']['dac_val'] = int(dac_val)
            print(f"mtd2:{mtd2['cells'][0]['system info']['dac_val']}")
            im.logger.log(logging.INFO, f"dac_val in mtd2 file was changed to: {dac_val}")
            print(f"dac_val in mtd2 file was changed to: {dac_val}")
        if rx_freq_offset is not None:
            mtd2['cells'][0]['system info']['rx_freq_offset'] = float(rx_freq_offset)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rx_freq_offset']}")
            im.logger.log(logging.INFO, f"rx_freq_offset in mtd2 file was changed to: {rx_freq_offset}")
            print(f"rx_freq_offset in mtd2 file was changed to: {rx_freq_offset}")
        if tx_offset_invert is not None:
            mtd2['cells'][0]['system info']['tx_offset_invert'] = int(tx_offset_invert)
            print(f"mtd2:{mtd2['cells'][0]['system info']['tx_offset_invert']}")
            im.logger.log(logging.INFO, f"tx_offset_invert in mtd2 file was changed to: {tx_offset_invert}")
            print(f"tx_offset_invert in mtd2 file was changed to: {tx_offset_invert}")
        if ambient is not None:
            mtd2['cells'][1]['temperature']['ambient'] = float(ambient)
            print(f"mtd2:{mtd2['cells'][1]['temperature']['ambient']}")
            im.logger.log(logging.INFO, f"ambient in mtd2 file was changed to: {ambient}")
            print(f"ambient in mtd2 file was changed to: {ambient}")
        if slope is not None:
            mtd2['cells'][1]['temperature']['slope'] = float(slope)
            print(f"mtd2:{mtd2['cells'][1]['temperature']['slope']}")
            im.logger.log(logging.INFO, f"slope in mtd2 file was changed to: {slope}")
            print(f"slope in mtd2 file was changed to: {slope}")
        if RFtemp is not None:
            mtd2['cells'][1]['temperature']['RFtemp'] = int(RFtemp)
            print(f"mtd2:{mtd2['cells'][1]['temperature']['RFtemp']}")
            im.logger.log(logging.INFO, f"RFtemp in mtd2 file was changed to: {RFtemp}")
            print(f"RFtemp in mtd2 file was changed to: {RFtemp}")
        if digital is not None:
            mtd2['cells'][1]['temperature']['digital'] = int(digital)
            print(f"mtd2:{mtd2['cells'][1]['temperature']['digital']}")
            im.logger.log(logging.INFO, f"digital in mtd2 file was changed to: {digital}")
            print(f"digital in mtd2 file was changed to: {digital}")
        if total_tpc is not None:
            mtd2['cells'][2]['pwr tx']['static']['total tpc'] = int(total_tpc)
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total tpc']}")
            im.logger.log(logging.INFO, f"total tpc in mtd2 file was changed to: {total_tpc}")
            print(f"total tpc in mtd2 file was changed to: {total_tpc}")
        if total_temps is not None:
            mtd2['cells'][2]['pwr tx']['static']['total temps'] = int(total_temps)
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total temps']}")
            im.logger.log(logging.INFO, f"total temps in mtd2 file was changed to: {total_temps}")
            print(f"total temps in mtd2 file was changed to: {total_temps}")
        if total_freqs is not None:
            mtd2['cells'][2]['pwr tx']['static']['total freqs'] = int(total_freqs)
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total freqs']}")
            im.logger.log(logging.INFO, f"total freqs in mtd2 file was changed to: {total_freqs}")
            print(f"total freqs in mtd2 file was changed to: {total_freqs}")
        if tpc_num_p1db is not None:
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['tpc num p1db'] = []
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['tpc num p1db'] = tpc_num_p1db
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['tpc num p1db']}")
            im.logger.log(logging.INFO, f"tpc num p1db in mtd2 file was changed to: {tpc_num_p1db}")
            print(f"tpc num p1db in mtd2 file was changed to: {tpc_num_p1db}")
        if temp_p1db is not None:
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['temp p1db'] = []
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['temp p1db'] = temp_p1db
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['temp p1db']}")
            im.logger.log(logging.INFO, f"tpc num p1db in mtd2 file was changed to: {temp_p1db}")
            print(f"tpc num p1db in mtd2 file was changed to: {temp_p1db}")
        if freqs_pw_sa is not None:
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw sa'] = {}
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw sa'] = freqs_pw_sa
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw sa']}")
            # im.logger.log(logging.INFO, f"freqs pw sa in mtd2 file was changed to: {freqs_pw_sa}")
            print(f"freqs pw sa in mtd2 file was changed to: {freqs_pw_sa}")
        if freqs_pw_ad is not None:
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw ad'] = {}
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw ad'] = freqs_pw_ad
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw ad']}")
            im.logger.log(logging.INFO, f"freqs pw ad in mtd2 file was changed to: {freqs_pw_ad}")
            print(f"freqs pw ad in mtd2 file was changed to: {freqs_pw_ad}")
        with open(file, 'w') as json_file:
            json.dump(mtd2, json_file, separators=(',', ':'))


if __name__ == "__main__":
    db = MongoConn_mtd("1", ".txt")
    db.upload_mtd_file_to_mongo()
    db.download_mtd_file_to_mongo()
    db.change_mtd1_file('p')
