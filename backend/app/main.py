from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.api.v1.sessions import router as sessions_router
from backend.app.api.v1.clinical_history import router as history_router

app = FastAPI(
    title="MediKiosk API",
    description="Multilingual patient clinical history-taking and document digitization platform",
    version="1.0.0",
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base routers
app.include_router(sessions_router, prefix="/api/v1")
app.include_router(history_router, prefix="/api/v1")

@app.get("/health", tags=["health"])
def health_check():
    return {"status": "healthy", "environment": settings.ENVIRONMENT}
