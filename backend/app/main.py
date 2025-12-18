from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import db
from contextlib import asynccontextmanager
from app.routes import crimes, chat, auth

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.connect()
    yield
    db.close()

app = FastAPI(title="NYPD Crime Analysis API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Welcome to NYPD Crime Analysis API"}

app.include_router(crimes.router)
app.include_router(chat.router)
app.include_router(auth.router)
