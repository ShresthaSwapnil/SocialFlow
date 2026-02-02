import secrets
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.social_account import SocialAccount
from app.services.meta_service import meta_service
from app.schemas.social import SocialAccountResponse, OAuthInitResponse

router = APIRouter(prefix="/social", tags=["Social Media"])

# In-memory state storage (use Redis in production)
oauth_states = {}


@router.get("/accounts", response_model=List[SocialAccountResponse])
async def get_connected_accounts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all connected social media accounts."""
    accounts = db.query(SocialAccount).filter(
        SocialAccount.user_id == current_user.id
    ).all()
    
    return accounts


@router.get("/connect/facebook", response_model=OAuthInitResponse)
async def init_facebook_oauth(
    current_user: User = Depends(get_current_user)
):
    """Initialize Facebook OAuth flow."""
    state = secrets.token_urlsafe(32)
    oauth_states[state] = current_user.id
    
    auth_url = meta_service.get_facebook_auth_url(state)
    
    return {"auth_url": auth_url}


@router.get("/callback/facebook")
async def facebook_oauth_callback(
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db)
):
    """Handle Facebook OAuth callback."""
    # Verify state
    user_id = oauth_states.pop(state, None)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OAuth state"
        )
    
    try:
        # Exchange code for token
        token_data = await meta_service.exchange_code_for_token(code)
        short_token = token_data.get("access_token")
        
        # Get long-lived token
        long_token_data = await meta_service.get_long_lived_token(short_token)
        access_token = long_token_data.get("access_token")
        token_expiry = long_token_data.get("expires_at")
        
        # Get user's pages
        pages = await meta_service.get_user_pages(access_token)
        
        if not pages:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No Facebook pages found. You need to manage at least one Page."
            )
        
        # Save first page (MVP: single page support)
        page = pages[0]
        
        # Check if account already exists
        existing = db.query(SocialAccount).filter(
            SocialAccount.user_id == user_id,
            SocialAccount.page_id == page["id"]
        ).first()
        
        if existing:
            existing.access_token = page.get("access_token", access_token)
            existing.token_expiry = token_expiry
            existing.page_name = page.get("name")
            existing.is_active = True
        else:
            # Create Facebook account
            fb_account = SocialAccount(
                user_id=user_id,
                platform="facebook",
                access_token=page.get("access_token", access_token),
                token_expiry=token_expiry,
                page_id=page["id"],
                page_name=page.get("name")
            )
            db.add(fb_account)
            
            # Check for Instagram business account
            ig_account_id = page.get("instagram_business_account", {}).get("id")
            if ig_account_id:
                ig_account = SocialAccount(
                    user_id=user_id,
                    platform="instagram",
                    access_token=page.get("access_token", access_token),
                    token_expiry=token_expiry,
                    page_id=page["id"],
                    instagram_account_id=ig_account_id
                )
                db.add(ig_account)
        
        db.commit()
        
        # Redirect to frontend success page
        return RedirectResponse(url="http://localhost:3000/dashboard/settings?connected=true")
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OAuth failed: {str(e)}"
        )


@router.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def disconnect_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Disconnect a social media account."""
    account = db.query(SocialAccount).filter(
        SocialAccount.id == account_id,
        SocialAccount.user_id == current_user.id
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    db.delete(account)
    db.commit()
