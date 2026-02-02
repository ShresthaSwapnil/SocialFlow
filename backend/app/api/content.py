from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.brand import BrandProfile
from app.services.ai_service import ai_service
from app.services.image_service import image_service
from app.schemas.content import (
    IdeaGenerationRequest, IdeaResponse,
    CaptionGenerationRequest, CaptionResponse,
    ImageGenerationRequest, ImageResponse,
    RegenerateRequest, IMAGE_STYLES
)

router = APIRouter(prefix="/content", tags=["Content Generation"])


def get_user_brand(db: Session, user_id: int) -> BrandProfile:
    """Helper to get user's brand profile or raise error."""
    profile = db.query(BrandProfile).filter(
        BrandProfile.user_id == user_id
    ).first()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please complete brand profile setup first"
        )
    
    return profile


@router.get("/image-styles")
async def get_image_styles():
    """Get available image generation styles."""
    return {"styles": IMAGE_STYLES}


@router.post("/ideas", response_model=IdeaResponse)
async def generate_ideas(
    request: IdeaGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate content ideas based on brand profile."""
    brand = get_user_brand(db, current_user.id)
    
    try:
        ideas = await ai_service.generate_ideas(brand, request.count)
        return {"ideas": ideas}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate ideas: {str(e)}"
        )


@router.post("/caption", response_model=CaptionResponse)
async def generate_caption(
    request: CaptionGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate caption and hashtags for a post idea."""
    brand = get_user_brand(db, current_user.id)
    
    try:
        caption, hashtags = await ai_service.generate_caption(
            idea=request.idea,
            brand=brand,
            custom_instructions=request.custom_instructions
        )
        return {"caption": caption, "hashtags": hashtags}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate caption: {str(e)}"
        )


@router.post("/image", response_model=ImageResponse)
async def generate_image(
    request: ImageGenerationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate image from caption using AI."""
    # Verify user has brand profile (for authorization)
    get_user_brand(db, current_user.id)
    
    try:
        image_url, prompt_used = await image_service.generate_image(
            caption=request.caption,
            style=request.style
        )
        return {"image_url": image_url, "prompt_used": prompt_used}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate image: {str(e)}"
        )


@router.post("/regenerate")
async def regenerate_content(
    request: RegenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Regenerate caption or image with optional feedback."""
    brand = get_user_brand(db, current_user.id)
    
    try:
        if request.type == "caption":
            caption, hashtags = await ai_service.generate_caption(
                idea=request.current_content,
                brand=brand,
                custom_instructions=request.feedback
            )
            return {"caption": caption, "hashtags": hashtags}
        
        elif request.type == "image":
            image_url, prompt_used = await image_service.regenerate_image(
                original_prompt=request.current_content,
                feedback=request.feedback
            )
            return {"image_url": image_url, "prompt_used": prompt_used}
        
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid regeneration type. Use 'caption' or 'image'."
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to regenerate content: {str(e)}"
        )
