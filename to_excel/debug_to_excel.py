import pdb
from pandas import json_normalize
from pymongo import MongoClient
from pathlib import Path

from aws.get_mongodb_cradentials_from_aws import GetMongoCredentialsFromAws

aws_mongo_crad = GetMongoCredentialsFromAws()
mongo_uri, mongo_password = aws_mongo_crad.get_mongo_credentials()

# Establish a connection to MongoDB
client = MongoClient(mongo_uri)

# Prompt the user for a comma-separated list of database names
input_str = input(f"example: jabil_tester1,tester1-IT-jabil,tester2-IT-jabil,tester3-IL-hisky\n"
                  f"Enter the database names (comma-separated): ")

# Split the input string into a list of names
database_names = [name.strip() for name in input_str.split(",")]
print(f'database_names:{database_names}')

# Create an empty list
documents = []
file_name = input_str

# Iterate over each database name
for db_name in database_names:
    # Access the specified database
    db = client[db_name]
    print(f'db:{db}')

    # Access a specific collection within the database
    collection = db["general_tester_data"]

    num_docs = collection.count_documents({})

    # Prompt the user for input
    input_str = input(f'do you want to get the last documents or not? (Y/N)')
    # Validate the input
    while input_str.lower() not in ['y', 'n']:
        print("Invalid input. Please enter 'Y' or 'N'.")
        input_str = input("Enter 'Y' or 'N': ")

    if input_str.lower() == 'n':
        # Prompt the user for a query
        query_str = input("example:{'SN': '29200100000086','Final_test_result': 'Pass'},\n"
                          'example:{"$and": [{"department": "Engineering"}, {"$or": [{"age": {"$gt": 25}}, {"salary": {"$gt": 50000}}]}]}\n'
                          f"Enter the query for database '{db_name}' {num_docs} docs: ")
        query = eval(query_str)  # Evaluate the query string into a dictionary

        # projection_str = input("example:{'SN'}\n"
        #                        f"Enter the filter for database '{db_name}' {num_docs} docs: ")
        # projection = eval(projection_str)  # Evaluate the query string into a dictionary

        # Execute the query
        result = collection.find(query)
    else:
        quantity = int(input(f'How many docs to get from last one?'))

        # projection_str = input("example:{'SN'}\n"
        #                        f"Enter the filter for database '{db_name}' {num_docs} docs: ")
        # projection = eval(projection_str)  # Evaluate the query string into a dictionary

        result = collection.find({}).sort("_id", -1).limit(quantity)

    # for item in result:
    #     print(f'item:{item}')

    # Iterate over the result and append each document to the documents list
    for document in result:
        documents.append(document)

df = json_normalize(documents)
# df = pd.DataFrame(documents)
# Export the DataFrame to Excel
desktop_path = Path.home() / "Desktop"
excel_file = f"{file_name}.xlsx"
file_path = desktop_path / excel_file
df.to_excel(file_path, index=False)

# Close the MongoDB connection
client.close()

print("Query results exported to", excel_file)