from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal
from app import models, schemas, auth
from app.database import get_db

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/users", response_model=List[schemas.UserResponse])
def get_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_type: Optional[models.UserType] = None,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(auth.get_current_admin)
):
    query = db.query(models.User)
    if user_type:
        query = query.filter(models.User.user_type == user_type)
    return query.offset(skip).limit(limit).all()

@router.put("/users/{user_id}/block")
def block_user(user_id: int, db: Session = Depends(get_db), current_admin: models.User = Depends(auth.get_current_admin)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_blocked = True
    db.commit()
    return {"message": f"User {user.username} blocked"}

@router.put("/users/{user_id}/unblock")
def unblock_user(user_id: int, db: Session = Depends(get_db), current_admin: models.User = Depends(auth.get_current_admin)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_blocked = False
    db.commit()
    return {"message": f"User {user.username} unblocked"}

@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_admin: models.User = Depends(auth.get_current_admin)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"message": "User deleted"}

@router.post("/users/admin", response_model=schemas.UserResponse)
def create_admin(
    user: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_admin: models.User = Depends(auth.get_current_admin)
):
    if user.user_type != schemas.UserType.ADMIN:
        raise HTTPException(status_code=400, detail="Can only create admin users")
    existing = db.query(models.User).filter(
        (models.User.username == user.username) | (models.User.email == user.email)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username or email exists")
    hashed = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed,
        full_name=user.full_name,
        user_type=models.UserType.ADMIN,
        phone=user.phone,
        address=user.address
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/dashboard/stats")
def get_stats(db: Session = Depends(get_db), current_admin: models.User = Depends(auth.get_current_admin)):
    total_users = db.query(models.User).count()
    total_workers = db.query(models.User).filter(models.User.user_type == models.UserType.WORKER).count()
    total_clients = db.query(models.User).filter(models.User.user_type == models.UserType.CLIENT).count()
    total_jobs = db.query(models.Job).count()
    completed_jobs = db.query(models.Job).filter(models.Job.status == models.JobStatus.COMPLETED).count()
    pending_jobs = db.query(models.Job).filter(models.Job.status == models.JobStatus.PENDING).count()

    # Calculate admin revenue = 10% of all paid jobs
    paid_jobs = db.query(models.Job).filter(models.Job.status == models.JobStatus.PAID).all()
    admin_revenue = sum(job.total_amount * Decimal('0.1') for job in paid_jobs) if paid_jobs else Decimal('0')

    return {
        "total_users": total_users,
        "total_workers": total_workers,
        "total_clients": total_clients,
        "total_jobs": total_jobs,
        "completed_jobs": completed_jobs,
        "pending_jobs": pending_jobs,
        "total_revenue": admin_revenue
    }

@router.get("/jobs", response_model=List[schemas.JobResponse])
def get_all_jobs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_admin: models.User = Depends(auth.get_current_admin)):
    return db.query(models.Job).offset(skip).limit(limit).all()

@router.post("/categories", response_model=schemas.JobCategoryResponse)
def create_category(cat: schemas.JobCategoryCreate, db: Session = Depends(get_db), admin=Depends(auth.get_current_admin)):
    db_cat = models.JobCategory(**cat.dict())
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat