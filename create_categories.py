import sys, os
sys.path.append(os.path.dirname(__file__))
from app.database import SessionLocal
from app.models import JobCategory

db = SessionLocal()
cats = ["Plumbing","Electrical","Carpentry","Painting","Cleaning","Gardening","Masonry","HVAC","Roofing","Moving"]
for name in cats:
    if not db.query(JobCategory).filter(JobCategory.name == name).first():
        db.add(JobCategory(name=name, description=f"{name} services"))
db.commit()
db.close()
print("Categories added")