"""
Create admin user script
"""
import sys
from app.database import SessionLocal, init_db
from app.models import User
from app.auth import get_password_hash


def create_admin():
    """Create admin user"""
    print("Creating admin user...")
    
    # Initialize database
    init_db()
    
    db = SessionLocal()
    
    try:
        # Check if admin exists
        existing_admin = db.query(User).filter(User.username == "admin").first()
        if existing_admin:
            print("Admin user already exists!")
            return
        
        # Create admin user
        admin = User(
            username="admin",
            email="admin@socautomation.local",
            hashed_password=get_password_hash("Admin@123456"),
            is_active=True,
            is_admin=True
        )
        
        db.add(admin)
        db.commit()
        
        print("✓ Admin user created successfully!")
        print("\nCredentials:")
        print("  Username: admin")
        print("  Password: Admin@123456")
        print("\n⚠️  Please change the password after first login!")
    
    except Exception as e:
        print(f"Error creating admin user: {str(e)}")
        db.rollback()
    
    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
