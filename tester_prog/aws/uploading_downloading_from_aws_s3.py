import pdb
import shutil
import subprocess
import time
import boto3
import os
import requests
from botocore.exceptions import NoCredentialsError, PartialCredentialsError
from pathlib import Path
from Tests.commFunctions import get_base_dir, get_is_sau, get_is_16x16, set_is_16x16, get_params_file
import boto3
from botocore.exceptions import SSLError, NoCredentialsError, PartialCredentialsError, ClientError
from Tests.commFunctions import get_base_dir


class awsS3:
    def __init__(self):
        self.s3 = None
        self.base_dir = get_base_dir()  # e.g. 'C:\\Users\\jonatanm\\PycharmProjects\\pythonProject\\ERP_Project_Card_DB'

    def connect_to_s3(self):
        try:
            # Try secure connection first
            self.s3 = boto3.client('s3', region_name='eu-north-1', verify=True)
            # Test connection (lightweight call)
            self.s3.list_buckets()
            print("Connected to AWS S3 successfully with SSL verification!")
        except SSLError:
            print("SSL verification failed, retrying with verify=False...")
            # Retry without SSL verification
            self.s3 = boto3.client('s3', region_name='eu-north-1', verify=False)
            try:
                self.s3.list_buckets()
                print("Connected to AWS S3 successfully (without SSL verification).")
            except Exception as e:
                print(f"Failed to connect to AWS S3 even with verify=False: {e}")
                raise
        except (NoCredentialsError, PartialCredentialsError) as e:
            print(f"Error connecting to AWS S3 (credentials issue): {e}")
            raise
        except ClientError as e:
            print(f"AWS ClientError: {e}")
            raise
        except Exception as e:
            print(f"Unexpected error while connecting to AWS S3: {e}")
            raise


    def create_bucket(self, bucket_name, region="eu-north-1"):
        try:
            if region == "us-east-1":
                response = self.s3.create_bucket(Bucket=bucket_name)
            else:
                response = self.s3.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': region}
                )
            print(f"Bucket '{bucket_name}' created successfully!")
            return response  # Ensure response is returned
        except self.s3.exceptions.BucketAlreadyOwnedByYou:
            print(f"Bucket '{bucket_name}' already exists.")
            return None  # Explicitly return None
        except Exception as e:
            print(f"Error creating bucket '{bucket_name}': {e}")
            return None  # Explicitly return None

    # Updated: Upload folder to S3 with s3_folder_path
    def upload_folder_to_bucket(self, local_folder_path, bucket_name, s3_folder_path=""):
        try:
            # Construct the base directory and local folder path
            local_folder = Path(self.base_dir, local_folder_path)
            print(f"local_folder: {local_folder}")

            # Check if the local folder exists, if not create it
            if not local_folder.exists():
                print(f"The folder '{local_folder_path}' does not exist. Creating it.")
                local_folder.mkdir(parents=True, exist_ok=True)

            # Replace backslashes with forward slashes and ensure no trailing slash in s3_folder_path
            s3_folder_path = s3_folder_path.replace("\\", "/").rstrip("/")
            print(f"s3_folder_path_after: {s3_folder_path}")

            # Walk through the local folder and upload files
            for file_path in local_folder.rglob("*"):  # Recursively iterate over all files
                if file_path.is_file():  # Ensure it's a file
                    # Construct the relative path for the file
                    relative_path = file_path.relative_to(local_folder).as_posix()
                    s3_file_path = f"{s3_folder_path}/{relative_path}".strip("/")  # Ensure no trailing "/"

                    # Check if the file already exists in S3
                    try:
                        self.s3.head_object(Bucket=bucket_name, Key=s3_file_path)
                        print(f"File already exists: s3://{bucket_name}/{s3_file_path}. Skipping upload.")
                    except self.s3.exceptions.ClientError as e:
                        if e.response['Error']['Code'] == '404':
                            # File doesn't exist, proceed with upload
                            self.s3.upload_file(str(file_path), bucket_name, s3_file_path)
                            print(f"Uploaded: {file_path} to s3://{bucket_name}/{s3_file_path}")
                        else:
                            print(f"Error checking file in S3: {e}")
            print("Upload completed.")
        except Exception as e:
            print(f"Error uploading folder to bucket: {e}")

    # Updated: Download folder from S3 with s3_folder_path
    def download_folder_from_bucket(self, bucket_name, s3_folder_path, local_folder_path):
        try:
            # Construct the local folder path
            local_folder = Path(self.base_dir, local_folder_path)

            # Ensure the parent directory of the local folder exists
            local_folder.parent.mkdir(parents=True, exist_ok=True)

            # List objects in the S3 bucket with the specified prefix
            objects = self.s3.list_objects_v2(Bucket=bucket_name, Prefix=s3_folder_path)
            print(f'objects: {objects}')

            # Check if the S3 folder path contains any objects
            if 'Contents' not in objects or not any(
                    obj['Key'].startswith(s3_folder_path) for obj in objects['Contents']):
                print(f"No folder found in s3://{bucket_name}/{s3_folder_path}")
                return

            # Download files from the S3 folder
            for obj in objects['Contents']:
                s3_file_key = obj['Key']
                print(f"s3_file_key: {s3_file_key}")

                # Ensure the key starts with the specified folder path
                if not s3_file_key.startswith(s3_folder_path):
                    print(f"Skipping key: {s3_file_key} as it does not match the folder path.")
                    continue

                # Compute the relative path manually
                relative_path = s3_file_key[len(s3_folder_path):].lstrip("\\/")
                print(f"relative_path: {relative_path}")

                local_file_path = local_folder / relative_path

                # Skip downloading if the local file already exists
                if local_file_path.exists():
                    print(f"File already exists locally: {local_file_path}. Skipping download.")
                    continue

                # Ensure the directory for the local file exists
                local_file_path.parent.mkdir(parents=True, exist_ok=True)

                # Download the file
                self.s3.download_file(bucket_name, s3_file_key, str(local_file_path))
                print(f"Downloaded: s3://{bucket_name}/{s3_file_key} to {local_file_path}")
        except Exception as e:
            print(f"Error downloading folder from bucket: {e}")

    # Updated: Upload specific file with s3_folder_path
    def upload_file_to_bucket(self, local_file_path, bucket_name, s3_folder_path=''):
        try:
            # Check if the local file exists
            local_file = Path(local_file_path)
            if not local_file.is_file():
                print(f"The file '{local_file_path}' does not exist.")
                return

            # Construct the S3 file path
            file_name = local_file.name
            s3_file_path = f"{s3_folder_path}/{file_name}".strip("/")

            # Check if the file already exists in the S3 bucket
            try:
                self.s3.head_object(Bucket=bucket_name, Key=s3_file_path)
                print(f"File already exists in s3://{bucket_name}/{s3_file_path}. Skipping upload.")
                return
            except self.s3.exceptions.ClientError as e:
                if e.response['Error']['Code'] != "404":
                    print(f"Error checking file existence in S3: {e}")
                    return

            # Upload the file to S3
            self.s3.upload_file(str(local_file), bucket_name, s3_file_path)
            print(f"Uploaded: {local_file_path} to s3://{bucket_name}/{s3_file_path}")
        except Exception as e:
            print(f"Error uploading file to bucket: {e}")

    # Download specific file remains unchanged
    def download_file_from_bucket(self, bucket_name, s3_file_path, local_file_path):
        try:
            local_file = Path(local_file_path)

            # Skip download if the file already exists
            if local_file.exists():
                print(f"The file '{local_file_path}' already exists. Skipping download.")
                return

            # Ensure the parent directory exists
            local_file.parent.mkdir(parents=True, exist_ok=True)

            # Download the file from the S3 bucket
            self.s3.download_file(bucket_name, s3_file_path, str(local_file))
            print(f"Downloaded: s3://{bucket_name}/{s3_file_path} to {local_file_path}")
        except Exception as e:
            print(f"Error downloading file from bucket: {e}")

    def upload_tar_to_s3(self, upload_source_file_path, upload_source_file_name,
                         upload_dest_file_path, upload_dest_file_name, bucket_name):
        """Upload a .tar file from a specific location to an S3 bucket with a specific key."""

        # Construct the full path of the source file
        source_file = Path(self.base_dir, upload_source_file_path, upload_source_file_name)
        print(f"Source file path: {source_file}")

        # Construct the S3 key
        s3_key = f"{upload_dest_file_path}/{upload_dest_file_name}".strip("/")
        print(f"S3 key: {s3_key}")
        # Check if the source file path exists; if not, create the parent folder
        if not source_file.parent.exists():
            print(f"Parent directory {source_file.parent} does not exist. Creating it...")
            source_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            # Check if the file already exists in the S3 bucket
            print(f"Checking if file exists in S3 bucket {bucket_name} at {s3_key}...")
            self.s3.head_object(Bucket=bucket_name, Key=s3_key)
            print(f"File already exists in S3 at {s3_key}. Skipping upload.")
        except self.s3.exceptions.ClientError as e:
            if e.response['Error']['Code'] == "404":
                # File does not exist in S3; proceed with upload
                print(f"Uploading {source_file} to S3 bucket {bucket_name} at {s3_key}...")
                try:
                    self.s3.upload_file(
                        Filename=str(source_file),
                        Bucket=bucket_name,
                        Key=s3_key
                    )
                    print("Upload completed successfully.")
                except Exception as upload_error:
                    print(f"Error during file upload: {upload_error}")
            else:
                print(f"Error checking file in S3: {e}")

    def download_tar_from_s3(self, download_dest_file_path, download_dest_file_name,
                             download_source_file_path, download_source_file_name,
                             bucket_name):
        """
        Download a .tar file from an S3 bucket to a specific location on the local filesystem,
        but only if the file exists in the specified local destination path.
        """
        # Combine the destination path and file name to get the full local file path
        local_file_path = Path(self.base_dir, download_dest_file_path, download_dest_file_name)

        # Combine the source path and file name to get the S3 key
        s3_key = f"{download_source_file_path}/{download_source_file_name}".strip("/")

        try:
            # Check if the file already exists in the destination path
            if local_file_path.exists():
                print(
                    f"File '{download_dest_file_name}' does not exist in '{download_dest_file_path}'. Skipping download.")
                return

            print(f"Downloading {s3_key} from S3 bucket {bucket_name} to {local_file_path}...")
            # Ensure the destination directory exists
            local_file_path.parent.mkdir(parents=True, exist_ok=True)

            # Download the file
            self.s3.download_file(
                Bucket=bucket_name,
                Key=s3_key,
                Filename=str(local_file_path)
            )
            print("Download completed successfully.")
        except Exception as e:
            print(f"Error downloading file from S3: {e}")

    def extract_tar_with_7zip(self, local_tar_location, extract_tar_location):
        """Extract a .tar.gz file to a specific location using 7-Zip."""
        local_tar_location = Path(self.base_dir, local_tar_location)
        extract_tar_location = Path(self.base_dir, extract_tar_location)
        # Check if the .tar.gz file exists
        if not local_tar_location.is_file():
            print(f"The file {local_tar_location} does not exist.")
            return

        # Create the extraction folder if it doesn't exist
        extract_tar_location.mkdir(parents=True, exist_ok=True)
        try:
            # Call 7-Zip to extract the .tar.gz file
            command = [
                r"C:\Program Files\7-Zip\7z.exe", "x",  # Extract command
                str(local_tar_location),  # Path to the .tar.gz file
                f"-o{extract_tar_location}",  # Destination folder
                "-y"
            ]
            print(f"Running command: {' '.join(command)}")
            subprocess.run(command, check=True)

            # Extract the inner .tar file (if applicable)
            inner_tar_file = extract_tar_location / local_tar_location.stem
            if inner_tar_file.suffix == ".tar":
                print(f"Found inner tar file: {inner_tar_file}. Extracting...")
                command = [
                    r"C:\Program Files\7-Zip\7z.exe", "x",
                    str(inner_tar_file),
                    f"-o{extract_tar_location}",
                    "-y"
                ]
                subprocess.run(command, check=True)
                # Optionally, delete the intermediate .tar file
                inner_tar_file.unlink()
                print(f"Inner tar file extracted and removed: {inner_tar_file}")

            print(f"Extraction completed successfully to {extract_tar_location}")
        except subprocess.CalledProcessError as e:
            print(f"Error during extraction: {e}")

    def copy_selected_folders(self, source_folder, dest_folder, folder_names, dir_name):
        """
        Copies specific folders from the source folder to the destination folder.
        """
        source_folder = Path(self.base_dir, source_folder, dir_name[0], "Binaries")
        dest_folder = Path(self.base_dir, dest_folder)
        # Check if the source folder exists
        if not source_folder.exists() or not source_folder.is_dir():
            print(f"The source folder '{source_folder}' does not exist or is not a directory.")
            return

        # Ensure the destination folder exists
        dest_folder.mkdir(parents=True, exist_ok=True)

        for folder_name in folder_names:
            source_item = source_folder / folder_name
            dest_item = dest_folder / folder_name

            # Check if the folder exists in the source folder
            if source_item.exists() and source_item.is_dir():
                shutil.copytree(source_item, dest_item, dirs_exist_ok=True)  # Copy folder
                print(f"Copied folder: {source_item} -> {dest_item}")
            else:
                print(f"Folder '{source_item}' does not exist in the source folder.")

    def delete_all_except(self, directory, folders_to_keep):
        """Deletes all files and folders in the given directory except the specified folders."""
        directory = Path(self.base_dir, directory)
        # Check if the directory exists
        if not directory.exists() or not directory.is_dir():
            print(f"The directory '{directory}' does not exist or is not a directory.")
            return

        # Convert folders to keep into absolute paths for comparison
        folders_to_keep_paths = {directory / folder for folder in folders_to_keep}

        # Iterate through all items in the directory
        for item in directory.iterdir():
            # Skip the folders to keep
            if item in folders_to_keep_paths:
                print(f"Skipping: {item}")
                continue

            # Remove files
            if item.is_file():
                item.unlink()
                print(f"Deleted file: {item}")

            # Remove directories
            elif item.is_dir():
                shutil.rmtree(item)
                print(f"Deleted folder: {item}")

        print(f"Cleanup complete. The following folders remain: {', '.join(folders_to_keep)}.")

    def rename_directory(self, directory_path, new_name):
        """Renames a directory to a new name."""
        directory_path = Path(self.base_dir,directory_path)

        # Check if the directory exists
        if not directory_path.exists() or not directory_path.is_dir():
            print(f"The directory '{directory_path}' does not exist or is not a valid directory.")
            return

        # Construct the new path for the directory
        new_directory_path = directory_path.parent / new_name

        # Check if a directory or file with the new name already exists
        if new_directory_path.exists():
            print(f"A directory or file with the name '{new_name}' already exists in '{directory_path.parent}'.")
            return

        # Rename the directory
        try:
            directory_path.rename(new_directory_path)
            print(f"Renamed '{directory_path}' to '{new_directory_path}'.")
        except Exception as e:
            print(f"Error renaming directory: {e}")

    def get_dir_names(self, location):
        """Gets the names of all directories in the specified location."""
        location = Path(self.base_dir, location)

        # Check if the location exists and is a directory
        if not location.exists() or not location.is_dir():
            print(f"The location '{location}' does not exist or is not a directory.")
            return []

        try:
            # Get the list of directory names
            dir_names = [item.name for item in location.iterdir() if item.is_dir()]
            return dir_names
        except Exception as e:
            print(f"An error occurred: {e}")
            return []

    def get_file_names(self, location):
        """Returns a list of file names from a local directory or a remote URL."""
        try:
            location = Path(self.base_dir, location)

            if location.exists() and location.is_dir():
                return [f.name for f in location.iterdir() if f.is_file()]
            else:
                print(f"The directory '{location}' does not exist.")
                return []
        except Exception as e:
            print(f"Error retrieving file names: {e}")
            return []

    def remove_directory_by_name(self,base_path, dir_name_to_remove):
        """Removes directories with a specific name from the given path recursively.
        Does not remove files, even if they match the name."""
        base_path = Path(self.base_dir,base_path)

        if not base_path.exists() or not base_path.is_dir():
            print(f"Invalid path: {base_path}")
            return

        # Iterate through all directories and subdirectories
        for dir_path in base_path.rglob(dir_name_to_remove):
            if dir_path.is_dir():  # Ensure it's a directory
                print(f"Removing directory: {dir_path}")
                shutil.rmtree(dir_path)

    from pathlib import Path

    def directory_name_exists(self,base_path, dir_name_to_check, ignore_case=True):
        """
        Checks if a directory with the specified name exists in the given path.

        Args:
            base_path (str): The base directory path to start the search.
            dir_name_to_check (str): The name of the directory to check.
            ignore_case (bool): If True, performs case-insensitive matching.

        Returns:
            bool: True if the directory exists, otherwise False.
        """
        base_path = Path(self.base_dir,base_path)

        if not base_path.exists() or not base_path.is_dir():
            print(f"Invalid path: {base_path}")
            return False

        # Normalize directory name for case-insensitive matching
        target_name = dir_name_to_check.casefold() if ignore_case else dir_name_to_check

        for dir_path in base_path.rglob('*'):
            if dir_path.is_dir():
                dir_name = dir_path.name.casefold() if ignore_case else dir_path.name
                if dir_name == target_name:
                    print(f"Directory found: {dir_path}")
                    return True

        print(f"Directory '{dir_name_to_check}' not found in path: {base_path}")
        return False

    def upload_download_hsmodem_log_config_file(self):
        bucket_name = fr"{get_params_file()['paths']['hsmodem_log_config_file']['bucket_name']}"
        upload_local_folder_path = fr"{get_params_file()['paths']['hsmodem_log_config_file']['upload_local_folder_path']}"
        upload_s3_folder_path = fr"{get_params_file()['paths']['hsmodem_log_config_file']['upload_s3_folder_path']}"
        download_local_folder_path = fr"{get_params_file()['paths']['hsmodem_log_config_file']['download_local_folder_path']}"
        download_s3_folder_path = fr"{get_params_file()['paths']['hsmodem_log_config_file']['download_s3_folder_path']}"
        self.create_bucket(bucket_name=bucket_name, region="eu-north-1")
        # Upload a folder
        self.upload_folder_to_bucket(local_folder_path=upload_local_folder_path,
                                     bucket_name=bucket_name,
                                     s3_folder_path=upload_s3_folder_path)
        # Download a folder
        self.download_folder_from_bucket(bucket_name=bucket_name, s3_folder_path=download_s3_folder_path,
                                         local_folder_path=download_local_folder_path)
        return download_local_folder_path

    def upload_download_stm_soft_control_files(self):
        bucket_name = fr"{get_params_file()['paths']['stm_soft_controll_files']['bucket_name']}"
        upload_local_folder_path = fr"{get_params_file()['paths']['stm_soft_controll_files']['upload_local_folder_path']}"
        upload_s3_folder_path = fr"{get_params_file()['paths']['stm_soft_controll_files']['upload_s3_folder_path']}"
        download_local_folder_path = fr"{get_params_file()['paths']['stm_soft_controll_files']['download_local_folder_path']}"
        download_s3_folder_path = fr"{get_params_file()['paths']['stm_soft_controll_files']['download_s3_folder_path']}"
        self.create_bucket(bucket_name=bucket_name, region="eu-north-1")
        # Upload a folder
        self.upload_folder_to_bucket(local_folder_path=upload_local_folder_path,
                                     bucket_name=bucket_name,
                                     s3_folder_path=upload_s3_folder_path)
        # Download a folder
        self.download_folder_from_bucket(bucket_name=bucket_name, s3_folder_path=download_s3_folder_path,
                                         local_folder_path=download_local_folder_path)
        return download_local_folder_path

    def upload_download_terminal_applications_files(self):
        bucket_name = fr"{get_params_file()['paths']['terminal_applications_files']['bucket_name']}"
        upload_local_folder_path = fr"{get_params_file()['paths']['terminal_applications_files']['upload_local_folder_path']}"
        upload_s3_folder_path = fr"{get_params_file()['paths']['terminal_applications_files']['upload_s3_folder_path']}"
        download_local_folder_path = fr"{get_params_file()['paths']['terminal_applications_files']['download_local_folder_path']}"
        download_s3_folder_path = fr"{get_params_file()['paths']['terminal_applications_files']['download_s3_folder_path']}"
        self.create_bucket(bucket_name=bucket_name, region="eu-north-1")
        # Upload a folder
        self.upload_folder_to_bucket(local_folder_path=upload_local_folder_path,
                                     bucket_name=bucket_name,
                                     s3_folder_path=upload_s3_folder_path)
        # Download a folder
        self.download_folder_from_bucket(bucket_name=bucket_name, s3_folder_path=download_s3_folder_path,
                                         local_folder_path=download_local_folder_path)
        return download_local_folder_path

    def upload_download_default_zynq_files(self):
        bucket_name = fr"{get_params_file()['paths']['default_zynq_files']['bucket_name']}"
        upload_local_folder_path = fr"{get_params_file()['paths']['default_zynq_files']['upload_local_folder_path']}"
        upload_s3_folder_path = fr"{get_params_file()['paths']['default_zynq_files']['upload_s3_folder_path']}"
        download_local_folder_path = fr"{get_params_file()['paths']['default_zynq_files']['download_local_folder_path']}"
        download_s3_folder_path = fr"{get_params_file()['paths']['default_zynq_files']['download_s3_folder_path']}"
        self.create_bucket(bucket_name=bucket_name, region="eu-north-1")
        # Upload a folder
        self.upload_folder_to_bucket(local_folder_path=upload_local_folder_path,
                                     bucket_name=bucket_name,
                                     s3_folder_path=upload_s3_folder_path)
        # Download a folder
        self.download_folder_from_bucket(bucket_name=bucket_name, s3_folder_path=download_s3_folder_path,
                                         local_folder_path=download_local_folder_path)
        return Path(download_local_folder_path)

    def extract_qspi_to_folder(self, download_sw_file_folder_path):
        """Extracts QSPI tar files to a specific folder if not already extracted."""
        # Define paths for local tar and extraction location
        local_tar_location = Path(Path(download_sw_file_folder_path).parent, 'Production')
        extract_tar_location = Path(Path(download_sw_file_folder_path).parent, 'qspi')
        extract_tar_location.mkdir(parents=True, exist_ok=True)
        qspi_bin_file_exist = False
        # Check for 'qspi.bin' in the directory
        for file in extract_tar_location.iterdir():
            if file.is_file() and file.name.lower() == 'qspi.bin':
                qspi_bin_file_exist = True
        qspi_zip_file_exist = ''
        for file in extract_tar_location.iterdir():
            if file.is_file() and file.suffix.lower() == ".rar" and "qspi" in file.name.lower():
                qspi_zip_file_exist = file.name
        # Proceed if the directory doesn't exist or no "qspi" file is found
        if not qspi_bin_file_exist:
            # Convert paths to strings relative to `self.base_dir`
            qspi_file = None
            for file in local_tar_location.iterdir():
                if "qspi" in file.name.lower():
                    qspi_file = file
                    break  # Stop after finding the first match
            local_tar_location = Path(str(local_tar_location).replace(str(self.base_dir), "").lstrip("\\"),qspi_file.name)
            extract_tar_location = str(extract_tar_location).replace(str(self.base_dir), "").lstrip("\\")
            # Extract tar file
            self.extract_tar_with_7zip(local_tar_location, extract_tar_location)
        return Path(extract_tar_location,'qspi.bin')

    def upload_download_package_to_s3(self):
        bucket_name = fr"{get_params_file()['paths']['sw']['bucket_name']}"
        upload_source_file_path = fr"{get_params_file()['paths']['sw']['upload_source_file_path']}"
        upload_source_file_name = fr"{get_params_file()['paths']['sw']['upload_source_file_name']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        upload_dest_file_path = fr"{get_params_file()['paths']['sw']['upload_dest_file_path']}"
        upload_dest_file_name = fr"{get_params_file()['paths']['sw']['upload_dest_file_name']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        download_dest_file_path = fr"{get_params_file()['paths']['sw']['download_dest_file_path']}"
        download_dest_file_name = fr"{get_params_file()['paths']['sw']['download_dest_file_name']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        download_source_file_path = fr"{get_params_file()['paths']['sw']['download_source_file_path']}"
        download_source_file_name = fr"{get_params_file()['paths']['sw']['download_source_file_name']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        local_tar_location = fr"{get_params_file()['paths']['sw']['local_tar_location']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        extract_tar_location = fr"{get_params_file()['paths']['sw']['extract_tar_location']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        source_folder = fr"{get_params_file()['paths']['sw']['source_folder']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        dest_folder = fr"{get_params_file()['paths']['sw']['dest_folder']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        directory_to_clean = fr"{get_params_file()['paths']['sw']['directory_to_clean']}".replace("{package_name}",get_params_file()['terminal_versions']['sw']['package_name'])
        delete_all_except_directories = get_params_file()['paths']['sw']['delete_all_except_directories']
        self.create_bucket(bucket_name=bucket_name, region="eu-north-1")
        import pdb
        self.upload_tar_to_s3(upload_source_file_path, upload_source_file_name, upload_dest_file_path,
                              upload_dest_file_name, bucket_name)
        self.download_tar_from_s3(download_dest_file_path, download_dest_file_name, download_source_file_path,
                                  download_source_file_name, bucket_name)
        if not Path(self.base_dir, extract_tar_location).is_dir():
            print('inside')
            self.extract_tar_with_7zip(local_tar_location, extract_tar_location)
            dir_name = self.get_dir_names(extract_tar_location)
            items_to_copy = delete_all_except_directories
            self.copy_selected_folders(source_folder, dest_folder, items_to_copy, dir_name)
            folders_to_keep_list = delete_all_except_directories
            self.delete_all_except(directory_to_clean, folders_to_keep_list)
        if get_is_sau():
            temp = Path(directory_to_clean, delete_all_except_directories[0], "Package")
        elif get_is_16x16():
            temp = Path(directory_to_clean, delete_all_except_directories[2], "Package")
        else:
            temp = Path(directory_to_clean, delete_all_except_directories[1], "Package")
        file_name = self.get_file_names(temp)[0]
        exists = self.directory_name_exists(
            temp.as_posix(),file_name, ignore_case=False)
        if not exists:
            self.extract_tar_with_7zip(Path(temp,file_name),Path(temp,file_name.removesuffix('.zip')))
            self.extract_tar_with_7zip(Path(temp,file_name.removesuffix('.zip'), file_name.removesuffix('.zip')),
                                       Path(temp,file_name.removesuffix('.zip') + "_package"))
            self.remove_directory_by_name(temp, file_name.removesuffix('.zip'))
        download_sw_file = Path(self.base_dir,temp)
        print(f"this is self.download_sw_file:{download_sw_file}")
        return download_sw_file,file_name


if __name__ == "__main__":
    s3 = awsS3()
    s3.connect_to_s3()
    if s3.s3 is not None:
        s3.create_bucket(bucket_name="testr-files", region="eu-north-1")
        download_sw_file_folder_path, download_sw_file_name = s3.upload_download_package_to_s3()
        # # Upload a folder
        # s3.upload_folder_to_bucket(local_folder_path=r"burn_versions\upload", bucket_name="testr-files",
        #                            s3_folder_path=r"bundel_versions")
        #
        # # Download a folder
        # s3.download_folder_from_bucket(bucket_name="testr-files", s3_folder_path="bundel_versions",
        #                                local_folder_path=r"burn_versions\download")
        #
        # # Upload a specific file
        # s3.upload_file_to_bucket(
        #     local_file_path=r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\upload\VersionControl-SAU_2_3_2_20082024.tar.gz",
        #     bucket_name="testr-files",
        #     s3_folder_path="bundel_versions2"
        # )
        #
        # # Download a specific file
        # s3.download_file_from_bucket(
        #     bucket_name="testr-files",
        #     s3_file_path="bundel_versions2/VersionControl-SAU_2_3_2_20082024.tar.gz",
        #     local_file_path=r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\VersionControl-SAU_2_3_2_20082024.tar.gz"
        # )

        # s3.upload_tar_to_s3(r'C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\upload',
        #                     'VersionControl-SAU_2_3_2_20082024.tar.gz',
        #                     'bundel_versions3', 'SAU_2_3_2', 'testr-files')

        # s3.download_tar_from_s3(
        #     r'C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download', 'SAU_2_3_1.tar.gz',
        #     'bundel_versions', 'VersionControl-SAU_2_3_2_20082024.tar.gz',
        #     'testr-files')
        #
        # local_tar_location = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_1.tar.gz"
        # extract_tar_location = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0"
        # s3.extract_tar_with_7zip(local_tar_location, extract_tar_location)
        #
        # dir_name = s3.get_dir_names(r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0")
        # pdb.set_trace()
        # directories = ["Terminal", "Terminal_138", "Terminal_138SL"]
        # source_folder = fr"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0\{dir_name[0]}\Binaries"
        # dest_folder = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0"
        # items_to_copy = directories
        # s3.copy_selected_folders(source_folder, dest_folder, items_to_copy)
        #
        # directory_to_clean = r"C:\Users\jonatanm\PycharmProjects\pythonProject\ERP_Project_Card_DB\burn_versions\download\SAU_2_3_0"
        # folders_to_keep_list = directories
        # s3.delete_all_except(directory_to_clean, folders_to_keep_list)

        # # Upload a folder
        # s3.upload_folder_to_bucket(local_folder_path=r"burn_versions\not_fota_to_fota_upgrade_files\upload", bucket_name="testr-files",
        #                            s3_folder_path=r"not_fota_to_fota_upgrade_files")
        #
        # # Download a folder
        # s3.download_folder_from_bucket(bucket_name="testr-files", s3_folder_path="not_fota_to_fota_upgrade_files",
        #                                local_folder_path=r"burn_versions\not_fota_to_fota_upgrade_files\download")
