"""Supplier Model"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Supplier(Base):
    """Supplier model"""
    __tablename__ = 'suppliers'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, index=True)
    company_name = Column(String(200))
    contact_person = Column(String(100))
    phone = Column(String(20), index=True)
    email = Column(String(100))
    address = Column(Text)
    tax_number = Column(String(20))
    tax_office = Column(String(100))
    
    # Financial
    debt_balance = Column(Float, default=0.0)  # Tedarikçiye borç
    
    # Status
    is_active = Column(Boolean, default=True)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    products = relationship('Product', back_populates='supplier')
    purchase_orders = relationship('PurchaseOrder', back_populates='supplier')
    
    def __repr__(self):
        return f'<Supplier {self.name}>'
