from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    club_id: int
    title: str = Field(..., min_length=2, max_length=150)
    description: str = Field(default="", max_length=1000)
    event_date: str = Field(..., min_length=4, max_length=30)
    location: str = Field(default="Əsas korpus", max_length=120)
    capacity: int = Field(..., ge=1, le=5000)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    club_id: int
    title: str
    description: str
    event_date: str
    location: str
    capacity: int
    created_at: datetime
