"""Customers Management Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QTextEdit, QMessageBox, QHeaderView,
                            QDoubleSpinBox, QDateEdit)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime
from ...models.database import db
from ...models.customer import Customer


class CustomersWindow(QWidget):
    """Customers management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_customers()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Top bar
        top_layout = QHBoxLayout()
        
        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Müşteri ara (isim, telefon)...')
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search)
        top_layout.addWidget(self.search_input)
        
        top_layout.addStretch()
        
        # Add button
        add_btn = QPushButton('+ Yeni Müşteri')
        add_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        add_btn.clicked.connect(self.on_add_customer)
        top_layout.addWidget(add_btn)
        
        layout.addLayout(top_layout)
        
        # Customers table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Ad Soyad', 'Telefon', 'Email',
            'Veresiye Bakiye', 'Puan', 'Durum', 'İşlemler'
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_customers(self, search_text=''):
        """Load customers from database"""
        session = db.get_session()
        try:
            query = session.query(Customer)
            
            if search_text:
                search_pattern = f'%{search_text}%'
                query = query.filter(
                    (Customer.name.ilike(search_pattern)) |
                    (Customer.phone.ilike(search_pattern))
                )
            
            customers = query.order_by(Customer.created_at.desc()).all()
            
            self.table.setRowCount(len(customers))
            
            for row, customer in enumerate(customers):
                self.table.setItem(row, 0, QTableWidgetItem(str(customer.id)))
                self.table.setItem(row, 1, QTableWidgetItem(customer.name))
                self.table.setItem(row, 2, QTableWidgetItem(customer.phone or '-'))
                self.table.setItem(row, 3, QTableWidgetItem(customer.email or '-'))
                
                # Credit balance
                credit_item = QTableWidgetItem(f'{customer.credit_balance:.2f} ₺')
                if customer.credit_balance > 0:
                    credit_item.setForeground(Qt.GlobalColor.red)
                self.table.setItem(row, 4, credit_item)
                
                # Points
                self.table.setItem(row, 5, QTableWidgetItem(f'{customer.points_balance:.0f}'))
                
                # Status
                status = '✓ Aktif' if customer.is_active else '✗ Pasif'
                self.table.setItem(row, 6, QTableWidgetItem(status))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                
                edit_btn = QPushButton('✏️')
                edit_btn.setMaximumWidth(30)
                edit_btn.clicked.connect(lambda checked, c=customer: self.on_edit_customer(c.id))
                
                delete_btn = QPushButton('🗑️')
                delete_btn.setMaximumWidth(30)
                delete_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                delete_btn.clicked.connect(lambda checked, c=customer: self.on_delete_customer(c.id))
                
                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_widget.setLayout(actions_layout)
                
                self.table.setCellWidget(row, 7, actions_widget)
        
        except Exception as e:
            QMessageBox.critical(self, 'Hata', f'Müşteriler yüklenemedi: {str(e)}')
        
        finally:
            session.close()
    
    def on_search(self):
        """Handle search"""
        self.load_customers(self.search_input.text())
    
    def on_add_customer(self):
        """Open add customer dialog"""
        dialog = CustomerDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_customers()
    
    def on_edit_customer(self, customer_id):
        """Open edit customer dialog"""
        dialog = CustomerDialog(self, customer_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_customers()
    
    def on_delete_customer(self, customer_id):
        """Delete customer"""
        reply = QMessageBox.question(
            self,
            'Müşteri Sil',
            'Bu müşteriyi silmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                customer = session.query(Customer).get(customer_id)
                if customer:
                    session.delete(customer)
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Müşteri silindi!')
                    self.load_customers()
            
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'Müşteri silinemedi: {str(e)}')
            
            finally:
                session.close()


class CustomerDialog(QDialog):
    """Customer add/edit dialog"""
    
    def __init__(self, parent, customer_id=None):
        super().__init__(parent)
        self.customer_id = customer_id
        self.init_ui()
        
        if customer_id:
            self.load_customer()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Müşteri Ekle' if not self.customer_id else 'Müşteri Düzenle')
        self.setMinimumWidth(500)
        
        layout = QFormLayout()
        
        # Name
        self.name_input = QLineEdit()
        layout.addRow('Ad Soyad:', self.name_input)
        
        # Phone
        self.phone_input = QLineEdit()
        layout.addRow('Telefon:', self.phone_input)
        
        # Email
        self.email_input = QLineEdit()
        layout.addRow('Email:', self.email_input)
        
        # Address
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(80)
        layout.addRow('Adres:', self.address_input)
        
        # Credit limit
        self.credit_limit_input = QDoubleSpinBox()
        self.credit_limit_input.setRange(0, 999999)
        self.credit_limit_input.setDecimals(2)
        self.credit_limit_input.setSuffix(' ₺')
        layout.addRow('Veresiye Limiti:', self.credit_limit_input)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton('💾 Kaydet')
        save_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        save_btn.clicked.connect(self.on_save)
        
        cancel_btn = QPushButton('❌ İptal')
        cancel_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addRow(buttons_layout)
        
        self.setLayout(layout)
    
    def load_customer(self):
        """Load customer data"""
        session = db.get_session()
        try:
            customer = session.query(Customer).get(self.customer_id)
            if customer:
                self.name_input.setText(customer.name)
                if customer.phone:
                    self.phone_input.setText(customer.phone)
                if customer.email:
                    self.email_input.setText(customer.email)
                if customer.address:
                    self.address_input.setText(customer.address)
                self.credit_limit_input.setValue(customer.credit_limit)
        finally:
            session.close()
    
    def on_save(self):
        """Save customer"""
        if not self.name_input.text():
            QMessageBox.warning(self, 'Hata', 'Müşteri adı gereklidir!')
            return
        
        session = db.get_session()
        try:
            if self.customer_id:
                customer = session.query(Customer).get(self.customer_id)
            else:
                customer = Customer()
            
            customer.name = self.name_input.text()
            customer.phone = self.phone_input.text() or None
            customer.email = self.email_input.text() or None
            customer.address = self.address_input.toPlainText() or None
            customer.credit_limit = self.credit_limit_input.value()
            
            if not self.customer_id:
                session.add(customer)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Müşteri kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Müşteri kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
