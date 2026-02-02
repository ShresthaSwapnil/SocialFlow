from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
import enum


class PostStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"


from app.core.database import Base


class Post(Base):
    """Content posts for scheduling and publishing."""
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Content
    caption = Column(Text, nullable=False)
    hashtags = Column(Text, nullable=True)  # Comma-separated
    image_url = Column(String(500), nullable=True)
    image_prompt = Column(Text, nullable=True)  # For regeneration
    
    # Scheduling
    status = Column(String(20), default=PostStatus.DRAFT.value)
    scheduled_time = Column(DateTime, nullable=True)
    published_at = Column(DateTime, nullable=True)
    
    # Publishing targets (JSON array of platform names)
    platforms = Column(JSON, default=list)
    
    # Platform post IDs after publishing
    facebook_post_id = Column(String(100), nullable=True)
    instagram_post_id = Column(String(100), nullable=True)
    
    # Analytics (cached from platform APIs)
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    shares_count = Column(Integer, default=0)
    
    # Error tracking
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="posts")
