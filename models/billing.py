"""
Billing and payment-related ORM models
"""
from sqlalchemy import Column, Integer, String, Date, DECIMAL, TIMESTAMP, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base

class Bill(Base):
    """Bill entity for member invoices"""
    __tablename__ = 'bill'
    
    bill_id = Column(Integer, primary_key=True, autoincrement=True)
    member_id = Column(Integer, ForeignKey('member.member_id', ondelete='CASCADE'), nullable=False)
    bill_date = Column(TIMESTAMP, server_default=func.current_timestamp())
    total_amount = Column(DECIMAL(10, 2), default=0.00)
    payment_status = Column(String(20), default='pending')
    
    # Relationships
    member = relationship('Member', back_populates='bills')
    line_items = relationship('BillLineItem', back_populates='bill', cascade='all, delete-orphan')
    payments = relationship('Payment', back_populates='bill', cascade='all, delete-orphan')
    
    __table_args__ = (
        CheckConstraint("payment_status IN ('pending', 'paid', 'overdue', 'cancelled')", name='check_payment_status'),
    )
    
    def __repr__(self):
        return f"<Bill(id={self.bill_id}, member_id={self.member_id}, total={self.total_amount}, status='{self.payment_status}')>"


class BillLineItem(Base):
    """BillLineItem entity for itemized charges"""
    __tablename__ = 'billlineitem'
    
    line_item_id = Column(Integer, primary_key=True, autoincrement=True)
    bill_id = Column(Integer, ForeignKey('bill.bill_id', ondelete='CASCADE'), nullable=False)
    description = Column(String(255), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    item_date = Column(Date, server_default='CURRENT_DATE')
    
    # Relationships
    bill = relationship('Bill', back_populates='line_items')
    
    def __repr__(self):
        return f"<BillLineItem(id={self.line_item_id}, bill_id={self.bill_id}, amount={self.amount})>"


class Payment(Base):
    """Payment entity for recording bill payments"""
    __tablename__ = 'payment'
    
    payment_id = Column(Integer, primary_key=True, autoincrement=True)
    bill_id = Column(Integer, ForeignKey('bill.bill_id', ondelete='CASCADE'), nullable=False)
    payment_date = Column(TIMESTAMP, server_default=func.current_timestamp())
    amount = Column(DECIMAL(10, 2), nullable=False)
    payment_method = Column(String(50), nullable=False)
    transaction_reference = Column(String(100))
    
    # Relationships
    bill = relationship('Bill', back_populates='payments')
    
    __table_args__ = (
        CheckConstraint("payment_method IN ('cash', 'credit_card', 'debit_card', 'bank_transfer', 'online')", name='check_payment_method'),
    )
    
    def __repr__(self):
        return f"<Payment(id={self.payment_id}, bill_id={self.bill_id}, amount={self.amount})>"

