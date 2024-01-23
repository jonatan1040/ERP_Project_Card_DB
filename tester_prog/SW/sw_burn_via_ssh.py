import time
from pathlib import Path
import subprocess
from pymongo import MongoClient
from bson import Binary
import os
import hashlib
import pdb
import subprocess
import time


class SwViaSsh:
    def __init__(self):
        # Connect to MongoDB
        from Tests.commFunctions import get_params_file, get_base_dir, get_db_col, get_db_collection_names
        self.db_name = Path(get_params_file()['paths']['swu_download']).name
        self.uploaded_files_path = Path(get_base_dir().as_posix()+ fr'/burn_versions/uploaded_files\{self.db_name}')
        self.uploaded_files_path.mkdir(exist_ok=True, parents=True)
        self.downloaded_files_path = Path(get_base_dir().as_posix()+ fr'/burn_versions/downloaded_files/{self.db_name}')
        self.MONGO_DB_PASSWORD = "MG841752!"
        self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net'
        self.mongo_client = MongoClient(self.con_str, tlsAllowInvalidCertificates=True)
        # self.db = self.mongo_client[f"{self.db_name + 'files'}"]
        # self.collection = self.db[f"{self.db_name.lower()}"]
        self.db_col = get_db_col()
        # self.collection_names = get_db_collection_names()
        # self.col_name = self.collection_names[15]
        # self.col_name = 'ku151'
        self.mycol = self.db_col.change_to_another_db_and_col(f"{self.db_name + 'files'}", f"{self.db_name.lower()}")
        # self.client=''
        import paramiko
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.host = get_params_file()["ips"]["unit_ip"] # '192.168.1.5'
        self.port = 22
        self.username = 'root'
        self.password = 'qwerty'
        self.source_directory = Path(get_base_dir().as_posix()+ fr'\burn_versions\downloaded_files\{self.db_name}')
        # self.source_directory = Path(
        #     r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\downloaded_files')
        self.destination_directory = Path(r'/mnt')
        self.tar_file = Path(get_base_dir().as_posix()+fr'\burn_versions\download\{self.db_name}\{self.db_name}')
        self.tar_output_dir = Path(get_base_dir().as_posix()+fr'\burn_versions\uploaded_files\{self.db_name}')
        self.zip_file_path = Path(get_base_dir().as_posix()+fr'\burn_versions\download\{self.db_name}.zip')
        self.zip_output_directory = Path(get_base_dir().as_posix()+fr'\burn_versions\download\{self.db_name}')

    def calculate_md5(self, file_path):
        md5_hash = hashlib.md5()
        with open(file_path, "rb") as file:
            # Read the file in chunks to handle large files
            for chunk in iter(lambda: file.read(4096), b""):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()

    def compare_files_md5_by_name(self):
        directory1 = Path(self.source_directory)
        directory2 = Path(self.destination_directory)

        # Fetch the list of files in /mnt on the remote server
        stdin, stdout, stderr = self.client.exec_command("ls /mnt")
        remote_files = stdout.read().decode('utf-8').splitlines()

        files1 = list(directory1.glob("*"))

        all_files_match = True
        for file1 in files1:
            file1_name = file1.name

            if file1_name not in remote_files:
                print(f"File not found in {self.destination_directory}: {file1_name}")
                all_files_match = False
                continue

            md5_1 = self.calculate_md5(file1)

            # Fetch the content of the file on the remote server as binary
            stdin, stdout, stderr = self.client.exec_command(f"cat /mnt/{file1_name}")
            remote_file_content = stdout.read()

            md5_2 = hashlib.md5(remote_file_content).hexdigest()

            if md5_1 != md5_2:
                print(f"MD5 mismatch for files: {file1_name} in {self.source_directory} and {self.destination_directory}")
                all_files_match = False
            else:
                print(f"MD5 match for files: {file1_name}")

        return all_files_match

    def is_database_exists(self):
        # Check if the specified database exists
        database_name = f"{self.db_name + 'files'}"
        return database_name in self.db_col.get_db_list()

    def is_collection_exists(self):
        # Check if the specified collection exists within the database
        collection_name = f"{self.db_name.lower()}"
        return collection_name in self.db_col.get_collection_list_of_db()

    # Function to upload files from a directory to MongoDB
    def upload_to_mongo(self):
        for filename in os.listdir(self.uploaded_files_path):
            file_path = os.path.join(self.uploaded_files_path, filename)
            with open(file_path, 'rb') as file:
                content = file.read()
                binary_data = Binary(content)
                document = {'filename': filename, 'content': binary_data}
                self.mycol.insert_one(document)

    # Function to download files from MongoDB to a directory
    def download_from_mongo(self):
        query = {}
        if self.is_database_exists() and self.is_collection_exists():
            for document in self.mycol.find(query):
                filename = document['filename']
                content = document['content']
                file_path = os.path.join(self.downloaded_files_path, filename)
                with open(file_path, 'wb') as file:
                    file.write(content)
            return True
        else:
            return False

    def run_ssh_command(self, command):
        try:
            # Run the command
            stdin, stdout, stderr = self.client.exec_command(command)

            # Get the output and error
            output = stdout.read().decode('utf-8')
            error = stderr.read().decode('utf-8')

            # Return code is not directly available in paramiko, assuming success if no exception is raised
            return 0, output, error

        except Exception as e:
            return 1, "", str(e)

    def run_scp_command(self, local_path, remote_path):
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
            return 1, "", str(e)

    def upload_files_to_mongo(self):
        # Upload file to MongoDB
        # file_path = Path(get_base_dir(), r'\burn_versions\uploaded_files')
        if not self.is_database_exists() and not self.is_collection_exists():
            self.extract_zip()
            time.sleep(2)
            self.extract_tar_with_7zip()
            self.upload_to_mongo()
            print(f'Upload file to MongoDB finish')

    def download_files_from_mongo(self):
        # Download file from MongoDB to temp folder
        # downloaded_files_path = Path(get_base_dir(), r'\burn_versions\downloaded_files')
        self.downloaded_files_path.mkdir(exist_ok=True, parents=True)
        self.download_from_mongo()
        print(f'Download file from MongoDB finish')

    def create_ssh_conn(self):
        # connect the SSH connection
        import paramiko
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    def conn_to_host(self):
        # Connect to the remote host
        self.client.connect(self.host, username=self.username, password=self.password, banner_timeout=60)

    def ssh_mount(self):
        # 1. Mount command
        mount_command = "mount /dev/mmcblk0p1 /mnt"
        return_code, output, error = self.run_ssh_command(mount_command)

        if return_code == 0:
            print("Mount successful!")
            print(output)
        else:
            print("Error during mount:")
            print(error)

    def ssh_transfer_files(self):
        # List of files in the source directory
        source_files = list(self.source_directory.glob("*"))

        # Transfer each file to the remote destination
        for source_file in source_files:
            local_file_path = source_file.as_posix()
            remote_file_path = (self.destination_directory / source_file.name).as_posix()
            return_code, output, error = self.run_scp_command(local_file_path, remote_file_path)
            if return_code == 0:
                print(f"File name {Path(local_file_path).name} transfer successful")
                print(output)
            else:
                print(f"Error during file transfer")
                print(error)

    def ssh_sync(self):
        # 3. Run 'sync' command
        sync_command = "sync"
        return_code, output, error = self.run_ssh_command(sync_command)
        if return_code == 0:
            print("sync successful!")

    def ssh_umount(self):
        # 4. Umount command
        umount_command = "umount /mnt"
        return_code, output, error = self.run_ssh_command(umount_command)
        if return_code == 0:
            print("Umount successful!")

    def ssh_reboot_device(self):
        # 5. reboot command
        reboot_command = "/sbin/reboot -f > /dev/null 2>&1 &"
        return_code, output, error = self.run_ssh_command(reboot_command)
        if return_code == 0:
            print("reboot successful!")

    def close_ssh_conn(self):
        self.client.close()

    def check_md5(self):
        # check md5 between terminal to pc files
        all_files_match = self.compare_files_md5_by_name()

        general_sw_result = False

        if all_files_match:
            general_sw_result = True
            print(f'md5 check result is: {all_files_match}')
            print(f'file transfer and files on terminal with md5 check result is: {general_sw_result}')
        else:
            print(f'md5 check result is: {all_files_match}')
            print(f'file transfer and files on terminal with md5 check result is: {general_sw_result}')
        return general_sw_result

    def delete_directory(self):
        for child in self.zip_output_directory.iterdir():
            if child.is_file():
                child.unlink()  # Remove the file
        self.zip_output_directory.rmdir()

    def extract_tar_with_7zip(self):
        try:
            # Use 7-Zip to extract the .tar file
            # Replace 'C:\\Program Files\\7-Zip\\7z.exe' with the actual path to your 7z.exe
            command = [r'C:\Program Files\7-Zip\7z.exe', 'x', self.tar_file, f'-o{self.tar_output_dir}']
            # Add input to automatically answer "Yes" to the overwrite prompt
            input_data = 'Y\n'

            subprocess.run(command, input=input_data, check=True, text=True)

            print(f"Extraction successful. Output directory: {self.tar_output_dir}")

            self.delete_directory()
        except subprocess.CalledProcessError as e:
            print(f"Error during extraction: {e}")

    def extract_zip(self):
        try:
            # Use the 7-Zip command to extract the .zip file
            command = [r'C:\Program Files\7-Zip\7z.exe', 'x', self.zip_file_path, f'-o{self.zip_output_directory}']
            # Add input to automatically answer "Yes" to the overwrite prompt
            input_data = 'Y\n'

            subprocess.run(command, input=input_data, check=True, text=True)

            print(f"Extraction successful! Files extracted to: {self.zip_output_directory}")
        except subprocess.CalledProcessError as e:
            print(f"Error during extraction: {e}")






# # Connect to MongoDB
# MONGO_DB_PASSWORD = "MG841752!"
# con_str = f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net'
# client = MongoClient(con_str, tlsAllowInvalidCertificates=True)
# db_name = "KU9998"
# db = client[f"{db_name + 'files'}"]
# collection = db[f"{db_name.lower()}"]
# # db_col = get_db_col()
# # collection_names = get_db_collection_names()
# # col_name = collection_names[15]
# # col_name = 'ku151'
# # mycol = db_col.change_to_another_db_and_col('KU151_files', col_name)
#
#
# # # Upload file to MongoDB
# # # file_path = Path(get_base_dir(), r'\burn_versions\uploaded_files')
# # file_path = Path(r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\uploaded_files')
# # upload_files_to_mongo(file_path, collection)
# # print(f'Upload file to MongoDB finish')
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
# # Replace these values with your actual SSH credentials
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
# sw.upload_to_mongo()
