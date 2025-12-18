import pandas as pd
import pymongo
import os
import sys
from datetime import datetime

# Configuration
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "nypd_crimes")
COLLECTION_NAME = "crimes"

def parse_datetime(date_str, time_str):
    try:
        if pd.isna(date_str) or pd.isna(time_str):
            return None
        dt_str = f"{date_str} {time_str}"
        return datetime.strptime(dt_str, "%m/%d/%Y %H:%M:%S")
    except Exception as e:
        return None

def ingest_data(csv_path):
    print(f"Connecting to MongoDB at {MONGO_URL}...")
    client = pymongo.MongoClient(MONGO_URL)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    print(f"Reading CSV from {csv_path}...")
    # Read CSV in chunks to handle large files
    chunk_size = 10000
    chunks = pd.read_csv(csv_path, chunksize=chunk_size, dtype=str) # Read all as string initially to avoid type errors

    total_inserted = 0
    
    # Create 2dsphere index
    print("Creating geospatial index...")
    collection.create_index([("location", "2dsphere")])
    collection.create_index([("date_time", 1)])
    collection.create_index([("offense_desc", 1)])
    collection.create_index([("borough", 1)])

    for chunk in chunks:
        documents = []
        for _, row in chunk.iterrows():
            try:
                # Parse coordinates
                lat = row.get('Latitude')
                lng = row.get('Longitude')
                
                location = None
                if pd.notna(lat) and pd.notna(lng):
                    try:
                        lat = float(lat)
                        lng = float(lng)
                        location = {
                            "type": "Point",
                            "coordinates": [lng, lat] # GeoJSON is [lng, lat]
                        }
                    except ValueError:
                        pass

                # Parse datetime
                dt = parse_datetime(row.get('CMPLNT_FR_DT'), row.get('CMPLNT_FR_TM'))

                doc = {
                    "complaint_id": row.get('CMPLNT_NUM'),
                    "date_time": dt,
                    "offense_desc": row.get('OFNS_DESC'),
                    "law_cat_cd": row.get('LAW_CAT_CD'),
                    "borough": row.get('BORO_NM'),
                    "precinct": row.get('ADDR_PCT_CD'),
                    "premises_desc": row.get('PREM_TYP_DESC'),
                    "location": location,
                    "raw_data": row.to_dict()
                }
                documents.append(doc)
            except Exception as e:
                print(f"Error processing row: {e}")
                continue
        
        if documents:
            collection.insert_many(documents)
            total_inserted += len(documents)
            print(f"Inserted {len(documents)} records. Total: {total_inserted}")

    print(f"Ingestion complete. Total records: {total_inserted}")
    client.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest_data.py <path_to_csv>")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    ingest_data(csv_file)
