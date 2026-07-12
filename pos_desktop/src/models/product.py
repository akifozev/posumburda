"""Product, Category and Brand Models"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Category(Base):
    """Product category"""
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    parent_id = Column(Integer, ForeignKey('categories.id'), nullable=True)
    description = Column(Text)
    vat_rate = Column(Float, default=18.0)  # KDV oranı
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    parent = relationship('Category', remote_side=[id], backref='subcategories')
    products = relationship('Product', back_populates='category')
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Brand(Base):
    """Product brand"""
    __tablename__ = 'brands'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    products = relationship('Product', back_populates='brand')
    
    def __repr__(self):
        return f'<Brand {self.name}>'


class Product(Base):
    """Product model"""
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, index=True)
    barcode = Column(String(50), unique=True, nullable=False, index=True)
    stock_code = Column(String(50), unique=True, index=True)
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    brand_id = Column(Integer, ForeignKey('brands.id'), nullable=True)
    supplier_id = Column(Integer, ForeignKey('suppliers.id'), nullable=True)
    
    # Pricing
    purchase_price = Column(Float, default=0.0)  # Alış fiyatı
    sale_price = Column(Float, nullable=False)  # Satış fiyatı
    vat_rate = Column(Float, default=18.0)  # KDV oranı
    
    # Stock
    unit_type = Column(String(20), default='piece')  # piece, kg, liter
    stock_quantity = Column(Float, default=0.0)
    critical_stock_level = Column(Float, default=10.0)
    shelf_number = Column(String(20))
    
    # Additional info
    description = Column(Text)
    image_path = Column(String(255))
    expiry_date = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    category = relationship('Category', back_populates='products')
    brand = relationship('Brand', back_populates='products')
    supplier = relationship('Supplier', back_populates='products')
    sale_items = relationship('SaleItem', back_populates='product')
    stock_movements = relationship('StockMovement', back_populates='product')
    
    @property
    def is_critical_stock(self):
        """Check if stock is below critical level"""
        return self.stock_quantity <= self.critical_stock_level
    
    @property
    def is_out_of_stock(self):
        """Check if product is out of stock"""
        return self.stock_quantity <= 0
    
    def __repr__(self):
        return f'<Product {self.name}>'
