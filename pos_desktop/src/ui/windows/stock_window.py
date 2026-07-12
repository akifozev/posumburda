"""Stock Management Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QMessageBox, QHeaderView, QDoubleSpinBox,
                            QComboBox, QTextEdit, QTabWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime
from ...models.database import db
from ...models.product import Product
from ...models.stock import StockMovement
from ...models.user import User


class StockWindow(QWidget):
    """Stock management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Tabs
        tabs = QTabWidget()
        
        # Stock list tab
        stock_widget = self.create_stock_tab()
        tabs.addTab(stock_widget, '📦 Stok Durumu')
        
        # Movements tab
        movements_widget = self.create_movements_tab()
        tabs.addTab(movements_widget, '📋 Stok Hareketleri')
        
        # Critical stock tab
        critical_widget = self.create_critical_tab()
        tabs.addTab(critical_widget, '⚠️ Kritik Stok')
        
        layout.addWidget(tabs)
        self.setLayout(layout)
    
    def create_stock_tab(self):
        """Create stock list tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Top bar
        top_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Ürün ara...')
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.load_stock)
        top_layout.addWidget(self.search_input)
        
        top_layout.addStretch()
        
        adjust_btn = QPushButton('⚙️ Stok Düzelt')
        adjust_btn.setStyleSheet('background-color: rgb(52, 152, 219);')
        adjust_btn.clicked.connect(self.on_adjust_stock)
        top_layout.addWidget(adjust_btn)
        
        layout.addLayout(top_layout)
        
        # Table
        self.stock_table = QTableWidget()
        self.stock_table.setColumnCount(7)
        self.stock_table.setHorizontalHeaderLabels([
            'ID', 'Ürün Adı', 'Barkod', 'Kategori', 'Mevcut Stok', 'Kritik Seviye', 'Durum'
        ])
        self.stock_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.stock_table)
        
        widget.setLayout(layout)
        
        self.load_stock()
        
        return widget
    
    def create_movements_tab(self):
        """Create movements tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Table
        self.movements_table = QTableWidget()
        self.movements_table.setColumnCount(7)
        self.movements_table.setHorizontalHeaderLabels([
            'ID', 'Ürün', 'İşlem', 'Miktar', 'Önceki', 'Yeni', 'Tarih'
        ])
        self.movements_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.movements_table)
        
        widget.setLayout(layout)
        
        self.load_movements()
        
        return widget
    
    def create_critical_tab(self):
        """Create critical stock tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Warning
        warning = QLabel('⚠️ Kritik seviyenin altındaki ürünler')
        warning.setStyleSheet('color: rgb(231, 76, 60); font-size: 16px; font-weight: bold; padding: 10px;')
        layout.addWidget(warning)
        
        # Table
        self.critical_table = QTableWidget()
        self.critical_table.setColumnCount(6)
        self.critical_table.setHorizontalHeaderLabels([
            'ID', 'Ürün Adı', 'Barkod', 'Mevcut Stok', 'Kritik Seviye', 'Eksik'
        ])
        self.critical_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.critical_table)
        
        widget.setLayout(layout)
        
        self.load_critical_stock()
        
        return widget
    
    def load_stock(self):
        """Load stock data"""
        session = db.get_session()
        try:
            query = session.query(Product).filter(Product.is_active == True)
            
            search_text = self.search_input.text()
            if search_text:
                pattern = f'%{search_text}%'
                query = query.filter(
                    (Product.name.ilike(pattern)) |
                    (Product.barcode.ilike(pattern))
                )
            
            products = query.order_by(Product.name).all()
            
            self.stock_table.setRowCount(len(products))
            
            for row, product in enumerate(products):
                self.stock_table.setItem(row, 0, QTableWidgetItem(str(product.id)))
                self.stock_table.setItem(row, 1, QTableWidgetItem(product.name))
                self.stock_table.setItem(row, 2, QTableWidgetItem(product.barcode))
                
                category_name = product.category.name if product.category else '-'
                self.stock_table.setItem(row, 3, QTableWidgetItem(category_name))
                
                stock_item = QTableWidgetItem(f'{product.stock_quantity:.2f}')
                stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if product.is_critical_stock:
                    stock_item.setForeground(Qt.GlobalColor.red)
                self.stock_table.setItem(row, 4, stock_item)
                
                critical_item = QTableWidgetItem(f'{product.critical_stock_level:.2f}')
                critical_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.stock_table.setItem(row, 5, critical_item)
                
                if product.is_out_of_stock:
                    status = '❌ Tükendi'
                elif product.is_critical_stock:
                    status = '⚠️ Kritik'
                else:
                    status = '✓ Yeterli'
                
                self.stock_table.setItem(row, 6, QTableWidgetItem(status))
        
        finally:
            session.close()
    
    def load_movements(self):
        """Load stock movements"""
        session = db.get_session()
        try:
            movements = session.query(StockMovement).order_by(
                StockMovement.movement_date.desc()
            ).limit(100).all()
            
            self.movements_table.setRowCount(len(movements))
            
            for row, movement in enumerate(movements):
                self.movements_table.setItem(row, 0, QTableWidgetItem(str(movement.id)))
                self.movements_table.setItem(row, 1, QTableWidgetItem(movement.product.name))
                self.movements_table.setItem(row, 2, QTableWidgetItem(movement.movement_type))
                self.movements_table.setItem(row, 3, QTableWidgetItem(f'{movement.quantity:.2f}'))
                self.movements_table.setItem(row, 4, QTableWidgetItem(f'{movement.previous_quantity:.2f}'))
                self.movements_table.setItem(row, 5, QTableWidgetItem(f'{movement.new_quantity:.2f}'))
                self.movements_table.setItem(row, 6, QTableWidgetItem(
                    movement.movement_date.strftime('%d.%m.%Y %H:%M')
                ))
        
        finally:
            session.close()
    
    def load_critical_stock(self):
        """Load critical stock"""
        session = db.get_session()
        try:
            products = session.query(Product).filter(
                Product.is_active == True,
                Product.stock_quantity <= Product.critical_stock_level
            ).order_by(Product.stock_quantity).all()
            
            self.critical_table.setRowCount(len(products))
            
            for row, product in enumerate(products):
                self.critical_table.setItem(row, 0, QTableWidgetItem(str(product.id)))
                self.critical_table.setItem(row, 1, QTableWidgetItem(product.name))
                self.critical_table.setItem(row, 2, QTableWidgetItem(product.barcode))
                
                stock_item = QTableWidgetItem(f'{product.stock_quantity:.2f}')
                stock_item.setForeground(Qt.GlobalColor.red)
                self.critical_table.setItem(row, 3, stock_item)
                
                self.critical_table.setItem(row, 4, QTableWidgetItem(f'{product.critical_stock_level:.2f}'))
                
                missing = product.critical_stock_level - product.stock_quantity
                missing_item = QTableWidgetItem(f'{missing:.2f}')
                missing_item.setForeground(Qt.GlobalColor.red)
                self.critical_table.setItem(row, 5, missing_item)
        
        finally:
            session.close()
    
    def on_adjust_stock(self):
        """Open stock adjustment dialog"""
        dialog = StockAdjustDialog(self, self.current_user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_stock()
            self.load_movements()
            self.load_critical_stock()


class StockAdjustDialog(QDialog):
    """Stock adjustment dialog"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent)
        self.current_user = current_user
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Stok Düzeltme')
        self.setMinimumWidth(500)
        
        layout = QFormLayout()
        
        # Product search
        self.product_combo = QComboBox()
        self.load_products()
        layout.addRow('Ürün:', self.product_combo)
        
        # Movement type
        self.type_combo = QComboBox()
        self.type_combo.addItems(['in', 'out', 'adjustment', 'damaged', 'expired'])
        layout.addRow('İşlem Türü:', self.type_combo)
        
        # Quantity
        self.quantity_input = QDoubleSpinBox()
        self.quantity_input.setRange(0, 999999)
        self.quantity_input.setDecimals(2)
        layout.addRow('Miktar:', self.quantity_input)
        
        # Reason
        self.reason_input = QTextEdit()
        self.reason_input.setMaximumHeight(80)
        layout.addRow('Açıklama:', self.reason_input)
        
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
    
    def load_products(self):
        """Load products"""
        session = db.get_session()
        try:
            products = session.query(Product).filter_by(is_active=True).order_by(Product.name).all()
            for product in products:
                self.product_combo.addItem(f'{product.name} ({product.barcode})', product.id)
        finally:
            session.close()
    
    def on_save(self):
        """Save stock adjustment"""
        if not self.product_combo.currentData():
            QMessageBox.warning(self, 'Hata', 'Ürün seçiniz!')
            return
        
        if self.quantity_input.value() <= 0:
            QMessageBox.warning(self, 'Hata', 'Miktar 0\'dan büyük olmalıdır!')
            return
        
        session = db.get_session()
        try:
            product = session.query(Product).get(self.product_combo.currentData())
            
            if not product:
                QMessageBox.warning(self, 'Hata', 'Ürün bulunamadı!')
                return
            
            old_qty = product.stock_quantity
            movement_type = self.type_combo.currentText()
            quantity = self.quantity_input.value()
            
            # Update stock
            if movement_type in ['in', 'adjustment']:
                product.stock_quantity += quantity
            elif movement_type in ['out', 'damaged', 'expired']:
                product.stock_quantity -= quantity
            
            # Log movement
            movement = StockMovement(
                product_id=product.id,
                user_id=self.current_user.id,
                movement_type=movement_type,
                quantity=quantity,
                previous_quantity=old_qty,
                new_quantity=product.stock_quantity,
                reference_type='manual_adjustment',
                reason=self.reason_input.toPlainText(),
                movement_date=datetime.utcnow()
            )
            session.add(movement)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Stok güncellendi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Stok güncellenemedi: {str(e)}')
        
        finally:
            session.close()
