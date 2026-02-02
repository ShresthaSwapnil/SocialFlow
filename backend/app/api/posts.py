from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.post import Post, PostStatus
from app.models.social_account import SocialAccount
from app.services.meta_service import meta_service
from app.schemas.post import (
    PostCreate, PostUpdate, PostResponse, PostScheduleRequest
)

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new post draft."""
    post = Post(
        user_id=current_user.id,
        caption=post_data.caption,
        hashtags=post_data.hashtags,
        image_url=post_data.image_url,
        platforms=post_data.platforms,
        scheduled_time=post_data.scheduled_time,
        status=PostStatus.SCHEDULED.value if post_data.scheduled_time else PostStatus.DRAFT.value
    )
    
    db.add(post)
    db.commit()
    db.refresh(post)
    
    return post


@router.get("/", response_model=List[PostResponse])
async def get_posts(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all posts for current user."""
    query = db.query(Post).filter(Post.user_id == current_user.id)
    
    if status_filter:
        query = query.filter(Post.status == status_filter)
    
    posts = query.order_by(Post.created_at.desc()).all()
    return posts


@router.get("/calendar", response_model=List[PostResponse])
async def get_calendar_posts(
    start_date: datetime,
    end_date: datetime,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get posts for calendar view within date range."""
    posts = db.query(Post).filter(
        Post.user_id == current_user.id,
        Post.scheduled_time >= start_date,
        Post.scheduled_time <= end_date
    ).order_by(Post.scheduled_time).all()
    
    return posts


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific post."""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.user_id == current_user.id
    ).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    return post


@router.put("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    updates: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a post."""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.user_id == current_user.id
    ).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    if post.status == PostStatus.PUBLISHED.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update published post"
        )
    
    update_data = updates.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)
    
    db.commit()
    db.refresh(post)
    
    return post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a post."""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.user_id == current_user.id
    ).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    if post.status == PostStatus.PUBLISHED.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete published post"
        )
    
    db.delete(post)
    db.commit()


@router.post("/{post_id}/schedule", response_model=PostResponse)
async def schedule_post(
    post_id: int,
    schedule_data: PostScheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Schedule a post for publishing."""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.user_id == current_user.id
    ).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Validate scheduled time is in the future
    if schedule_data.scheduled_time <= datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Scheduled time must be in the future"
        )
    
    post.scheduled_time = schedule_data.scheduled_time
    post.platforms = schedule_data.platforms
    post.status = PostStatus.SCHEDULED.value
    
    db.commit()
    db.refresh(post)
    
    return post


@router.post("/{post_id}/publish", response_model=PostResponse)
async def publish_post_now(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Publish a post immediately."""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.user_id == current_user.id
    ).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    if post.status == PostStatus.PUBLISHED.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Post already published"
        )
    
    if not post.platforms:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No platforms selected for publishing"
        )
    
    # Get user's social accounts
    social_accounts = db.query(SocialAccount).filter(
        SocialAccount.user_id == current_user.id,
        SocialAccount.is_active == True
    ).all()
    
    if not social_accounts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No connected social accounts. Connect Facebook or Instagram first."
        )
    
    post.status = PostStatus.PUBLISHING.value
    db.commit()
    
    errors = []
    full_caption = f"{post.caption}\n\n{post.hashtags}" if post.hashtags else post.caption
    
    try:
        for account in social_accounts:
            if account.platform == "facebook" and "facebook" in post.platforms:
                result = await meta_service.publish_to_facebook(
                    page_id=account.page_id,
                    page_access_token=account.access_token,
                    message=full_caption,
                    image_url=post.image_url
                )
                post.facebook_post_id = result.get("id") or result.get("post_id")
            
            elif account.platform == "instagram" and "instagram" in post.platforms:
                if not post.image_url:
                    errors.append("Instagram requires an image")
                    continue
                
                result = await meta_service.publish_to_instagram(
                    instagram_id=account.instagram_account_id,
                    page_access_token=account.access_token,
                    caption=full_caption,
                    image_url=post.image_url
                )
                post.instagram_post_id = result.get("id")
        
        if errors:
            post.status = PostStatus.FAILED.value
            post.error_message = "; ".join(errors)
        else:
            post.status = PostStatus.PUBLISHED.value
            post.published_at = datetime.utcnow()
        
    except Exception as e:
        post.status = PostStatus.FAILED.value
        post.error_message = str(e)
    
    db.commit()
    db.refresh(post)
    
    return post
