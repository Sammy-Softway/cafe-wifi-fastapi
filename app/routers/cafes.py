from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/cafes", tags=["Cafes"])

@router.get("/", response_model=list[schemas.CafeResponse])
def list_cafes(
    location: str | None = Query(default=None, description="Filter by neighborhood or city"),
    has_wifi: bool | None = Query(default=None, description="Filter by Wi-Fi availability"),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = select(models.Cafe)
    if location:
        # ilike performs a case-insensitive partial match (e.g., "lagos" matches "Lagos")
        stmt = stmt.where(models.Cafe.location.ilike(f"%{location}%"))
    if has_wifi is not None:
        stmt = stmt.where(models.Cafe.has_wifi == has_wifi)

    cafes = db.scalars(stmt.limit(limit)).all()
    return cafes

@router.get("/{cafe_id}", response_model=schemas.CafeResponse)
def get_cafe(
    cafe_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
):
    cafe = db.get(models.Cafe, cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cafe with id {cafe_id} not found",
        )
    return cafe

@router.post("/", response_model=schemas.CafeResponse, status_code=status.HTTP_201_CREATED)
def create_cafe(
    payload: schemas.CafeCreate,
    db: Session = Depends(get_db),
):
    # Prevent duplicate cafe names cleanly with 409 Conflict
    existing = db.scalar(select(models.Cafe).where(models.Cafe.name == payload.name))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A cafe named '{payload.name}' already exists",
        )

    # mode="json" converts HttpUrl fields into plain strings for SQLAlchemy
    new_cafe = models.Cafe(**payload.model_dump(mode="json"))
    db.add(new_cafe)
    db.commit()
    db.refresh(new_cafe)
    return new_cafe

@router.patch("/{cafe_id}", response_model=schemas.CafeResponse)
def update_cafe(
    payload: schemas.CafeUpdate,
    cafe_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
):
    cafe = db.get(models.Cafe, cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cafe with id {cafe_id} not found",
        )

    update_data = payload.model_dump(exclude_unset=True, mode="json")
    for field, value in update_data.items():
        setattr(cafe, field, value)

    db.commit()
    db.refresh(cafe)
    return cafe

@router.delete("/{cafe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cafe(
    cafe_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
):
    cafe = db.get(models.Cafe, cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cafe with id {cafe_id} not found",
        )

    db.delete(cafe)
    db.commit()
    return
