from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import models, schemas, auth
from app.database import get_db
from datetime import datetime

router = APIRouter(prefix="/worker", tags=["Worker"])

@router.get("/profile", response_model=schemas.UserResponse)
def get_profile(current: models.User = Depends(auth.get_current_worker)):
    return current

@router.put("/profile")
def update_profile(update: schemas.UserUpdate, db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_worker)):
    for key, value in update.dict(exclude_unset=True).items():
        setattr(current, key, value)
    db.commit()
    return {"message": "Profile updated"}

@router.post("/job-offers", response_model=schemas.JobResponse)
def create_job_offer(job: schemas.JobCreate, db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_worker)):
    category = db.query(models.JobCategory).filter(models.JobCategory.id == job.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    db_job = models.Job(
        **job.dict(),
        worker_id=current.id,
        client_id=None,
        total_amount=job.hours_required * job.hourly_rate,
        status=models.JobStatus.PENDING
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

@router.get("/my-offers", response_model=List[schemas.JobResponse])
def my_offers(skip: int = 0, limit: int = 50, db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_worker)):
    return db.query(models.Job).filter(models.Job.worker_id == current.id).offset(skip).limit(limit).all()

@router.get("/hired-jobs", response_model=List[schemas.JobResponse])
def hired_jobs(skip: int = 0, limit: int = 50, db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_worker)):
    return db.query(models.Job).filter(
        models.Job.worker_id == current.id,
        models.Job.client_id.isnot(None),
        models.Job.status.in_([models.JobStatus.ACCEPTED, models.JobStatus.IN_PROGRESS, models.JobStatus.COMPLETED])
    ).offset(skip).limit(limit).all()

@router.put("/jobs/{job_id}/start")
def start_job(job_id: int, db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_worker)):
    job = db.query(models.Job).filter(models.Job.id == job_id, models.Job.worker_id == current.id).first()
    if not job or job.status != models.JobStatus.ACCEPTED:
        raise HTTPException(status_code=400, detail="Job not in accepted state")
    job.status = models.JobStatus.IN_PROGRESS
    job.started_at = datetime.now()
    db.commit()
    return {"message": "Job started"}

@router.put("/jobs/{job_id}/complete")
def complete_job(job_id: int, db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_worker)):
    job = db.query(models.Job).filter(models.Job.id == job_id, models.Job.worker_id == current.id).first()
    if not job or job.status != models.JobStatus.IN_PROGRESS:
        raise HTTPException(status_code=400, detail="Job not in progress")
    job.status = models.JobStatus.COMPLETED
    job.completed_at = datetime.now()
    # Update worker's total hours worked (only hours, not earnings yet)
    current.total_hours_worked += job.hours_required
    db.commit()
    return {"message": "Job completed"}

@router.get("/earnings")
def earnings(current: models.User = Depends(auth.get_current_worker)):
    # Note: total_earned now reflects only paid jobs (after admin commission)
    return {
        "total_earned": current.total_earned,
        "total_hours": current.total_hours_worked,
        "rating": current.rating
    }

@router.get("/dashboard/stats")
def stats(current: models.User = Depends(auth.get_current_worker), db: Session = Depends(get_db)):
    completed = db.query(models.Job).filter(
        models.Job.worker_id == current.id,
        models.Job.status == models.JobStatus.COMPLETED
    ).count()
    in_progress = db.query(models.Job).filter(
        models.Job.worker_id == current.id,
        models.Job.status == models.JobStatus.IN_PROGRESS
    ).count()
    paid_jobs = db.query(models.Job).filter(
        models.Job.worker_id == current.id,
        models.Job.status == models.JobStatus.PAID
    ).count()
    return {
        "total_earned": current.total_earned,
        "total_hours_worked": current.total_hours_worked,
        "completed_jobs": completed,
        "in_progress_jobs": in_progress,
        "paid_jobs": paid_jobs,
        "rating": current.rating
    }