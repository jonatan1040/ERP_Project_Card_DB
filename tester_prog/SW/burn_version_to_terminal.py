import pathlib
import gridfs
from Tests.commFunctions import get_file_debugger
import pdb

class MongoConn:
    def __init__(self):
        from Tests.commFunctions import get_params_file, get_base_dir,get_db_col
        self.base_dir = get_base_dir()
        self.tester_params = get_params_file()
        self.file_name = self.tester_params["paths"]["swu_download"].split('\\')[-1]
        self.upload_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["swu_upload"])
        self.download_file_path_object = pathlib.Path(self.base_dir, self.tester_params["paths"]["swu_download"])
        self.db_col = get_db_col()
        self.db_names = self.db_col.get_db_list()
        try:
            self.mydb = self.db_col.change_to_another_db(self.file_name)
        except Exception as e:
            print("Error in mongo connection:", e)
            get_file_debugger().debug("Error in mongo connection:", e)

    def upload_terminal_version_file_to_mongo(self):
        match_found = False
        for name in self.db_names:
            if name == self.file_name:
                match_found = True
                break
        if match_found:
            print("File already exist")
            get_file_debugger().debug("File already exist")
        else:
            self.upload_file_path_object.parent.mkdir(parents=True, exist_ok=True)
            if pathlib.Path(self.upload_file_path_object.parent, self.file_name + '.zip').is_file():
                print(f"file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
                get_file_debugger().debug(f"file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
                file_location = pathlib.Path(self.upload_file_path_object.parent, self.file_name + '.zip')
                file_data = open(file_location, "rb")
                data = file_data.read()
                fs = gridfs.GridFS(self.mydb)
                fs.put(data, filename=self.file_name)
                print("Upload Completed")
                get_file_debugger().debug("Upload Completed")
            else:
                print(f"make sure you put the software version uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")
                get_file_debugger().debug(f"make sure you put the software version uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")

    def download_terminal_version_file_to_mongo(self):
        if pathlib.Path(self.download_file_path_object.parent, self.file_name + '.zip').is_file():
            print(f"file to download already exist in folder {self.download_file_path_object.as_posix()}")
            get_file_debugger().debug(f"file to download already exist in folder {self.download_file_path_object.as_posix()}")
        else:
            self.download_file_path_object.parent.mkdir(parents=True, exist_ok=True)
            fs = gridfs.GridFS(self.mydb)
            data = self.mydb.fs.files.find_one({'filename': self.file_name})
            my_id = data['_id']
            outputdata = fs.get(my_id).read()
            download_location = pathlib.Path(self.download_file_path_object.parent, self.file_name + '.zip')
            output = open(download_location, "wb")
            output.write(outputdata)
            output.close()
            print(f"Download Completed - the downloaded software version is in dir path {self.download_file_path_object.as_posix()}")
            get_file_debugger().debug(f"Download Completed - the downloaded software version is in dir path {self.download_file_path_object.as_posix()}")


if __name__ == "__main__":
    db = MongoConn('tester1')
    db.upload_terminal_version_file_to_mongo()
    db.download_terminal_version_file_to_mongo()