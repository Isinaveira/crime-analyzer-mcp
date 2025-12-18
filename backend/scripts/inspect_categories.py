import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = "mongodb://localhost:27017"

async def inspect_categories():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client["nypd"]
    collection = db["complaints"]
    
    categories = await collection.distinct("properties.law_cat_cd")
    print("Unique Law Categories:", categories)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(inspect_categories())
