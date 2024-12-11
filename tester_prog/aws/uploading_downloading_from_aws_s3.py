import boto3
import os
from botocore.exceptions import NoCredentialsError, PartialCredentialsError

def connect_to_s3():
    try:
        s3 = boto3.client('s3', region_name='eu-north-1')
        print("Connected to AWS S3 successfully!")
        return s3
    except (NoCredentialsError, PartialCredentialsError) as e:
        print(f"Error connecting to AWS S3: {e}")
        return None

def create_bucket(s3_client, bucket_name, region="eu-north-1"):
    try:
        if region == "us-east-1":
            response = s3_client.create_bucket(Bucket=bucket_name)
        else:
            response = s3_client.create_bucket(
                Bucket=bucket_name,
                CreateBucketConfiguration={'LocationConstraint': region}
            )
        print(f"Bucket '{bucket_name}' created successfully!")
        return response
    except s3_client.exceptions.BucketAlreadyOwnedByYou:
        print(f"Bucket '{bucket_name}' already exists.")
    except Exception as e:
        print(f"Error creating bucket '{bucket_name}': {e}")

# Updated: Upload folder to S3 with s3_folder_path
def upload_folder_to_bucket(s3_client, local_folder_path, bucket_name, s3_folder_path=""):
    try:
        if not os.path.exists(local_folder_path):
            print(f"The folder '{local_folder_path}' does not exist.")
            return

        for root, _, files in os.walk(local_folder_path):
            for file in files:
                local_file_path = os.path.join(root, file)
                relative_path = os.path.relpath(local_file_path, local_folder_path).replace("\\", "/")
                s3_file_path = f"{s3_folder_path}/{relative_path}".strip("/")
                s3_client.upload_file(local_file_path, bucket_name, s3_file_path)
                print(f"Uploaded: {local_file_path} to s3://{bucket_name}/{s3_file_path}")
    except Exception as e:
        print(f"Error uploading folder to bucket: {e}")

# Updated: Download folder from S3 with s3_folder_path
def download_folder_from_bucket(s3_client, bucket_name, s3_folder_path, local_folder_path):
    try:
        if not os.path.exists(local_folder_path):
            os.makedirs(local_folder_path)

        objects = s3_client.list_objects_v2(Bucket=bucket_name, Prefix=s3_folder_path)

        if 'Contents' not in objects:
            print(f"No files found in s3://{bucket_name}/{s3_folder_path}")
            return

        for obj in objects['Contents']:
            s3_file_key = obj['Key']
            local_file_path = os.path.join(local_folder_path, os.path.relpath(s3_file_key, s3_folder_path)).replace("\\", "/")
            os.makedirs(os.path.dirname(local_file_path), exist_ok=True)
            s3_client.download_file(bucket_name, s3_file_key, local_file_path)
            print(f"Downloaded: s3://{bucket_name}/{s3_file_key} to {local_file_path}")
    except Exception as e:
        print(f"Error downloading folder from bucket: {e}")

# Updated: Upload specific file with s3_folder_path
def upload_file_to_bucket(s3_client, local_file_path, bucket_name, s3_folder_path=""):
    try:
        if not os.path.exists(local_file_path):
            print(f"The file '{local_file_path}' does not exist.")
            return

        file_name = os.path.basename(local_file_path)
        s3_file_path = f"{s3_folder_path}/{file_name}".strip("/")
        s3_client.upload_file(local_file_path, bucket_name, s3_file_path)
        print(f"Uploaded: {local_file_path} to s3://{bucket_name}/{s3_file_path}")
    except Exception as e:
        print(f"Error uploading file to bucket: {e}")

# Download specific file remains unchanged
def download_file_from_bucket(s3_client, bucket_name, s3_file_path, local_file_path):
    try:
        local_folder_path = os.path.dirname(local_file_path)
        if not os.path.exists(local_folder_path):
            os.makedirs(local_folder_path)

        s3_client.download_file(bucket_name, s3_file_path, local_file_path)
        print(f"Downloaded: s3://{bucket_name}/{s3_file_path} to {local_file_path}")
    except Exception as e:
        print(f"Error downloading file from bucket: {e}")

if __name__ == "__main__":
    s3 = connect_to_s3()

    if s3:
        create_bucket(s3, bucket_name="testforjo2", region="eu-north-1")

        # Upload a folder
        upload_folder_to_bucket(
            s3,
            local_folder_path=r"C:\Users\jonatanm\Downloads\pass_is-hisky",
            bucket_name="testforjo2",
            s3_folder_path="pass_is-hisky"
        )

        # Download a folder
        download_folder_from_bucket(
            s3,
            bucket_name="testforjo2",
            s3_folder_path="pass_is-hisky",
            local_folder_path=r"C:\Users\jonatanm\Downloads\pass_is-hisky2"
        )

        create_bucket(s3, bucket_name="testforjo3", region="eu-north-1")

        # Upload a specific file
        upload_file_to_bucket(
            s3,
            local_file_path=r"C:\Users\jonatanm\Downloads\pass_is-hisky\kill_and_update_stm_in_iot.sh",
            bucket_name="testforjo3",
            s3_folder_path="pass_is-hisky2"
        )

        # Download a specific file
        download_file_from_bucket(
            s3,
            bucket_name="testforjo3",
            s3_file_path="pass_is-hisky2/kill_and_update_stm_in_iot.sh",
            local_file_path=r"C:\Users\jonatanm\Downloads\pass_is-hisky3\kill_and_update_stm_in_iot.sh"
        )
