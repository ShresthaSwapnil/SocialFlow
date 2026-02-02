from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.brand import BrandVoice, LanguagePreference


class BrandProfileBase(BaseModel):
    business_name: str
    industry: str
    location: str = "Nepal"
    description: Optional[str] = None
    brand_voice: str = BrandVoice.FRIENDLY.value
    target_audience: Optional[str] = None
    language_preference: str = LanguagePreference.ENGLISH.value


class BrandProfileCreate(BrandProfileBase):
    pass


class BrandProfileUpdate(BaseModel):
    business_name: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    brand_voice: Optional[str] = None
    target_audience: Optional[str] = None
    language_preference: Optional[str] = None


class BrandProfileResponse(BrandProfileBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Industry presets for Nepal
NEPAL_INDUSTRIES = [
    "Café/Restaurant",
    "Retail/Fashion",
    "Hotel/Tourism",
    "Education/Tutoring",
    "Healthcare/Clinic",
    "Grocery/Supermarket",
    "Salon/Beauty",
    "Tech/IT Services",
    "Real Estate",
    "Event Planning",
    "Fitness/Gym",
    "Handicraft/Artisan",
    "Travel Agency",
    "Other"
]

# Brand voice options with descriptions
BRAND_VOICE_OPTIONS = {
    "professional": "Formal, polished, and business-oriented",
    "witty": "Clever, humorous, and engaging",
    "friendly": "Warm, approachable, and conversational",
    "traditional": "Cultural, respectful, and heritage-focused"
}
