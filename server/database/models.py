"""server.database.models

SQLAlchemy models for Warden database
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from pathlib import Path

Base = declarative_base()


class Packet(Base):
    """Network packet captured"""
    __tablename__ = 'packets'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    src_ip = Column(String(45), nullable=False, index=True)  # IPv4/IPv6
    dst_ip = Column(String(45), nullable=False, index=True)
    protocol = Column(String(10), nullable=False, index=True)
    src_port = Column(Integer)
    dst_port = Column(Integer, index=True)
    length = Column(Integer)
    flags = Column(String(50))
    info = Column(Text)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    is_malicious = Column(Boolean, default=False, index=True)
    prediction_score = Column(Float)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'src_ip': self.src_ip,
            'dst_ip': self.dst_ip,
            'protocol': self.protocol,
            'src_port': self.src_port,
            'dst_port': self.dst_port,
            'length': self.length,
            'flags': self.flags,
            'info': self.info,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'is_malicious': self.is_malicious,
            'prediction_score': self.prediction_score
        }


class Alert(Base):
    """Security alert"""
    __tablename__ = 'alerts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    source_ip = Column(String(45), nullable=False, index=True)
    dest_ip = Column(String(45))
    description = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False, index=True)  # low, medium, high, critical
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    resolved = Column(Boolean, default=False, index=True)
    action_taken = Column(String(100))  # blocked, logged, notified
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'source_ip': self.source_ip,
            'dest_ip': self.dest_ip,
            'description': self.description,
            'severity': self.severity,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'resolved': self.resolved,
            'action_taken': self.action_taken
        }


class User(Base):
    """User account"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    def to_dict(self):
        """Convert to dictionary (without password)"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_active': self.is_active,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }


class BlockedIP(Base):
    """Blocked IP address"""
    __tablename__ = 'blocked_ips'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    ip_address = Column(String(45), unique=True, nullable=False, index=True)
    reason = Column(Text)
    blocked_at = Column(DateTime, default=datetime.utcnow, index=True)
    expires_at = Column(DateTime)
    is_active = Column(Boolean, default=True, index=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'ip_address': self.ip_address,
            'reason': self.reason,
            'blocked_at': self.blocked_at.isoformat() if self.blocked_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_active': self.is_active
        }


# Database engine and session
def get_database_engine(db_path: str = None):
    """Create database engine"""
    if db_path is None:
        # Default path
        db_dir = Path(__file__).parent.parent / 'database'
        db_dir.mkdir(exist_ok=True)
        db_path = db_dir / 'warden.db'
    
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    Base.metadata.create_all(engine)
    return engine


def get_session(engine=None):
    """Get database session"""
    if engine is None:
        engine = get_database_engine()
    
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal()


# Dependency for FastAPI
def get_db():
    """FastAPI dependency for database session"""
    db = get_session()
    try:
        yield db
    finally:
        db.close()
