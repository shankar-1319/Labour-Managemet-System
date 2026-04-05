import sys, os
sys.path.append(os.path.dirname(__file__))
from app.database import SessionLocal
from app.models import User, UserType
from app.auth import get_password_hash

db = SessionLocal()
if not db.query(User).filter(User.username == "admin").first():
    admin = User(
        username="admin",
        email="admin@example.com",
        hashed_password=get_password_hash("admin123"),
        full_name="Super Admin",
        user_type=UserType.ADMIN,
        is_active=True
    )
    db.add(admin)
    db.commit()
    print("Admin created: admin / admin123")
else:
    print("Admin already exists")
db.close()