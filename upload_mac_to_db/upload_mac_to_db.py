import pdb

import pymongo

# Define the MongoDB connection
client = pymongo.MongoClient(f'mongodb+srv://testerDBuser:MG841752!@cluster0.nfwjm.mongodb.net/jabil_tester1',
                             tlsAllowInvalidCertificates=True)  # Replace with your MongoDB connection URI
55
# Create or access the database
db = client["testers_config"]  # Replace with your database name

# Delete the collection if it exists
collection_name = "mac_addresses"
# if collection_name in db.list_collection_names():
#     db[collection_name].drop()
#     print(f"The collection '{collection_name}' has been deleted.")

# Create or access the collection
collection = db[collection_name]
pdb.set_trace()
print(f'Are you sure you want to continue and insert MACs to the database?')

# Define the common MAC address prefix
mac_prefix = "8C:1F:64:CB:"

# Loop through the hexadecimal range for the last two octets (A0:00 to AF:FF)
for i in range(0xA000, 0xB000):  # Hexadecimal range for A0:00 to AF:FF
    # Format the hexadecimal value as A0:00 to AF:FF
    hex_value = f"{(i >> 8) & 0xFF:02X}:{i & 0xFF:02X}"
    # Combine the prefix with the formatted hexadecimal value
    mac_address = f"{mac_prefix}{hex_value}"

    document = {
        "Mac_Address": mac_address,
        "isTaken": "FALSE",
        "SN": ""
    }
    collection.insert_one(document)

print(f"MAC addresses have been written to the {collection_name} collection in the database.")

# Close the MongoDB connection
client.close()
