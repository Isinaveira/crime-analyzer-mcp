import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = "mongodb://localhost:27017"

async def create_indexes():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client["nypd"]
    collection = db["complaints"]
    
    print("Creating indexes...")
    await collection.create_index([("properties.boro_nm", 1)])
    await collection.create_index([("properties.ofns_desc", 1)])
    await collection.create_index([("properties.cmplnt_fr_dt", 1)])
    
    print("Indexes created.")
    client.close()

if __name__ == "__main__":
    asyncio.run(create_indexes())
