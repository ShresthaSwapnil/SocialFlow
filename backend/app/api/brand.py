from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.brand import BrandProfile
from app.schemas.brand import (
    BrandProfileCreate, BrandProfileUpdate, BrandProfileResponse,
    NEPAL_INDUSTRIES, BRAND_VOICE_OPTIONS
)

router = APIRouter(prefix="/brand", tags=["Brand Profile"])


@router.get("/industries")
async def get_industries():
    """Get list of industry options for brand setup."""
    return {"industries": NEPAL_INDUSTRIES}


@router.get("/voice-options")
async def get_voice_options():
    """Get brand voice options with descriptions."""
    return {"options": BRAND_VOICE_OPTIONS}


@router.post("/setup", response_model=BrandProfileResponse, status_code=status.HTTP_201_CREATED)
async def setup_brand_profile(
    profile_data: BrandProfileCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create brand profile during onboarding."""
    # Check if profile already exists
    existing = db.query(BrandProfile).filter(
        BrandProfile.user_id == current_user.id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Brand profile already exists. Use PUT to update."
        )
    
    # Create new profile
    profile = BrandProfile(
        user_id=current_user.id,
        **profile_data.model_dump()
    )
    
    db.add(profile)
    db.commit()
    db.refresh(profile)
    
    return profile


@router.get("/profile", response_model=BrandProfileResponse)
async def get_brand_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's brand profile."""
    profile = db.query(BrandProfile).filter(
        BrandProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand profile not found. Complete onboarding first."
        )
    
    return profile


@router.put("/profile", response_model=BrandProfileResponse)
async def update_brand_profile(
    updates: BrandProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update brand profile."""
    profile = db.query(BrandProfile).filter(
        BrandProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand profile not found"
        )
    
    # Update only provided fields
    update_data = updates.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)
    
    db.commit()
    db.refresh(profile)
    
    return profile


@router.get("/has-profile")
async def check_has_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Check if user has completed brand profile setup."""
    profile = db.query(BrandProfile).filter(
        BrandProfile.user_id == current_user.id
    ).first()
    
    return {"has_profile": profile is not None}
