"""Public announcements and authenticated management endpoints."""

from datetime import date, datetime, timezone
from typing import Optional

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ..database import announcements_collection
from .auth import current_teacher

router = APIRouter(prefix="/announcements", tags=["announcements"])


class AnnouncementInput(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    start_date: Optional[date] = None
    expiration_date: date


def serialize(announcement):
    return {
        "id": str(announcement["_id"]),
        "message": announcement["message"],
        "start_date": announcement.get("start_date"),
        "expiration_date": announcement["expiration_date"],
    }


def validated_document(data: AnnouncementInput):
    message = data.message.strip()
    if not message or (data.start_date and data.start_date > data.expiration_date):
        raise HTTPException(status_code=400, detail="Invalid announcement")
    return {
        "message": message,
        "start_date": data.start_date.isoformat() if data.start_date else None,
        "expiration_date": data.expiration_date.isoformat(),
    }


def object_id(announcement_id: str):
    if not ObjectId.is_valid(announcement_id):
        raise HTTPException(status_code=404, detail="Announcement not found")
    return ObjectId(announcement_id)


@router.get("")
def active_announcements():
    today = datetime.now(timezone.utc).date().isoformat()
    query = {
        "expiration_date": {"$gte": today},
        "$or": [{"start_date": None}, {"start_date": {"$lte": today}}],
    }
    return [serialize(item) for item in announcements_collection.find(query).sort("_id", -1)]


@router.get("/manage", dependencies=[Depends(current_teacher)])
def list_announcements():
    return [serialize(item) for item in announcements_collection.find().sort("_id", -1)]


@router.post("", status_code=201, dependencies=[Depends(current_teacher)])
def create_announcement(data: AnnouncementInput):
    document = validated_document(data)
    result = announcements_collection.insert_one(document)
    document["_id"] = result.inserted_id
    return serialize(document)


@router.put("/{announcement_id}", dependencies=[Depends(current_teacher)])
def update_announcement(announcement_id: str, data: AnnouncementInput):
    identifier = object_id(announcement_id)
    document = validated_document(data)
    result = announcements_collection.update_one({"_id": identifier}, {"$set": document})
    if not result.matched_count:
        raise HTTPException(status_code=404, detail="Announcement not found")
    document["_id"] = identifier
    return serialize(document)


@router.delete("/{announcement_id}", dependencies=[Depends(current_teacher)])
def delete_announcement(announcement_id: str):
    result = announcements_collection.delete_one({"_id": object_id(announcement_id)})
    if not result.deleted_count:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return {"message": "Announcement deleted"}
