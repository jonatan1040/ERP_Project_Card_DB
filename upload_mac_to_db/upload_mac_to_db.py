import pymongo
import pdb

# Define the MongoDB connection
client = pymongo.MongoClient(f'mongodb+srv://testerDBuser:MG841752!@cluster0.nfwjm.mongodb.net/jabil_tester1',tlsAllowInvalidCertificates=True)  # Replace with your MongoDB connection URI

# Create or access the database
db = client["testers_config"]  # Replace with your database name

# Create or access the collection
collection = db["mac_addresses"]

print(f'are you sure you want to continue and insert macs to db?')
pdb.set_trace()
# Define the common MAC address prefix
mac_prefix = "8C:1F:64:C1:"

# Create a list of MAC addresses
mac_addresses = []

# Loop through the hexadecimal values from 0xB000 to 0xBFFF
for i in range(0xB000, 0xC000):
    # Convert the current value to a hexadecimal string (e.g., "B000" to "BFFF")
    hex_value = format(i, '04X')
    hex_value= hex_value[:2] + ':' + hex_value[2:]
    # Combine the prefix with the current value
    mac_address = f"{mac_prefix}{hex_value}"
    # pdb.set_trace()
    document = {
        "Mac_Address": mac_address,
        "isTaken": "FALSE",
        "SN": ""
    }
    collection.insert_one(document)

print("MAC addresses have been written to mac_addresses db")

# Close the MongoDB connection
client.close()