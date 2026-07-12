"""Suppliers Management Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QTextEdit, QMessageBox, QHeaderView)
from PyQt6.QtCore import Qt
from ...models.database import db
from ...models.supplier import Supplier


class SuppliersWindow(QWidget):
    """Suppliers management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_suppliers()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Top bar
        top_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Tedarikçi ara...')
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search)
        top_layout.addWidget(self.search_input)
        
        top_layout.addStretch()
        
        add_btn = QPushButton('+ Yeni Tedarikçi')
        add_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        add_btn.clicked.connect(self.on_add_supplier)
        top_layout.addWidget(add_btn)
        
        layout.addLayout(top_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Firma Adı', 'Yetkili', 'Telefon', 'Email', 'Durum', 'İşlemler'
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_suppliers(self, search_text=''):
        """Load suppliers"""
        session = db.get_session()
        try:
            query = session.query(Supplier)
            
            if search_text:
                pattern = f'%{search_text}%'
                query = query.filter(
                    (Supplier.name.ilike(pattern)) |
                    (Supplier.company_name.ilike(pattern))
                )
            
            suppliers = query.order_by(Supplier.created_at.desc()).all()
            self.table.setRowCount(len(suppliers))
            
            for row, supplier in enumerate(suppliers):
                self.table.setItem(row, 0, QTableWidgetItem(str(supplier.id)))
                self.table.setItem(row, 1, QTableWidgetItem(supplier.company_name or supplier.name))
                self.table.setItem(row, 2, QTableWidgetItem(supplier.contact_person or '-'))
                self.table.setItem(row, 3, QTableWidgetItem(supplier.phone or '-'))
                self.table.setItem(row, 4, QTableWidgetItem(supplier.email or '-'))
                
                status = '✓ Aktif' if supplier.is_active else '✗ Pasif'
                self.table.setItem(row, 5, QTableWidgetItem(status))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                
                edit_btn = QPushButton('✏️')
                edit_btn.setMaximumWidth(30)
                edit_btn.clicked.connect(lambda checked, s=supplier: self.on_edit_supplier(s.id))
                
                delete_btn = QPushButton('🗑️')
                delete_btn.setMaximumWidth(30)
                delete_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                delete_btn.clicked.connect(lambda checked, s=supplier: self.on_delete_supplier(s.id))
                
                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_widget.setLayout(actions_layout)
                
                self.table.setCellWidget(row, 6, actions_widget)
        
        finally:
            session.close()
    
    def on_search(self):
        self.load_suppliers(self.search_input.text())
    
    def on_add_supplier(self):
        dialog = SupplierDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_suppliers()
    
    def on_edit_supplier(self, supplier_id):
        dialog = SupplierDialog(self, supplier_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_suppliers()
    
    def on_delete_supplier(self, supplier_id):
        reply = QMessageBox.question(
            self, 'Tedarikçi Sil',
            'Bu tedarikçiyi silmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                supplier = session.query(Supplier).get(supplier_id)
                if supplier:
                    session.delete(supplier)
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Tedarikçi silindi!')
                    self.load_suppliers()
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'Tedarikçi silinemedi: {str(e)}')
            finally:
                session.close()


class SupplierDialog(QDialog):
    """Supplier add/edit dialog"""
    
    def __init__(self, parent, supplier_id=None):
        super().__init__(parent)
        self.supplier_id = supplier_id
        self.init_ui()
        
        if supplier_id:
            self.load_supplier()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Tedarikçi Ekle' if not self.supplier_id else 'Tedarikçi Düzenle')
        self.setMinimumWidth(500)
        
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        layout.addRow('Tedarikçi Adı:', self.name_input)
        
        self.company_input = QLineEdit()
        layout.addRow('Firma Adı:', self.company_input)
        
        self.contact_input = QLineEdit()
        layout.addRow('Yetkili Kişi:', self.contact_input)
        
        self.phone_input = QLineEdit()
        layout.addRow('Telefon:', self.phone_input)
        
        self.email_input = QLineEdit()
        layout.addRow('Email:', self.email_input)
        
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(80)
        layout.addRow('Adres:', self.address_input)
        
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
    
    def load_supplier(self):
        """Load supplier data"""
        session = db.get_session()
        try:
            supplier = session.query(Supplier).get(self.supplier_id)
            if supplier:
                self.name_input.setText(supplier.name)
                if supplier.company_name:
                    self.company_input.setText(supplier.company_name)
                if supplier.contact_person:
                    self.contact_input.setText(supplier.contact_person)
                if supplier.phone:
                    self.phone_input.setText(supplier.phone)
                if supplier.email:
                    self.email_input.setText(supplier.email)
                if supplier.address:
                    self.address_input.setText(supplier.address)
        finally:
            session.close()
    
    def on_save(self):
        """Save supplier"""
        if not self.name_input.text():
            QMessageBox.warning(self, 'Hata', 'Tedarikçi adı gereklidir!')
            return
        
        session = db.get_session()
        try:
            if self.supplier_id:
                supplier = session.query(Supplier).get(self.supplier_id)
            else:
                supplier = Supplier()
            
            supplier.name = self.name_input.text()
            supplier.company_name = self.company_input.text() or None
            supplier.contact_person = self.contact_input.text() or None
            supplier.phone = self.phone_input.text() or None
            supplier.email = self.email_input.text() or None
            supplier.address = self.address_input.toPlainText() or None
            
            if not self.supplier_id:
                session.add(supplier)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Tedarikçi kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Tedarikçi kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
