import httpx
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from urllib.parse import urlencode

from app.core.config import get_settings

settings = get_settings()


class MetaService:
    """Service for Facebook and Instagram Graph API integration."""

    def __init__(self):
        self.app_id = settings.meta_app_id
        self.app_secret = settings.meta_app_secret
        self.redirect_uri = settings.meta_redirect_uri
        self.graph_url = settings.meta_graph_url

    def get_facebook_auth_url(self, state: str) -> str:
        """Generate Facebook OAuth authorization URL."""
        params = {
            "client_id": self.app_id,
            "redirect_uri": self.redirect_uri,
            "state": state,
            "scope": "pages_show_list,pages_read_engagement,pages_manage_posts,instagram_basic,instagram_content_publish",
            "response_type": "code"
        }
        return f"https://www.facebook.com/v18.0/dialog/oauth?{urlencode(params)}"

    async def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        """Exchange authorization code for access token."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.graph_url}/oauth/access_token",
                params={
                    "client_id": self.app_id,
                    "client_secret": self.app_secret,
                    "redirect_uri": self.redirect_uri,
                    "code": code
                }
            )
            
            if response.status_code != 200:
                raise Exception(f"Token exchange failed: {response.text}")
            
            return response.json()

    async def get_long_lived_token(self, short_token: str) -> Dict[str, Any]:
        """Exchange short-lived token for long-lived token (60 days)."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.graph_url}/oauth/access_token",
                params={
                    "grant_type": "fb_exchange_token",
                    "client_id": self.app_id,
                    "client_secret": self.app_secret,
                    "fb_exchange_token": short_token
                }
            )
            
            if response.status_code != 200:
                raise Exception(f"Long-lived token exchange failed: {response.text}")
            
            data = response.json()
            # Calculate expiry
            expires_in = data.get("expires_in", 5184000)  # Default 60 days
            data["expires_at"] = datetime.utcnow() + timedelta(seconds=expires_in)
            
            return data

    async def get_user_pages(self, access_token: str) -> list:
        """Get list of Facebook pages the user manages."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.graph_url}/me/accounts",
                params={
                    "access_token": access_token,
                    "fields": "id,name,access_token,instagram_business_account"
                }
            )
            
            if response.status_code != 200:
                raise Exception(f"Failed to get pages: {response.text}")
            
            return response.json().get("data", [])

    async def publish_to_facebook(
        self,
        page_id: str,
        page_access_token: str,
        message: str,
        image_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Publish a post to a Facebook page."""
        async with httpx.AsyncClient() as client:
            if image_url:
                # Photo post
                response = await client.post(
                    f"{self.graph_url}/{page_id}/photos",
                    data={
                        "url": image_url,
                        "caption": message,
                        "access_token": page_access_token
                    }
                )
            else:
                # Text-only post
                response = await client.post(
                    f"{self.graph_url}/{page_id}/feed",
                    data={
                        "message": message,
                        "access_token": page_access_token
                    }
                )
            
            if response.status_code != 200:
                raise Exception(f"Facebook publish failed: {response.text}")
            
            return response.json()

    async def publish_to_instagram(
        self,
        instagram_id: str,
        page_access_token: str,
        caption: str,
        image_url: str
    ) -> Dict[str, Any]:
        """Publish a post to Instagram (requires image)."""
        async with httpx.AsyncClient() as client:
            # Step 1: Create media container
            container_response = await client.post(
                f"{self.graph_url}/{instagram_id}/media",
                data={
                    "image_url": image_url,
                    "caption": caption,
                    "access_token": page_access_token
                }
            )
            
            if container_response.status_code != 200:
                raise Exception(f"Instagram container creation failed: {container_response.text}")
            
            creation_id = container_response.json().get("id")
            
            # Step 2: Publish the container
            publish_response = await client.post(
                f"{self.graph_url}/{instagram_id}/media_publish",
                data={
                    "creation_id": creation_id,
                    "access_token": page_access_token
                }
            )
            
            if publish_response.status_code != 200:
                raise Exception(f"Instagram publish failed: {publish_response.text}")
            
            return publish_response.json()

    async def get_post_insights(
        self,
        post_id: str,
        access_token: str,
        platform: str = "facebook"
    ) -> Dict[str, Any]:
        """Get engagement metrics for a post."""
        async with httpx.AsyncClient() as client:
            if platform == "facebook":
                response = await client.get(
                    f"{self.graph_url}/{post_id}",
                    params={
                        "fields": "likes.summary(true),comments.summary(true),shares",
                        "access_token": access_token
                    }
                )
            else:
                # Instagram insights
                response = await client.get(
                    f"{self.graph_url}/{post_id}/insights",
                    params={
                        "metric": "engagement,impressions,reach",
                        "access_token": access_token
                    }
                )
            
            if response.status_code != 200:
                return {"likes": 0, "comments": 0, "shares": 0}
            
            data = response.json()
            
            # Parse Facebook response
            if platform == "facebook":
                return {
                    "likes": data.get("likes", {}).get("summary", {}).get("total_count", 0),
                    "comments": data.get("comments", {}).get("summary", {}).get("total_count", 0),
                    "shares": data.get("shares", {}).get("count", 0)
                }
            
            return data


# Singleton instance
meta_service = MetaService()
