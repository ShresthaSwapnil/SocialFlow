from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class SocialAccountResponse(BaseModel):
    id: int
    platform: str
    page_id: Optional[str]
    page_name: Optional[str]
    instagram_account_id: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class OAuthInitResponse(BaseModel):
    auth_url: str


class OAuthCallbackRequest(BaseModel):
    code: str
    state: Optional[str] = None
