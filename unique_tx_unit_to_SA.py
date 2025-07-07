from pymongo import MongoClient
import json
from bson import ObjectId
from datetime import datetime
from pathlib import Path

# Connect to MongoDB
client = MongoClient("mongodb+srv://testerDBuser:MG841752%21@cluster0.nfwjm.mongodb.net/testDB?authSource=admin&replicaSet=Cluster0-shard-0&readPreference=primary&ssl=true")
db = client["tester6-IL-hisky-debug"]
collection = db["general_tester_data"]

# Track unique tx_unit_to_SA signature values
seen = set()
unique_docs = []

# Utility: convert non-serializable types
def convert_mongo_types(doc):
    if isinstance(doc, list):
        return [convert_mongo_types(item) for item in doc]
    elif isinstance(doc, dict):
        return {k: convert_mongo_types(v) for k, v in doc.items()}
    elif isinstance(doc, ObjectId):
        return str(doc)
    elif isinstance(doc, datetime):
        return doc.isoformat()
    else:
        return doc

# Find unique tx_unit_to_SA maps
for doc in collection.find():
    try:
        tx_map = doc["Tester_params"]["p1db_calibration"]["tx_unit_to_SA"]
        key_signature = json.dumps(tx_map, sort_keys=True)

        if key_signature not in seen:
            seen.add(key_signature)
            unique_docs.append(doc)
    except KeyError:
        continue

print(f"Found {len(unique_docs)} unique calibration entries.")

# Convert and save to JSON
converted_docs = [convert_mongo_types(doc) for doc in unique_docs]

output_path = Path("unique_tx_unit_to_SA_results.json")
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(converted_docs, f, indent=2)

print(f"Saved to {output_path}")
