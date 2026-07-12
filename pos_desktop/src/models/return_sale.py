"""Return/Refund Models"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Return(Base):
    """Product return/refund"""
    __tablename__ = 'returns'
    
    id = Column(Integer, primary_key=True)
    return_number = Column(String(50), unique=True, nullable=False, index=True)
    original_sale_id = Column(Integer, ForeignKey('sales.id'), nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)
    cashier_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Return details
    total_amount = Column(Float, nullable=False)
    refund_method = Column(String(20), nullable=False)  # cash, card, credit
    reason = Column(Text)
    
    # Status
    status = Column(String(20), default='completed')  # completed, cancelled
    return_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    original_sale = relationship('Sale', back_populates='returns')
    customer = relationship('Customer')
    cashier = relationship('User')
    items = relationship('ReturnItem', back_populates='return_record', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Return {self.return_number}>'


class ReturnItem(Base):
    """Individual item in a return"""
    __tablename__ = 'return_items'
    
    id = Column(Integer, primary_key=True)
    return_id = Column(Integer, ForeignKey('returns.id'), nullable=False)
    sale_item_id = Column(Integer, ForeignKey('sale_items.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    
    # Item details
    product_name = Column(String(200), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    line_total = Column(Float, nullable=False)
    
    reason = Column(Text)
    
    # Relationships
    return_record = relationship('Return', back_populates='items')
    sale_item = relationship('SaleItem')
    product = relationship('Product')
    
    def __repr__(self):
        return f'<ReturnItem {self.product_name} x {self.quantity}>'
