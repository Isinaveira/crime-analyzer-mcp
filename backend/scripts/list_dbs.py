import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os

MONGO_URL = "mongodb://localhost:27017"

async def list_all():
    client = AsyncIOMotorClient(MONGO_URL)
    dbs = await client.list_database_names()
    print(f"Databases: {dbs}")
    
    for db_name in dbs:
        db = client[db_name]
        cols = await db.list_collection_names()
        print(f"  DB '{db_name}' collections: {cols}")
        for col_name in cols:
            count = await db[col_name].count_documents({})
            print(f"    - {col_name}: {count} docs")
            
    client.close()

if __name__ == "__main__":
    asyncio.run(list_all())
