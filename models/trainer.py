"""
Trainer-related ORM models
"""
from sqlalchemy import Column, Integer, String, Date, TIME, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from .base import Base

class Trainer(Base):
    """Trainer entity representing gym trainers"""
    __tablename__ = 'trainer'
    
    trainer_id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20))
    specialization = Column(String(255))
    certification = Column(String(255))
    hire_date = Column(Date, server_default='CURRENT_DATE')
    
    # Relationships
    availabilities = relationship('TrainerAvailability', back_populates='trainer', cascade='all, delete-orphan')
    pt_sessions = relationship('PersonalTrainingSession', back_populates='trainer')
    group_classes = relationship('GroupClass', back_populates='trainer')
    
    def __repr__(self):
        return f"<Trainer(id={self.trainer_id}, name='{self.first_name} {self.last_name}', spec='{self.specialization}')>"


class TrainerAvailability(Base):
    """TrainerAvailability entity for managing trainer schedules"""
    __tablename__ = 'traineravailability'
    
    availability_id = Column(Integer, primary_key=True, autoincrement=True)
    trainer_id = Column(Integer, ForeignKey('trainer.trainer_id', ondelete='CASCADE'), nullable=False)
    day_of_week = Column(String(20))
    start_time = Column(TIME, nullable=False)
    end_time = Column(TIME, nullable=False)
    available_date = Column(Date)
    
    # Relationships
    trainer = relationship('Trainer', back_populates='availabilities')
    
    __table_args__ = (
        CheckConstraint('end_time > start_time', name='check_time_order'),
    )
    
    def __repr__(self):
        return f"<TrainerAvailability(id={self.availability_id}, trainer_id={self.trainer_id}, date={self.available_date})>"

