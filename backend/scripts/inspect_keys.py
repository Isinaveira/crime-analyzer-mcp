import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import json

MONGO_URL = "mongodb://localhost:27017"

async def inspect_keys():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client["nypd"]
    collection = db["complaints"]
    
    doc = await collection.find_one()
    if doc:
        print("Keys in properties:")
        print(json.dumps(doc.get("properties", {}), indent=2))
    else:
        print("No document found")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(inspect_keys())
