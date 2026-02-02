from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum


class SocialPlatform(str, enum.Enum):
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"


from app.core.database import Base


class SocialAccount(Base):
    """Connected social media accounts for publishing."""
    __tablename__ = "social_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    platform = Column(String(20), nullable=False)
    access_token = Column(String(500), nullable=False)
    token_expiry = Column(DateTime, nullable=True)
    
    # Platform-specific identifiers
    page_id = Column(String(100), nullable=True)  # Facebook Page ID
    page_name = Column(String(255), nullable=True)  # Display name
    instagram_account_id = Column(String(100), nullable=True)  # IG Business Account ID
    
    # Status
    is_active = Column(Integer, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="social_accounts")
