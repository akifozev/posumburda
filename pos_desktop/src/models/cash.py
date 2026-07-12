"""Cash Session and Transaction Models"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class CashSession(Base):
    """Cash register session"""
    __tablename__ = 'cash_sessions'
    
    id = Column(Integer, primary_key=True)
    session_number = Column(String(50), unique=True, nullable=False, index=True)
    cashier_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Opening
    opening_balance = Column(Float, nullable=False)
    opening_time = Column(DateTime, default=datetime.utcnow, index=True)
    opening_notes = Column(Text)
    
    # Closing
    expected_balance = Column(Float, default=0.0)
    actual_balance = Column(Float, default=0.0)
    difference = Column(Float, default=0.0)
    closing_time = Column(DateTime, nullable=True)
    closing_notes = Column(Text)
    
    # Status
    status = Column(String(20), default='open')  # open, closed
    
    # Relationships
    cashier = relationship('User')
    sales = relationship('Sale', back_populates='cash_session')
    transactions = relationship('CashTransaction', back_populates='cash_session', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<CashSession {self.session_number}>'


class CashTransaction(Base):
    """Cash in/out transaction"""
    __tablename__ = 'cash_transactions'
    
    id = Column(Integer, primary_key=True)
    cash_session_id = Column(Integer, ForeignKey('cash_sessions.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Transaction details
    transaction_type = Column(String(20), nullable=False)  # in, out
    amount = Column(Float, nullable=False)
    reason = Column(Text, nullable=False)
    
    transaction_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    cash_session = relationship('CashSession', back_populates='transactions')
    user = relationship('User')
    
    def __repr__(self):
        return f'<CashTransaction {self.transaction_type} - {self.amount}>'
