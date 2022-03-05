import pymongo
import gridfs


class MongoConn:
    def __init__(self):
        self.upload_file_name = "KU0.8.zip"
        try:
            self.MONGO_DB_PASSWORD = "MG841752!"
            self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/testDB'
            self.myclient = pymongo.MongoClient(self.con_str)
            self.col_name = "KU-081"
            self.mydb = self.myclient[self.col_name]
            # self.mydb.insert_one({"name" : "Joe Drumgoole"})
        except Exception as e:
            print("Error in mongo connection:", e)

    def upload_terminal_version_file_to_mongo(self):
        file_location = "D:\\terminal_versions\\" + self.upload_file_name
        file_data = open(file_location, "rb")
        data = file_data.read()
        fs = gridfs.GridFS(self.mydb)
        if(self.mydb.fs.files.find_one({'filename': self.upload_file_name})):
            print("File already exist")
        else:
            fs.put(data, filename=self.upload_file_name)
            print("Upload Completed")

    def download_terminal_version_file_to_mongo(self):
        fs = gridfs.GridFS(self.mydb)
        data = self.mydb.fs.files.find_one({'filename': self.upload_file_name})
        my_id = data['_id']
        outputdata = fs.get(my_id).read()
        download_location = "D:\\terminal_versions\\downloads\\" + self.upload_file_name
        output = open(download_location, "wb")
        output.write(outputdata)
        output.close()
        print("Download Completed")


if __name__ == "__main__":
    db = MongoConn()
    db.upload_terminal_version_file_to_mongo()
    db.download_terminal_version_file_to_mongo()
