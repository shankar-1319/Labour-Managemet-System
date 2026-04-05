from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/common", tags=["Common"])

@router.get("/categories", response_model=List[schemas.JobCategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return db.query(models.JobCategory).all()