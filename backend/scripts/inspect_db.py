import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
import json

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
# User mentioned two DBs, let's check both or the one matching my config
DB_NAME = "nypd_crimes" 
COLLECTION_NAME = "crimes"

async def inspect_data():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    
    count = await collection.count_documents({})
    print(f"Total documents in {DB_NAME}.{COLLECTION_NAME}: {count}")
    
    if count > 0:
        doc = await collection.find_one()
        # Convert ObjectId and datetime to string for printing
        print("Sample document:")
        print(json.dumps(doc, indent=2, default=str))
    else:
        print("Collection is empty.")
        
        # Check the other one mentioned by user
        db2 = client["nypd"]
        col2 = db2["complaint"]
        count2 = await col2.count_documents({})
        print(f"\nTotal documents in nypd.complaint: {count2}")
        if count2 > 0:
            doc2 = await col2.find_one()
            print("Sample document from nypd.complaint:")
            print(json.dumps(doc2, indent=2, default=str))

    client.close()

if __name__ == "__main__":
    asyncio.run(inspect_data())
