import os
import re
import pdb
import os
import datetime


def find_directories_with_tag(root_dir, tag):
    dir_list = []

    # Walk through the directory tree
    for root, dirs, files in os.walk(root_dir):
        for dir in dirs:
            if dir == 'mtd':
                path1 = os.path.join(root, dir)
                path2 = os.listdir(path1)
                for file in path2:
                    file_path = os.path.join(path1, file)
                    # Check if the file contains the specific tag
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        if re.search(tag, content):
                            last_modified = file_path.split("\\")[6].split('_')[1] + " " + get_directory_last_modified(
                                root).strftime('%Y-%m-%d %H:%M:%S')
                            dir_list.append(last_modified)
                            break  # Stop checking other files in the same directory

    return dir_list


def get_directory_last_modified(directory_path):
    try:
        # Get the timestamp of the last modification
        timestamp = os.path.getmtime(directory_path)

        # Convert the timestamp to a datetime object
        last_modified_datetime = datetime.datetime.fromtimestamp(timestamp)

        return last_modified_datetime
    except OSError as e:
        print(f"Error: {e}")
        return None


if __name__ == "__main__":
    root_directory = r"C:\Users\labuser\PycharmProjects\ERP_Project_Card_DB\result"
    specific_tag = "hiskyid"

    directories_with_tag = find_directories_with_tag(root_directory, specific_tag)

    if directories_with_tag:

        print("Directories with the specific tag:")
        for directory in directories_with_tag:
            print(directory)
    else:
        print("No directories found with the specific tag.")
