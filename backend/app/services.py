from app.database import get_database
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

# --- Helper Functions ---
def map_doc_to_model(doc):
    props = doc.get("properties", {})
    # Parse date and time
    dt_str = props.get("cmplnt_fr_dt")
    tm_str = props.get("cmplnt_fr_tm")
    dt = None
    
    if dt_str:
        try:
            # Clean date string
            dt_str = dt_str.replace('Z', '+00:00')
            # Parse base date
            date_obj = datetime.fromisoformat(dt_str)
            
            # Parse time if available
            if tm_str and tm_str != "(null)":
                try:
                    h, m, s = map(int, tm_str.split(':'))
                    date_obj = date_obj.replace(hour=h, minute=m, second=s)
                except:
                    pass
            
            dt = date_obj
        except:
            pass

    return {
        "_id": str(doc["_id"]),
        "complaint_id": props.get("cmplnt_num", ""),
        "date_time": dt,
        "offense_desc": props.get("ofns_desc"),
        "law_cat_cd": props.get("law_cat_cd"),
        "borough": props.get("boro_nm"),
        "precinct": int(props.get("addr_pct_cd")) if props.get("addr_pct_cd") and props.get("addr_pct_cd").isdigit() else None,
        "premises_desc": props.get("prem_typ_desc"),
        "location": doc.get("geometry")
    }

# --- Service Functions ---

async def list_crimes_service(
    limit: int = 100,
    offset: int = 0,
    borough: Optional[str] = None,
    offense: Optional[str] = None,
    date_start: Optional[datetime] = None,
    date_end: Optional[datetime] = None,
    law_cat_cd: Optional[str] = None
) -> List[Dict[str, Any]]:
    db = await get_database()
    query = {}
    
    if borough:
        query["properties.boro_nm"] = borough.upper()
    if offense:
        query["properties.ofns_desc"] = offense.upper()
    if law_cat_cd:
        query["properties.law_cat_cd"] = law_cat_cd.upper()
    
    date_query = {}
    if date_start:
        date_query["$gte"] = date_start.isoformat()
    if date_end:
        date_query["$lte"] = date_end.isoformat()
    
    if date_query:
        query["properties.cmplnt_fr_dt"] = date_query

    # Sort by date descending
    cursor = db.complaints.find(query).sort("properties.cmplnt_fr_dt", -1).skip(offset).limit(limit)
    docs = await cursor.to_list(length=limit)
    
    return [map_doc_to_model(doc) for doc in docs]

async def get_crimes_geo_service(
    lat: float,
    lng: float,
    radius: float = 1000.0,
    limit: int = 100
) -> List[Dict[str, Any]]:
    db = await get_database()
    query = {
        "geometry": {
            "$near": {
                "$geometry": {
                    "type": "Point",
                    "coordinates": [lng, lat]
                },
                "$maxDistance": radius
            }
        }
    }
    
    cursor = db.complaints.find(query).limit(limit)
    docs = await cursor.to_list(length=limit)
    return [map_doc_to_model(doc) for doc in docs]

async def get_crime_stats_service(borough: Optional[str] = None) -> List[Dict[str, Any]]:
    db = await get_database()
    match_stage = {}
    if borough:
        match_stage["properties.boro_nm"] = borough.upper()
        
    pipeline = [
        {"$match": match_stage},
        {"$group": {"_id": "$properties.ofns_desc", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    
    stats = await db.complaints.aggregate(pipeline).to_list(length=10)
    return stats

async def count_crimes_service(borough: str = None, crime_type: str = None, days_ago: int = None) -> int:
    db = await get_database()
    query = {}
    if borough:
        query["properties.boro_nm"] = borough.upper()
    if crime_type:
        query["properties.ofns_desc"] = {"$regex": crime_type.upper()}
    
    if days_ago:
        start_date = datetime.now() - timedelta(days=days_ago)
        query["properties.cmplnt_fr_dt"] = {"$gte": start_date.isoformat()}
        
    count = await db.complaints.count_documents(query)
    return count

async def get_demographic_stats_service(target: str, dimension: str, borough: str = None) -> List[Dict[str, Any]]:
    db = await get_database()
    prefix = "vic" if target == "victim" else "susp"
    field_map = {
        "race": f"{prefix}_race",
        "sex": f"{prefix}_sex",
        "age": f"{prefix}_age_group"
    }
    db_field = f"properties.{field_map.get(dimension)}"
    
    match_stage = {}
    if borough:
        match_stage["properties.boro_nm"] = borough.upper()
        
    pipeline = [
        {"$match": match_stage},
        {"$group": {"_id": f"${db_field}", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    
    return await db.complaints.aggregate(pipeline).to_list(length=10)

async def get_time_stats_service(borough: str = None, crime_type: str = None) -> List[Dict[str, Any]]:
    db = await get_database()
    match_stage = {}
    if borough:
        match_stage["properties.boro_nm"] = borough.upper()
    if crime_type:
        match_stage["properties.ofns_desc"] = {"$regex": crime_type.upper()}

    pipeline = [
        {"$match": match_stage},
        {"$project": {"hour": {"$substr": ["$properties.cmplnt_fr_tm", 0, 2]}}},
        {"$group": {"_id": "$hour", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]
    
    return await db.complaints.aggregate(pipeline).to_list(length=24)
