import pdb
from pymongo import MongoClient
from datetime import datetime
import json
import os
import re


def get_tester_dbs():
    mongo_uri = "mongodb+srv://testerDBuser:MG841752!@cluster0.nfwjm.mongodb.net"  # Removed the comma here
    client = MongoClient(mongo_uri, tlsAllowInvalidCertificates=True)
    # Get all database names
    all_dbs = client.list_database_names()
    # Filter names containing "tester" followed by a number
    tester_dbs = [name for name in all_dbs if re.search(r'tester\d+', name)]
    return tester_dbs


def connect_to_mongo(db_name):
    mongo_uri = "mongodb+srv://testerDBuser:MG841752!@cluster0.nfwjm.mongodb.net"  # Removed the comma here
    client = MongoClient(f'{mongo_uri}/{db_name}', tlsAllowInvalidCertificates=True)
    db = client[db_name]
    collection = db['general_tester_data']
    return collection


def get_date_range_docs(collection, start_date, end_date):
    # Convert input dates to string format matching DB
    start_date = datetime.strptime(start_date, "%d/%m/%Y").strftime("%Y-%m-%d %H:%M:%S.%f")
    end_date = datetime.strptime(end_date, "%d/%m/%Y").strftime("%Y-%m-%d %H:%M:%S.%f")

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


def export_to_json(docs, filename):
    desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
    file_path = os.path.join(desktop, filename)
    with open(file_path, 'w') as file:
        json.dump(docs, file, default=str, indent=4)
    print(f"Results exported to {file_path}")


def main():
    tester_dbs = get_tester_dbs()

    if not tester_dbs:
        print("No matching tester databases found.")
        return

    # Keep prompting until a valid database name is entered
    while True:
        db_name = input(f"Enter the database name ({', '.join(tester_dbs)}): ")
        if db_name in tester_dbs:
            break
        print("Invalid database name. Please enter exactly as listed.")

    collection = connect_to_mongo(db_name)

    print("Choose an option:")
    print("1. Get all documents in a date range")
    print("2. Get all documents")
    print("3. Get last X number of documents")

    # Keep prompting until the user enters a valid option
    valid_options = {"1", "2", "3"}
    while True:
        option = input("Enter the option number: ")
        if option in valid_options:
            break
        print("Invalid option. Please enter a number from 1 to 3.")

    if option == "1":
        start_date = input("Enter the start date (dd/mm/yyyy): ")
        end_date = input("Enter the end date (dd/mm/yyyy): ")
        docs = get_date_range_docs(collection, start_date, end_date)
    elif option == "2":
        docs = get_all_docs(collection)
    elif option == "3":
        x = int(input("Enter the number of documents to retrieve: "))
        docs = get_last_x_docs(collection, x)

    export_to_json(docs, 'mongo_results.json')
    input("Press Enter to exit...")


if __name__ == "__main__":
    main()

