from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import engine, Base
from app.api import (
    auth_router,
    brand_router,
    content_router,
    posts_router,
    social_router,
    analytics_router
)
from app.tasks.scheduler import scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # Startup
    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    # Start background scheduler
    scheduler.start()
    print("✅ Scheduler started")
    
    yield
    
    # Shutdown
    scheduler.shutdown()
    print("🛑 Scheduler stopped")


app = FastAPI(
    title="SocialNepal API",
    description="AI-powered social media management platform for Nepali businesses",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js frontend
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routers
app.include_router(auth_router, prefix="/api")
app.include_router(brand_router, prefix="/api")
app.include_router(content_router, prefix="/api")
app.include_router(posts_router, prefix="/api")
app.include_router(social_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "message": "SocialNepal API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "database": "connected",
        "scheduler": "running" if scheduler.running else "stopped"
    }
