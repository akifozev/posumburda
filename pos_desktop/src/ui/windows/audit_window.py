"""Audit Log Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                            QTableWidget, QTableWidgetItem, QComboBox, QDateEdit,
                            QHeaderView, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime
from ...models.database import db
from ...models.audit import AuditLog
from ...models.user import User


class AuditWindow(QWidget):
    """Audit log interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_logs()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel('İşlem Geçmişi')
        title_font = QFont('Segoe UI', 20, QFont.Weight.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Filters
        filter_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Açıklama ara...')
        self.search_input.setMinimumWidth(250)
        self.search_input.textChanged.connect(self.on_search)
        filter_layout.addWidget(self.search_input)
        
        self.action_filter = QComboBox()
        self.action_filter.addItems(['Tüm İşlemler', 'Oluşturma', 'Güncelleme', 'Silme', 'Giriş'])
        self.action_filter.currentTextChanged.connect(self.on_search)
        filter_layout.addWidget(self.action_filter)
        
        self.entity_filter = QComboBox()
        self.load_entity_types()
        self.entity_filter.currentTextChanged.connect(self.on_search)
        filter_layout.addWidget(self.entity_filter)
        
        self.user_filter = QComboBox()
        self.load_users()
        self.user_filter.currentTextChanged.connect(self.on_search)
        filter_layout.addWidget(self.user_filter)
        
        filter_layout.addWidget(QLabel('Tarih:'))
        
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.start_date.setCalendarPopup(True)
        self.start_date.dateChanged.connect(self.on_search)
        filter_layout.addWidget(self.start_date)
        
        filter_layout.addWidget(QLabel('-'))
        
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        self.end_date.dateChanged.connect(self.on_search)
        filter_layout.addWidget(self.end_date)
        
        filter_layout.addStretch()
        
        export_btn = QPushButton('📊 Dışa Aktar')
        export_btn.clicked.connect(self.on_export)
        filter_layout.addWidget(export_btn)
        
        layout.addLayout(filter_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            'Tarih', 'Kullanıcı', 'İşlem', 'Varlık', 'Varlık ID', 'Açıklama', 'IP Adresi'
        ])
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        # Info label
        self.info_label = QLabel('Son 1000 kayıt gösteriliyor')
        self.info_label.setStyleSheet('color: rgb(127, 140, 141); font-size: 12px;')
        layout.addWidget(self.info_label)
        
        self.setLayout(layout)
    
    def load_entity_types(self):
        """Load entity types"""
        self.entity_filter.addItem('Tüm Varlıklar', None)
        
        session = db.get_session()
        try:
            entity_types = session.query(AuditLog.entity_type).distinct().all()
            for (entity_type,) in entity_types:
                if entity_type:
                    # Make it readable
                    readable = entity_type.replace('_', ' ').title()
                    self.entity_filter.addItem(readable, entity_type)
        finally:
            session.close()
    
    def load_users(self):
        """Load users for filter"""
        self.user_filter.addItem('Tüm Kullanıcılar', None)
        
        session = db.get_session()
        try:
            users = session.query(User).order_by(User.full_name).all()
            for user in users:
                self.user_filter.addItem(user.full_name, user.id)
        finally:
            session.close()
    
    def load_logs(self, search_text='', action_filter='Tüm İşlemler', 
                  entity_type=None, user_id=None, start_date=None, end_date=None):
        """Load audit logs"""
        session = db.get_session()
        try:
            query = session.query(AuditLog).join(User)
            
            if search_text:
                pattern = f'%{search_text}%'
                query = query.filter(AuditLog.description.ilike(pattern))
            
            action_map = {
                'Oluşturma': 'create',
                'Güncelleme': 'update',
                'Silme': 'delete',
                'Giriş': 'login'
            }
            if action_filter in action_map:
                query = query.filter(AuditLog.action == action_map[action_filter])
            
            if entity_type:
                query = query.filter(AuditLog.entity_type == entity_type)
            
            if user_id:
                query = query.filter(AuditLog.user_id == user_id)
            
            if start_date:
                query = query.filter(AuditLog.timestamp >= start_date)
            
            if end_date:
                # Add one day to include end date
                from datetime import timedelta
                end_datetime = datetime.combine(end_date, datetime.max.time())
                query = query.filter(AuditLog.timestamp <= end_datetime)
            
            logs = query.order_by(AuditLog.timestamp.desc()).limit(1000).all()
            self.table.setRowCount(len(logs))
            
            for row, log in enumerate(logs):
                date_str = log.timestamp.strftime('%d.%m.%Y %H:%M:%S')
                self.table.setItem(row, 0, QTableWidgetItem(date_str))
                
                self.table.setItem(row, 1, QTableWidgetItem(log.user.full_name))
                
                action_names = {
                    'create': 'Oluşturma',
                    'update': 'Güncelleme',
                    'delete': 'Silme',
                    'login': 'Giriş',
                    'logout': 'Çıkış'
                }
                action_name = action_names.get(log.action, log.action)
                action_item = QTableWidgetItem(action_name)
                
                if log.action == 'delete':
                    action_item.setForeground(Qt.GlobalColor.red)
                elif log.action == 'create':
                    action_item.setForeground(Qt.GlobalColor.darkGreen)
                elif log.action == 'update':
                    action_item.setForeground(Qt.GlobalColor.blue)
                
                self.table.setItem(row, 2, action_item)
                
                entity_readable = log.entity_type.replace('_', ' ').title() if log.entity_type else '-'
                self.table.setItem(row, 3, QTableWidgetItem(entity_readable))
                
                self.table.setItem(row, 4, QTableWidgetItem(str(log.entity_id) if log.entity_id else '-'))
                self.table.setItem(row, 5, QTableWidgetItem(log.description or '-'))
                self.table.setItem(row, 6, QTableWidgetItem(log.ip_address or '-'))
            
            self.info_label.setText(f'{len(logs)} kayıt gösteriliyor')
        
        finally:
            session.close()
    
    def on_search(self):
        """Handle search/filter"""
        start_qdate = self.start_date.date()
        start_date = datetime(start_qdate.year(), start_qdate.month(), start_qdate.day())
        
        end_qdate = self.end_date.date()
        end_date = datetime(end_qdate.year(), end_qdate.month(), end_qdate.day())
        
        self.load_logs(
            search_text=self.search_input.text(),
            action_filter=self.action_filter.currentText(),
            entity_type=self.entity_filter.currentData(),
            user_id=self.user_filter.currentData(),
            start_date=start_date,
            end_date=end_date
        )
    
    def on_export(self):
        """Export logs to CSV"""
        QMessageBox.information(
            self,
            'Dışa Aktar',
            'CSV export özelliği yakında eklenecek!'
        )
