"""Stock Movement Model"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class StockMovement(Base):
    """Stock movement log"""
    __tablename__ = 'stock_movements'
    
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Movement details
    movement_type = Column(String(20), nullable=False)  # in, out, adjustment, return, damaged, expired
    quantity = Column(Float, nullable=False)
    previous_quantity = Column(Float, nullable=False)
    new_quantity = Column(Float, nullable=False)
    
    # Reference
    reference_type = Column(String(50))  # sale, purchase, adjustment, return
    reference_id = Column(Integer)
    
    reason = Column(Text)
    movement_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    product = relationship('Product', back_populates='stock_movements')
    user = relationship('User')
    
    def __repr__(self):
        return f'<StockMovement {self.movement_type} - {self.quantity}>'
