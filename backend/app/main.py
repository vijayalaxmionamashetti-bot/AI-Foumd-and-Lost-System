from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database import init_db_indexes, client, items_collection
from app.routes import auth, users, items, matches, ai

logger = logging.getLogger("uvicorn.error")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    logger.info("Initializing database connection and indexes...")
    init_db_indexes()
    yield
    # Shutdown actions
    logger.info("Shutting down application...")

app = FastAPI(
    title="AI-Powered Smart Lost & Found System API",
    description="Backend REST API for Lost & Found management with OpenRouter AI integration and MongoDB Atlas.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS configuration for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route modules
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(items.router)
app.include_router(matches.router)
app.include_router(ai.router)

@app.get(
    "/",
    summary="Root Endpoint",
    description="Returns basic welcome message."
)
async def root():
    return {"message": "AI Lost & Found API is running"}

@app.get(
    "/health",
    summary="Health Check Endpoint",
    description="Checks status of API, MongoDB connection, and AI service configuration without revealing secrets."
)
async def health_check():
    db_status = "disconnected"
    if client:
        try:
            client.admin.command("ping")
            db_status = "connected"
        except Exception:
            db_status = "error"

    ai_status = "configured" if bool(settings.OPENROUTER_API_KEY) else "unconfigured"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "database": db_status,
        "ai_service": ai_status
    }

@app.get(
    "/api/dashboard/stats",
    summary="Dashboard Statistics",
    description="Returns aggregate counts of lost, found, active, claimed, returned, and closed items."
)
async def get_dashboard_stats():
    if items_collection is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database operation failed"
        )

    total_items = items_collection.count_documents({})
    lost_items = items_collection.count_documents({"type": "lost"})
    found_items = items_collection.count_documents({"type": "found"})
    active_items = items_collection.count_documents({"status": "active"})
    possible_matches = items_collection.count_documents({"status": "possible_match"})
    claimed_items = items_collection.count_documents({"status": "claimed"})
    returned_items = items_collection.count_documents({"status": "returned"})
    closed_items = items_collection.count_documents({"status": "closed"})

    return {
        "total_items": total_items,
        "lost_items": lost_items,
        "found_items": found_items,
        "active_items": active_items,
        "possible_matches": possible_matches,
        "claimed_items": claimed_items,
        "returned_items": returned_items,
        "closed_items": closed_items
    }
