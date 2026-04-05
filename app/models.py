from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum, Text, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

class UserType(str, enum.Enum):
    ADMIN = "admin"
    WORKER = "worker"
    CLIENT = "client"

class JobStatus(str, enum.Enum):
    PENDING = "pending"      # worker posted, waiting for client
    ACCEPTED = "accepted"    # client hired
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    PAID = "paid"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(150), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    user_type = Column(Enum(UserType), nullable=False)
    phone = Column(String(15))
    address = Column(Text)
    profile_picture = Column(String(500))
    is_blocked = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Worker specific
    skills = Column(Text)
    hourly_rate = Column(Numeric(10, 2), default=0)
    available_area = Column(String(200))
    is_available = Column(Boolean, default=True)
    rating = Column(Numeric(3, 2), default=0)
    total_hours_worked = Column(Numeric(10, 2), default=0)
    total_earned = Column(Numeric(12, 2), default=0)

    # relationships
    job_offers = relationship("Job", foreign_keys="Job.worker_id", back_populates="worker")
    hires = relationship("Job", foreign_keys="Job.client_id", back_populates="client")
    payments = relationship("Payment", back_populates="client")

class JobCategory(Base):
    __tablename__ = "job_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)

    jobs = relationship("Job", back_populates="category")

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("users.id"), nullable=False)   # who offers the job
    client_id = Column(Integer, ForeignKey("users.id"), nullable=True)    # who hires (initially null)
    category_id = Column(Integer, ForeignKey("job_categories.id"))

    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    location = Column(String(200), nullable=False)   # worker's area

    hours_required = Column(Numeric(10, 2), nullable=False)
    hourly_rate = Column(Numeric(10, 2), nullable=False)
    total_amount = Column(Numeric(12, 2), nullable=False)

    status = Column(Enum(JobStatus), default=JobStatus.PENDING)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    worker = relationship("User", foreign_keys=[worker_id], back_populates="job_offers")
    client = relationship("User", foreign_keys=[client_id], back_populates="hires")
    category = relationship("JobCategory", back_populates="jobs")
    payments = relationship("Payment", back_populates="job")

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    payment_method = Column(String(50))
    transaction_id = Column(String(100), unique=True)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job = relationship("Job", back_populates="payments")
    client = relationship("User", back_populates="payments")