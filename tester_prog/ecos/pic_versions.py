import pymongo

from aws.get_mongodb_cradentials_from_aws import GetMongoCredentialsFromAws


class GetPicVersionsFromDB:
    def __init__(self):
        try:
            aws_mongo_crad = GetMongoCredentialsFromAws()
            mongo_uri, mongo_password = aws_mongo_crad.get_mongo_credentials()
            self.con_str = f'{mongo_uri}/jabil_tester1'
            self.myclient = pymongo.MongoClient(self.con_str,tlsAllowInvalidCertificates=True)
            self.mydb = self.myclient.jabil_tester1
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
