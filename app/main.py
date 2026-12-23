from fastapi import FastAPI

from app import models
from app.config import settings
from app.database import engine
from app.routers import auth, cafes, users

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description="REST API for discovering and managing remote-work-friendly cafes.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(cafes.router)
app.include_router(users.router)

@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "app": settings.app_name,
        "environment": settings.environment,
    }
