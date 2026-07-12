"""Settings Model - DB şemasına uyumlu"""

from sqlalchemy import Column, Integer, String, Text
from .database import Base


class Setting(Base):
    """Application settings model"""
    __tablename__ = 'settings'

    id = Column(Integer, primary_key=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(Text)
    category = Column(String(50), default='general')
    description = Column(String(255))

    def __repr__(self):
        return f'<Setting {self.key}={self.value}>'
