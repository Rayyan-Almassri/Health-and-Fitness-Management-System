"""
Session and class-related ORM models
"""
from sqlalchemy import Column, Integer, String, Date, TIME, Text, TIMESTAMP, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base

class PersonalTrainingSession(Base):
    """PersonalTrainingSession entity for one-on-one training"""
    __tablename__ = 'personaltrainingsession'
    
    session_id = Column(Integer, primary_key=True, autoincrement=True)
    member_id = Column(Integer, ForeignKey('member.member_id', ondelete='CASCADE'), nullable=False)
    trainer_id = Column(Integer, ForeignKey('trainer.trainer_id', ondelete='CASCADE'), nullable=False)
    room_id = Column(Integer, ForeignKey('room.room_id', ondelete='SET NULL'))
    session_date = Column(Date, nullable=False)
    start_time = Column(TIME, nullable=False)
    end_time = Column(TIME, nullable=False)
    status = Column(String(20), default='scheduled')
    notes = Column(Text)
    
    # Relationships
    member = relationship('Member', back_populates='pt_sessions')
    trainer = relationship('Trainer', back_populates='pt_sessions')
    room = relationship('Room', back_populates='pt_sessions')
    
    __table_args__ = (
        CheckConstraint('end_time > start_time', name='check_session_time'),
        CheckConstraint("status IN ('scheduled', 'completed', 'cancelled')", name='check_session_status'),
    )
    
    def __repr__(self):
        return f"<PersonalTrainingSession(id={self.session_id}, member_id={self.member_id}, date={self.session_date})>"


class GroupClass(Base):
    """GroupClass entity for group fitness classes"""
    __tablename__ = 'groupclass'
    
    class_id = Column(Integer, primary_key=True, autoincrement=True)
    class_name = Column(String(100), nullable=False)
    description = Column(Text)
    trainer_id = Column(Integer, ForeignKey('trainer.trainer_id', ondelete='SET NULL'))
    room_id = Column(Integer, ForeignKey('room.room_id', ondelete='SET NULL'))
    class_date = Column(Date, nullable=False)
    start_time = Column(TIME, nullable=False)
    end_time = Column(TIME, nullable=False)
    capacity = Column(Integer, nullable=False)
    current_enrollment = Column(Integer, default=0)
    status = Column(String(20), default='scheduled')
    
    # Relationships
    trainer = relationship('Trainer', back_populates='group_classes')
    room = relationship('Room', back_populates='group_classes')
    registrations = relationship('ClassRegistration', back_populates='group_class', cascade='all, delete-orphan')
    
    __table_args__ = (
        CheckConstraint('end_time > start_time', name='check_class_time'),
        CheckConstraint('current_enrollment <= capacity', name='check_enrollment'),
        CheckConstraint("status IN ('scheduled', 'completed', 'cancelled')", name='check_class_status'),
    )
    
    def __repr__(self):
        return f"<GroupClass(id={self.class_id}, name='{self.class_name}', date={self.class_date})>"


class ClassRegistration(Base):
    """ClassRegistration entity for member enrollment in group classes"""
    __tablename__ = 'classregistration'
    
    registration_id = Column(Integer, primary_key=True, autoincrement=True)
    member_id = Column(Integer, ForeignKey('member.member_id', ondelete='CASCADE'), nullable=False)
    class_id = Column(Integer, ForeignKey('groupclass.class_id', ondelete='CASCADE'), nullable=False)
    registration_date = Column(TIMESTAMP, server_default=func.current_timestamp())
    attendance_status = Column(String(20), default='registered')
    
    # Relationships
    member = relationship('Member', back_populates='class_registrations')
    group_class = relationship('GroupClass', back_populates='registrations')
    
    __table_args__ = (
        UniqueConstraint('member_id', 'class_id', name='unique_member_class'),
        CheckConstraint("attendance_status IN ('registered', 'attended', 'missed', 'cancelled')", name='check_attendance_status'),
    )
    
    def __repr__(self):
        return f"<ClassRegistration(id={self.registration_id}, member_id={self.member_id}, class_id={self.class_id})>"

