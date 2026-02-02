from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class PostBase(BaseModel):
    caption: str
    hashtags: Optional[str] = None
    image_url: Optional[str] = None


class PostCreate(PostBase):
    platforms: List[str] = []
    scheduled_time: Optional[datetime] = None


class PostUpdate(BaseModel):
    caption: Optional[str] = None
    hashtags: Optional[str] = None
    image_url: Optional[str] = None
    platforms: Optional[List[str]] = None
    scheduled_time: Optional[datetime] = None


class PostResponse(PostBase):
    id: int
    user_id: int
    status: str
    platforms: List[str]
    scheduled_time: Optional[datetime]
    published_at: Optional[datetime]
    likes_count: int
    comments_count: int
    shares_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class PostScheduleRequest(BaseModel):
    scheduled_time: datetime
    platforms: List[str]


class CalendarQuery(BaseModel):
    start_date: datetime
    end_date: datetime
