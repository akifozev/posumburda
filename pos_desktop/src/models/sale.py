"""Sale, SaleItem, Payment and PendingSale Models"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Sale(Base):
    """Sale transaction"""
    __tablename__ = 'sales'
    
    id = Column(Integer, primary_key=True)
    sale_number = Column(String(50), unique=True, nullable=False, index=True)
    cashier_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)
    cash_session_id = Column(Integer, ForeignKey('cash_sessions.id'), nullable=True)
    
    # Totals
    subtotal = Column(Float, default=0.0)  # Ara toplam (KDV hariç)
    vat_total = Column(Float, default=0.0)  # Toplam KDV
    discount_amount = Column(Float, default=0.0)  # İndirim tutarı
    discount_percent = Column(Float, default=0.0)  # İndirim yüzdesi
    total_amount = Column(Float, nullable=False)  # Genel toplam
    
    # Payment info
    paid_amount = Column(Float, default=0.0)
    change_amount = Column(Float, default=0.0)
    
    # Status
    status = Column(String(20), default='completed')  # completed, cancelled, returned
    notes = Column(Text)
    sale_date = Column(DateTime, default=datetime.utcnow, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    cashier = relationship('User', back_populates='sales')
    customer = relationship('Customer', back_populates='sales')
    cash_session = relationship('CashSession', back_populates='sales')
    items = relationship('SaleItem', back_populates='sale', cascade='all, delete-orphan')
    payments = relationship('Payment', back_populates='sale', cascade='all, delete-orphan')
    returns = relationship('Return', back_populates='original_sale')
    
    def __repr__(self):
        return f'<Sale {self.sale_number}>'


class SaleItem(Base):
    """Individual item in a sale"""
    __tablename__ = 'sale_items'
    
    id = Column(Integer, primary_key=True)
    sale_id = Column(Integer, ForeignKey('sales.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    
    # Item details
    product_name = Column(String(200), nullable=False)
    barcode = Column(String(50))
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    vat_rate = Column(Float, default=18.0)
    discount_amount = Column(Float, default=0.0)
    discount_percent = Column(Float, default=0.0)
    line_total = Column(Float, nullable=False)  # quantity * (unit_price - discount)
    
    # Campaign info
    campaign_id = Column(Integer, ForeignKey('campaigns.id'), nullable=True)
    campaign_applied = Column(String(200))  # Uygulanan kampanya açıklaması
    
    notes = Column(Text)
    
    # Relationships
    sale = relationship('Sale', back_populates='items')
    product = relationship('Product', back_populates='sale_items')
    campaign = relationship('Campaign')
    
    def __repr__(self):
        return f'<SaleItem {self.product_name} x {self.quantity}>'


class Payment(Base):
    """Payment record for a sale"""
    __tablename__ = 'payments'
    
    id = Column(Integer, primary_key=True)
    sale_id = Column(Integer, ForeignKey('sales.id'), nullable=False)
    
    # Payment details
    payment_method = Column(String(20), nullable=False)  # cash, card, credit, qr, gift_card, points
    amount = Column(Float, nullable=False)
    
    # Card payment details
    card_type = Column(String(20))  # credit_card, debit_card
    card_last_four = Column(String(4))
    transaction_id = Column(String(100))
    
    payment_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    sale = relationship('Sale', back_populates='payments')
    
    def __repr__(self):
        return f'<Payment {self.payment_method} - {self.amount}>'


class PendingSale(Base):
    """Parked/pending sale"""
    __tablename__ = 'pending_sales'
    
    id = Column(Integer, primary_key=True)
    cashier_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)
    
    # Stored cart data as JSON
    cart_data = Column(JSON, nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    cashier = relationship('User')
    customer = relationship('Customer')
    
    def __repr__(self):
        return f'<PendingSale by {self.cashier.username}>'
