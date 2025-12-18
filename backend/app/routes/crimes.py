from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional
from app.models import CrimeDB
from datetime import datetime
from app.services import list_crimes_service, get_crimes_geo_service, get_crime_stats_service

router = APIRouter(prefix="/crimes", tags=["crimes"])

@router.get("/", response_model=List[CrimeDB])
async def list_crimes(
    limit: int = 100,
    offset: int = 0,
    borough: Optional[str] = None,
    offense: Optional[str] = None,
    date_start: Optional[datetime] = None,
    date_end: Optional[datetime] = None
):
    return await list_crimes_service(limit, offset, borough, offense, date_start, date_end)

@router.get("/geo", response_model=List[CrimeDB])
async def get_crimes_geo(
    lat: float,
    lng: float,
    radius: float = 1000.0, # meters
    limit: int = 100
):
    return await get_crimes_geo_service(lat, lng, radius, limit)

@router.get("/stats")
async def get_crime_stats(
    borough: Optional[str] = None
):
    stats = await get_crime_stats_service(borough)
    return {"stats": stats}
