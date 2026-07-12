"""Notification Model"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class Notification(Base):
    """Notification model"""
    __tablename__ = 'notifications'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    message = Column(Text)
    notification_type = Column(Enum('info', 'warning', 'error', 'success', name='notification_type'), default='info')
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f'<Notification {self.title}>'
