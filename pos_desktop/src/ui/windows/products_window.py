"""Products Management Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QComboBox, QDoubleSpinBox, QSpinBox, QMessageBox,
                            QHeaderView, QFileDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from ...models.database import db
from ...models.product import Product, Category, Brand
from ...models.supplier import Supplier


class ProductsWindow(QWidget):
    """Products management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_products()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Top bar
        top_layout = QHBoxLayout()
        
        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Ürün ara (isim, barkod)...')
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search)
        top_layout.addWidget(self.search_input)
        
        top_layout.addStretch()
        
        # Add button
        add_btn = QPushButton('+ Yeni Ürün')
        add_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        add_btn.clicked.connect(self.on_add_product)
        top_layout.addWidget(add_btn)
        
        # Import button
        import_btn = QPushButton('📥 Excel İçe Aktar')
        import_btn.setStyleSheet('background-color: rgb(52, 152, 219);')
        import_btn.clicked.connect(self.on_import_excel)
        top_layout.addWidget(import_btn)
        
        # Export button
        export_btn = QPushButton('📤 Excel Dışa Aktar')
        export_btn.setStyleSheet('background-color: rgb(155, 89, 182);')
        export_btn.clicked.connect(self.on_export_excel)
        top_layout.addWidget(export_btn)
        
        layout.addLayout(top_layout)
        
        # Products table
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Barkod', 'Ürün Adı', 'Kategori', 'Marka',
            'Alış Fiyatı', 'Satış Fiyatı', 'Stok', 'Durum', 'İşlemler'
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_products(self, search_text=''):
        """Load products from database"""
        session = db.get_session()
        try:
            query = session.query(Product)
            
            if search_text:
                search_pattern = f'%{search_text}%'
                query = query.filter(
                    (Product.name.ilike(search_pattern)) |
                    (Product.barcode.ilike(search_pattern))
                )
            
            products = query.order_by(Product.created_at.desc()).all()
            
            self.table.setRowCount(len(products))
            
            for row, product in enumerate(products):
                # ID
                self.table.setItem(row, 0, QTableWidgetItem(str(product.id)))
                
                # Barcode
                self.table.setItem(row, 1, QTableWidgetItem(product.barcode))
                
                # Name
                self.table.setItem(row, 2, QTableWidgetItem(product.name))
                
                # Category
                category_name = product.category.name if product.category else '-'
                self.table.setItem(row, 3, QTableWidgetItem(category_name))
                
                # Brand
                brand_name = product.brand.name if product.brand else '-'
                self.table.setItem(row, 4, QTableWidgetItem(brand_name))
                
                # Purchase price
                self.table.setItem(row, 5, QTableWidgetItem(f'{product.purchase_price:.2f} ₺'))
                
                # Sale price
                self.table.setItem(row, 6, QTableWidgetItem(f'{product.sale_price:.2f} ₺'))
                
                # Stock
                stock_item = QTableWidgetItem(f'{product.stock_quantity:.0f}')
                if product.is_critical_stock:
                    stock_item.setForeground(Qt.GlobalColor.red)
                self.table.setItem(row, 7, stock_item)
                
                # Status
                status = '✓ Aktif' if product.is_active else '✗ Pasif'
                self.table.setItem(row, 8, QTableWidgetItem(status))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                
                edit_btn = QPushButton('✏️')
                edit_btn.setMaximumWidth(30)
                edit_btn.clicked.connect(lambda checked, p=product: self.on_edit_product(p.id))
                
                delete_btn = QPushButton('🗑️')
                delete_btn.setMaximumWidth(30)
                delete_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                delete_btn.clicked.connect(lambda checked, p=product: self.on_delete_product(p.id))
                
                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_widget.setLayout(actions_layout)
                
                self.table.setCellWidget(row, 9, actions_widget)
        
        except Exception as e:
            QMessageBox.critical(self, 'Hata', f'Ürünler yüklenemedi: {str(e)}')
        
        finally:
            session.close()
    
    def on_search(self):
        """Handle search"""
        self.load_products(self.search_input.text())
    
    def on_add_product(self):
        """Open add product dialog"""
        dialog = ProductDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_products()
    
    def on_edit_product(self, product_id):
        """Open edit product dialog"""
        dialog = ProductDialog(self, product_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_products()
    
    def on_delete_product(self, product_id):
        """Delete product"""
        reply = QMessageBox.question(
            self,
            'Ürün Sil',
            'Bu ürünü silmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                product = session.query(Product).get(product_id)
                if product:
                    session.delete(product)
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Ürün silindi!')
                    self.load_products()
            
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'Ürün silinemedi: {str(e)}')
            
            finally:
                session.close()
    
    def on_import_excel(self):
        """Import products from Excel"""
        QMessageBox.information(self, 'Bilgi', 'Excel içe aktarma özelliği yakında eklenecek...')
    
    def on_export_excel(self):
        """Export products to Excel"""
        QMessageBox.information(self, 'Bilgi', 'Excel dışa aktarma özelliği yakında eklenecek...')


class ProductDialog(QDialog):
    """Product add/edit dialog"""
    
    def __init__(self, parent, product_id=None):
        super().__init__(parent)
        self.product_id = product_id
        self.init_ui()
        
        if product_id:
            self.load_product()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Ürün Ekle' if not self.product_id else 'Ürün Düzenle')
        self.setMinimumWidth(500)
        
        layout = QFormLayout()
        
        # Barcode
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText('Barkod numarası')
        layout.addRow('Barkod:', self.barcode_input)
        
        # Name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('Ürün adı')
        layout.addRow('Ürün Adı:', self.name_input)
        
        # Category
        self.category_combo = QComboBox()
        self.load_categories()
        layout.addRow('Kategori:', self.category_combo)
        
        # Brand
        self.brand_combo = QComboBox()
        self.load_brands()
        layout.addRow('Marka:', self.brand_combo)
        
        # Supplier
        self.supplier_combo = QComboBox()
        self.load_suppliers()
        layout.addRow('Tedarikçi:', self.supplier_combo)
        
        # Purchase price
        self.purchase_price_input = QDoubleSpinBox()
        self.purchase_price_input.setRange(0, 999999)
        self.purchase_price_input.setDecimals(2)
        self.purchase_price_input.setSuffix(' ₺')
        layout.addRow('Alış Fiyatı:', self.purchase_price_input)
        
        # Sale price
        self.sale_price_input = QDoubleSpinBox()
        self.sale_price_input.setRange(0, 999999)
        self.sale_price_input.setDecimals(2)
        self.sale_price_input.setSuffix(' ₺')
        layout.addRow('Satış Fiyatı:', self.sale_price_input)
        
        # VAT rate
        self.vat_rate_input = QDoubleSpinBox()
        self.vat_rate_input.setRange(0, 100)
        self.vat_rate_input.setDecimals(0)
        self.vat_rate_input.setValue(18)
        self.vat_rate_input.setSuffix(' %')
        layout.addRow('KDV Oranı:', self.vat_rate_input)
        
        # Unit type
        self.unit_combo = QComboBox()
        self.unit_combo.addItems(['piece', 'kg', 'liter'])
        layout.addRow('Birim:', self.unit_combo)
        
        # Stock quantity
        self.stock_input = QDoubleSpinBox()
        self.stock_input.setRange(0, 999999)
        self.stock_input.setDecimals(2)
        layout.addRow('Stok Miktarı:', self.stock_input)
        
        # Critical stock
        self.critical_stock_input = QDoubleSpinBox()
        self.critical_stock_input.setRange(0, 999999)
        self.critical_stock_input.setDecimals(2)
        self.critical_stock_input.setValue(10)
        layout.addRow('Kritik Stok:', self.critical_stock_input)
        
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
    
    def load_categories(self):
        """Load categories"""
        session = db.get_session()
        try:
            categories = session.query(Category).filter_by(is_active=True).all()
            for cat in categories:
                self.category_combo.addItem(cat.name, cat.id)
        finally:
            session.close()
    
    def load_brands(self):
        """Load brands"""
        session = db.get_session()
        try:
            brands = session.query(Brand).filter_by(is_active=True).all()
            self.brand_combo.addItem('-', None)
            for brand in brands:
                self.brand_combo.addItem(brand.name, brand.id)
        finally:
            session.close()
    
    def load_suppliers(self):
        """Load suppliers"""
        session = db.get_session()
        try:
            suppliers = session.query(Supplier).filter_by(is_active=True).all()
            self.supplier_combo.addItem('-', None)
            for supplier in suppliers:
                self.supplier_combo.addItem(supplier.name, supplier.id)
        finally:
            session.close()
    
    def load_product(self):
        """Load product data"""
        session = db.get_session()
        try:
            product = session.query(Product).get(self.product_id)
            if product:
                self.barcode_input.setText(product.barcode)
                self.name_input.setText(product.name)
                
                # Set category
                index = self.category_combo.findData(product.category_id)
                if index >= 0:
                    self.category_combo.setCurrentIndex(index)
                
                # Set brand
                index = self.brand_combo.findData(product.brand_id)
                if index >= 0:
                    self.brand_combo.setCurrentIndex(index)
                
                # Set supplier
                index = self.supplier_combo.findData(product.supplier_id)
                if index >= 0:
                    self.supplier_combo.setCurrentIndex(index)
                
                self.purchase_price_input.setValue(product.purchase_price)
                self.sale_price_input.setValue(product.sale_price)
                self.vat_rate_input.setValue(product.vat_rate)
                
                # Set unit type
                index = self.unit_combo.findText(product.unit_type)
                if index >= 0:
                    self.unit_combo.setCurrentIndex(index)
                
                self.stock_input.setValue(product.stock_quantity)
                self.critical_stock_input.setValue(product.critical_stock_level)
        
        finally:
            session.close()
    
    def on_save(self):
        """Save product"""
        # Validation
        if not self.barcode_input.text():
            QMessageBox.warning(self, 'Hata', 'Barkod gereklidir!')
            return
        
        if not self.name_input.text():
            QMessageBox.warning(self, 'Hata', 'Ürün adı gereklidir!')
            return
        
        if self.sale_price_input.value() <= 0:
            QMessageBox.warning(self, 'Hata', 'Satış fiyatı 0\'dan büyük olmalıdır!')
            return
        
        session = db.get_session()
        try:
            if self.product_id:
                # Update existing
                product = session.query(Product).get(self.product_id)
            else:
                # Create new
                product = Product()
                product.stock_code = self.barcode_input.text()[-6:]
            
            product.barcode = self.barcode_input.text()
            product.name = self.name_input.text()
            product.category_id = self.category_combo.currentData()
            product.brand_id = self.brand_combo.currentData()
            product.supplier_id = self.supplier_combo.currentData()
            product.purchase_price = self.purchase_price_input.value()
            product.sale_price = self.sale_price_input.value()
            product.vat_rate = self.vat_rate_input.value()
            product.unit_type = self.unit_combo.currentText()
            product.stock_quantity = self.stock_input.value()
            product.critical_stock_level = self.critical_stock_input.value()
            
            if not self.product_id:
                session.add(product)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Ürün kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Ürün kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
