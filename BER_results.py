from pymongo import MongoClient
import pandas as pd

# --- MongoDB connection ---
client = MongoClient("mongodb+srv://testerDBuser:MG841752%21@cluster0.nfwjm.mongodb.net/testDB?authSource=admin&replicaSet=Cluster0-shard-0&readPreference=primary&ssl=true")
db = client["tester4-IT-jabil"]
collection = db["general_tester_data"]

rows = []

for doc in collection.find({}):
    downlink_results = doc.get("downlink_results", {})

    # Find the real downlink result object
    result = None
    for value in downlink_results.values():
        if isinstance(value, dict) and "SN" in value:
            result = value
            break

    if result is None:
        continue

    row = {
        "id": doc.get("_id"),
        "SN": result.get("SN", "not available"),
        "packets_total": result.get("packets_total", [None])[0],
        "crc": result.get("crc", [None])[0],
        "droped": result.get("droped", [None])[0],
    }

    rows.append(row)

df = pd.DataFrame(rows)
df.to_excel("general_tester_data.xlsx", index=False)

print("Excel file created: general_tester_data.xlsx")