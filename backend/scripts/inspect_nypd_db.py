import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
import json

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")

async def inspect_nypd_complaint():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client["nypd"]
    collection = db["complaint"]
    
    count = await collection.count_documents({})
    print(f"Total documents in nypd.complaint: {count}")
    
    if count > 0:
        doc = await collection.find_one()
        print("Sample document from nypd.complaint:")
        print(json.dumps(doc, indent=2, default=str))
    
    client.close()

if __name__ == "__main__":
    asyncio.run(inspect_nypd_complaint())
