from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from datetime import datetime, timezone, timedelta
from motor.motor_asyncio import AsyncIOMotorClient

# Import database connection
from database import client, db

app = FastAPI(title="Quick Messages API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mongo collection
collection = db.messages


@app.get("/messages", response_model=List[dict])
async def get_messages():
    messages = []

    cursor = collection.find().sort("createdAt", -1)

    async for document in cursor:
        created_at = document.get("createdAt")

        if isinstance(created_at, datetime):
            created_at = created_at.isoformat()

        messages.append({
            "id": str(document["_id"]),
            "text": document["text"],
            "createdAt": created_at
        })

    return messages


@app.post("/messages", response_model=dict)
async def create_message(message: dict):

    try:
        text = message.get("text", "").strip()

        if not text:
            raise HTTPException(status_code=400, detail="Message text cannot be empty")

        # Store timestamps in UTC (frontend will display in IST)
        message_doc = {
            "text": text,
            "createdAt": datetime.now(timezone.utc)
        }

        result = await collection.insert_one(message_doc)

        return {
            "id": str(result.inserted_id),
            "text": text,
            "createdAt": message_doc["createdAt"].isoformat()
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    return {"status": "ok", "message": "Quick Messages API is running"}