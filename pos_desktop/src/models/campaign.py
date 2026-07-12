"""Campaign Model"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON
from datetime import datetime
from .database import Base


class Campaign(Base):
    """Marketing campaign"""
    __tablename__ = 'campaigns'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    campaign_type = Column(String(30), nullable=False)  # percent_discount, fixed_discount, buy_x_get_y, second_half, coupon
    
    # Discount details
    discount_percent = Column(Float, default=0.0)
    discount_amount = Column(Float, default=0.0)
    
    # Buy X Get Y details (2 al 1 öde gibi)
    buy_quantity = Column(Integer, default=0)
    get_quantity = Column(Integer, default=0)
    
    # Applicable products (JSON array of product IDs or category IDs)
    applicable_products = Column(JSON)  # [1, 2, 3] or ["all"]
    applicable_categories = Column(JSON)
    
    # Minimum requirements
    min_purchase_amount = Column(Float, default=0.0)
    min_quantity = Column(Integer, default=0)
    
    # Coupon code
    coupon_code = Column(String(50), unique=True, nullable=True)
    usage_limit = Column(Integer, default=0)  # 0 = unlimited
    used_count = Column(Integer, default=0)
    
    # Validity
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=0)  # Higher priority applied first
    
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def is_valid(self):
        """Check if campaign is currently valid"""
        now = datetime.utcnow()
        return (self.is_active and 
                self.start_date <= now <= self.end_date and
                (self.usage_limit == 0 or self.used_count < self.usage_limit))
    
    def __repr__(self):
        return f'<Campaign {self.name}>'
