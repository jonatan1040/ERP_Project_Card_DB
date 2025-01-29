import pathlib
import pdb
import time
import gridfs
from SW.sw_burn_via_ssh import SwViaSsh
from Tests.commFunctions import turn_ps_on, reset_check_ping_ext_count, get_file_debugger, get_params_file, get_db_col, \
    get_base_dir
import subprocess
import os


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

    def get_qspi_version_from_compare_qspi_files(self):
        sw = SwViaSsh()
        sw.create_ssh_conn()
        time.sleep(0.5)
        sw.conn_to_host()
        time.sleep(0.5)
        from Tests.commFunctions import get_s3_connection
        s3 = get_s3_connection()
        download_sw_file_folder_path, download_sw_file_name = s3.upload_download_package_to_s3()
        qspi_dir_path = s3.extract_qspi_to_folder(download_sw_file_folder_path)
        terminal_applications_dir_path = s3.upload_download_terminal_applications_files()
        sw.run_scp_command(pathlib.Path(self.base_dir, terminal_applications_dir_path) / 'hsmtd.elf','/root')  # Copy hsmtd.elf to terminal root directory
        qspi_ver_match = []
        mtd = '11'
        # qspi_dir_path = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\VersionControl-IOT_v0.10.4_15_12_2024\VersionControl-IOT_v0.10.4_15_12_2024\Binaries\Terminal_138SL\Production\QSPI_flash\qspi.bin"
        sw.run_ssh_command('chmod a+x ./hsmtd.elf')
        file_name = "fsbl_recovery.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '00000000', '00040000',mtd))
        mtd = '12'
        file_name = "uboot_recovery.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '00040000', '00080000', mtd))
        mtd = '3'
        file_name = "fsbl_a.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '000C0000', '00040000', mtd))
        mtd = '4'
        file_name = "uboot_a.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '00100000', '00080000', mtd))
        mtd = '5'
        file_name = "fsbl_b.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '00180000', '00040000', mtd))
        mtd = '6'
        file_name = "uboot_b.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '001C0000', '00080000', mtd))
        mtd = '13'
        file_name = "ramdisk_recovery.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '00240000', '00810000', mtd))
        mtd = '14'
        file_name = "kernel_recovery.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '00A50000', '003E0000', mtd))
        mtd = '15'
        file_name = "dts_recovery.bin"
        sw.run_ssh_command(f'./hsmtd.elf -m {mtd} -r {file_name}')
        qspi_ver_match.append(sw.compare_file_content(qspi_dir_path, r"\root", '00E30000', '00010000', mtd))
        pdb.set_trace()
        qspi_ver=[]
        for item in qspi_ver_match:
            if not item[0]:
                qspi_ver.append(item)
        if len(qspi_ver) > 0:
            qspi_ver_match = False
        else:
            qspi_ver_match = True
        pdb.set_trace()
        return qspi_ver_match

    def get_qspi_version_from_terminal(self):
        sw = SwViaSsh()
        sw.create_ssh_conn()
        time.sleep(0.5)
        sw.conn_to_host()
        pdb.set_trace()
        return_code, output, error = sw.run_ssh_command("cat /opt/zedboard/bin/pkg_ver.txt")
        pdb.set_trace()
        if output == get_params_file()["terminal_versions"]["qspi"]["version"]:
            return [True,output]
        else:
            return [False,output]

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
        sw.run_scp_command(pathlib.Path(download_sw_file_folder_path) / 'zynq-zed.dtb','/mnt') #Copy “zynq-zed.dtb” /mnt
        sw.run_scp_command(pathlib.Path(download_sw_file_folder_path) / 'zynq-zed.md5','/mnt') #Copy “zynq-zed.md5” to /mnt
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
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class(False)
        if addr and rtt != '':
            sw.create_ssh_conn()
            time.sleep(0.5)
            sw.conn_to_host()
            time.sleep(0.5)
            sw.conn_via_scp_to_host()
            time.sleep(0.5)
            sw.ssh_mount()
            qspi_dir_path = s3.extract_qspi_to_folder(download_sw_file_folder_path)
            terminal_applications_dir_path = s3.upload_download_terminal_applications_files()
            sw.run_scp_command(pathlib.Path(self.base_dir,terminal_applications_dir_path) / 'hsmtd.elf', '/root') #Copy hsmtd.elf to terminal root directory
            sw.run_scp_command(qspi_dir_path, '/root') #Copy the appropriate qspi.bin file to root directory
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
            [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class(False)
            if addr and rtt != '':
                return [True,True,"qspi burnning process finished successfully"] # [qspi burn_status,ping,message]
            else:
                return [True,False,f'got stuck after reboot,did not got ping in qspi burnning process inside']
        else:
            [False, False, f'got stuck after reboot,did not got ping in qspi burnning process']

    # def burn_revert_qspi(self):
    #     sw = SwViaSsh()
    #     sw.create_ssh_conn()
    #     time.sleep(0.5)
    #     sw.conn_to_host()
    #     time.sleep(0.5)
    #     sw.conn_via_scp_to_host()
    #     time.sleep(0.5)
    #     sw.ssh_mount()
    #     sw.run_scp_command(pathlib.Path(self.download_file_path_object) / 'qspi.bin',
    #                        '/root')  # Copy the appropriate qspi.bin file to root directory
    #     sw.run_scp_command(pathlib.Path(self.download_file_path_object) / 'hsmtd.elf',
    #                        '/root')  # Copy hsmtd.elf to terminal root directory
    #     sw.run_ssh_command('chmod a+x hsmtd.elf')
    #     sw.run_ssh_command('./hsmtd.elf -m 10 -f qspi.bin')
    #     sw.run_ssh_command('/usr/sbin/parted /dev/mmcblk0 rm 1')
    #     sw.run_ssh_command('/usr/sbin/parted /dev/mmcblk0 rm 2')
    #     sw.run_ssh_command('/usr/sbin/parted /dev/mmcblk0 rm 3')
    #     sw.run_ssh_command("echo -e 'n\np\n1\n\n\nw' | /sbin/fdisk /dev/mmcblk0")
    #     sw.run_ssh_command('/sbin/mkfs.vfat /dev/mmcblk0p1')
    #     sw.ssh_sync()
    #     sw.ssh_umount()
    #     sw.close_scp_conn()
    #     sw.close_ssh_conn()
    #     turn_ps_on(0)
    #     time.sleep(2)
    #     turn_ps_on()
    #     from Drivers.test import CheckSwHwPicRegs
    #     CheckSwHwPicRegs = CheckSwHwPicRegs(self.rcvD)
    #     reset_check_ping_ext_count()
    #     [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class(False)
    #     if addr and rtt != '':
    #         return [True, True,
    #                 "qspi burnning process finished successfully"]  # [qspi burn_status,ping,message]
    #     else:
    #         return [False, False, f'got stuck after reboot,did not got ping in qspi burnning process inside']
