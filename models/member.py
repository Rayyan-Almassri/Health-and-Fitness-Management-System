"""
Member-related ORM models
"""
from sqlalchemy import Column, Integer, String, Date, Text, TIMESTAMP, DECIMAL, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base

class Member(Base):
    """Member entity representing gym members"""
    __tablename__ = 'member'
    
    member_id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date)
    gender = Column(String(20))
    phone = Column(String(20))
    address = Column(Text)
    registration_date = Column(TIMESTAMP, server_default=func.current_timestamp())
    membership_status = Column(String(20), default='active')
    
    # Relationships
    fitness_goals = relationship('FitnessGoal', back_populates='member', cascade='all, delete-orphan')
    health_metrics = relationship('HealthMetric', back_populates='member', cascade='all, delete-orphan')
    pt_sessions = relationship('PersonalTrainingSession', back_populates='member', cascade='all, delete-orphan')
    class_registrations = relationship('ClassRegistration', back_populates='member', cascade='all, delete-orphan')
    bills = relationship('Bill', back_populates='member', cascade='all, delete-orphan')
    
    __table_args__ = (
        CheckConstraint("membership_status IN ('active', 'suspended', 'cancelled')", name='check_membership_status'),
    )
    
    def __repr__(self):
        return f"<Member(id={self.member_id}, name='{self.first_name} {self.last_name}', email='{self.email}')>"


class FitnessGoal(Base):
    """FitnessGoal entity for tracking member goals"""
    __tablename__ = 'fitnessgoal'
    
    goal_id = Column(Integer, primary_key=True, autoincrement=True)
    member_id = Column(Integer, ForeignKey('member.member_id', ondelete='CASCADE'), nullable=False)
    goal_type = Column(String(100), nullable=False)
    target_value = Column(DECIMAL(10, 2))
    current_value = Column(DECIMAL(10, 2))
    target_date = Column(Date)
    created_date = Column(TIMESTAMP, server_default=func.current_timestamp())
    status = Column(String(20), default='active')
    
    # Relationships
    member = relationship('Member', back_populates='fitness_goals')
    
    __table_args__ = (
        CheckConstraint("status IN ('active', 'achieved', 'abandoned')", name='check_goal_status'),
    )
    
    def __repr__(self):
        return f"<FitnessGoal(id={self.goal_id}, type='{self.goal_type}', status='{self.status}')>"


class HealthMetric(Base):
    """HealthMetric entity for historical health data tracking"""
    __tablename__ = 'healthmetric'
    
    metric_id = Column(Integer, primary_key=True, autoincrement=True)
    member_id = Column(Integer, ForeignKey('member.member_id', ondelete='CASCADE'), nullable=False)
    recorded_date = Column(TIMESTAMP, server_default=func.current_timestamp())
    weight = Column(DECIMAL(5, 2))
    height = Column(DECIMAL(5, 2))
    body_fat_percentage = Column(DECIMAL(5, 2))
    heart_rate = Column(Integer)
    blood_pressure = Column(String(20))
    notes = Column(Text)
    
    # Relationships
    member = relationship('Member', back_populates='health_metrics')
    
    def __repr__(self):
        return f"<HealthMetric(id={self.metric_id}, member_id={self.member_id}, date={self.recorded_date})>"

