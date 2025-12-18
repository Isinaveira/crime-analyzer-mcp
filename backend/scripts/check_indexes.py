import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = "mongodb://localhost:27017"

async def check_indexes():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client["nypd"]
    collection = db["complaints"]
    
    indexes = await collection.index_information()
    print("Indexes:")
    for name, info in indexes.items():
        print(f"- {name}: {info['key']}")
        
    client.close()

if __name__ == "__main__":
    asyncio.run(check_indexes())
