import pymongo

MONGO_DB_PASSWORD = "MG841752!"

con_str1 = 'mongodb+srv://testerDBuser:<password>@cluster0.nfwjm.mongodb.net/myFirstDatabase' \
           '?retryWrites=true&w=majority'

con_str = f'mongodb+srv://testerDBuser:{MONGO_DB_PASSWORD}@cluster0.nfwjm.mongodb.net/jabil_tester1'
          # f'?retryWrites=true&w=majority'
print(con_str)
try:
    myclient = pymongo.MongoClient(con_str)
    myclient.server_info()
    mydb = myclient["jabil_tester"]
    col_name = "general_tester_data"
    mac_col_name = "mac_addresses"
    mycol = mydb[col_name]
    col_mac = mydb[mac_col_name]
    # x = mycol.find_one()
    for x in col_mac.find():
        print(x)
except pymongo.errors.ServerSelectionTimeoutError as err:
    print(err)

print('Done')
