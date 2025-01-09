from pymongo import MongoClient
from datetime import datetime
import json
import os

from Tests.commFunctions import get_mongo_crad, set_mongo_crad
from aws.get_mongodb_cradentials_from_aws import GetMongoCredentialsFromAws


def connect_to_mongo(db_name):
    # connect to aws and get mongo db cradentials
    aws_mongo_crad = GetMongoCredentialsFromAws()
    mongo_uri, mongo_password = aws_mongo_crad.get_mongo_credentials()
    client = MongoClient(f'{mongo_uri}/{db_name}', tlsAllowInvalidCertificates=True)
    db = client[db_name]
    collection = db['general_tester_data']
    return collection

def get_date_range_docs(collection, start_date, end_date):
    start_date = datetime.strptime(start_date, "%d/%m/%Y")
    end_date = datetime.strptime(end_date, "%d/%m/%Y")
    docs = collection.find({
        'Test_Date_start': {
            '$gte': start_date,
            '$lte': end_date
        }
    })
    return list(docs)

def get_all_docs(collection):
    docs = collection.find()
    return list(docs)

def get_last_x_docs(collection, x):
    docs = collection.find().sort('_id', -1).limit(x)
    return list(docs)

def get_custom_query_docs(collection, query):
    docs = collection.find(query)
    return list(docs)

def export_to_json(docs, filename):
    desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
    file_path = os.path.join(desktop, filename)
    with open(file_path, 'w') as file:
        json.dump(docs, file, default=str, indent=4)  # Added indent=4 for pretty print
    print(f"Results exported to {file_path}")

def main():
    db_name = input("Enter the database name: ")

    collection = connect_to_mongo(db_name)

    print("Choose an option:")
    print("1. Get all documents in a date range")
    print("2. Get all documents")
    print("3. Get last X number of documents")
    print("4. Apply custom MongoDB query")
    option = int(input("Enter the option number: "))

    if option == 1:
        start_date = input("Enter the start date (dd/mm/yyyy): ")
        end_date = input("Enter the end date (dd/mm/yyyy): ")
        docs = get_date_range_docs(collection, start_date, end_date)
    elif option == 2:
        docs = get_all_docs(collection)
    elif option == 3:
        x = int(input("Enter the number of documents to retrieve: "))
        docs = get_last_x_docs(collection, x)
    elif option == 4:
        query = input("Enter your MongoDB query (in JSON format): ")
        query = json.loads(query)
        docs = get_custom_query_docs(collection, query)
    else:
        print("Invalid option")
        return

    export_to_json(docs, 'mongo_results.json')
    input("Press Enter to exit...")

if __name__ == "__main__":
    main()
