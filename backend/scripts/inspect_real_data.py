import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import json

MONGO_URL = "mongodb://localhost:27017"

async def inspect_real_data():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client["nypd"]
    collection = db["complaints"]
    
    doc = await collection.find_one()
    print("Sample document from nypd.complaints:")
    print(json.dumps(doc, indent=2, default=str))
    
    client.close()

if __name__ == "__main__":
    asyncio.run(inspect_real_data())
