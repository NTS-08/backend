import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import engine, Base
from app.models.user import User
from app.models.lead import Lead
import bcrypt

def init_database():
    """Initialize database tables and create default admin user"""
    
    print("🔧 Creating database tables...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database tables created successfully!")
    print("\nTables created:")
    print("  - users")
    print("  - leads")
    
    # Create default admin user
    from app.db.database import SessionLocal
    db = SessionLocal()
    
    try:
        # Check if admin already exists
        existing_admin = db.query(User).filter(User.email == "admin@gainhub.com").first()
        
        if not existing_admin:
            print("\n👤 Creating default admin user...")
            
            # Hash password directly with bcrypt
            password = "admin123".encode('utf-8')
            hashed = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')
            
            admin = User(
                email="admin@gainhub.com",
                name="Admin User",
                hashed_password=hashed,
                role="admin",
                is_active=True
            )
            db.add(admin)
            db.commit()
            
            print("✅ Admin user created!")
            print("\n📧 Login Credentials:")
            print("   Email: admin@gainhub.com")
            print("   Password: admin123")
            print("\n⚠️  IMPORTANT: Change this password after first login!")
        else:
            print("\n✅ Admin user already exists")
            print("   Email: admin@gainhub.com")
    
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()
    
    print("\n🎉 Database initialization complete!")

if __name__ == "__main__":
    print("=" * 60)
    print("GainHub Chatbot - Database Initialization")
    print("=" * 60)
    init_database()
