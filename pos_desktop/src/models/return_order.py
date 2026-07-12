"""Return Order Model"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class ReturnOrder(Base):
    """Return order model"""
    __tablename__ = 'return_orders'
    
    id = Column(Integer, primary_key=True)
    return_number = Column(String(50), unique=True, nullable=False, index=True)
    sale_id = Column(Integer, ForeignKey('sales.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    return_type = Column(Enum('refund', 'exchange', name='return_type'), default='refund')
    total_amount = Column(Float, default=0)
    reason = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    
    # Relationships
    sale = relationship('Sale', backref='returns')
    user = relationship('User', backref='returns')
    items = relationship('ReturnItem', back_populates='return_order', cascade='all, delete-orphan')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.return_number:
            self.return_number = self.generate_return_number()
    
    @staticmethod
    def generate_return_number():
        """Generate unique return number"""
        from .database import db
        session = db.get_session()
        try:
            count = session.query(ReturnOrder).count()
            return f'RET{datetime.now().strftime("%Y%m%d")}{count+1:04d}'
        finally:
            session.close()


class ReturnItem(Base):
    """Return order item model"""
    __tablename__ = 'return_items'
    
    id = Column(Integer, primary_key=True)
    return_order_id = Column(Integer, ForeignKey('return_orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    
    # Relationships
    return_order = relationship('ReturnOrder', back_populates='items')
    product = relationship('Product')
