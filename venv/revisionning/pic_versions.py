import pymongo


class GetPicVersionsFromDB:
    def __init__(self):
        # terminal_type, stORdy
        # self.terminal_type = terminal_type
        # self.stORdy = stORdy
        self.terminal_type = 1
        self.stORdy = 2
        try:
            self.MONGO_DB_PASSWORD = "MG841752!"
            self.con_str = f'mongodb+srv://testerDBuser:{self.MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/testDB'
            self.myclient = pymongo.MongoClient(self.con_str)
            self.mydb = self.myclient.testDB
            self.col_name = "pic_versions"
            self.collection = self.mydb[self.col_name]
        except Exception as e:
            print(f"Error in mongo connection is: {e}")

    def terminal_pic_doc(self):
        try:
            pic_doc_from_db = self.collection.find_one(
                {"terminal_type": 'ku',"stORdy": 'dynamic'},  # self.terminal_type self.stORdy = stORdy
            )
            hisky_sw_ver_from_db = pic_doc_from_db['sw_ver']
            hisky_hw_ver_from_db = pic_doc_from_db['hw_ver']
            return [hisky_sw_ver_from_db, hisky_hw_ver_from_db]
        except Exception as e:
            print("could not find the pic doc from db because:", e)


if __name__ == "__main__":
    d = GetPicVersionsFromDB()
    data = d.terminal_pic_doc()
    print(f"this is the document: {data}")
