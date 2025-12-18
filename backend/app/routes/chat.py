from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.mcp.processor import process_chat_message
from app.auth import get_current_user
from app.database import get_database
from app.models import UserDB

import logging

# Configure logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[dict]] = []

@router.post("/")
async def chat_endpoint(
    request: ChatRequest,
    current_user: UserDB = Depends(get_current_user)
):
    logger.info(f"\n[ROUTE DEBUG] Chat endpoint hit! Message: {request.message}")
    db = await get_database()
    
    # 1. Save User Message
    await db.chat_logs.insert_one({
        "user_id": str(current_user["_id"]),
        "role": "user",
        "content": request.message,
        "timestamp": datetime.utcnow()
    })
    
    # 2. Process with LLM
    response_content = await process_chat_message(request.message, request.history)
    
    # 3. Save Assistant Response
    await db.chat_logs.insert_one({
        "user_id": str(current_user["_id"]),
        "role": "assistant",
        "content": response_content,
        "timestamp": datetime.utcnow()
    })
    
    return {"response": response_content}

@router.get("/history")
async def get_chat_history(
    limit: int = 50,
    current_user: UserDB = Depends(get_current_user)
):
    db = await get_database()
    cursor = db.chat_logs.find({"user_id": str(current_user["_id"])}).sort("timestamp", -1).limit(limit)
    logs = await cursor.to_list(length=limit)
    
    # Return in chronological order for the UI
    return sorted([
        {"role": log["role"], "content": log["content"], "timestamp": log["timestamp"]} 
        for log in logs
    ], key=lambda x: x["timestamp"])
