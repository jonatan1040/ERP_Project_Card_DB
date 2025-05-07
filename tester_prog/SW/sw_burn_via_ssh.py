import ftplib
import json
import pathlib
from pathlib import Path
import re
from scp import SCPClient
import gridfs
import paramiko
from gridfs import GridFS
from pymongo import MongoClient
from bson import Binary
import os
import hashlib
import pdb
import subprocess
import time
from ftplib import FTP
import io
from Tests.commFunctions import get_is_sau, get_serial_number, get_db_collection_names, get_file_debugger, get_base_dir, \
    get_params_file, get_mongo_crad


class SwViaSsh:
    def __init__(self):
        # Connect to MongoDB
        from Tests.commFunctions import get_params_file, get_base_dir, get_db_col
        self.mongo_uri, self.mongo_password = get_mongo_crad()
        self.param = get_params_file()
        self.base_dir = get_base_dir()
        # self.db_name = Path(self.param['paths']['swu_download']).name
        # self.uploaded_files_path = Path(self.base_dir + fr'/burn_versions/uploaded_files\{self.db_name}')
        # self.uploaded_files_path.mkdir(exist_ok=True, parents=True)
        # self.downloaded_files_path = Path(
        #     self.base_dir + fr'/burn_versions/downloaded_files/{self.db_name}')
        # self.MONGO_DB_PASSWORD = self.mongo_password
        # self.con_str = self.mongo_uri
        # self.mongo_client = MongoClient(self.con_str, tlsAllowInvalidCertificates=True)
        # self.db = self.mongo_client[f"{self.db_name + 'files'}"]
        # self.collection = self.db[f"{self.db_name.lower()}"]
        # self.db_col = get_db_col()
        # self.collection_names = get_db_collection_names()
        # self.col_name = self.collection_names[15]
        # self.col_name = 'ku151'
        # self.mycol = self.db_col.change_to_another_db_and_col(f"{self.db_name + 'files'}", f"{self.db_name.lower()}")
        import paramiko
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.host = self.param["ips"]["unit_ip"]  # '192.168.10.33'
        self.username = 'root'
        if get_is_sau():
            self.port = 21
            self.password = 'root'
        elif not get_is_sau():
            self.port = 22
            self.password = 'qwerty'
        # self.source_directory = Path(self.base_dir + fr'\burn_versions\downloaded_files\{self.db_name}')
        # self.destination_directory = Path(r'/mnt')
        # self.tar_file = Path(self.base_dir + fr'\burn_versions\download\{self.db_name}\{self.db_name}')
        # self.tar_output_dir = Path(self.base_dir + fr'\burn_versions\uploaded_files\{self.db_name}')
        # self.zip_file_path = Path(self.base_dir + fr'\burn_versions\download\{self.db_name}.zip')
        # self.zip_output_directory = Path(self.base_dir + fr'\burn_versions\download\{self.db_name}')
        # self.remote_path = ''
        # self.file_name = self.param["paths"]["swu_download"].split('\\')[-1]
        # self.upload_file_path_object = pathlib.Path(self.base_dir, self.param["paths"]["swu_upload"])
        # self.download_file_path_object = pathlib.Path(self.base_dir, self.param["paths"]["swu_download"])
        # self.mydb = self.db_col.change_to_another_db(self.db_name)

    def get_client(self):
        return self.client

    def calculate_md5(self, file_path):
        print(f"calculate_md5: {file_path}")
        # get_file_debugger().debug(f"calculate_md5: {file_path}")
        md5_hash = hashlib.md5()
        with open(file_path, "rb") as file:
            # Read the file in chunks to handle large files
            for chunk in iter(lambda: file.read(4096), b""):
                md5_hash.update(chunk)
        print(f"md5_hash.hexdigest(): {md5_hash.hexdigest()}")
        # get_file_debugger().debug(f"md5_hash.hexdigest(): {md5_hash.hexdigest()}")
        return md5_hash.hexdigest()

    def compare_files_md5_by_name(self):
        directory1 = Path(self.source_directory)
        directory2 = Path(self.destination_directory)

        print(f"directory1: {directory1}")
        # get_file_debugger().debug(f"directory1: {directory1}")

        print(f"directory2: {directory2}")
        # get_file_debugger().debug(f"directory2: {directory2}")

        # Fetch the list of files in /mnt on the remote server
        stdin, stdout, stderr = self.client.exec_command(f"ls {directory2.as_posix()}")
        remote_files = stdout.read().decode('utf-8').splitlines()

        print(f"remote_files: {remote_files}")
        # get_file_debugger().debug(f"remote_files: {remote_files}")

        files1 = list(directory1.glob("*"))

        print(f"files1: {files1}")
        # get_file_debugger().debug(f"files1: {files1}")

        all_files_match = True
        for file1 in files1:
            file1_name = file1.name

            if file1_name not in remote_files:
                print(f"File not found in {self.destination_directory}/{file1_name}")
                # get_file_debugger().debug(f"File not found in {self.destination_directory}\{file1_name}")
                all_files_match = False
                continue

            md5_1 = self.calculate_md5(file1)

            # Fetch the content of the file on the remote server as binary
            stdin, stdout, stderr = self.client.exec_command(f"cat /{directory2}/{file1_name}")
            remote_file_content = stdout.read()

            md5_2 = hashlib.md5(remote_file_content).hexdigest()

            print(f"md5_1: {md5_1}")
            # get_file_debugger().debug(f"md5_1: {md5_1}")
            print(f"md5_2: {md5_2}")
            # get_file_debugger().debug(f"md5_2: {md5_2}")

            if md5_1 != md5_2:
                print(
                    f"MD5 mismatch for files: {file1_name} in {self.source_directory} and {self.destination_directory}")
                # get_file_debugger().debug(
                #     f"MD5 mismatch for files: {file1_name} in {self.source_directory} and {self.destination_directory}")
                all_files_match = False
            else:
                print(f"MD5 match for files: {file1_name}")
                # get_file_debugger().debug(f"MD5 match for files: {file1_name}")
        return all_files_match

    # def is_database_exists(self):
    #     # Check if the specified database exists
    #     database_name = f"{self.db_name + 'files'}"
    #     print(f"is_database_exists:{database_name}")
    #     # get_file_debugger().debug(f"is_database_exists:{database_name}")
    #     return database_name in self.db_col.get_db_list()

    # def is_collection_exists(self):
    #     # Check if the specified collection exists within the database
    #     collection_name = f"{self.db_name.lower()}"
    #     print(f"is_collection_exists:{collection_name}")
    #     # get_file_debugger().debug(f"is_collection_exists:{collection_name}")
    #     return collection_name in self.db_col.get_collection_list_of_db()

    # Function to upload files from a directory to MongoDB
    # def upload_to_mongo(self):
    #     print(f"upload_to_mongo")
    #     # get_file_debugger().debug(f"upload_to_mongo")
    #     print(f"upload_to_mongo")
    #     # get_file_debugger().debug(f"upload_to_mongo")
    #     self.fs = GridFS(self.mydb)
    #     for root, dirs, files in os.walk(self.uploaded_files_path):
    #         for filename in files:
    #             file_path = os.path.join(root, filename)
    #             with open(file_path, 'rb') as file:
    #                 self.fs.put(file, filename=file_path)
    #                 # content = file.read()
    #                 # binary_data = Binary(content)
    #                 # document = {'filename': filename, 'content': binary_data}
    #                 # self.mycol.insert_one(document)

    # # Function to download files from MongoDB to a directory
    # def download_from_mongo(self):
    #     print(f"download_from_mongo")
    #     # get_file_debugger().debug(f"download_from_mongo")
    #     if self.is_database_exists() and self.is_collection_exists():
    #         files = self.fs.find()
    #         for file in files:
    #             # Create output directory if it doesn't exist
    #             output_path = os.path.join(self.downloaded_files_path, os.path.dirname(file.filename))
    #             os.makedirs(output_path, exist_ok=True)
    #             # Open the file
    #             with open(os.path.join(output_path, os.path.basename(file.filename)), 'wb') as output_file:
    #                 # Read the file content
    #                 output_file.write(file.read())
    #         return True
    #     else:
    #         return False

    def run_ssh_command(self, command):
        print(f"run_ssh_command:{command}")
        # get_file_debugger().debug(f"run_ssh_command:{command}")
        try:
            # Run the command
            stdin, stdout, stderr = self.client.exec_command(command)
            # Get the output and error
            output = stdout.read().decode('utf-8')
            print(f"output:{output}")
            # get_file_debugger().debug(f"output:{output}")
            error = stderr.read().decode('utf-8')
            print(f"error:{error}")
            # get_file_debugger().debug(f"error:{error}")
            # Return code is not directly available in paramiko, assuming success if no exception is raised
            return 0, output, error

        except Exception as e:
            return 1, "", str(e)

    def run_scp_command(self, local_path, remote_path):
        print(f"run_scp_command")
        # get_file_debugger().debug(f"run_scp_command")
        try:
            # Use SCP to transfer the file
            file_name = Path(local_path).name
            with self.client.get_transport().open_session() as session:
                session.exec_command(f"scp -t {remote_path}")
                with session.makefile("wb") as scp_out:
                    with open(local_path, "rb") as local_file:
                        scp_out.write(f"C0644 {os.path.getsize(local_path)} {os.path.basename(local_path)}\n".encode())
                        scp_out.write(local_file.read())

            return 0, f"File {Path(local_path).name} transferred successfully", ""

        except Exception as e:
            return 1, "e1", str(e)

    def download_file_from_terminal(self, remote_path, local_path):
        # remote_path is the Path to the file on the IoT device
        # local_path is the Destination path on your computer
        with self.scp_client as scp:
            scp.get(remote_path, local_path)

    def download_file_from_terminal2(self, remote_path, local_path, min_size=30000000, timeout=30, interval=2):
        """
        Downloads a file from the IoT device, ensuring its size exceeds 'min_size' before downloading.

        :param remote_path: Path to the file on the IoT device.
        :param local_path: Destination path on your computer.
        :param min_size: Minimum required file size in bytes before downloading.
        :param timeout: Maximum time to wait for the file to reach the required size.
        :param interval: Time (in seconds) to wait between size checks.
        """
        start_time = time.time()

        # Check file size on remote device
        while time.time() - start_time < timeout:
            r, output, error = self.run_ssh_command(f"ls -l {remote_path} | awk '{{print $5}}'")

            if error:
                print(f"Error checking file size: {error}")
                return False

            try:
                file_size = int(output.strip())
                print(f"Current file size: {file_size} bytes")

                if file_size >= min_size:
                    print(f"File size is sufficient ({file_size} bytes), downloading now...")
                    break
            except ValueError:
                print("Invalid file size output, retrying...")

            time.sleep(interval)

        else:
            print("Timeout reached. File size did not meet the minimum requirement.")
            return False

        # Download the file
        with self.scp_client as scp:
            scp.get(remote_path, local_path)

        # Verify the downloaded file size
        downloaded_size = Path(local_path).stat().st_size
        if downloaded_size >= min_size:
            print(f"Download successful: {downloaded_size} bytes")
            return True
        else:
            print(f"Downloaded file is too small ({downloaded_size} bytes).")
            return False

    # def upload_files_to_mongo(self):
    #     # Upload file to MongoDB
    #     print(f"upload_files_to_mongo")
    #     # get_file_debugger().debug(f"upload_files_to_mongo")
    #     # file_path = Path(get_base_dir(), r'\burn_versions\uploaded_files')
    #     if not self.is_database_exists() and not self.is_collection_exists():
    #         self.extract_zip()
    #         time.sleep(2)
    #         self.extract_tar_with_7zip()
    #         self.upload_to_mongo()
    #         print(f'Upload file to MongoDB finish')


    # def download_files_from_mongo(self):
    #     print(f"download_files_from_mongo")
    #     # get_file_debugger().debug(f"download_files_from_mongo")
    #     # Download file from MongoDB to temp folder
    #     # downloaded_files_path = Path(get_base_dir(), r'\burn_versions\downloaded_files')
    #     self.downloaded_files_path.mkdir(exist_ok=True, parents=True)
    #     self.download_from_mongo()
    #     print(f'Download file from MongoDB finish')

    def create_ssh_conn(self):
        # connect the SSH connection
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        print(f"create_ssh_conn")
#         # get_file_debugger().debug(f"create_ssh_conn")

    def conn_to_host(self):
        # Connect to the remote host
        self.client.connect(self.host, port=self.port,username=self.username, password=self.password, banner_timeout=60)
        print(f"conn_to_host")
