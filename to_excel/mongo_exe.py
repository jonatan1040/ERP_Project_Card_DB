import pdb
from pymongo import MongoClient
from datetime import datetime
import json
import os
from pathlib import Path
import re


def get_tester_dbs():
    mongo_uri = "mongodb+srv://testerDBuser:MG841752!@cluster0.nfwjm.mongodb.net"
    client = MongoClient(mongo_uri, tlsAllowInvalidCertificates=True)
    # Get all database names
    all_dbs = client.list_database_names()
    # print(f'all_dbs:{all_dbs}')
    # Filter names containing "tester" followed by a number
    tester_dbs = [name for name in all_dbs if re.search(r'tester\d+', name, re.IGNORECASE)]
    # print(f'tester_dbs:{tester_dbs}')
    tester_dbs2 = [name for name in all_dbs if re.search(r'sealing', name, re.IGNORECASE)]
    # print(f'tester_dbs2:{tester_dbs2}')
    tester_dbs = tester_dbs + tester_dbs2
    return tester_dbs,client


def connect_to_mongo(client, db_name,collection_name):
    # mongo_uri = "mongodb+srv://testerDBuser:MG841752!@cluster0.nfwjm.mongodb.net"
    # client = MongoClient(f'{mongo_uri}/{db_name}', tlsAllowInvalidCertificates=True)
    db = client[db_name]
    collection = db[collection_name]
    return collection


def get_date_range_docs(collection, start_date, end_date):
    if re.search(r'Test_Data', collection.name, re.IGNORECASE):
        start_date = datetime.strptime(start_date, "%d/%m/%Y")
        end_date = datetime.strptime(end_date, "%d/%m/%Y")
        # end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        print('sealing')
        obj = {'start_time': {
            '$gte': start_date,
            '$lte': end_date
        }}
    else:
        start_date = datetime.strptime(start_date, "%d/%m/%Y").strftime("%Y-%m-%d %H:%M:%S.%f")
        end_date = datetime.strptime(end_date, "%d/%m/%Y").strftime("%Y-%m-%d %H:%M:%S.%f")
        obj = {'Test_Date_start': {
            '$gte': start_date,
            '$lte': end_date
        }}
    docs = collection.find(obj)
    return list(docs)


def get_all_docs(collection):
    docs = collection.find()
    return list(docs)


def get_last_x_docs(collection, x):
    docs = collection.find().sort('_id', -1).limit(x)
    return list(docs)


def export_to_json(docs, filename):
    desktop = Path.home() / "Desktop"

    # Create Desktop if it doesn't exist
    desktop.mkdir(parents=True, exist_ok=True)
    file_path = desktop / filename

    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(docs, file, default=str, indent=4)
    print(f"Results exported to {file_path}")


def main():
    tester_dbs, client = get_tester_dbs()

    if not tester_dbs:
        print("No matching tester databases found.")
        return

    try:
        while True:
            # Choose DB
            while True:
                db_name = input(f"Enter the database name ({', '.join(tester_dbs)}): ")
                if db_name in tester_dbs:
                    break
                print("Invalid database name. Please enter exactly as listed.")

            # Choose collection based on name
            if re.search(r'sealing', db_name, re.IGNORECASE):
                collection = connect_to_mongo(client, db_name, 'Test_Data')
            else:
                collection = connect_to_mongo(client, db_name, 'general_tester_data')

            # Choose option
            print("Choose an option:")
            print("1. Get all documents in a date range")
            print("2. Get all documents")
            print("3. Get last X number of documents")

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
            else:  # option == "3"
                x = int(input("Enter the number of documents to retrieve: "))
                docs = get_last_x_docs(collection, x)

            export_to_json(docs, 'mongo_results.json')

            # Ask whether to run again
            again = input("do you want to extract more data? (y/n): ").strip().lower()
            if again != 'y':
                break
    finally:
        client.close()
        print("Mongo client closed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Error:", e)
    finally:
        input("Press Enter to exit...")

