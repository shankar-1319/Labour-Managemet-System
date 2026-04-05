from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal
from app import models, schemas, auth
from app.database import get_db

router = APIRouter(prefix="/client", tags=["Client"])

@router.get("/profile", response_model=schemas.UserResponse)
def get_profile(current: models.User = Depends(auth.get_current_client)):
    return current

@router.put("/profile")
def update_profile(update: schemas.UserUpdate, db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_client)):
    for key, value in update.dict(exclude_unset=True).items():
        setattr(current, key, value)
    db.commit()
    return {"message": "Profile updated"}

@router.get("/available-workers", response_model=List[schemas.JobResponse])
def browse_worker_offers(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1),
    category_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current: models.User = Depends(auth.get_current_client)
):
    # Only show jobs that are not yet hired (client_id is None) and status PENDING
    query = db.query(models.Job).filter(
        models.Job.client_id == None,
        models.Job.status == models.JobStatus.PENDING
    )
    if category_id:
        query = query.filter(models.Job.category_id == category_id)
    return query.offset(skip).limit(limit).all()

@router.post("/jobs/{job_id}/hire")
def hire_worker(job_id: int, db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_client)):
    job = db.query(models.Job).filter(
        models.Job.id == job_id,
        models.Job.client_id == None,
        models.Job.status == models.JobStatus.PENDING
    ).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job offer not available")
    job.client_id = current.id
    job.status = models.JobStatus.ACCEPTED
    db.commit()
    return {"message": "Worker hired successfully"}

@router.get("/my-hires", response_model=List[schemas.JobResponse])
def my_hires(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1),
    db: Session = Depends(get_db),
    current: models.User = Depends(auth.get_current_client)
):
    # Return ALL jobs where client is the hiring party, regardless of status
    return db.query(models.Job).filter(
        models.Job.client_id == current.id
    ).order_by(models.Job.created_at.desc()).offset(skip).limit(limit).all()

@router.post("/jobs/{job_id}/pay", response_model=schemas.PaymentResponse)
def pay_job(
    job_id: int,
    payment: schemas.PaymentCreate,
    db: Session = Depends(get_db),
    current: models.User = Depends(auth.get_current_client)
):
    job = db.query(models.Job).filter(
        models.Job.id == job_id,
        models.Job.client_id == current.id
    ).first()
    if not job or job.status != models.JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Job not completed or not found")

    # Worker gets 90%
    worker_earnings = job.total_amount * Decimal('0.9')
    worker = job.worker
    if worker:
        worker.total_earned += worker_earnings
        db.add(worker)

    # Create payment record
    db_payment = models.Payment(
        **payment.dict(),
        client_id=current.id,
        status="completed"
    )
    job.status = models.JobStatus.PAID
    db.add(db_payment)
    
    # --- AUTO-RELIST WORKER: Create a new pending job offer (clone) ---
    new_offer = models.Job(
        worker_id=job.worker_id,
        client_id=None,
        category_id=job.category_id,
        title=job.title,
        description=job.description,
        location=job.location,
        hours_required=job.hours_required,
        hourly_rate=job.hourly_rate,
        total_amount=job.total_amount,
        status=models.JobStatus.PENDING
    )
    db.add(new_offer)
    
    db.commit()
    db.refresh(db_payment)
    return db_payment

@router.get("/dashboard/stats")
def client_stats(db: Session = Depends(get_db), current: models.User = Depends(auth.get_current_client)):
    total = db.query(models.Job).filter(models.Job.client_id == current.id).count()
    completed = db.query(models.Job).filter(
        models.Job.client_id == current.id,
        models.Job.status == models.JobStatus.COMPLETED
    ).count()
    paid = db.query(models.Job).filter(
        models.Job.client_id == current.id,
        models.Job.status == models.JobStatus.PAID
    ).count()
    total_spent = db.query(models.Payment).filter(
        models.Payment.client_id == current.id,
        models.Payment.status == "completed"
    ).all()
    spent = sum(p.amount for p in total_spent) if total_spent else Decimal('0')
    return {
        "total_jobs": total,
        "completed_jobs": completed,
        "paid_jobs": paid,
        "total_spent": spent
    }