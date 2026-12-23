from fastapi import FastAPI
from app import models
from app.config import settings
from app.database import engine

# Creates database tables if they do not exist yet
models.Base.metadata.create_all(bind=engine)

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
