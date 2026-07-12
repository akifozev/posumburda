"""Customer Model"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Date, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Customer(Base):
    """Customer model"""
    __tablename__ = 'customers'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, index=True)
    phone = Column(String(20), unique=True, index=True)
    email = Column(String(100))
    address = Column(Text)
    tax_number = Column(String(20))
    tax_office = Column(String(100))
    
    # Loyalty program
    points_balance = Column(Float, default=0.0)
    total_spent = Column(Float, default=0.0)
    credit_limit = Column(Float, default=0.0)  # Veresiye limiti
    credit_balance = Column(Float, default=0.0)  # Mevcut borç
    
    # Personal info
    birth_date = Column(Date, nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_blacklisted = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    sales = relationship('Sale', back_populates='customer')
    credit_transactions = relationship('CreditTransaction', back_populates='customer')
    
    @property
    def remaining_credit(self):
        """Calculate remaining credit limit"""
        return self.credit_limit - self.credit_balance
    
    def __repr__(self):
        return f'<Customer {self.name}>'
