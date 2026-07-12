"""Purchase Order Models"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class PurchaseOrder(Base):
    """Purchase order from supplier"""
    __tablename__ = 'purchase_orders'
    
    id = Column(Integer, primary_key=True)
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    supplier_id = Column(Integer, ForeignKey('suppliers.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Totals
    total_amount = Column(Float, default=0.0)
    paid_amount = Column(Float, default=0.0)
    
    # Status
    status = Column(String(20), default='pending')  # pending, received, partial, cancelled
    order_date = Column(DateTime, default=datetime.utcnow, index=True)
    expected_date = Column(DateTime, nullable=True)
    received_date = Column(DateTime, nullable=True)
    
    notes = Column(Text)
    
    # Relationships
    supplier = relationship('Supplier', back_populates='purchase_orders')
    user = relationship('User')
    items = relationship('PurchaseOrderItem', back_populates='purchase_order', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<PurchaseOrder {self.order_number}>'


class PurchaseOrderItem(Base):
    """Individual item in purchase order"""
    __tablename__ = 'purchase_order_items'
    
    id = Column(Integer, primary_key=True)
    purchase_order_id = Column(Integer, ForeignKey('purchase_orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    
    # Item details
    product_name = Column(String(200), nullable=False)
    ordered_quantity = Column(Float, nullable=False)
    received_quantity = Column(Float, default=0.0)
    unit_price = Column(Float, nullable=False)
    line_total = Column(Float, nullable=False)
    
    # Relationships
    purchase_order = relationship('PurchaseOrder', back_populates='items')
    product = relationship('Product')
    
    def __repr__(self):
        return f'<PurchaseOrderItem {self.product_name} x {self.ordered_quantity}>'
