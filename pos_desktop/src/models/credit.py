"""Credit Transaction Model"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class CreditTransaction(Base):
    """Customer credit/debt transaction"""
    __tablename__ = 'credit_transactions'
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False)
    sale_id = Column(Integer, ForeignKey('sales.id'), nullable=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Transaction details
    transaction_type = Column(String(20), nullable=False)  # debt, payment
    amount = Column(Float, nullable=False)
    previous_balance = Column(Float, nullable=False)
    new_balance = Column(Float, nullable=False)
    
    # Payment details
    payment_method = Column(String(20))  # cash, card, bank_transfer
    
    notes = Column(Text)
    transaction_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    customer = relationship('Customer', back_populates='credit_transactions')
    sale = relationship('Sale')
    user = relationship('User')
    
    def __repr__(self):
        return f'<CreditTransaction {self.transaction_type} - {self.amount}>'
