import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import db
from app.routes import auth, users, items, ai, matches, dashboard

logger = logging.getLogger("uvicorn.error")

app = FastAPI(
    title="AI-Powered Smart Lost & Found Management System API",
    description="Full-featured RESTful backend supporting lost/found item management, user auth, and AI categorization & matching powered by OpenRouter.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(items.router)
app.include_router(ai.router)
app.include_router(matches.router)
app.include_router(dashboard.router)

@app.get("/", tags=["System"])
async def root():
    return {"message": "AI Lost & Found API is running"}

@app.get("/health", tags=["System"])
async def health_check():
    db_status = "connected" if db is not None else "disconnected"
    ai_status = "configured" if bool(settings.OPENROUTER_API_KEY) else "not_configured"

    return {
        "status": "healthy",
        "database": db_status,
        "ai_service": ai_status
    }
