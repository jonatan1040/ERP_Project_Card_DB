import time
from pathlib import Path
import subprocess
from pymongo import MongoClient
from bson import Binary
import paramiko
import os
import hashlib
import pdb

from Tests.commFunctions import get_params_file


class SW_VIA_SSH:
    def __init__(self):
        # Connect to MongoDB
        self.MONGO_DB_PASSWORD = "MG841752!"
        self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net'
        self.mongo_client = MongoClient(self.con_str, tlsAllowInvalidCertificates=True)
        self.db_name = "KU9998"
        self.db = self.mongo_client[f"{self.db_name + 'files'}"]
        self.collection = db[f"{self.db_name.lower()}"]
        # self.db_col = get_db_col()
        # self.collection_names = get_db_collection_names()
        # self.col_name = collection_names[15]
        # self.col_name = 'ku151'
        # self.mycol = self.db_col.change_to_another_db_and_col('KU151_files', self.col_name)
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.host = get_params_file()["ips"]["unit_ip"] # '192.168.1.5'
        self.port = 22
        self.username = 'root'
        self.password = 'qwerty'
        # self.source_directory = Path(get_base_dir(), r'\burn_versions\temp2')
        self.source_directory = Path(
            r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\temp_download')
        self.destination_directory = Path(r'/mnt')

    def calculate_md5(self, file_path):
        md5_hash = hashlib.md5()
        with open(file_path, "rb") as file:
            # Read the file in chunks to handle large files
            for chunk in iter(lambda: file.read(4096), b""):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()

    def compare_files_md5_by_name(self, path1, path2):
        directory1 = Path(path1)
        directory2 = Path(path2)

        # Fetch the list of files in /mnt on the remote server
        stdin, stdout, stderr = self.client.exec_command("ls /mnt")
        remote_files = stdout.read().decode('utf-8').splitlines()

        files1 = list(directory1.glob("*"))

        all_files_match = True
        for file1 in files1:
            file1_name = file1.name

            if file1_name not in remote_files:
                print(f"File not found in {path2}: {file1_name}")
                all_files_match = False
                continue

            md5_1 = self.calculate_md5(file1)

            # Fetch the content of the file on the remote server as binary
            stdin, stdout, stderr = self.client.exec_command(f"cat /mnt/{file1_name}")
            remote_file_content = stdout.read()

            md5_2 = hashlib.md5(remote_file_content).hexdigest()

            if md5_1 != md5_2:
                print(f"MD5 mismatch for files: {file1_name} in {path1} and {path2}")
                all_files_match = False
            else:
                print(f"MD5 match for files: {file1_name}")

        return all_files_match

    def is_database_exists(self):
        # Check if the specified database exists
        database_name = f"{self.db_name + 'files'}"
        return database_name in self.db.list_database_names()

    def is_collection_exists(self):
        # Check if the specified collection exists within the database
        collection_name = f"{self.db_name.lower()}"
        return collection_name in self.db.list_collection_names()

    # Function to upload files from a directory to MongoDB
    def upload_files_to_mongo(self, directory_path):
        for filename in os.listdir(directory_path):
            file_path = os.path.join(directory_path, filename)
            with open(file_path, 'rb') as file:
                content = file.read()
                binary_data = Binary(content)
                document = {'filename': filename, 'content': binary_data}
                self.collection.insert_one(document)

    # Function to download files from MongoDB to a directory
    def download_files_from_mongo(self, query, output_directory):
        for document in self.collection.find(query):
            filename = document['filename']
            content = document['content']
            file_path = os.path.join(output_directory, filename)
            with open(file_path, 'wb') as file:
                file.write(content)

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
        # file_path = Path(get_base_dir(), r'\burn_versions\temp')
        file_path = Path(
            r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\temp')
        self.upload_files_to_mongo(file_path)
        print(f'Upload file to MongoDB finish')

    def upload_files_to_mongo(self):
        # Download file from MongoDB to temp folder
        query = {}
        # temp_folder_path = Path(get_base_dir(), r'\burn_versions\temp_download')
        temp_folder_path = Path(
            r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\temp_download')
        temp_folder_path.mkdir(exist_ok=True, parents=True)
        self.download_files_from_mongo(query, temp_folder_path)
        print(f'Download file from MongoDB finish')

    def create_ssh_conn(self):
        # connect the SSH connection
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    def conn_to_host(self):
        # Connect to the remote host
        self.client.connect(host, username=username, password=password, banner_timeout=60)

    def mount(self):
        # 1. Mount command
        mount_command = "mount /dev/mmcblk0p1 /mnt"
        return_code, output, error = self.run_ssh_command(mount_command)

        if return_code == 0:
            print("Mount successful!")
            print(output)
        else:
            print("Error during mount:")
            print(error)

    def transfer_files(self):
        # List of files in the source directory
        source_files = list(source_directory.glob("*"))

        # Transfer each file to the remote destination
        for source_file in source_files:
            local_file_path = source_file.as_posix()
            remote_file_path = (destination_directory / source_file.name).as_posix()
            return_code, output, error = self.run_scp_command(local_file_path, remote_file_path)
            if return_code == 0:
                print(f"File name {Path(local_file_path).name} transfer successful")
                print(output)
            else:
                print(f"Error during file transfer")
                print(error)

    def sync(self):
        # 3. Run 'sync' command
        sync_command = "sync"
        return_code, output, error = self.run_ssh_command(sync_command)
        if return_code == 0:
            print("sync successful!")

    def umount(self):
        # 4. Umount command
        umount_command = "umount /mnt"
        return_code, output, error = self.run_ssh_command(umount_command)
        if return_code == 0:
            print("Umount successful!")

    def reboot_device(self):
        # 5. reboot command
        reboot_command = "/sbin/reboot -f > /dev/null 2>&1 &"
        return_code, output, error = self.run_ssh_command(reboot_command)
        if return_code == 0:
            print("reboot successful!")

    def close_ssh_conn(self):
        self.client.close()

    def check_md5(self):
        # check md5 between terminal to pc files
        all_files_match = self.compare_files_md5_by_name(source_directory, destination_directory)

        general_sw_result = False

        if all_files_match:
            general_sw_result = True
            print(f'md5 check result is: {all_files_match}')
            print(f'file transfer and files on terminal with md5 check result is: {general_sw_result}')
        else:
            print(f'md5 check result is: {all_files_match}')
            print(f'file transfer and files on terminal with md5 check result is: {general_sw_result}')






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
# # # file_path = Path(get_base_dir(), r'\burn_versions\temp')
# # file_path = Path(r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\temp')
# # upload_files_to_mongo(file_path, collection)
# # print(f'Upload file to MongoDB finish')
#
# # Download file from MongoDB to temp folder
# query = {}
# # temp_folder_path = Path(get_base_dir(), r'\burn_versions\temp_download')
# temp_folder_path = Path(
#     r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\temp_download')
# temp_folder_path.mkdir(exist_ok=True, parents=True)
# download_files_from_mongo(query, temp_folder_path, collection)
# print(f'Download file from MongoDB finish')
#
# # Replace these values with your actual SSH credentials
# host = '192.168.1.5'
# port = 22
# username = 'root'
# password = 'qwerty'
# # source_directory = Path(get_base_dir(), r'\burn_versions\temp2')
# source_directory = Path(
#     r'C:\Users\labuser.HISKYSAT\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\temp_download')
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
