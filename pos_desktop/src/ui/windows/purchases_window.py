"""Purchases Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QMessageBox, QHeaderView, QComboBox,
                            QDoubleSpinBox, QDateEdit, QSpinBox)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime
from ...models.database import db
from ...models.purchase import PurchaseOrder, PurchaseOrderItem
from ...models.supplier import Supplier
from ...models.product import Product


class PurchasesWindow(QWidget):
    """Purchases management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_purchases()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel('Satın Alma Yönetimi')
        title_font = QFont('Segoe UI', 20, QFont.Weight.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Top bar
        top_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Sipariş No veya Tedarikçi ara...')
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search)
        top_layout.addWidget(self.search_input)
        
        self.status_filter = QComboBox()
        self.status_filter.addItems(['Tümü', 'Bekliyor', 'Onaylandı', 'Teslim Alındı', 'İptal'])
        self.status_filter.currentTextChanged.connect(self.on_search)
        top_layout.addWidget(self.status_filter)
        
        top_layout.addStretch()
        
        add_btn = QPushButton('+ Yeni Satın Alma')
        add_btn.setStyleSheet('background-color: rgb(46, 204, 113); min-height: 45px; font-size: 14px;')
        add_btn.clicked.connect(self.on_add_purchase)
        top_layout.addWidget(add_btn)
        
        layout.addLayout(top_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'Sipariş No', 'Tedarikçi', 'Tarih', 'Toplam', 'Durum', 'Kullanıcı', 'Notlar', 'İşlemler'
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_purchases(self, search_text='', status_filter='Tümü'):
        """Load purchases"""
        session = db.get_session()
        try:
            query = session.query(PurchaseOrder)
            
            if search_text:
                pattern = f'%{search_text}%'
                query = query.join(Supplier).filter(
                    (PurchaseOrder.order_number.ilike(pattern)) |
                    (Supplier.name.ilike(pattern))
                )
            
            if status_filter != 'Tümü':
                query = query.filter(PurchaseOrder.status == status_filter.lower())
            
            purchases = query.order_by(PurchaseOrder.order_date.desc()).all()
            self.table.setRowCount(len(purchases))
            
            for row, purchase in enumerate(purchases):
                self.table.setItem(row, 0, QTableWidgetItem(purchase.order_number))
                self.table.setItem(row, 1, QTableWidgetItem(purchase.supplier.name))
                
                date_str = purchase.order_date.strftime('%d.%m.%Y')
                self.table.setItem(row, 2, QTableWidgetItem(date_str))
                
                total = f'{purchase.total_amount:.2f} ₺'
                self.table.setItem(row, 3, QTableWidgetItem(total))
                
                status_map = {
                    'pending': 'Bekliyor',
                    'approved': 'Onaylandı',
                    'received': 'Teslim Alındı',
                    'cancelled': 'İptal'
                }
                self.table.setItem(row, 4, QTableWidgetItem(status_map.get(purchase.status, purchase.status)))
                self.table.setItem(row, 5, QTableWidgetItem(purchase.user.full_name))
                self.table.setItem(row, 6, QTableWidgetItem(purchase.notes or '-'))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                actions_layout.setSpacing(5)
                
                view_btn = QPushButton('👁️')
                view_btn.setMaximumWidth(35)
                view_btn.clicked.connect(lambda checked, p=purchase: self.on_view_purchase(p.id))
                
                receive_btn = QPushButton('✓')
                receive_btn.setMaximumWidth(35)
                receive_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
                receive_btn.clicked.connect(lambda checked, p=purchase: self.on_receive_purchase(p.id))
                receive_btn.setEnabled(purchase.status == 'approved')
                
                cancel_btn = QPushButton('✗')
                cancel_btn.setMaximumWidth(35)
                cancel_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                cancel_btn.clicked.connect(lambda checked, p=purchase: self.on_cancel_purchase(p.id))
                cancel_btn.setEnabled(purchase.status in ['pending', 'approved'])
                
                actions_layout.addWidget(view_btn)
                actions_layout.addWidget(receive_btn)
                actions_layout.addWidget(cancel_btn)
                actions_widget.setLayout(actions_layout)
                
                self.table.setCellWidget(row, 7, actions_widget)
        
        finally:
            session.close()
    
    def on_search(self):
        self.load_purchases(self.search_input.text(), self.status_filter.currentText())
    
    def on_add_purchase(self):
        dialog = PurchaseDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_purchases()
    
    def on_view_purchase(self, purchase_id):
        dialog = PurchaseDialog(self, purchase_id, view_only=True)
        dialog.exec()
    
    def on_receive_purchase(self, purchase_id):
        reply = QMessageBox.question(
            self, 'Teslim Al',
            'Bu siparişi teslim aldınız mı? Stok güncellenecek.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                purchase = session.query(PurchaseOrder).get(purchase_id)
                if purchase:
                    purchase.receive_order()
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Sipariş teslim alındı, stok güncellendi!')
                    self.load_purchases()
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'İşlem başarısız: {str(e)}')
            finally:
                session.close()
    
    def on_cancel_purchase(self, purchase_id):
        reply = QMessageBox.question(
            self, 'İptal Et',
            'Bu siparişi iptal etmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                purchase = session.query(PurchaseOrder).get(purchase_id)
                if purchase:
                    purchase.status = 'cancelled'
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Sipariş iptal edildi!')
                    self.load_purchases()
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'İptal başarısız: {str(e)}')
            finally:
                session.close()


class PurchaseDialog(QDialog):
    """Purchase order dialog"""
    
    def __init__(self, parent, purchase_id=None, view_only=False):
        super().__init__(parent)
        self.purchase_id = purchase_id
        self.view_only = view_only
        self.items = []
        self.init_ui()
        
        if purchase_id:
            self.load_purchase()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Satın Alma Detayı' if self.view_only else 'Yeni Satın Alma')
        self.setMinimumSize(800, 600)
        
        layout = QVBoxLayout()
        
        # Header form
        header_layout = QFormLayout()
        
        self.supplier_combo = QComboBox()
        self.load_suppliers()
        header_layout.addRow('Tedarikçi:', self.supplier_combo)
        
        self.order_date = QDateEdit()
        self.order_date.setDate(QDate.currentDate())
        self.order_date.setCalendarPopup(True)
        header_layout.addRow('Tarih:', self.order_date)
        
        self.notes_input = QLineEdit()
        header_layout.addRow('Notlar:', self.notes_input)
        
        layout.addLayout(header_layout)
        
        # Items section
        items_label = QLabel('Ürünler')
        items_label.setStyleSheet('font-size: 16px; font-weight: bold; margin-top: 15px;')
        layout.addWidget(items_label)
        
        if not self.view_only:
            add_item_layout = QHBoxLayout()
            
            self.product_combo = QComboBox()
            self.load_products()
            add_item_layout.addWidget(self.product_combo, 2)
            
            self.quantity_spin = QSpinBox()
            self.quantity_spin.setRange(1, 10000)
            self.quantity_spin.setValue(1)
            add_item_layout.addWidget(self.quantity_spin, 1)
            
            self.price_spin = QDoubleSpinBox()
            self.price_spin.setRange(0, 1000000)
            self.price_spin.setDecimals(2)
            add_item_layout.addWidget(self.price_spin, 1)
            
            add_item_btn = QPushButton('+ Ekle')
            add_item_btn.clicked.connect(self.on_add_item)
            add_item_layout.addWidget(add_item_btn)
            
            layout.addLayout(add_item_layout)
        
        # Items table
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(5 if not self.view_only else 4)
        headers = ['Ürün', 'Miktar', 'Birim Fiyat', 'Toplam']
        if not self.view_only:
            headers.append('Sil')
        self.items_table.setHorizontalHeaderLabels(headers)
        self.items_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.items_table)
        
        # Total
        self.total_label = QLabel('TOPLAM: 0.00 ₺')
        self.total_label.setStyleSheet('font-size: 18px; font-weight: bold; color: rgb(44, 62, 80);')
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.total_label)
        
        # Buttons
        if not self.view_only:
            buttons_layout = QHBoxLayout()
            
            save_btn = QPushButton('Kaydet')
            save_btn.setStyleSheet('background-color: rgb(46, 204, 113); min-height: 45px;')
            save_btn.clicked.connect(self.on_save)
            
            cancel_btn = QPushButton('İptal')
            cancel_btn.setStyleSheet('background-color: rgb(231, 76, 60); min-height: 45px;')
            cancel_btn.clicked.connect(self.reject)
            
            buttons_layout.addWidget(save_btn)
            buttons_layout.addWidget(cancel_btn)
            
            layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
        if self.view_only:
            self.supplier_combo.setEnabled(False)
            self.order_date.setEnabled(False)
            self.notes_input.setEnabled(False)
    
    def load_suppliers(self):
        """Load suppliers"""
        session = db.get_session()
        try:
            suppliers = session.query(Supplier).filter_by(is_active=True).all()
            for supplier in suppliers:
                self.supplier_combo.addItem(supplier.name, supplier.id)
        finally:
            session.close()
    
    def load_products(self):
        """Load products"""
        session = db.get_session()
        try:
            products = session.query(Product).filter_by(is_active=True).all()
            for product in products:
                self.product_combo.addItem(f'{product.name} - {product.barcode}', product.id)
        finally:
            session.close()
    
    def load_purchase(self):
        """Load purchase data"""
        session = db.get_session()
        try:
            purchase = session.query(PurchaseOrder).get(self.purchase_id)
            if purchase:
                index = self.supplier_combo.findData(purchase.supplier_id)
                if index >= 0:
                    self.supplier_combo.setCurrentIndex(index)
                
                self.order_date.setDate(QDate(purchase.order_date.year, 
                                              purchase.order_date.month,
                                              purchase.order_date.day))
                
                if purchase.notes:
                    self.notes_input.setText(purchase.notes)
                
                self.items = []
                for item in purchase.items:
                    self.items.append({
                        'product_id': item.product_id,
                        'product_name': item.product.name,
                        'quantity': item.quantity,
                        'unit_price': item.unit_price
                    })
                
                self.refresh_items_table()
        finally:
            session.close()
    
    def on_add_item(self):
        """Add item to list"""
        product_id = self.product_combo.currentData()
        if not product_id:
            return
        
        quantity = self.quantity_spin.value()
        price = self.price_spin.value()
        
        if price <= 0:
            QMessageBox.warning(self, 'Hata', 'Fiyat 0\'dan büyük olmalı!')
            return
        
        product_name = self.product_combo.currentText()
        
        self.items.append({
            'product_id': product_id,
            'product_name': product_name,
            'quantity': quantity,
            'unit_price': price
        })
        
        self.refresh_items_table()
    
    def refresh_items_table(self):
        """Refresh items table"""
        self.items_table.setRowCount(len(self.items))
        total = 0
        
        for row, item in enumerate(self.items):
            self.items_table.setItem(row, 0, QTableWidgetItem(item['product_name']))
            self.items_table.setItem(row, 1, QTableWidgetItem(str(item['quantity'])))
            self.items_table.setItem(row, 2, QTableWidgetItem(f"{item['unit_price']:.2f} ₺"))
            
            item_total = item['quantity'] * item['unit_price']
            self.items_table.setItem(row, 3, QTableWidgetItem(f"{item_total:.2f} ₺"))
            total += item_total
            
            if not self.view_only:
                delete_btn = QPushButton('🗑️')
                delete_btn.setMaximumWidth(35)
                delete_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                delete_btn.clicked.connect(lambda checked, r=row: self.on_delete_item(r))
                self.items_table.setCellWidget(row, 4, delete_btn)
        
        self.total_label.setText(f'TOPLAM: {total:.2f} ₺')
    
    def on_delete_item(self, row):
        """Delete item from list"""
        self.items.pop(row)
        self.refresh_items_table()
    
    def on_save(self):
        """Save purchase order"""
        if not self.supplier_combo.currentData():
            QMessageBox.warning(self, 'Hata', 'Tedarikçi seçiniz!')
            return
        
        if not self.items:
            QMessageBox.warning(self, 'Hata', 'En az bir ürün ekleyiniz!')
            return
        
        session = db.get_session()
        try:
            purchase = PurchaseOrder()
            purchase.supplier_id = self.supplier_combo.currentData()
            purchase.user_id = self.parent().current_user.id
            
            qdate = self.order_date.date()
            purchase.order_date = datetime(qdate.year(), qdate.month(), qdate.day())
            
            purchase.notes = self.notes_input.text() or None
            
            total = 0
            for item_data in self.items:
                item = PurchaseOrderItem()
                item.product_id = item_data['product_id']
                item.quantity = item_data['quantity']
                item.unit_price = item_data['unit_price']
                purchase.items.append(item)
                total += item_data['quantity'] * item_data['unit_price']
            
            purchase.total_amount = total
            
            session.add(purchase)
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Satın alma kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Kayıt başarısız: {str(e)}')
        
        finally:
            session.close()
