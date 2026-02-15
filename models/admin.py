"""
Administrative staff ORM model
"""
from sqlalchemy import Column, Integer, String
from .base import Base

class AdminStaff(Base):
    """AdminStaff entity representing administrative personnel"""
    __tablename__ = 'adminstaff'
    
    admin_id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20))
    role = Column(String(100), default='staff')
    
    def __repr__(self):
        return f"<AdminStaff(id={self.admin_id}, name='{self.first_name} {self.last_name}', role='{self.role}')>"