#         # get_file_debugger().debug(f"conn_to_host")

    def conn_via_scp_to_host(self):
        # Connect to the remote host
        print(f"conn_via_scp_to_host")
#         # get_file_debugger().debug(f"conn_via_scp_to_host")
        self.scp_client = SCPClient(self.client.get_transport())

    def ssh_mount(self):
        # 1. Mount command
        mount_command = "mount /dev/mmcblk0p1 /mnt"
        return_code, output, error = self.run_ssh_command(mount_command)

        if return_code == 0:
            print("Mount successful!")
            # get_file_debugger().debug(f"Mount successful!")
            print(output)
        else:
            print("Error during mount:")
            # get_file_debugger().debug(f"Error during mount:")
            print(error)

    def ssh_transfer_files(self):
        # List of files in the source directory
        source_files = list(self.source_directory.glob("*"))
        print(f"ssh_transfer_files:{source_files}")
        # get_file_debugger().debug(f"Error during mount:{source_files}")
        # Transfer each file to the remote destination
        res =[]
        for source_file in source_files:
            local_file_path = source_file.as_posix()
            remote_file_path = (self.destination_directory / source_file.name).as_posix()
            return_code, output, error = self.run_scp_command(local_file_path, remote_file_path)
            if return_code == 0:
                print(f"File name {Path(local_file_path).name} transfer successful")
                # get_file_debugger().debug(f"File name {Path(local_file_path).name} transfer successful")
                print(output)
                res.append(True)
            else:
                print(f"Error during file transfer")
                # get_file_debugger().debug(f"Error during file transfer")
                print(error)
                res.append(False)
        print(f"ssh_transfer_files res is: {res}")
        # get_file_debugger().debug(f"ssh_transfer_files res is: {res}")
        if all(res):
            return True
        else:
            return False

    def ssh_transfer_files_and_subdir(self, local_directory, remote_directory):
        def transfer_file(local_file_path, remote_file_path):
            # Run SCP command to transfer file
            scp_command = f"scp {local_file_path} {remote_file_path}"
            result = subprocess.run(scp_command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            return result.returncode, result.stdout, result.stderr

        def transfer_directory(local_directory1, remote_directory1):
            # Create remote directory if it doesn't exist
            if not remote_directory1.exists():
                mkdir_command = f"mkdir -p {remote_directory1}"
                subprocess.run(mkdir_command, shell=True)

            # Transfer each file in the local directory
            for item in local_directory1.iterdir():
                if item.is_file():
                    local_file_path = item.as_posix()
                    remote_file_path = (remote_directory1 / item.name).as_posix()
                    return_code, output, error = transfer_file(local_file_path, remote_file_path)
                    if return_code == 0:
                        print(f"File {item.name} transfer successful")
                        print(output)
                    else:
                        print(f"Error during file transfer")
                        print(error)
                elif item.is_dir():
                    local_subdirectory = item
                    print(f'local_subdirectory:{local_subdirectory}')
                    remote_subdirectory = remote_directory1 / item.name
                    print(f'remote_subdirectory:{remote_subdirectory}')
                    transfer_directory(local_subdirectory, remote_subdirectory)

        # Start transferring files and directories recursively
        transfer_directory(local_directory, remote_directory)

    def ssh_sync(self):
        # 3. Run 'sync' command
        sync_command = "sync"
        return_code, output, error = self.run_ssh_command(sync_command)
        if return_code == 0:
            print("sync successful!")
            # get_file_debugger().debug("sync successful!")

    def ssh_umount(self):
        # 4. Umount command
        umount_command = "umount /mnt"
        return_code, output, error = self.run_ssh_command(umount_command)
        if return_code == 0:
            print("Umount successful!")
            print(f"ssh_umount")
            # get_file_debugger().debug(f"ssh_umount")

    def ssh_reboot_device(self):
        # 5. reboot command
        reboot_command = "/sbin/reboot -f > /dev/null 2>&1 &"
        return_code, output, error = self.run_ssh_command(reboot_command)
        if return_code == 0:
            print("reboot successful!")
            print(f"ssh_reboot_device")
            # get_file_debugger().debug(f"ssh_reboot_device")
            time.sleep(5)

    def close_ssh_conn(self):
        self.client.close()
        print(f"close_ssh_conn")
#         # get_file_debugger().debug(f"close_ssh_conn")

    def close_scp_conn(self):
        self.scp_client.close()
        print(f"close_scp_conn")
#         # get_file_debugger().debug(f"close_ssh_conn")

    def check_md5(self):
        # check md5 between terminal to pc files
        all_files_match = self.compare_files_md5_by_name()

        general_sw_result = False

        if all_files_match:
            general_sw_result = True
            print(f'md5 check result is: {all_files_match}')
            # get_file_debugger().debug(f"md5 check result is: {all_files_match}")
            print(f'file transfer and files on terminal with md5 check result is: {general_sw_result}')
            # get_file_debugger().debug(
            #     f"file transfer and files on terminal with md5 check result is: {general_sw_result}")
        else:
            print(f'md5 check result is: {all_files_match}')
            # get_file_debugger().debug(f"md5 check result is: {all_files_match}")
            print(f'file transfer and files on terminal with md5 check result is: {general_sw_result}')
            # get_file_debugger().debug(
            #     f"file transfer and files on terminal with md5 check result is: {general_sw_result}")
        return general_sw_result

    # def delete_directory(self):
    #     for child in self.zip_output_directory.iterdir():
    #         if child.is_file():
    #             child.unlink()  # Remove the file
    #     self.zip_output_directory.rmdir()
    #     print(f'delete_directory')
    #     # get_file_debugger().debug(f"delete_directory")

    # def extract_tar_with_7zip(self):
    #     try:
    #         # Use 7-Zip to extract the .tar file
    #         # Replace 'C:\\Program Files\\7-Zip\\7z.exe' with the actual path to your 7z.exe
    #         command = [r'C:\Program Files\7-Zip\7z.exe', 'x', self.tar_file, f'-o{self.tar_output_dir}']
    #         # Add input to automatically answer "Yes" to the overwrite prompt
    #         input_data = 'Y\n'
    #
    #         subprocess.run(command, input=input_data, check=True, text=True)
    #
    #         print(f"Extraction successful. Output directory: {self.tar_output_dir}")
    #         # get_file_debugger().debug(f"Extraction successful. Output directory: {self.tar_output_dir}")
    #
    #         self.delete_directory()
    #     except subprocess.CalledProcessError as e:
    #         print(f"Error during extraction: {e}")

    # def extract_zip(self):
    #     try:
    #         # Use the 7-Zip command to extract the .zip file
    #         command = [r'C:\Program Files\7-Zip\7z.exe', 'x', self.zip_file_path, f'-o{self.zip_output_directory}']
    #         # Add input to automatically answer "Yes" to the overwrite prompt
    #         input_data = 'Y\n'
    #
    #         subprocess.run(command, input=input_data, check=True, text=True)
    #
    #         print(f"Extraction successful! Files extracted to: {self.zip_output_directory}")
    #         # get_file_debugger().debug(f"Extraction successful! Files extracted to: {self.zip_output_directory}")
    #     except subprocess.CalledProcessError as e:
    #         print(f"Error during extraction: {e}")

    def delete_file_from_device(self, file_path):
        self.run_ssh_command(f"rm {file_path}")
        print(f"delete_file_from_device")
        # get_file_debugger().debug(f"delete_file_from_device")

    def delete_dir_files_from_device(self, directory_path):
        try:
            # Connect to the FTP server
            ftp = FTP(self.host)
            ftp.login(self.username, self.password)

            # Change directory to the specified directory
            ftp.cwd(directory_path)

            # List all files in the directory
            files = ftp.nlst()

            # Delete each file in the directory
            for file in files:
                ftp.delete(file)
                print(f"Deleted file: {file}")

            # Close the FTP connection
            ftp.quit()

            print("All files deleted successfully.")
        except Exception as e:
            print(f"Error deleting files: {e}")
        print(f"delete_dir_files_from_device")
        # get_file_debugger().debug(f"delete_dir_files_from_device")

    # def ssh_modify_json(self, file_path, sw_or_mtd="sw"):
    #     try:
    #         # Open an SFTP session to transfer the file
    #         sftp = self.client.open_sftp()
    #
    #         # Read the content of the existing file and load it as JSON
    #         with sftp.open(file_path, 'r') as file:
    #             old_json_content = json.load(file)
    #
    #         if sw_or_mtd == "sw":
    #             # Modify the JSON content
    #             old_json_content.update(self.sw_new_json_content)
    #         elif sw_or_mtd == "mtd":
    #             # Modify the JSON content
    #             old_json_content.update(self.mtd_new_json_content)
    #
    #         # Write the modified JSON content back to the file
    #         with sftp.open(file_path, 'w') as file:
    #             json.dump(old_json_content, file, indent=4)
    #
    #         print("JSON content updated successfully.")
    #
    #         # Close the SFTP session and SSH connection
    #         sftp.close()
    #         print(f"ssh_modify_json")
    #         # get_file_debugger().debug(f"ssh_modify_json")
    #
    #     except Exception as e:
    #         print(f"Error: {e}")

    def run_ssh_command2(self, command):
        print(f"run_ssh_command: {command}")
        # get_file_debugger().debug(f"run_ssh_command: {command}")
        try:
            stdin, stdout, stderr = self.client.exec_command(command)
            output = stdout.read().decode('utf-8').strip()
            error = stderr.read().decode('utf-8').strip()
            exit_status = stdout.channel.recv_exit_status()
            return exit_status, output, error
        except Exception as e:
            return 1, "", str(e)

    def check_if_file_exist(self,file_path):
        # Check if the file exists
        command = f"test -f {file_path}"
        res = self.run_ssh_command2(command)
        print(f'res is:{res}')
        # get_file_debugger().debug(f"res is:{res}")
        if res[0] == 0:
            print(f'File exist in {file_path}')
            # get_file_debugger().debug(f"File exist in {file_path}")
            return True
        else:
            print(f'File does not exist in {file_path}')
            # get_file_debugger().debug(f"File does not exist in {file_path}")
            return False

    def check_if_file_pattern_exist(self, directory, file_name_pattern):
        # Construct the search pattern for the remote command
        search_pattern = f"*{file_name_pattern}"

        # Use find to search for matching files on the IoT device
        command = f"find {directory} -name '{search_pattern}'"
        res = self.run_ssh_command2(command)
        path_obj = Path(res[1])
        split_parts = path_obj.name
        if res[0] == 0 and split_parts:  # Command succeeded and output is not empty
            print(f'File matching the pattern {file_name_pattern} exists in {directory}: {split_parts}')
            # get_file_debugger().debug(
            #     f"File matching the pattern {file_name_pattern} exists in {directory}: {split_parts}")
            return True, split_parts
        else:
            print(f'No file matching the pattern {file_name_pattern} found in {directory}')
            # get_file_debugger().debug(f"No file matching the pattern {file_name_pattern} found in {directory}")
            return False, None

    # def download_terminal_version_file_from_mongo(self):
    #     if pathlib.Path(self.download_file_path_object.parent, self.file_name + '.zip').is_file():
    #         print(f"file to download already exist in folder {self.download_file_path_object.as_posix()}")
    #         # get_file_debugger().debug(f"file to download already exist in folder {self.download_file_path_object.as_posix()}")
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
    #         # get_file_debugger().debug(f"Download Completed - the downloaded software version is in dir path {self.download_file_path_object.as_posix()}")

    # def upload_zip_to_iot(self):
    #     try:
    #         # Change to the remote directory
    #         self.ftp_client.cwd(r'/mnt/')
    #
    #         # Open the local zip file in binary mode
    #         with open(self.zip_file_path, 'rb') as file:
    #             # Upload the file to the FTP server
    #             self.ftp_client.storbinary(f'STOR {self.zip_file_path}', file)
    #
    #         print("Zip file uploaded successfully.")
    #     except Exception as e:
    #         print(f"Error: {e}")

    def create_ftp_conn(self):
        # Establish FTP connection
        self.ftp_client = FTP()
        self.ftp_client.connect(self.host, self.port)
        self.ftp_client.login(self.username)
        # self.ftp_client = FTP(self.host, self.username, self.password)
        # get_file_debugger().debug(f"Create Ftp connection.")
        print("Create Ftp connection.")

    def change_remote_path(self,remote_path):
        self.remote_path = remote_path
        print(f"remote_path changed to: {self.remote_path}")
        # get_file_debugger().debug(f"remote_path changed to: {self.remote_path}")

    def change_source_directory_path(self,source_directory):
        self.source_directory = source_directory
        print(f"source_directory changed to: {self.source_directory}")
        # get_file_debugger().debug(f"source_directory changed to: {self.source_directory}")

    def change_destination_directory_path(self,destination_directory):
        self.destination_directory = destination_directory
        print(f"destination_directory changed to: {self.destination_directory}")
        # get_file_debugger().debug(f"destination_directory changed to: {self.destination_directory}")

    def change_host(self,host):
        self.host = host

    def change_password(self,password):
        self.password = password

    def change_port(self,port):
        self.port = port

    def get_host(self):
        return self.host

    def get_password(self):
        return self.password

    def get_port(self):
        return self.port

    def ftp_download_file(self):
        try:
            print(f'remote_path:{self.remote_path}')
            # Create an in-memory file-like object to store the downloaded content
            file_content = io.BytesIO()

            # Download the file from the IoT device
            self.ftp_client.retrbinary(f'RETR {self.remote_path}', file_content.write)
            file_content.seek(0)  # Reset the file pointer to the beginning

            file_content_json = file_content.read().decode('utf-8')
            self.downloaded_content = json.loads(file_content_json)
            print("File download successfully via FTP.")
            # get_file_debugger().debug(f"File download successfully via FTP.")
        except Exception as e:
            print(f"Error downloading file via FTP: {e}")

    def save_downloaded_content_to_file_path(self,file_path):
        with open(file_path, "w") as f:
            json.dump(self.downloaded_content, f)

    def modify_json(self, sw_or_mtd="rcp",test="",restore_to_defult=""):
        if sw_or_mtd == "rcp":
            self.downloaded_content['CH1 Parameters']['RX_RF_FREQ'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["ch1_parameters"]["rx_rf_freq"]
            self.downloaded_content['CH1 Parameters']['TX_RF_FREQ'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["ch1_parameters"]["tx_rf_freq"]
            self.downloaded_content['CH1 Parameters']['SPR_FACTOR_RX'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["ch1_parameters"]["spr_factor_rx"]
            self.downloaded_content['CH1 Parameters']['SYM_RATE_RX'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["ch1_parameters"]["sym_rate_rx"]
            self.downloaded_content['CH1 Parameters']['SPR_FACTOR_TX'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["ch1_parameters"]["spr_factor_tx"]
            self.downloaded_content['CH1 Parameters']['SYM_RATE_TX'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["ch1_parameters"]["sym_rate_tx"]
            self.downloaded_content['CH1 Parameters']['pol_tx'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["ch1_parameters"]["pol_tx"]
            self.downloaded_content['CH1 Parameters']['pol_rx'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["ch1_parameters"]["pol_rx"]
            self.downloaded_content['catalina_parameters']['pmr_tx_frequency'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["catalina_parameters"]["pmr_tx_frequency"]
            self.downloaded_content['catalina_parameters']['pmr_rx_frequency'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["catalina_parameters"]["pmr_rx_frequency"]
            self.downloaded_content['wired_ip_address']['interface_name'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["wired_ip_address"]["interface_name"]
            self.downloaded_content['wired_ip_address']['ip_address'] = \
                self.param["ips"]['unit_ip']
            self.downloaded_content['wired_ip_address']['subnet_mask'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["wired_ip_address"]["subnet_mask"]
            self.downloaded_content['rcp_default']['sat_param'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["rcp_default"]["sat_param"]
            if restore_to_defult != "":
                self.downloaded_content['catalina_parameters']['pmr_tx_frequency'] = "78.85"
                self.downloaded_content['catalina_parameters']['pmr_rx_frequency'] = "78.85"
            if test == "uplink":
                self.downloaded_content['rcp_default']['radio_name'] = \
                self.param["tests"][12]["catalina"]["rcp_parameters"]["rcp_default"]["radio_name_for_uplink_only"]
            else:
                self.downloaded_content['rcp_default']['radio_name'] = \
                    self.param["tests"][12]["catalina"]["rcp_parameters"]["rcp_default"]["radio_name"]
        elif sw_or_mtd == "ssid":
            self.downloaded_content['hostapd.conf']['ssid'] = get_serial_number()
        print("modify json successfully")
        # get_file_debugger().debug(f"modify json successfully")

    def ftp_upload_file(self):
        try:
            # Convert the modified JSON data back to a JSON string
            modified_json_string = json.dumps(self.downloaded_content)

            # Convert content to bytes-like object
            content_bytes = modified_json_string.encode('utf-8')

            # Upload the file
            self.ftp_client.storbinary(f'STOR {self.remote_path}', io.BytesIO(content_bytes))
            print("File uploaded successfully via FTP.")
            # get_file_debugger().debug(f"File uploaded successfully via FTP.")
        except Exception as e:
            print(f"Error uploading file via FTP: {e}")

    def close_ftp_conn(self):
        # Establish FTP connection
        self.ftp_client.quit()
        print("FTP connection established.")
        # get_file_debugger().debug(f"FTP connection established.")

    def rename_file_on_device(self, old_name, new_name, directory_path):
        try:
            # Full paths to the old and new filenames
            old_path = f"{directory_path}/{old_name}"
            new_path = f"{directory_path}/{new_name}"

            # Rename the file
            rename_command = f"mv {old_path} {new_path}"
            stdin, stdout, stderr = self.client.exec_command(rename_command)
            print(f"stdin is: {stdin}")
            # get_file_debugger().debug(f"stdin is: {stdin}")
            print(f"stdout is: {stdout}")
            # get_file_debugger().debug(f"stdout is: {stdout}")
            print(f"stderr is: {stderr}")
            # get_file_debugger().debug(f"stderr is: {stderr}")
            exit_status = stdout.channel.recv_exit_status()  # Blocking call
            print(f"exit_status is: {exit_status}")
            # get_file_debugger().debug(f"exit_status is: {exit_status}")
            if exit_status == 0:
                print(f"File renamed from {old_name} to {new_name}")
                # get_file_debugger().debug(f"File renamed from {old_name} to {new_name}")
                return exit_status
            else:
                error_msg = stderr.read().decode()
                print(f"Error during file rename: {error_msg}")
                # get_file_debugger().debug(f"Error during file rename: {error_msg}")
                return error_msg
        except Exception as e:
            print(f"An error occurred while rename_file_on_device: {e}")
            # get_file_debugger().debug(f"An error occurredwhile rename_file_on_device: {e}")

    def read_remote_file_range(self, remote_file_path):
        """Read a specific range from a remote file over SSH."""
        self.create_ssh_conn()
        self.conn_to_host()

        # Use `dd` to extract the range of bytes
        command = f"dd if={remote_file_path} bs=1 status=none"
        stdin, stdout, stderr = self.run_ssh_command(command)
        pdb.set_trace()
        self.close_ssh_conn()
        return stdout

    def read_local_file_range(self, file_path, start_address, end_address):
        """Read a specific range from a local file."""
        file = Path(self.base_dir, file_path)

        with file.open("rb") as f:
            f.seek(start_address)
            range_size = end_address - start_address
            return f.read(range_size)

    def compare_file_content(self,local_file_path, remote_file_path, start_address, end_address,mtd):
        """Compare a range of bytes between a remote and a local file."""
        # Read the remote file range
        remote_data = self.read_remote_file_range(remote_file_path)

        # Read the local file range
        local_data = self.read_local_file_range(local_file_path, start_address, end_address)
        pdb.set_trace()
        # Compare the data
        if remote_data == local_data:
            return [True,"Files match within the specified range.",start_address, end_address,mtd]
        else:
            return [False,"Files do not match within the specified range.",start_address, end_address,mtd]

    def parse_versions(self, version_string):
        # Define a regular expression pattern to capture the version numbers
        pattern = r"Main APP Version:(\w+) ,BootLoader Version: (\w+)"

        # Search the version string using the pattern
        match = re.search(pattern, version_string)

        if match:
            # Extract the main app and bootloader versions from the match groups
            main_app_version = match.group(1)
            bootloader_version = match.group(2)

            # Create a dictionary with the extracted values
            version_info = {
                'main_app_version': main_app_version,
                'bootloader_version': bootloader_version
            }

            return version_info
        else:
            # Handle the case where the pattern does not match
            return False

    def st_check(self):
        self.create_ssh_conn()
        self.conn_to_host()
        self.conn_via_scp_to_host()
        # 3. Run 'st_check' command
        st_check_command = "/opt/zedboard/bin/stm_soft_control.elf -t /dev/ttyUL1 -v"
        return_code, output, error = self.run_ssh_command(st_check_command)
        self.close_scp_conn()
        self.close_ssh_conn()
        print(f"st_check_return_code:{return_code}")
        print(f"st_check_output:{output}")
        print(f"st_check_error:{error}")
        version_info = self.parse_versions(output)
        get_file_debugger().debug(f"st_check_version_info:{version_info}")
        print(f"st_check_version_info:{version_info}")
        bootloader_expected_outputs = get_params_file()["terminal_versions"]["st"]["bootloader_version"]
        get_file_debugger().debug(f"st_check_bootloader_expected_outputs:{bootloader_expected_outputs}")
        print(f"st_check_bootloader_expected_outputs:{bootloader_expected_outputs}")
        main_app_expected_outputs = get_params_file()["terminal_versions"]["st"]["main_app_version"]
        get_file_debugger().debug(f"st_check_main_app_expected_outputs:{main_app_expected_outputs}")
        print(f"st_check_main_app_expected_outputs:{main_app_expected_outputs}")
        if version_info:
            if version_info['bootloader_version'] in bootloader_expected_outputs and version_info['main_app_version'] in main_app_expected_outputs:
                print(f"st_check_st version is:{output}")
                # get_file_debugger().debug(f"st_check_st version is:{output}")
                print(f"st_check_version_info is:{version_info}")
                # get_file_debugger().debug(f"st_check_version_info is:{version_info}")
                return [True, main_app_expected_outputs, bootloader_expected_outputs, version_info]
            else:
                return [False, main_app_expected_outputs, bootloader_expected_outputs, version_info]
        else:
            print(f"st_check_st version is unknown")
            get_file_debugger().debug(f"st_check_st version is unknown")
            return [False, main_app_expected_outputs, bootloader_expected_outputs, 'no_st_version']

    def burn_st(self,rcvD):
        from Tests.commFunctions import get_s3_connection
        s3 = get_s3_connection()
        self.create_ssh_conn()
        self.conn_to_host()
        self.conn_via_scp_to_host()
        self.ssh_mount()
        stm_soft_control_folder_path = s3.upload_download_stm_soft_control_files()
        stm_soft_control_folder_path = pathlib.Path(self.base_dir, stm_soft_control_folder_path)
        get_file_debugger().debug(f"burn_st_stm_soft_control_folder_path:{stm_soft_control_folder_path}")
        print(f"burn_st_stm_soft_control_folder_path:{stm_soft_control_folder_path}")
        download_sw_file_folder_path, download_sw_file_name = s3.upload_download_package_to_s3()
        get_file_debugger().debug(f"burn_st_download_sw_file_folder_path:{download_sw_file_folder_path}")
        print(f"burn_st_download_sw_file_folder_path:{download_sw_file_folder_path}")
        get_file_debugger().debug(f"burn_st_download_sw_file_name:{download_sw_file_name}")
        print(f"burn_st_download_sw_file_name:{download_sw_file_name}")
        file_names = s3.get_file_names(stm_soft_control_folder_path)
        get_file_debugger().debug(f"burn_st_file_names:{file_names}")
        print(f"burn_st_file_names:{file_names}")
        for file_name in file_names:
            self.run_scp_command(pathlib.Path(stm_soft_control_folder_path,file_name),'/root')
            time.sleep(0.5)
        self.run_scp_command(pathlib.Path(download_sw_file_folder_path,download_sw_file_name.removesuffix('.zip')+"_package","st.bin").as_posix(),'/root')
        time.sleep(0.5)
        self.run_scp_command(pathlib.Path(download_sw_file_folder_path,download_sw_file_name.removesuffix('.zip')+"_package","st_boot.bin").as_posix(),'/root')
        self.ssh_sync()
        self.ssh_umount()
        burn_st_command = 'chmod a+x kill_and_update_stm_in_iot.sh; ./kill_and_update_stm_in_iot.sh'
        return_code, output, error = self.run_ssh_command(burn_st_command)
        self.close_scp_conn()
        self.close_ssh_conn()
        print(f"burn_st_return_code:{return_code}")
        print(f"burn_s_toutput:{output}")
        print(f"burn_s_terror:{error}")
        # Success pattern
        success_pattern = r"(st\.bin: Update successful).*(st_boot\.bin: Update successful)"
        # Failure pattern
        failure_pattern = r"(st\.bin: Update failed|st_boot\.bin: Update failed)"
        res = re.search(success_pattern, output, re.DOTALL) and not re.search(failure_pattern, output)
        from Drivers.test import CheckSwHwPicRegs
        from Tests.commFunctions import reset_check_ping_ext_count
        CheckSwHwPicRegs = CheckSwHwPicRegs(rcvD)
        reset_check_ping_ext_count()
        [addr, rtt] = CheckSwHwPicRegs.create_check_sw_hw_pic_regs_class()
        if return_code == 0 and res:
            print(f"st Updates were successful:{output}")
            get_file_debugger().debug(f"st Updates were successful:{output}")
            return [True, output]
        else:
            print(f"st Updates were fail")
            get_file_debugger().debug(f"st Updates were fail")
            return [False, 'st Updates were fail']

    def burn_st2(self):
        kill_process_command = "pids=$(ps | grep 'opt' | grep -v 'grep' | awk '{print $1}'); for pid in $pids; do kill -9 $pid; done"
        update_main_app_command = './stm_soft_control.elf -t /dev/ttyUL1 -u -f /root/st.bin'
        update_boot_command = './stm_soft_control.elf -t /dev/ttyUL1 --boot_update -f /root/st_boot.bin'
        from Tests.commFunctions import get_s3_connection
        s3 = get_s3_connection()
        self.create_ssh_conn()
        self.conn_to_host()
        self.conn_via_scp_to_host()
        self.ssh_mount()
        stm_soft_control_folder_path = s3.upload_download_stm_soft_control_files()
        stm_soft_control_folder_path = pathlib.Path(self.base_dir, stm_soft_control_folder_path)
        get_file_debugger().debug(f"burn_st_stm_soft_control_folder_path:{stm_soft_control_folder_path}")
        print(f"burn_st_stm_soft_control_folder_path:{stm_soft_control_folder_path}")
        download_sw_file_folder_path, download_sw_file_name = s3.upload_download_package_to_s3()
        get_file_debugger().debug(f"burn_st_download_sw_file_folder_path:{download_sw_file_folder_path}")
        print(f"burn_st_download_sw_file_folder_path:{download_sw_file_folder_path}")
        get_file_debugger().debug(f"burn_st_download_sw_file_name:{download_sw_file_name}")
        print(f"burn_st_download_sw_file_name:{download_sw_file_name}")
        file_names = s3.get_file_names(stm_soft_control_folder_path)
        get_file_debugger().debug(f"burn_st_file_names:{file_names}")
        print(f"burn_st_file_names:{file_names}")

        # Step 2: Copy files to /root/ directory on the remote terminal and verify
        for file_name in file_names:
            self.run_scp_command(pathlib.Path(stm_soft_control_folder_path, file_name), '/root')
            time.sleep(0.5)
        self.run_scp_command(
            pathlib.Path(download_sw_file_folder_path, download_sw_file_name.removesuffix('.zip') + "_package",
                         "st.bin").as_posix(), '/root')
        time.sleep(0.5)
        self.run_scp_command(
            pathlib.Path(download_sw_file_folder_path, download_sw_file_name.removesuffix('.zip') + "_package",
                         "st_boot.bin").as_posix(), '/root')
        self.ssh_sync()
        self.ssh_umount()

        # Step 3: Give execute permission to stm_soft_control.elf
        chmod_command = f"chmod a+x /root/stm_soft_control.elf"
        mount_command = "mount /dev/mmcblk0p1 /mnt"
        return_code, stdout, stderr = self.run_ssh_command(chmod_command)
        print("Chmod command executed. Output:", stdout, stderr)

        # Step 4: Kill processes and update ST main app
        return_code, stdout, stderr = self.run_ssh_command(kill_process_command)
        print("Kill process command executed for main app update. Output:", stdout, stderr)

        # Main app update
        return_code, stdout_main, stderr_main = self.run_ssh_command(update_main_app_command)
        print("Main app update executed. Output:", stdout_main, stderr_main)
        time.sleep(5)  # Delay between the updates

        # Boot update
        return_code, stdout_boot, stderr_boot = self.run_ssh_command(update_boot_command)
        print("Boot update executed. Output:", stdout_boot, stderr_boot)

        # Step 6: Check if both updates were successful
        if "success" in stdout_main.lower() and "success" in stdout_boot.lower():
            print("Both Main app and Boot updates succeeded.")
            return 0  # Success
        else:
            print("Either Main app or Boot update failed.")
            return 1  # Failure



# Function to upload files from a directory to MongoDB
# def upload_to_mongo():
#     print(f"upload_to_mongo")
#     print(f"upload_to_mongo")
#     for root, dirs, files in os.walk(r"C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\uploaded_files"):
#         for filename in files:
#             file_path = os.path.join(root, filename)
#             with open(file_path, 'rb') as file:
#                 fs.put(file, filename=file_path)
#
#
# # Function to download files from MongoDB to a directory
# def download_from_mongo():
#     print(f"download_from_mongo")
#     files = fs.find()
#     for file in files:
#         # Create output directory if it doesn't exist
#         output_path = os.path.join(r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\downloaded_files\SAU104')
#         os.makedirs(output_path, exist_ok=True)
#         # Open the file
#         with open(os.path.join(output_path, os.path.basename(file.filename)), 'wb') as output_file:
#             # Read the file content
#             output_file.write(file.read())



# Connect to MongoDB
# MONGO_DB_PASSWORD = "MG841752!"
# con_str = f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net'
# client = MongoClient(con_str, tlsAllowInvalidCertificates=True)
# db_name = "SAU104"
# db = client[f"{db_name + 'files'}"]
# collection = db[f"{db_name.lower()}"]
# sw = SwViaSsh()
# old_filename = 'zzzhiSkyIDzzz_Terminal_Configuration.json'
# new_filename = f'{get_serial_number()}_Terminal_Configuration.json'
# sw.rename_file_via_ssh(old_filename,new_filename)
# sw.st_check()
# db_col = get_db_col()
# collection_names = get_db_collection_names()
# col_name = collection_names[15]
# col_name = 'ku151'
# mycol = db_col.change_to_another_db_and_col('KU151_files', col_name)

# fs = GridFS(db)
# upload_to_mongo()
# download_from_mongo()
# # Upload file to MongoDB
# # file_path = Path(get_base_dir(), r'\burn_versions\uploaded_files')
# file_path = Path(r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\uploaded_files')
# upload_files_to_mongo(file_path, collection)
# print(f'Upload file to MongoDB finish')
#
# # Download file from MongoDB to temp folder
# query = {}
# # downloaded_files_path = Path(get_base_dir(), r'\burn_versions\downloaded_files')
# downloaded_files_path = Path(
#     r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\downloaded_files')
# downloaded_files_path.mkdir(exist_ok=True, parents=True)
# download_files_from_mongo(query, downloaded_files_path, collection)
# print(f'Download file from MongoDB finish')
#
# Replace these values with your actual SSH credentials
# host = '192.168.1.5'
# port = 22
# username = 'root'
# password = 'qwerty'
# # source_directory = Path(get_base_dir(), r'\burn_versions\temp2')
# source_directory = Path(
#     r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\downloaded_files')
# destination_directory = Path(r'/mnt')
#
# # connect the SSH connection
# client = paramiko.SSHClient()
# client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
#
# # Connect to the remote host
# conn = client.connect(host, username=username, password=password, banner_timeout=60)
#
# # 1. Mount command
# mount_command = "mount /dev/mmcblk0p1 /mnt"
# return_code, output, error = run_ssh_command(mount_command, client)
#
# if return_code == 0:
#     print("Mount successful!")
#     print(output)
# else:
#     print("Error during mount:")
#     print(error)
#
# # List of files in the source directory
# source_files = list(source_directory.glob("*"))
#
# # Transfer each file to the remote destination
# for source_file in source_files:
#     local_file_path = source_file.as_posix()
#     remote_file_path = (destination_directory / source_file.name).as_posix()
#     return_code, output, error = run_scp_command(local_file_path, remote_file_path, client)
#     if return_code == 0:
#         print(f"File name {Path(local_file_path).name} transfer successful")
#         print(output)
#     else:
#         print(f"Error during file transfer")
#         print(error)
#
# # 3. Run 'sync' command
# sync_command = "sync"
# return_code, output, error = run_ssh_command(sync_command, client)
# if return_code == 0:
#     print("sync successful!")
#
# # 4. Umount command
# umount_command = "umount /mnt"
# return_code, output, error = run_ssh_command(umount_command, client)
# if return_code == 0:
#     print("Umount successful!")
#
# # 5. reboot command
# reboot_command = "/sbin/reboot -f > /dev/null 2>&1 &"
# return_code, output, error = run_ssh_command(reboot_command, client)
# if return_code == 0:
#     print("reboot successful!")
#
# client.close()
# time.sleep(20)
# print('after')
#
# # connect the SSH connection
# client = paramiko.SSHClient()
# client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
#
# # Connect to the remote host
# conn = client.connect(host, username=username, password=password, banner_timeout=60)
#
# # 1. Mount command
# mount_command = "mount /dev/mmcblk0p1 /mnt"
# return_code, output, error = run_ssh_command(mount_command, client)
# print("Mount successful!")
#
# # check md5 between terminal to pc files
# all_files_match = compare_files_md5_by_name(source_directory, destination_directory, client)
#
# general_sw_result = False
#
# if all_files_match:
#     general_sw_result = True
#     print(f'md5 check result is: {all_files_match}')
#     print(f'file transfer and files on terminal with md5 check result is: {general_sw_result}')
# else:
#     print(f'md5 check result is: {all_files_match}')
#     print(f'file transfer and files on terminal with md5 check result is: {general_sw_result}')
#
# # 4. Umount command
# umount_command = "umount /mnt"
# return_code, output, error = run_ssh_command(umount_command, client)
# if return_code == 0:
#     print("Umount successful!")
#
# # # 5. reboot command
# # reboot_command = "/sbin/reboot -f > /dev/null 2>&1 &"
# # return_code, output, error = run_ssh_command(reboot_command, client)
# # if return_code == 0:
# #     print("reboot successful!")
#
# # Close the SSH connection
# client.close()
# print("close ssh connection successful!")
# sw = SwViaSsh()
# sw.close_ssh_conn()
# sw.create_ssh_conn()
# sw.conn_to_host()
# sw.check_if_file_exist('/mnt/zzzhiSkyIDzzz_Terminal_Configuration.json')
