"""
Facility-related ORM models (Rooms and Equipment)
"""
from sqlalchemy import Column, Integer, String, Date, Text, Boolean, TIMESTAMP, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base

class Room(Base):
    """Room entity representing training and class spaces"""
    __tablename__ = 'room'
    
    room_id = Column(Integer, primary_key=True, autoincrement=True)
    room_name = Column(String(100), nullable=False)
    capacity = Column(Integer, nullable=False)
    room_type = Column(String(50))
    is_available = Column(Boolean, default=True)
    
    # Relationships
    equipment = relationship('Equipment', back_populates='room')
    group_classes = relationship('GroupClass', back_populates='room')
    pt_sessions = relationship('PersonalTrainingSession', back_populates='room')
    
    def __repr__(self):
        return f"<Room(id={self.room_id}, name='{self.room_name}', capacity={self.capacity})>"


class Equipment(Base):
    """Equipment entity for gym equipment tracking"""
    __tablename__ = 'equipment'
    
    equipment_id = Column(Integer, primary_key=True, autoincrement=True)
    equipment_name = Column(String(100), nullable=False)
    room_id = Column(Integer, ForeignKey('room.room_id', ondelete='SET NULL'))
    purchase_date = Column(Date)
    last_maintenance_date = Column(Date)
    status = Column(String(50), default='operational')
    
    # Relationships
    room = relationship('Room', back_populates='equipment')
    maintenance_records = relationship('EquipmentMaintenance', back_populates='equipment', cascade='all, delete-orphan')
    
    __table_args__ = (
        CheckConstraint("status IN ('operational', 'under_maintenance', 'out_of_service')", name='check_equipment_status'),
    )
    
    def __repr__(self):
        return f"<Equipment(id={self.equipment_id}, name='{self.equipment_name}', status='{self.status}')>"


class EquipmentMaintenance(Base):
    """EquipmentMaintenance entity for tracking maintenance issues"""
    __tablename__ = 'equipmentmaintenance'
    
    maintenance_id = Column(Integer, primary_key=True, autoincrement=True)
    equipment_id = Column(Integer, ForeignKey('equipment.equipment_id', ondelete='CASCADE'), nullable=False)
    reported_by = Column(Integer, ForeignKey('adminstaff.admin_id'))
    issue_description = Column(Text, nullable=False)
    reported_date = Column(TIMESTAMP, server_default=func.current_timestamp())
    resolved_date = Column(TIMESTAMP)
    maintenance_status = Column(String(50), default='pending')
    resolution_notes = Column(Text)
    
    # Relationships
    equipment = relationship('Equipment', back_populates='maintenance_records')
    
    __table_args__ = (
        CheckConstraint("maintenance_status IN ('pending', 'in_progress', 'completed')", name='check_maintenance_status'),
    )
    
    def __repr__(self):
        return f"<EquipmentMaintenance(id={self.maintenance_id}, equipment_id={self.equipment_id}, status='{self.maintenance_status}')>"

