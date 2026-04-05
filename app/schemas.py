from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional, List
from decimal import Decimal
from enum import Enum

class UserType(str, Enum):
    ADMIN = "admin"
    WORKER = "worker"
    CLIENT = "client"

class JobStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    PAID = "paid"

# User schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=150)
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    user_type: UserType
    phone: Optional[str] = Field(None, max_length=15)
    address: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    skills: Optional[str] = None
    hourly_rate: Optional[Decimal] = None
    available_area: Optional[str] = None
    is_available: Optional[bool] = None

class UserResponse(UserBase):
    id: int
    is_blocked: bool
    is_active: bool
    created_at: datetime
    skills: Optional[str] = None
    hourly_rate: Optional[Decimal] = None
    available_area: Optional[str] = None
    is_available: Optional[bool] = None
    rating: Optional[Decimal] = None
    total_hours_worked: Optional[Decimal] = None
    total_earned: Optional[Decimal] = None

    class Config:
        from_attributes = True

# Category schemas
class JobCategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None

class JobCategoryCreate(JobCategoryBase):
    pass

class JobCategoryResponse(JobCategoryBase):
    id: int

    class Config:
        from_attributes = True

# Job schemas (worker posts a job offer)
class JobBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1)
    location: str = Field(..., min_length=1, max_length=200)
    hours_required: Decimal = Field(..., gt=0)
    hourly_rate: Decimal = Field(..., gt=0)
    category_id: int

class JobCreate(JobBase):
    pass

class JobUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    hours_required: Optional[Decimal] = None
    hourly_rate: Optional[Decimal] = None
    status: Optional[JobStatus] = None

class JobResponse(JobBase):
    id: int
    worker_id: int
    client_id: Optional[int] = None
    total_amount: Decimal
    status: JobStatus
    created_at: datetime
    updated_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    worker: Optional[UserResponse] = None
    client: Optional[UserResponse] = None
    category: Optional[JobCategoryResponse] = None

    class Config:
        from_attributes = True

# Payment schemas
class PaymentBase(BaseModel):
    job_id: int
    amount: Decimal = Field(..., gt=0)
    payment_method: str = Field(..., min_length=1, max_length=50)
    transaction_id: str = Field(..., min_length=1, max_length=100)

class PaymentCreate(PaymentBase):
    pass

class PaymentResponse(PaymentBase):
    id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

# Token
class Token(BaseModel):
    access_token: str
    token_type: str
    user_type: UserType
    user_id: int

class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None
    user_type: Optional[UserType] = None