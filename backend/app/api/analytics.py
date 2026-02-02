from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.post import Post, PostStatus
from app.models.social_account import SocialAccount
from app.services.meta_service import meta_service
from app.schemas.post import PostResponse

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/posts", response_model=List[PostResponse])
async def get_post_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all published posts with analytics."""
    posts = db.query(Post).filter(
        Post.user_id == current_user.id,
        Post.status == PostStatus.PUBLISHED.value
    ).order_by(Post.published_at.desc()).all()
    
    return posts


@router.get("/posts/{post_id}/refresh")
async def refresh_post_metrics(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Refresh metrics for a specific post from social platforms."""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.user_id == current_user.id,
        Post.status == PostStatus.PUBLISHED.value
    ).first()
    
    if not post:
        return {"error": "Published post not found"}
    
    # Get user's social accounts for API access
    accounts = db.query(SocialAccount).filter(
        SocialAccount.user_id == current_user.id
    ).all()
    
    account_map = {acc.platform: acc for acc in accounts}
    
    total_likes = 0
    total_comments = 0
    total_shares = 0
    
    # Fetch Facebook metrics
    if post.facebook_post_id and "facebook" in account_map:
        try:
            fb_metrics = await meta_service.get_post_insights(
                post_id=post.facebook_post_id,
                access_token=account_map["facebook"].access_token,
                platform="facebook"
            )
            total_likes += fb_metrics.get("likes", 0)
            total_comments += fb_metrics.get("comments", 0)
            total_shares += fb_metrics.get("shares", 0)
        except Exception:
            pass  # Silently fail for individual platform errors
    
    # Fetch Instagram metrics
    if post.instagram_post_id and "instagram" in account_map:
        try:
            ig_metrics = await meta_service.get_post_insights(
                post_id=post.instagram_post_id,
                access_token=account_map["instagram"].access_token,
                platform="instagram"
            )
            total_likes += ig_metrics.get("likes", 0)
            total_comments += ig_metrics.get("comments", 0)
        except Exception:
            pass
    
    # Update post with new metrics
    post.likes_count = total_likes
    post.comments_count = total_comments
    post.shares_count = total_shares
    
    db.commit()
    
    return {
        "post_id": post.id,
        "likes": total_likes,
        "comments": total_comments,
        "shares": total_shares,
        "refreshed_at": post.updated_at
    }


@router.get("/summary")
async def get_analytics_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get overall analytics summary."""
    posts = db.query(Post).filter(
        Post.user_id == current_user.id,
        Post.status == PostStatus.PUBLISHED.value
    ).all()
    
    total_posts = len(posts)
    total_likes = sum(p.likes_count for p in posts)
    total_comments = sum(p.comments_count for p in posts)
    total_shares = sum(p.shares_count for p in posts)
    
    scheduled_count = db.query(Post).filter(
        Post.user_id == current_user.id,
        Post.status == PostStatus.SCHEDULED.value
    ).count()
    
    draft_count = db.query(Post).filter(
        Post.user_id == current_user.id,
        Post.status == PostStatus.DRAFT.value
    ).count()
    
    return {
        "total_published": total_posts,
        "total_scheduled": scheduled_count,
        "total_drafts": draft_count,
        "total_likes": total_likes,
        "total_comments": total_comments,
        "total_shares": total_shares,
        "engagement_rate": round(
            (total_likes + total_comments + total_shares) / max(total_posts, 1), 2
        )
    }
