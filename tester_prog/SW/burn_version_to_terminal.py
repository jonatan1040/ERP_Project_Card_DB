import logging
import pathlib
import pymongo
import gridfs
import TesterGUI.init_gui as im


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
            # self.mydb1 = self.db_col.get_myclient()
            self.mydb = self.db_col.change_to_another_db(self.file_name)
            # self.MONGO_DB_PASSWORD = "MG841752!"
            # self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
            # self.myclient = pymongo.MongoClient(self.con_str,tlsAllowInvalidCertificates=True)
            # self.col_name = self.file_name
            # self.mydb = self.myclient[self.col_name]
        except Exception as e:
            print("Error in mongo connection:", e)

    def upload_terminal_version_file_to_mongo(self):
        if self.file_name in self.db_names:
            print("File already exist")
        else:
            self.upload_file_path_object.parent.mkdir(parents=True, exist_ok=True)
            if pathlib.Path(self.upload_file_path_object.parent, self.file_name + '.zip').is_file():
                print(f"file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
                im.logger.log(logging.INFO,
                              f"file to upload exist in folder {self.upload_file_path_object.parent.as_posix()}")
                file_location = pathlib.Path(self.upload_file_path_object.parent, self.file_name + '.zip')
                file_data = open(file_location, "rb")
                data = file_data.read()
                # import pdb
                # pdb.set_trace()
                fs = gridfs.GridFS(self.mydb)
                fs.put(data, filename=self.file_name)
                print("Upload Completed")
            else:
                print(
                    f"make sure you put the software version uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")
                im.logger.log(logging.INFO,
                              f"make sure you put the software version uploaded file in dir path {self.upload_file_path_object.parent.as_posix()}")

    def download_terminal_version_file_to_mongo(self):
        if pathlib.Path(self.download_file_path_object.parent, self.file_name + '.zip').is_file():
            print(f"file to download already exist in folder {self.download_file_path_object.as_posix()}")
            im.logger.log(logging.INFO,
                          f"file to download already exist in folder {self.download_file_path_object.as_posix()}")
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
            print(
                f"Download Completed - the downloaded software version is in dir path {self.download_file_path_object.as_posix()}")
            im.logger.log(logging.INFO,
                          f"Download Completed - the downloaded software version is in dir path {self.download_file_path_object.as_posix()}")


if __name__ == "__main__":
    db = MongoConn('tester1')
    db.upload_terminal_version_file_to_mongo()
    db.download_terminal_version_file_to_mongo()
