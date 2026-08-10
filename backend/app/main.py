import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from app.config import settings
from app.database import init_db, client
from app.routes import auth, users, items, matches, ai, dashboard

logger = logging.getLogger("uvicorn.error")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup
    try:
        init_db()
    except Exception as e:
        logger.error(f"Failed to initialize database on startup: {e}")
    yield
    # On shutdown
    if client:
        client.close()
        logger.info("MongoDB client connection closed.")

app = FastAPI(
    title="AI-Powered Smart Lost & Found System API",
    description="RESTful Backend API for managing Lost and Found items with OpenRouter AI matching, categorization, and description enhancement.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Configuration (Development configuration allowing all origins)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handlers
@app.exception_handler(PyMongoError)
async def pymongo_exception_handler(request: Request, exc: PyMongoError):
    logger.error(f"Database operation failed: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Database operation failed"}
    )

# Include Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(items.router)
app.include_router(ai.router)
app.include_router(matches.router)
app.include_router(dashboard.router)

# Health & Root Endpoints
@app.get(
    "/",
    tags=["System"],
    summary="Root Endpoint",
    description="Returns welcome message indicating API status."
)
async def root():
    return {"message": "AI Lost & Found API is running"}

@app.get(
    "/health",
    tags=["System"],
    summary="Health Check",
    description="Returns health status of API, MongoDB connection, and AI service configuration."
)
async def health_check():
    db_status = "disconnected"
    if client:
        try:
            client.admin.command('ping')
            db_status = "connected"
        except Exception:
            db_status = "error"
            
    ai_status = "configured" if settings.OPENROUTER_API_KEY else "not_configured"
    
    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "database": db_status,
        "ai_service": ai_status
    }
