from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://socialnepal:socialnepal123@localhost:5432/socialnepal"
    
    # JWT
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Ollama
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "gemma3:4b"
    
    # ImageRouter
    imagerouter_api_key: str = ""
    imagerouter_base_url: str = "https://ir-api.myqa.cc"
    
    # Meta Graph API
    meta_app_id: str = ""
    meta_app_secret: str = ""
    meta_redirect_uri: str = "http://localhost:8000/api/social/callback/facebook"
    meta_graph_url: str = "https://graph.facebook.com/v18.0"
    
    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""
    
    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
