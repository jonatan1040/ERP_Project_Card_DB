import pathlib
import pdb
import shutil
import time
import gridfs
from SW.sw_burn_via_ssh import SwViaSsh
from Tests.commFunctions import turn_ps_on, reset_check_ping_ext_count, get_file_debugger, get_params_file, get_db_col, \
    get_base_dir
import subprocess
import os
from pathlib import Path


class qspi_burnning():
    def __init__(self, rcvD):
        self.rcvD = rcvD
        self.base_dir = get_base_dir()
        self.tester_params = get_params_file()
        # self.file_name = self.tester_params["paths"]["qspi_pkg_name"]
        # self.upload_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["qspi_upload"], self.file_name)
        # self.download_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["qspi_download"].replace('{qspi_pkg_name}', self.file_name))
        # self.zip_file_path = pathlib.Path(self.download_file_path_object.parent,fr'{self.file_name}.zip')
        # self.zip_output_directory = self.download_file_path_object
        self.db_col = get_db_col()
        self.db_names = self.db_col.get_db_list()
        # try:
        #     self.mydb = self.db_col.change_to_another_db(self.file_name)
        # except Exception as e:
        #     print("Error in mongo connection:", e)
        #     get_file_debugger().debug("Error in mongo connection:", e)

    # def upload_qspi_zip_version_to_mongo(self):
    #     match_found = False
    #     for name in self.db_names:
    #         if name == self.file_name:
    #             match_found = True
    #             break
    #     if match_found:
    #         print("qspi File already exist")
    #         get_file_debugger().debug("qspi File already exist")
    #     else:
    #         self.upload_file_path_object.parent.mkdir(parents=True, exist_ok=True)
    #         if pathlib.Path(self.upload_file_path_object.parent, self.file_name + '.zip').is_file():
    #             print(f"qspi file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
    #             get_file_debugger().debug(f"qspi file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
    #             file_location = pathlib.Path(self.upload_file_path_object.parent, self.file_name + '.zip')
    #             file_data = open(file_location, "rb")
    #             data = file_data.read()
    #             fs = gridfs.GridFS(self.mydb)
    #             fs.put(data, filename=self.file_name)
    #             print("qspi Upload Completed")
    #             get_file_debugger().debug("qspi Upload Completed")
    #         else:
    #             print(f"make sure you put the qspi uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")
    #             get_file_debugger().debug(f"make sure you put the qspi uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")
    #
    # def download_qspi_zip_version_to_mongo(self):
    #     if pathlib.Path(self.download_file_path_object.parent, self.file_name + '.zip').is_file():
    #         print(f"file to download already exist in folder {self.download_file_path_object.as_posix()}")
    #         get_file_debugger().debug(f"file to download already exist in folder {self.download_file_path_object.as_posix()}")
    #     else:
    #         self.download_file_path_object.parent.mkdir(parents=True, exist_ok=True)
    #         fs = gridfs.GridFS(self.mydb)
    #         data = self.mydb.fs.files.find_one({'filename': self.file_name})
    #         my_id = data['_id']
    #         outputdata = fs.get(my_id).read()
    #         download_location = pathlib.Path(self.download_file_path_object.parent, self.file_name + '.zip')
    #         output = open(download_location, "wb")
    #         output.write(outputdata)
    #         output.close()
    #         print(f"Download Completed - the downloaded software version is in dir path {self.download_file_path_object.as_posix()}")
    #         get_file_debugger().debug(f"Download Completed - the downloaded software version is in dir path {self.download_file_path_object.as_posix()}")
    #
    # def check_files_in_folder(self):
    #     folder_name = self.download_file_path_object
    #     file_names = ['hsmtd.elf', 'qspi.bin', 'zynq-zed.dtb', 'zynq-zed.md5']  # Example file names
    #
    #     # Check if the folder exists
    #     if not os.path.exists(folder_name):
    #         print(f"The folder '{folder_name}' does not exist.")
    #         get_file_debugger().debug(f"The folder '{folder_name}' does not exist.")
    #         return False
    #
    #     # Get a list of all files in the folder
    #     files_in_folder = os.listdir(folder_name)
    #     print(f"files_in_folder: {files_in_folder}")
    #     get_file_debugger().debug(f"files_in_folder: {files_in_folder}")
    #
    #     # Check if exactly 4 files from file_names are present in the folder
    #     matching_files = [f for f in file_names if f in files_in_folder]
    #     print(f"matching_files: {matching_files}")
    #     get_file_debugger().debug(f"matching_files: {matching_files}")
    #
    #     if len(matching_files) == 4:
    #         print(f"The folder '{folder_name}' contains exactly 4 matching files: {matching_files}")
    #         get_file_debugger().debug(f"The folder '{folder_name}' contains exactly 4 matching files: {matching_files}")
    #         return True
    #     else:
    #         print(f"The folder '{folder_name}' contains {len(matching_files)} matching files, which is not exactly 4.")
    #         get_file_debugger().debug(f"The folder '{folder_name}' contains {len(matching_files)} matching files, which is not exactly 4.")
    #         return False
    #
    # def extract_zip(self):
    #     # check if folder name zip files exist and if there are files in that folder
    #     zip_extracted = self.check_files_in_folder()
    #     if not zip_extracted:
    #         try:
    #             # Use the 7-Zip command to extract the .zip file
    #             command = [r'C:\Program Files\7-Zip\7z.exe', 'x', self.zip_file_path, f'-o{self.zip_output_directory}']
    #             # Add input to automatically answer "Yes" to the overwrite prompt
    #             input_data = 'Y\n'
    #
    #             subprocess.run(command, input=input_data, check=True, text=True)
    #
    #             print(f"Extraction successful! Files extracted to: {self.zip_output_directory}")
    #             get_file_debugger().debug(f"Extraction successful! Files extracted to: {self.zip_output_directory}")
    #         except subprocess.CalledProcessError as e:
    #             print(f"Error during extraction: {e}")

    # compare specific start/end addresses between 2 files
    def compare_bin_files(self, bin1_path, bin2_path, start_address, end_address):
        """Compare a specific range of two binary files and report mismatched addresses.

        Returns False if mismatches are found, otherwise returns True.
        """

        bin1 = Path(bin1_path).read_bytes()
        bin2 = Path(bin2_path).read_bytes()

        # Ensure end_address does not exceed file lengths
        file1_end = min(end_address, len(bin1))
        file2_end = min(end_address, len(bin2))
        min_size = min(file1_end - start_address, file2_end - start_address)

        mismatches = []

        # Compare the specified range
        for i in range(min_size):
            addr = start_address + i
            if bin1[addr] != bin2[addr]:
                mismatches.append((hex(addr), bin1[addr], bin2[addr]))  # Store address and values

        # Check if one file is shorter in the range
        if file1_end < end_address:
            for i in range(file1_end, file2_end):
                mismatches.append((hex(i), "EOF", bin2[i]))  # bin1 ended first
        elif file2_end < end_address:
            for i in range(file2_end, file1_end):
                mismatches.append((hex(i), bin1[i], "EOF"))  # bin2 ended first

        # Print results
        if mismatches:
            print("\nDifferences found at the following addresses:")
            for addr, b1, b2 in mismatches:
                if b1 == "EOF":
                    print(f"Address {addr}: bin1 ended, bin2 = {b2}")
                elif b2 == "EOF":
                    print(f"Address {addr}: bin2 ended, bin1 = {b1}")
                else:
                    print(f"Address {addr}: bin1 = {b1}, bin2 = {b2}")

            print(f"\nTotal mismatches found: {len(mismatches)}")
            return False  # Mismatch found

        print(f"Files are identical in the range {hex(start_address)} to {hex(end_address)}.")
        return True  # No mismatches

    # compare whole file content again another whole file content
    def compare_whole_bin_files(self, bin1_path, bin2_path):
        """Compare two binary files and report all mismatched addresses.
        Returns False if mismatches are found, otherwise returns True.
        """

        bin1 = Path(bin1_path).read_bytes()
        bin2 = Path(bin2_path).read_bytes()

        # Determine the minimum file size to avoid out-of-bounds errors
        min_size = min(len(bin1), len(bin2))
        mismatches = []

        # Compare byte by byte
        for i in range(min_size):
            if bin1[i] != bin2[i]:
                mismatches.append((hex(i), bin1[i], bin2[i]))  # Store address and values

        # Check if one file is longer than the other
        if len(bin1) > len(bin2):
            for i in range(min_size, len(bin1)):
                mismatches.append((hex(i), bin1[i], "EOF"))  # bin2 ended first
        elif len(bin2) > len(bin1):
            for i in range(min_size, len(bin2)):
                mismatches.append((hex(i), "EOF", bin2[i]))  # bin1 ended first

        # Print results
        if mismatches:
            print("\nDifferences found at the following addresses:")
            for addr, b1, b2 in mismatches:
                if b1 == "EOF":
                    print(f"Address {addr}: bin1 ended, bin2 = {b2}")
                elif b2 == "EOF":
                    print(f"Address {addr}: bin2 ended, bin1 = {b1}")
                else:
                    print(f"Address {addr}: bin1 = {b1}, bin2 = {b2}")

            print(f"\nTotal mismatches found: {len(mismatches)}")
            return False  # Mismatch found

        print("Files are identical.")
        return True  # No mismatches

    def get_file_names(self, location):
        """Returns a list of file names from a local directory or a remote URL."""
        try:
            location = Path(location)

            if location.exists() and location.is_dir():
                return [f.name for f in location.iterdir() if f.is_file()]
            else:
                print(f"The directory '{location}' does not exist.")
                return []
        except Exception as e:
            print(f"Error retrieving file names: {e}")
            return []

    def get_qspi_version_from_compare_qspi_files(self, addresses):
        sw = SwViaSsh()
        from Tests.commFunctions import get_s3_connection
        s3 = get_s3_connection()
        download_sw_file_folder_path, download_sw_file_name = s3.upload_download_package_to_s3()
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_download_sw_file_folder_path:{download_sw_file_folder_path}")
        print(f"get_qspi_version_from_compare_qspi_files_download_sw_file_folder_path:{download_sw_file_folder_path}")
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_download_sw_file_name:{download_sw_file_name}")
        print(f"get_qspi_version_from_compare_qspi_files_download_sw_file_name:{download_sw_file_name}")
        qspi_dir_path = s3.extract_qspi_to_folder(download_sw_file_folder_path)
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_qspi_dir_path:{qspi_dir_path}")
        print(f"get_qspi_version_from_compare_qspi_files_qspi_dir_path:{qspi_dir_path}")
        # terminal_applications_dir_path = s3.upload_download_terminal_applications_files()
        sw.create_ssh_conn()
        time.sleep(0.5)
        sw.conn_to_host()
        time.sleep(0.5)
        sw.ssh_mount()
        sw.conn_via_scp_to_host()
        # Check if the directory exists and remove it
        temp_path = pathlib.Path(self.base_dir, qspi_dir_path.parent, "temp")
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_temp_path:{temp_path}")
        print(f"get_qspi_version_from_compare_qspi_files_temp_path:{temp_path}")
        if temp_path.exists():
            shutil.rmtree(temp_path)
        # Recreate the directory
        temp_path.mkdir(parents=True, exist_ok=True)
        sw.download_file_from_terminal("/mnt/zynq-zed.dtb", temp_path)
        sw.download_file_from_terminal("/mnt/zynq-zed.md5", temp_path)
        from aws.uploading_downloading_from_aws_s3 import awsS3
        awsS3 = awsS3()
        awsS3.connect_to_s3()
        default_zynq_files_download_local_folder_path = awsS3.upload_download_default_zynq_files()
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_default_zynq_files_download_local_folder_path:{default_zynq_files_download_local_folder_path}")
        print(f"get_qspi_version_from_compare_qspi_files_default_zynq_files_download_local_folder_path:{default_zynq_files_download_local_folder_path}")
        zynq_file_names = []
        for file in pathlib.Path(self.base_dir,default_zynq_files_download_local_folder_path).iterdir():
            if file.is_file():
                file_name = file.stem  # File name without extension
                file_extension = file.suffix.lstrip('.')  # File extension without the dot
                zynq_file_names.append(f"{file_name}.{file_extension}")
        sw.run_scp_command(pathlib.Path(self.base_dir,default_zynq_files_download_local_folder_path,zynq_file_names[0]),"/mnt")
        time.sleep(1)
        sw.run_scp_command(pathlib.Path(self.base_dir, default_zynq_files_download_local_folder_path,zynq_file_names[1]),"/mnt")
        time.sleep(1)
        sw.ssh_sync()
        sw.close_ssh_conn()
        sw.close_scp_conn()
        # pdb.set_trace()
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class(False)
        sw.create_ssh_conn()
        time.sleep(0.5)
        sw.conn_to_host()
        time.sleep(0.5)
        sw.ssh_mount()
        sw.conn_via_scp_to_host()
        status, output, error = sw.run_ssh_command("ls /dev/mtd*")
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_output:{output}")
        print(f"get_qspi_version_from_compare_qspi_files_output:{output}")
        num_paths = len(output.strip().split("\n"))
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_num_paths:{num_paths}")
        print(f"get_qspi_version_from_compare_qspi_files_num_paths:{num_paths}")
        if num_paths > 3:
            print(f'get_qspi_version_from_compare_qspi_files_the number of files in ls /dev/mtd* bigger then 3')
            get_file_debugger().debug("get_qspi_version_from_compare_qspi_files_the number of files in ls /dev/mtd* bigger then 3")
        status, output, error = sw.run_ssh_command("dd if=/dev/mtd0 of=/root/terminal_qspi.bin bs=1M")
        print("status:", status)
        print("output:", output)
        print("error:", error)
        terminal_qspi_file_path = pathlib.Path(self.base_dir,qspi_dir_path.parent, "terminal_qspi")
        if terminal_qspi_file_path.exists():
            shutil.rmtree(terminal_qspi_file_path)
        # Recreate the directory
        terminal_qspi_file_path.mkdir(parents=True, exist_ok=True)
        sw.download_file_from_terminal2("/root/terminal_qspi.bin", terminal_qspi_file_path, min_size=33000000, timeout=30, interval=2)
        time.sleep(1)
        sw.run_scp_command(pathlib.Path(temp_path,'zynq-zed.dtb'),"/mnt")
        time.sleep(1)
        sw.run_scp_command(pathlib.Path(temp_path,'zynq-zed.md5'),"/mnt")
        time.sleep(1)
        sw.ssh_sync()
        sw.ssh_umount()
        sw.close_scp_conn()
        sw.close_ssh_conn()
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        qspi_ver_match = []
        terminal_qspi_file_name = self.get_file_names(terminal_qspi_file_path)
        bin1_path = pathlib.Path(self.base_dir,qspi_dir_path)
        bin2_path = pathlib.Path(self.base_dir,terminal_qspi_file_path,terminal_qspi_file_name[0])
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_bin1_path:{bin1_path}")
        print(f"get_qspi_version_from_compare_qspi_files_bin1_path:{bin1_path}")
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_bin2_path:{bin2_path}")
        print(f"get_qspi_version_from_compare_qspi_files_bin2_path:{bin2_path}")
        for entry in addresses:
            keys = list(entry.keys())  # Get the keys in order
            start_address = entry[keys[0]]
            end_address = entry[keys[1]]
            compare_bin_files_res = self.compare_bin_files(bin1_path, bin2_path, start_address, end_address)
            qspi_ver_match.append(compare_bin_files_res)
        qspi_ver = []
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_qspi_ver_match:{qspi_ver_match}")
        print(f"get_qspi_version_from_compare_qspi_files_qspi_ver_match:{qspi_ver_match}")
        for item in qspi_ver_match:
            if not item:
                qspi_ver.append(item)
        if len(qspi_ver) > 0:
            qspi_ver_match = False
        else:
            qspi_ver_match = True
        get_file_debugger().debug(f"get_qspi_version_from_compare_qspi_files_qspi_ver_match1:{qspi_ver_match}")
        print(f"get_qspi_version_from_compare_qspi_files_qspi_ver_match1:{qspi_ver_match}")
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        return qspi_ver_match

    def get_qspi_version_from_terminal(self):
        sw = SwViaSsh()
        sw.create_ssh_conn()
        time.sleep(0.5)
        sw.conn_to_host()
        return_code, output, error = sw.run_ssh_command("cat /opt/zedboard/bin/pkg_ver.txt")
        if output == get_params_file()["terminal_versions"]["qspi"]["version"]:
            return [True, output]
        else:
            return [False, output]

    def burn_qspi(self):
        sw = SwViaSsh()
        sw.create_ssh_conn()
        time.sleep(0.5)
        sw.conn_to_host()
        time.sleep(0.5)
        sw.conn_via_scp_to_host()
        time.sleep(0.5)
        sw.ssh_mount()
        from Tests.commFunctions import get_s3_connection
        s3 = get_s3_connection()
        download_sw_file_folder_path, download_sw_file_name = s3.upload_download_package_to_s3()
        get_file_debugger().debug(f"burn_qspi_download_sw_file_folder_path:{download_sw_file_folder_path}")
        print(f"burn_qspi_download_sw_file_folder_path:{download_sw_file_folder_path}")
        get_file_debugger().debug(f"burn_qspi_download_sw_file_name:{download_sw_file_name}")
        print(f"burn_qspi_download_sw_file_name:{download_sw_file_name}")
        download_sw_open_package_file_folder_path = pathlib.Path(download_sw_file_folder_path,download_sw_file_name.removesuffix('.zip') + "_package")
        get_file_debugger().debug(f"burn_qspi_download_sw_open_package_file_folder_path:{download_sw_open_package_file_folder_path}")
        print(f"burn_qspi_download_sw_open_package_file_folder_path:{download_sw_open_package_file_folder_path}")
        sw.run_scp_command(pathlib.Path(download_sw_open_package_file_folder_path) / 'zynq-zed.dtb',
                           '/mnt')  # Copy “zynq-zed.dtb” /mnt
        sw.run_scp_command(pathlib.Path(download_sw_open_package_file_folder_path) / 'zynq-zed.md5',
                           '/mnt')  # Copy “zynq-zed.md5” to /mnt
        sw.ssh_sync()
        sw.ssh_umount()
        sw.close_scp_conn()
        sw.close_ssh_conn()
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        if addr and rtt != '':
            sw.create_ssh_conn()
            time.sleep(0.5)
            sw.conn_to_host()
            time.sleep(0.5)
            sw.conn_via_scp_to_host()
            time.sleep(0.5)
            sw.ssh_mount()
            qspi_dir_path = s3.extract_qspi_to_folder(download_sw_file_folder_path)
            get_file_debugger().debug(f"burn_qspi_qspi_dir_path:{qspi_dir_path}")
            print(f"burn_qspi_qspi_dir_path:{qspi_dir_path}")
            terminal_applications_dir_path = s3.upload_download_terminal_applications_files()
            get_file_debugger().debug(f"burn_qspi_terminal_applications_dir_path:{terminal_applications_dir_path}")
            print(f"burn_qspi_terminal_applications_dir_path:{terminal_applications_dir_path}")
            sw.run_scp_command(pathlib.Path(self.base_dir, terminal_applications_dir_path) / 'hsmtd.elf',
                               '/root')  # Copy hsmtd.elf to terminal root directory
            sw.run_scp_command(qspi_dir_path, '/root')  # Copy the appropriate qspi.bin file to root directory
            sw.run_ssh_command('chmod a+x hsmtd.elf')
            time.sleep(1)
            sw.ssh_sync()
            sw.ssh_umount()
            sw.run_ssh_command('./hsmtd.elf -m 7 -r oldmtd0.bin')
            sw.run_ssh_command('./hsmtd.elf -m 8 -r oldmtd1.bin')
            sw.run_ssh_command('./hsmtd.elf -m 9 -r oldmtd2.bin')
            sw.run_ssh_command('./hsmtd.elf -m 10 -f qspi.bin')
            sw.run_ssh_command('./hsmtd.elf -m 0 -f oldmtd0.bin')
            sw.run_ssh_command('./hsmtd.elf -m 1 -f oldmtd1.bin')
            sw.run_ssh_command('./hsmtd.elf -m 2 -f oldmtd2.bin')
            sw.close_scp_conn()
            sw.close_ssh_conn()
            turn_ps_on(0)
            time.sleep(2)
            turn_ps_on()
            from Drivers.test import CheckSwHwPicRegs
            CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
            reset_check_ping_ext_count()
            [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
            # pdb.set_trace()
            if addr and rtt != '':
                return [True, True, "qspi burnning process finished successfully"]  # [qspi burn_status,ping,message]
            else:
                return [True, False, f'got stuck after reboot,did not got ping in qspi burnning process inside']
        else:
            [False, False, f'got stuck after reboot,did not got ping in qspi burnning process']

    def burn_revert_qspi(self):
        sw = SwViaSsh()
        sw.create_ssh_conn()
        time.sleep(0.5)
        sw.conn_to_host()
        time.sleep(0.5)
        sw.conn_via_scp_to_host()
        time.sleep(0.5)
        sw.ssh_mount()
        from Tests.commFunctions import get_s3_connection
        s3 = get_s3_connection()
        # pdb.set_trace()
        download_sw_file_folder_path, download_sw_file_name = s3.upload_download_package_to_s3()
        get_file_debugger().debug(f"burn_revert_qspi_download_sw_file_folder_path:{download_sw_file_folder_path}")
        print(f"burn_revert_qspi_download_sw_file_folder_path:{download_sw_file_folder_path}")
        get_file_debugger().debug(f"burn_revert_qspi_download_sw_file_name:{download_sw_file_name}")
        print(f"burn_revert_qspi_download_sw_file_name:{download_sw_file_name}")
        # pdb.set_trace()
        sw.run_scp_command(pathlib.Path(download_sw_file_folder_path) / 'qspi.bin',
                           '/root')  # Copy the appropriate qspi.bin file to root directory
        sw.run_scp_command(pathlib.Path(download_sw_file_folder_path) / 'hsmtd.elf',
                           '/root')  # Copy hsmtd.elf to terminal root directory
        # pdb.set_trace()
        sw.run_ssh_command('chmod a+x hsmtd.elf')
        sw.run_ssh_command('./hsmtd.elf -m 10 -f qspi.bin')
        sw.run_ssh_command('/usr/sbin/parted /dev/mmcblk0 rm 1')
        sw.run_ssh_command('/usr/sbin/parted /dev/mmcblk0 rm 2')
        sw.run_ssh_command('/usr/sbin/parted /dev/mmcblk0 rm 3')
        sw.run_ssh_command("echo -e 'n\np\n1\n\n\nw' | /sbin/fdisk /dev/mmcblk0")
        sw.run_ssh_command('/sbin/mkfs.vfat /dev/mmcblk0p1')
        sw.ssh_sync()
        sw.ssh_umount()
        sw.close_scp_conn()
        sw.close_ssh_conn()
        turn_ps_on(0)
        time.sleep(2)
        turn_ps_on()
        from Drivers.test import CheckSwHwPicRegs
        CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        if addr and rtt != '':
            return [True, True,
                    "qspi burnning process finished successfully"]  # [qspi burn_status,ping,message]
        else:
            return [False, False, f'got stuck after reboot,did not got ping in qspi burnning process inside']
