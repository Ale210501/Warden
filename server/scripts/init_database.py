"""Initialize Warden Database

Creates database schema and default admin user
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent))

from server.database import get_database_engine, get_session, User, Base
from server.api.auth import get_password_hash
from datetime import datetime


def init_database():
    """Initialize database and create tables"""
    print("Initializing Warden database...")
    
    # Create database engine
    db_path = Path(__file__).parent.parent / 'database' / 'warden.db'
    engine = get_database_engine(db_path)
    
    # Create all tables
    Base.metadata.create_all(engine)
    print(f"✓ Database created: {db_path}")
    
    # Create session
    db = get_session(engine)
    
    # Check if admin user exists
    admin = db.query(User).filter(User.username == 'admin').first()
    if admin:
        print("✓ Admin user already exists")
    else:
        # Create default admin user
        admin = User(
            username='admin',
            email='admin@warden.local',
            hashed_password=get_password_hash('admin123'),
            is_active=True,
            is_admin=True,
            created_at=datetime.utcnow()
        )
        db.add(admin)
        db.commit()
        print("✓ Admin user created (username: admin, password: admin123)")
    
    db.close()
    print("\n✓ Database initialization complete!")
    print(f"\nDatabase location: {db_path}")
    print("Admin credentials: admin / admin123")


if __name__ == "__main__":
    init_database()
