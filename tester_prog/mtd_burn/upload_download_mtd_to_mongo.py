import json
import logging
import pathlib
import pdb
import gridfs
from Drivers.mac_add_assign import mac_management
import TesterGUI.init_gui as im
import re
from bs4 import BeautifulSoup
from Tests.commFunctions import get_serial_number,get_file_debugger,get_params_file, get_base_dir,get_db_col


class MongoConn_mtd:
    def __init__(self, mtd_num, extention_type):
        self.my_mac = mac_management()
        self.extention_type = extention_type
        self.base_dir = get_base_dir()
        self.tester_params = get_params_file()
        self.file_name = self.tester_params["paths"]["mtd_download"].split('\\')[-1]
        self.file_name = str(self.file_name).replace('{num}', mtd_num)
        self.upload_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["mtd_upload"])
        self.download_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["mtd_download"])
        self.db_col = get_db_col()
        try:
            self.mydb = self.db_col.change_to_another_db(self.file_name)
        except Exception as e:
            print("Error in mongo connection:", e)
            get_file_debugger().debug("Error in mongo connection:", e)

    def upload_mtd_file_to_mongo(self):
        if self.mydb.fs.files.find_one({'filename': self.file_name}):
            print("File already exist")
            get_file_debugger().debug("File already exist")
        else:
            self.upload_file_path_object.parent.mkdir(parents=True, exist_ok=True)
            print(
                f"pathlib.Path(self.upload_file_path_object.parent, self.file_name):{pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type)}")
            get_file_debugger().debug(f"pathlib.Path(self.upload_file_path_object.parent, self.file_name):{pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type)}")
            print(
                f"pathlib.Path(self.upload_file_path_object.parent, self.file_name).is_file():{pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type).is_file()}")
            get_file_debugger().debug(f"pathlib.Path(self.upload_file_path_object.parent, self.file_name).is_file():{pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type).is_file()}")
            if pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type).is_file():
                print(f"file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
                get_file_debugger().debug(f"file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
                file_location = pathlib.Path(self.upload_file_path_object.parent, self.file_name + self.extention_type)
                file_data = open(file_location, "rb")
                data = file_data.read()
                fs = gridfs.GridFS(self.mydb)
                fs.put(data, filename=self.file_name)
                print("Upload Completed")
                get_file_debugger().debug("Upload Completed")
            else:
                print(
                    f"make sure you put the mtd uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")
                get_file_debugger().debug(
                              f"make sure you put the mtd uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")

    def download_mtd_file_to_mongo(self):
        if pathlib.Path(self.download_file_path_object.parent, self.file_name + self.extention_type).is_file():
            print(f"file to download already exist in folder {self.download_file_path_object.parent.as_posix()}")
            get_file_debugger().debug(f"file to download already exist in folder {self.download_file_path_object.parent.as_posix()}")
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
            get_file_debugger().debug(f"Download Completed - the mtd file is in dir path {self.download_file_path_object.parent.as_posix()}")

    def change_mtd0_file(self, hiskyid=None, macaddr=None, hwVer=None, remove_hwver=None):
        print(f"hiskyid:{hiskyid}")
        get_file_debugger().debug(f"hiskyid:{hiskyid}")
        print(f"macaddr:{macaddr}")
        get_file_debugger().debug(f"macaddr:{macaddr}")
        file = pathlib.Path(self.download_file_path_object.parent, self.file_name + self.extention_type)
        print(f"file:{file}")
        get_file_debugger().debug(f"file:{file}")
        # Read the file content
        with open(file, 'r') as f:
            content = f.read()
        if hiskyid is not None:
            # Define the new content and new tag name
            new_content = get_serial_number()
            new_tag = hiskyid  # This is the new tag name
            # Use regex to replace the <hiSkyId> tag and its content with the new tag and content
            pattern = re.compile(rf'<{new_tag}>.*?</{new_tag}>', re.DOTALL)
            replacement = f'<{new_tag}>{new_content}</{new_tag}>'
            content = pattern.sub(replacement, content)
            print(f"hiskyid in mtd0 file was changed to: {hiskyid}")
            get_file_debugger().debug(f"hiskyid in mtd0 file was changed to: {hiskyid}")
        if macaddr is not None:
            # Define the new content and new tag name
            # new_content = macaddr
            new_tag = 'macaddr'  # This is the new tag name
            # if macaddr == 0:
            #     new_tag.string = str(macaddr)
            # else:
            #     new_tag.string = macaddr
            # Use regex to replace the <hiSkyId> tag and its content with the new tag and content
            pattern = re.compile(rf"(<{new_tag}>).*?(</{new_tag}>)", re.DOTALL)
            replacement = r"\g<1>{}\g<2>".format(macaddr)
            content = pattern.sub(replacement, content)
            print(f"macaddr in mtd0 file was changed to: {macaddr}")
            get_file_debugger().debug(f"macaddr in mtd0 file was changed to: {macaddr}")
        if hwVer is not None:
            # Append <hwVer>138.4</hwVer> to the content
            content = content + f'<hwVer>{str(hwVer)}</hwVer>'
            print(f"Added new tag <hwVer> with value {hwVer}")
            get_file_debugger().debug(f"Added new tag <hwVer> with value {hwVer}")
        if remove_hwver is not None:
            # Use regex to remove all occurrences of the <hwVer> tag and its value
            pattern = re.compile(r'<hwVer>[^<]*</hwVer>', re.IGNORECASE)
            content = pattern.sub('', content)
            print("Removed <hwVer> tag from file")
            get_file_debugger().debug(f"Removed <hwVer> tag from file")
        # Write the modified content back to the file
        with open(file, 'w') as f:
            f.write(content)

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
            print(f"password in mtd1 file was changed to: {password}")
            get_file_debugger().debug(f"password in mtd1 file was changed to: {password}")
        if ssid is not None:
            old_tag = getattr(soup, ssid)
            new_tag = soup.new_tag(ssid)
            new_tag.string = get_serial_number()
            old_tag.replace_with(new_tag)
            print(f"ssid in mtd1 file was changed to: {ssid}")
            get_file_debugger().debug(f"ssid in mtd1 file was changed to: {ssid}")
        if b is not None:
            old_tag = getattr(soup, b)
            new_tag = soup.new_tag(b)
            new_tag.string = '000000000000'
            old_tag.replace_with(new_tag)
            print(f"b in mtd1 file was changed to: {b}")
            get_file_debugger().debug(f"b in mtd1 file was changed to: {b}")
        if version is not None:
            old_tag = getattr(soup, version)
            new_tag = soup.new_tag(version)
            new_tag.string = '0'
            old_tag.replace_with(new_tag)
            print(f"version in mtd1 file was changed to: {version}")
            get_file_debugger().debug(f"version in mtd1 file was changed to: {version}")
        if udp_rx is not None:
            old_tag = getattr(soup, udp_rx)
            new_tag = soup.new_tag(udp_rx)
            new_tag.string = '8080'
            old_tag.replace_with(new_tag)
            print(f"udp_rx in mtd1 file was changed to: {udp_rx}")
            get_file_debugger().debug(f"udp_rx in mtd1 file was changed to: {udp_rx}")
        if udp_tx is not None:
            old_tag = getattr(soup, udp_tx)
            new_tag = soup.new_tag(udp_tx)
            new_tag.string = '8080'
            old_tag.replace_with(new_tag)
            print(f"udp_tx in mtd1 file was changed to: {udp_tx}")
            get_file_debugger().debug(f"udp_tx in mtd1 file was changed to: {udp_tx}")
        if i is not None:
            old_tag = getattr(soup, i)
            new_tag = soup.new_tag(i)
            new_tag.string = i_val
            old_tag.replace_with(new_tag)
            print(f"i in mtd1 file was changed to: {i}")
            get_file_debugger().debug(f"i in mtd1 file was changed to: {i}")
        if gps_lat is not None:
            old_tag = getattr(soup, gps_lat)
            new_tag = soup.new_tag(gps_lat)
            new_tag.string = '41.0306'
            old_tag.replace_with(new_tag)
            print(f"gps_lat in mtd1 file was changed to: {gps_lat}")
            get_file_debugger().debug(f"gps_lat in mtd1 file was changed to: {gps_lat}")
        if gps_long is not None:
            old_tag = getattr(soup, gps_long)
            new_tag = soup.new_tag(gps_long)
            new_tag.string = '14.2987'
            old_tag.replace_with(new_tag)
            print(f"gps_long in mtd1 file was changed to: {gps_long}")
            get_file_debugger().debug(f"gps_long in mtd1 file was changed to: {gps_long}")
        if gps_alt is not None:
            old_tag = getattr(soup, gps_alt)
            new_tag = soup.new_tag(gps_alt)
            new_tag.string = '0'
            old_tag.replace_with(new_tag)
            print(f"gps_alt in mtd1 file was changed to: {gps_alt}")
            get_file_debugger().debug(f"gps_alt in mtd1 file was changed to: {gps_alt}")
        if fms is not None:
            old_tag = getattr(soup, fms)
            new_tag = soup.new_tag(fms)
            new_tag.string = '10'
            old_tag.replace_with(new_tag)
            print(f"fms in mtd1 file was changed to: {fms}")
            get_file_debugger().debug(f"fms in mtd1 file was changed to: {fms}")
        if fms_gpspeed is not None:
            print(f"fms_gpsspeed:{fms_gpspeed}")
            get_file_debugger().debug(f"fms_gpsspeed:{fms_gpspeed}")
            old_tag = getattr(soup, fms_gpspeed)
            new_tag = soup.new_tag(fms_gpspeed)
            new_tag.string = '0'
            old_tag.replace_with(new_tag)
            print(f"fms_gpspeed in mtd1 file was changed to: {fms_gpspeed}")
            get_file_debugger().debug(f"fms_gpspeed in mtd1 file was changed to: {fms_gpspeed}")
        with open(file, 'w') as f:
            f.write(str(soup))

    def change_mtd2_file(self, system_sn=None, mac_address=None, digital_serial_number=None, rf_rx_serial_number=None,
                         rf_tx_serial_number=None, rf_rx_hw_rev=None, rf_tx_hw_rev=None, dac_val=None,
                         rx_freq_offset=None, tx_offset_invert=None,v=None , ambient=None, slope=None, RFtemp=None, digital=None
                         , total_tpc=None, total_temps=None, total_freqs=None, tpc_num_p1db=None, temp_p1db=None
                         , freqs_pw_sa=None, freqs_pw_ad=None, remove_16_structure=None, add_16_structure=None, change_16_structure=None):
        file = pathlib.Path(self.download_file_path_object.parent, self.file_name + self.extention_type)
        from Tests.commFunctions import get_is_sau,get_product_type
        with open(file) as f:
            mtd2 = json.load(f)
        if system_sn is not None:
            mtd2['cells'][0]['system info']['system_serial_number'] = int(system_sn)
            print(f"mtd2:{mtd2['cells'][0]['system info']['system_serial_number']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['system_serial_number']}")
            print(f"system_serial_number in mtd2 file was changed to: {system_sn}")
            get_file_debugger().debug(f"system_serial_number in mtd2 file was changed to: {system_sn}")
        if mac_address is not None:
            mtd2['cells'][0]['system info']['mac_address'] = str(mac_address)
            print(f"mtd2:{mtd2['cells'][0]['system info']['mac_address']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['mac_address']}")
            print(f"mac_address in mtd2 file was changed to: {mac_address}")
            get_file_debugger().debug(f"mac_address in mtd2 file was changed to: {mac_address}")
        if digital_serial_number is not None:
            mtd2['cells'][0]['system info']['digital_serial_number'] = str(digital_serial_number)
            print(f"mtd2:{mtd2['cells'][0]['system info']['digital_serial_number']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['digital_serial_number']}")
            print(f"digital_serial_number in mtd2 file was changed to: {digital_serial_number}")
            get_file_debugger().debug(f"digital_serial_number in mtd2 file was changed to: {digital_serial_number}")
        if rf_rx_serial_number is not None:
            mtd2['cells'][0]['system info']['rf_rx_serial_number'] = str(rf_rx_serial_number)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rf_rx_serial_number']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['rf_rx_serial_number']}")
            print(f"rf_rx_serial_number in mtd2 file was changed to: {rf_rx_serial_number}")
            get_file_debugger().debug(f"rf_rx_serial_number in mtd2 file was changed to: {rf_rx_serial_number}")
        if rf_tx_serial_number is not None:
            mtd2['cells'][0]['system info']['rf_tx_serial_number'] = str(rf_tx_serial_number)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rf_tx_serial_number']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['rf_tx_serial_number']}")
            print(f"rf_tx_serial_number in mtd2 file was changed to: {rf_tx_serial_number}")
            get_file_debugger().debug(f"rf_tx_serial_number in mtd2 file was changed to: {rf_tx_serial_number}")
        if rf_rx_hw_rev is not None:
            mtd2['cells'][0]['system info']['rf_rx_hw_rev'] = str(rf_rx_hw_rev)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rf_rx_hw_rev']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['rf_rx_hw_rev']}")
            print(f"rf_rx_hw_rev in mtd2 file was changed to: {rf_rx_hw_rev}")
            get_file_debugger().debug(f"rf_rx_hw_rev in mtd2 file was changed to: {rf_rx_hw_rev}")
        if rf_tx_hw_rev is not None:
            mtd2['cells'][0]['system info']['rf_tx_hw_rev'] = str(rf_tx_hw_rev)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rf_tx_hw_rev']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['rf_tx_hw_rev']}")
            print(f"rf_tx_hw_rev in mtd2 file was changed to: {rf_tx_hw_rev}")
            get_file_debugger().debug(f"rf_tx_hw_rev in mtd2 file was changed to: {rf_tx_hw_rev}")
        if dac_val is not None:
            mtd2['cells'][0]['system info']['dac_val'] = int(dac_val)
            print(f"mtd2:{mtd2['cells'][0]['system info']['dac_val']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['dac_val']}")
            print(f"dac_val in mtd2 file was changed to: {dac_val}")
            get_file_debugger().debug(f"dac_val in mtd2 file was changed to: {dac_val}")
        if rx_freq_offset is not None:
            mtd2['cells'][0]['system info']['rx_freq_offset'] = float(rx_freq_offset)
            print(f"mtd2:{mtd2['cells'][0]['system info']['rx_freq_offset']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['rx_freq_offset']}")
            print(f"rx_freq_offset in mtd2 file was changed to: {rx_freq_offset}")
            get_file_debugger().debug(f"rx_freq_offset in mtd2 file was changed to: {rx_freq_offset}")
        if tx_offset_invert is not None:
            mtd2['cells'][0]['system info']['tx_offset_invert'] = int(tx_offset_invert)
            print(f"mtd2:{mtd2['cells'][0]['system info']['tx_offset_invert']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][0]['system info']['tx_offset_invert']}")
            print(f"tx_offset_invert in mtd2 file was changed to: {tx_offset_invert}")
            get_file_debugger().debug(f"tx_offset_invert in mtd2 file was changed to: {tx_offset_invert}")
        if v is not None:
            # Remove "v" key and its value from each "system info" object if it exit
            for cell in mtd2['cells']:
                if 'system info' in cell:
                    system_info = cell['system info']
                    if 'v' in system_info:
                        del system_info['v']
            if get_is_sau() and get_product_type() == 'Ka':
                # Modify data
                for cell in mtd2['cells']:
                    if 'system info' in cell:
                        system_info = cell['system info']
                        if 'v' not in system_info:
                            system_info['v'] = 0
                        else:
                            system_info['v'] = 0
        if ambient is not None:
            mtd2['cells'][1]['temperature']['ambient'] = float(ambient)
            print(f"mtd2:{mtd2['cells'][1]['temperature']['ambient']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][1]['temperature']['ambient']}")
            print(f"ambient in mtd2 file was changed to: {ambient}")
            get_file_debugger().debug(f"ambient in mtd2 file was changed to: {ambient}")
        if slope is not None:
            mtd2['cells'][1]['temperature']['slope'] = float(slope)
            print(f"mtd2:{mtd2['cells'][1]['temperature']['slope']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][1]['temperature']['slope']}")
            print(f"slope in mtd2 file was changed to: {slope}")
            get_file_debugger().debug(f"slope in mtd2 file was changed to: {slope}")
        if RFtemp is not None:
            mtd2['cells'][1]['temperature']['RFtemp'] = int(RFtemp)
            print(f"mtd2:{mtd2['cells'][1]['temperature']['RFtemp']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][1]['temperature']['RFtemp']}")
            print(f"RFtemp in mtd2 file was changed to: {RFtemp}")
            get_file_debugger().debug(f"RFtemp in mtd2 file was changed to: {RFtemp}")
        if digital is not None:
            mtd2['cells'][1]['temperature']['digital'] = int(digital)
            print(f"mtd2:{mtd2['cells'][1]['temperature']['digital']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][1]['temperature']['digital']}")
            print(f"digital in mtd2 file was changed to: {digital}")
            get_file_debugger().debug(f"digital in mtd2 file was changed to: {digital}")
        if total_tpc is not None:
            mtd2['cells'][2]['pwr tx']['static']['total tpc'] = int(total_tpc)
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total tpc']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total tpc']}")
            print(f"total tpc in mtd2 file was changed to: {total_tpc}")
            get_file_debugger().debug(f"total tpc in mtd2 file was changed to: {total_tpc}")
        if total_temps is not None:
            mtd2['cells'][2]['pwr tx']['static']['total temps'] = int(total_temps)
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total temps']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total temps']}")
            print(f"total temps in mtd2 file was changed to: {total_temps}")
            get_file_debugger().debug(f"total temps in mtd2 file was changed to: {total_temps}")
        if total_freqs is not None:
            mtd2['cells'][2]['pwr tx']['static']['total freqs'] = int(total_freqs)
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total freqs']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['total freqs']}")
            print(f"total freqs in mtd2 file was changed to: {total_freqs}")
            get_file_debugger().debug(f"total freqs in mtd2 file was changed to: {total_freqs}")
        if tpc_num_p1db is not None:
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['tpc num p1db'] = []
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['tpc num p1db'] = tpc_num_p1db
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['tpc num p1db']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['tpc num p1db']}")
            print(f"tpc num p1db in mtd2 file was changed to: {tpc_num_p1db}")
            get_file_debugger().debug(f"tpc num p1db in mtd2 file was changed to: {tpc_num_p1db}")
        if temp_p1db is not None:
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['temp p1db'] = []
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['temp p1db'] = temp_p1db
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['temp p1db']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['temp p1db']}")
            print(f"tpc num p1db in mtd2 file was changed to: {temp_p1db}")
            get_file_debugger().debug(f"tpc num p1db in mtd2 file was changed to: {temp_p1db}")
        if freqs_pw_sa is not None:
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw sa'] = {}
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw sa'] = freqs_pw_sa
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw sa']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw sa']}")
            print(f"freqs pw sa in mtd2 file was changed to: {freqs_pw_sa}")
            get_file_debugger().debug(f"freqs pw sa in mtd2 file was changed to: {freqs_pw_sa}")
        if freqs_pw_ad is not None:
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw ad'] = {}
            mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw ad'] = freqs_pw_ad
            print(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw ad']}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][2]['pwr tx']['static']['temps'][0]['freqs pw ad']}")
            print(f"freqs pw ad in mtd2 file was changed to: {freqs_pw_ad}")
            get_file_debugger().debug(f"freqs pw ad in mtd2 file was changed to: {freqs_pw_ad}")


        # Define the specific structure to check for and add
        specific_structure = {"index": 3,"pwr_rx": {"rx_freq": [0, 0, 0],"tpc_rx_temp": [0, 0, 0],"tpc_rx_val": [0, 0, 0]}}

        def keys_match(item, target):
            """Check if the keys in the item match the keys in the target structure."""
            if isinstance(item, dict) and isinstance(target, dict):
                if item.keys() != target.keys():
                    return False
                for key in target.keys():
                    if not keys_match(item[key], target[key]):
                        return False
                return True
            return True

        def structure_exists(data, target):
            """Check if the specific structure with identical keys exists in the list of cells."""
            for item in data:
                if keys_match(item, target):
                    return True
            return False

        def remove_structure2(data, target):
            """Remove the specific structure from the list of cells."""

            def match_structure(item, target):
                return keys_match(item, target)

            return [item for item in data if not match_structure(item, target)]

        def add_structure(data, target):
            """Add the specific structure to the list of cells."""
            data.append(target)
            return data

        # Check if the specific structure exists in the "cells" list
        if remove_16_structure is not None:
            if structure_exists(mtd2.get("cells", []), specific_structure):
                # Remove the specific structure from the "cells" list
                mtd2["cells"] = remove_structure2(mtd2["cells"], specific_structure)
                mtd2['cells count'] = 3
                print("Structure removed.")
            get_file_debugger().debug(f"mtd2:{mtd2['cells']}")
            print(f"remove_16_structure: {remove_16_structure}")
            get_file_debugger().debug(f"remove_16_structure: {remove_16_structure}")

        if add_16_structure is not None and not structure_exists(mtd2.get("cells", []), specific_structure):
            # Add the specific structure to the "cells" list
            mtd2["cells"] = add_structure(mtd2["cells"], specific_structure)
            mtd2['cells count'] = 4
            print("Structure added.")
            print(f"mtd2:{mtd2['cells'][3]}")
            get_file_debugger().debug(f"mtd2:{mtd2['cells'][3]}")
            print(f"add_16_structure: {add_16_structure}")
            get_file_debugger().debug(f"add_16_structure: {add_16_structure}")

        if change_16_structure is not None:
            if structure_exists(mtd2.get("cells", []), specific_structure):
                mtd2['cells count'] = 4

                mtd2['cells'][3]['pwr_rx']['rx_freq'] = []
                mtd2['cells'][3]['pwr_rx']['rx_freq'] = change_16_structure['rx_freq']
                print(f"mtd2:{mtd2['cells'][3]['pwr_rx']['rx_freq']}")
                get_file_debugger().debug(f"mtd2:{mtd2['cells'][3]['pwr_rx']['rx_freq']}")

                mtd2['cells'][3]['pwr_rx']['tpc_rx_temp'] = []
                mtd2['cells'][3]['pwr_rx']['tpc_rx_temp'] = change_16_structure['tpc_rx_temp']
                print(f"mtd2:{mtd2['cells'][3]['pwr_rx']['tpc_rx_temp']}")
                get_file_debugger().debug(f"mtd2:{mtd2['cells'][3]['pwr_rx']['tpc_rx_temp']}")

                mtd2['cells'][3]['pwr_rx']['tpc_rx_val'] = []
                mtd2['cells'][3]['pwr_rx']['tpc_rx_val'] = change_16_structure['tpc_rx_val']
                print(f"mtd2:{mtd2['cells'][3]['pwr_rx']['tpc_rx_val']}")
                get_file_debugger().debug(f"mtd2:{mtd2['cells'][3]['pwr_rx']['tpc_rx_val']}")
                print(f"freqs pw ad in mtd2 file was changed to: {freqs_pw_ad}")
                get_file_debugger().debug(f"freqs pw ad in mtd2 file was changed to: {freqs_pw_ad}")
            else:
                print(f"specific_structure is not exit in the file so can not be change ")
                get_file_debugger().debug(f"specific_structure is not exit in the file so can not be change")

        with open(file, 'w') as json_file:
            json.dump(mtd2, json_file, separators=(',', ':'))


# if __name__ == "__main__":
    # db = MongoConn_mtd("0", ".txt")
    # # db.upload_mtd_file_to_mongo()
    # # db.download_mtd_file_to_mongo()
    # kwargs = {'hiskyid': 'hiSkyId', 'hwVer': 138.4}
    # db.change_mtd0_file(**kwargs)

    # kwargs = {"remove_hwver": True}
    # mtd_to_burn = "0"
    # extention_type = ".json"
    # db = MongoConn_mtd(mtd_to_burn, extention_type)
    # db.change_mtd0_file(**kwargs)

    # kwargs = {"add_16_structure": True} # "remove_16_structure": True, "add_16_structure": True, "change_16_structure": True
    # mtd_to_burn = "2"
    # extention_type = ".json"
    # db = MongoConn_mtd(mtd_to_burn, extention_type)
    # db.change_mtd2_file(**kwargs)
