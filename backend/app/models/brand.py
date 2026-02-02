from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
import enum


class BrandVoice(str, enum.Enum):
    PROFESSIONAL = "professional"
    WITTY = "witty"
    FRIENDLY = "friendly"
    TRADITIONAL = "traditional"


class LanguagePreference(str, enum.Enum):
    ENGLISH = "english"
    NEPALI = "nepali"
    ROMANIZED = "romanized"


from app.core.database import Base


class BrandProfile(Base):
    """Brand profile for AI context and content generation."""
    __tablename__ = "brand_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Business Details
    business_name = Column(String(255), nullable=False)
    industry = Column(String(100), nullable=False)
    location = Column(String(255), default="Nepal")
    description = Column(Text, nullable=True)
    
    # Brand Voice & Style
    brand_voice = Column(String(50), default=BrandVoice.FRIENDLY.value)
    target_audience = Column(Text, nullable=True)
    
    # Language Settings
    language_preference = Column(String(20), default=LanguagePreference.ENGLISH.value)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="brand_profile")
