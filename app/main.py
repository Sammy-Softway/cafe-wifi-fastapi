from fastapi import FastAPI
from app.config import settings

app = FastAPI(
    title=settings.app_name,
    description="REST API for discovering and managing remote-work-friendly cafes.",
    version="1.0.0",
)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "app": settings.app_name,
        "environment": settings.environment,
    }
