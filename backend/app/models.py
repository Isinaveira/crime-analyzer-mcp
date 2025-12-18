from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Any
from datetime import datetime

# ... existing models ...
class GeoJSONPoint(BaseModel):
    type: str = "Point"
    coordinates: List[float]

class CrimeBase(BaseModel):
    complaint_id: str
    date_time: Optional[datetime] = None
    offense_desc: Optional[str] = None
    law_cat_cd: Optional[str] = None
    borough: Optional[str] = None
    precinct: Optional[int] = None
    premises_desc: Optional[str] = None
    location: Optional[GeoJSONPoint] = None

    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class CrimeDB(CrimeBase):
    id: str = Field(..., alias="_id")

# --- New Auth Models ---

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserDB(BaseModel):
    id: str = Field(..., alias="_id")
    email: EmailStr
    full_name: Optional[str] = None
    
class Token(BaseModel):
    access_token: str
    token_type: str

class ChatLog(BaseModel):
    user_id: str
    role: str
    content: str
    timestamp: datetime
