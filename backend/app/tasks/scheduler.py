from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.post import Post, PostStatus
from app.models.social_account import SocialAccount
from app.services.meta_service import meta_service


async def publish_scheduled_posts():
    """Background task to publish scheduled posts."""
    db: Session = SessionLocal()
    
    try:
        # Find posts due for publishing
        due_posts = db.query(Post).filter(
            Post.status == PostStatus.SCHEDULED.value,
            Post.scheduled_time <= datetime.utcnow()
        ).all()
        
        for post in due_posts:
            post.status = PostStatus.PUBLISHING.value
            db.commit()
            
            try:
                # Get user's social accounts
                accounts = db.query(SocialAccount).filter(
                    SocialAccount.user_id == post.user_id,
                    SocialAccount.is_active == True
                ).all()
                
                account_map = {acc.platform: acc for acc in accounts}
                full_caption = f"{post.caption}\n\n{post.hashtags}" if post.hashtags else post.caption
                
                # Publish to Facebook
                if "facebook" in post.platforms and "facebook" in account_map:
                    acc = account_map["facebook"]
                    result = await meta_service.publish_to_facebook(
                        page_id=acc.page_id,
                        page_access_token=acc.access_token,
                        message=full_caption,
                        image_url=post.image_url
                    )
                    post.facebook_post_id = result.get("id") or result.get("post_id")
                
                # Publish to Instagram
                if "instagram" in post.platforms and "instagram" in account_map:
                    if post.image_url:
                        acc = account_map["instagram"]
                        result = await meta_service.publish_to_instagram(
                            instagram_id=acc.instagram_account_id,
                            page_access_token=acc.access_token,
                            caption=full_caption,
                            image_url=post.image_url
                        )
                        post.instagram_post_id = result.get("id")
                
                post.status = PostStatus.PUBLISHED.value
                post.published_at = datetime.utcnow()
                
            except Exception as e:
                post.status = PostStatus.FAILED.value
                post.error_message = str(e)
            
            db.commit()
    
    finally:
        db.close()


def create_scheduler() -> AsyncIOScheduler:
    """Create and configure the background scheduler."""
    scheduler = AsyncIOScheduler()
    
    # Check for scheduled posts every minute
    scheduler.add_job(
        publish_scheduled_posts,
        'interval',
        minutes=1,
        id='publish_scheduled_posts',
        replace_existing=True
    )
    
    return scheduler


# Global scheduler instance
scheduler = create_scheduler()
