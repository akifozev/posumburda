"""Expense Models - DB şemasına uyumlu"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Date
from sqlalchemy.orm import relationship
from sqlalchemy import ForeignKey
from datetime import datetime
from .database import Base


class ExpenseCategory(Base):
    """Expense category model"""
    __tablename__ = 'expense_categories'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f'<ExpenseCategory {self.name}>'


class Expense(Base):
    """Expense model - DB'deki gerçek şemaya uygun"""
    __tablename__ = 'expenses'

    id = Column(Integer, primary_key=True)
    # DB'de category TEXT olarak tutuluyor (category_id FK yok)
    category = Column(String(100))
    amount = Column(Float, nullable=False)
    description = Column(Text)
    payment_method = Column(String(50))   # cash, card, bank
    paid_to = Column(String(200))
    receipt_number = Column(String(100))
    document_path = Column(String(500))
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    expense_date = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.now)

    # Relationships
    user = relationship('User', backref='expenses')

    def __repr__(self):
        return f'<Expense {self.amount} - {self.category}>'
