import sys
sys.path.append('..')

from app.db.database import SessionLocal, engine
from app.models.user import User
from app.models.lead import Lead
from app.db.database import Base
from app.core.security import get_password_hash

# Create tables
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Create admin user
admin = User(
    email="admin@company.com",
    name="Admin User",
    hashed_password=get_password_hash("admin123"),
    role="admin",
    is_active=True
)

db.add(admin)
db.commit()

print("Admin user created: admin@company.com / admin123")
