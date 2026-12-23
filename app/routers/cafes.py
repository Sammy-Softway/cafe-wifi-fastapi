from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import get_current_user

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
        stmt = stmt.where(models.Cafe.location.ilike(f"%{location}%"))
    if has_wifi is not None:
        stmt = stmt.where(models.Cafe.has_wifi == has_wifi)
    return db.scalars(stmt.limit(limit)).all()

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
    current_user: models.User = Depends(get_current_user),
):
    existing = db.scalar(select(models.Cafe).where(models.Cafe.name == payload.name))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A cafe named '{payload.name}' already exists",
        )

    new_cafe = models.Cafe(
        **payload.model_dump(mode="json"),
        owner_id=current_user.id,
    )
    db.add(new_cafe)
    db.commit()
    db.refresh(new_cafe)
    return new_cafe

@router.patch("/{cafe_id}", response_model=schemas.CafeResponse)
def update_cafe(
    payload: schemas.CafeUpdate,
    cafe_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    cafe = db.get(models.Cafe, cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cafe with id {cafe_id} not found",
        )
    if cafe.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this cafe",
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
    current_user: models.User = Depends(get_current_user),
):
    cafe = db.get(models.Cafe, cafe_id)
    if not cafe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cafe with id {cafe_id} not found",
        )
    if cafe.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this cafe",
        )

    db.delete(cafe)
    db.commit()
    return
