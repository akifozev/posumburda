"""Audit Log Model"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base


class AuditLog(Base):
    """Audit trail for all important operations"""
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    
    # Action details
    action = Column(String(50), nullable=False, index=True)  # create, update, delete, login, logout, etc.
    entity_type = Column(String(50), nullable=False, index=True)  # user, product, sale, etc.
    entity_id = Column(Integer)
    
    # Changes
    old_values = Column(JSON)  # Previous state
    new_values = Column(JSON)  # New state
    
    # Additional info
    description = Column(Text)
    ip_address = Column(String(50))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship('User')
    
    def __repr__(self):
        return f'<AuditLog {self.action} on {self.entity_type}>'
