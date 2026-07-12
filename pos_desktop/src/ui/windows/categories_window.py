"""Categories and Brands Management Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QTextEdit, QMessageBox, QHeaderView, QTabWidget,
                            QDoubleSpinBox)
from PyQt6.QtCore import Qt
from ...models.database import db
from ...models.product import Category, Brand


class CategoriesWindow(QWidget):
    """Categories and brands management interface"""
    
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
        
        # Categories tab
        categories_widget = self.create_categories_tab()
        tabs.addTab(categories_widget, '📁 Kategoriler')
        
        # Brands tab
        brands_widget = self.create_brands_tab()
        tabs.addTab(brands_widget, '🏷️ Markalar')
        
        layout.addWidget(tabs)
        self.setLayout(layout)
    
    def create_categories_tab(self):
        """Create categories tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Top bar
        top_layout = QHBoxLayout()
        
        add_btn = QPushButton('+ Yeni Kategori')
        add_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        add_btn.clicked.connect(self.on_add_category)
        
        top_layout.addStretch()
        top_layout.addWidget(add_btn)
        
        layout.addLayout(top_layout)
        
        # Table
        self.categories_table = QTableWidget()
        self.categories_table.setColumnCount(5)
        self.categories_table.setHorizontalHeaderLabels(['ID', 'Kategori Adı', 'KDV Oranı', 'Durum', 'İşlemler'])
        self.categories_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.categories_table)
        
        widget.setLayout(layout)
        
        self.load_categories()
        
        return widget
    
    def create_brands_tab(self):
        """Create brands tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Top bar
        top_layout = QHBoxLayout()
        
        add_btn = QPushButton('+ Yeni Marka')
        add_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        add_btn.clicked.connect(self.on_add_brand)
        
        top_layout.addStretch()
        top_layout.addWidget(add_btn)
        
        layout.addLayout(top_layout)
        
        # Table
        self.brands_table = QTableWidget()
        self.brands_table.setColumnCount(4)
        self.brands_table.setHorizontalHeaderLabels(['ID', 'Marka Adı', 'Durum', 'İşlemler'])
        self.brands_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.brands_table)
        
        widget.setLayout(layout)
        
        self.load_brands()
        
        return widget
    
    def load_categories(self):
        """Load categories"""
        session = db.get_session()
        try:
            categories = session.query(Category).order_by(Category.name).all()
            
            self.categories_table.setRowCount(len(categories))
            
            for row, category in enumerate(categories):
                self.categories_table.setItem(row, 0, QTableWidgetItem(str(category.id)))
                self.categories_table.setItem(row, 1, QTableWidgetItem(category.name))
                self.categories_table.setItem(row, 2, QTableWidgetItem(f'%{category.vat_rate:.0f}'))
                
                status = '✓ Aktif' if category.is_active else '✗ Pasif'
                self.categories_table.setItem(row, 3, QTableWidgetItem(status))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                
                edit_btn = QPushButton('✏️')
                edit_btn.setMaximumWidth(30)
                edit_btn.clicked.connect(lambda checked, c=category: self.on_edit_category(c.id))
                
                delete_btn = QPushButton('🗑️')
                delete_btn.setMaximumWidth(30)
                delete_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                delete_btn.clicked.connect(lambda checked, c=category: self.on_delete_category(c.id))
                
                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_widget.setLayout(actions_layout)
                
                self.categories_table.setCellWidget(row, 4, actions_widget)
        
        finally:
            session.close()
    
    def load_brands(self):
        """Load brands"""
        session = db.get_session()
        try:
            brands = session.query(Brand).order_by(Brand.name).all()
            
            self.brands_table.setRowCount(len(brands))
            
            for row, brand in enumerate(brands):
                self.brands_table.setItem(row, 0, QTableWidgetItem(str(brand.id)))
                self.brands_table.setItem(row, 1, QTableWidgetItem(brand.name))
                
                status = '✓ Aktif' if brand.is_active else '✗ Pasif'
                self.brands_table.setItem(row, 2, QTableWidgetItem(status))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                
                edit_btn = QPushButton('✏️')
                edit_btn.setMaximumWidth(30)
                edit_btn.clicked.connect(lambda checked, b=brand: self.on_edit_brand(b.id))
                
                delete_btn = QPushButton('🗑️')
                delete_btn.setMaximumWidth(30)
                delete_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                delete_btn.clicked.connect(lambda checked, b=brand: self.on_delete_brand(b.id))
                
                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_widget.setLayout(actions_layout)
                
                self.brands_table.setCellWidget(row, 3, actions_widget)
        
        finally:
            session.close()
    
    def on_add_category(self):
        """Add category"""
        dialog = CategoryDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_categories()
    
    def on_edit_category(self, category_id):
        """Edit category"""
        dialog = CategoryDialog(self, category_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_categories()
    
    def on_delete_category(self, category_id):
        """Delete category"""
        reply = QMessageBox.question(
            self,
            'Kategori Sil',
            'Bu kategoriyi silmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                category = session.query(Category).get(category_id)
                if category:
                    session.delete(category)
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Kategori silindi!')
                    self.load_categories()
            
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'Kategori silinemedi: {str(e)}')
            
            finally:
                session.close()
    
    def on_add_brand(self):
        """Add brand"""
        dialog = BrandDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_brands()
    
    def on_edit_brand(self, brand_id):
        """Edit brand"""
        dialog = BrandDialog(self, brand_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_brands()
    
    def on_delete_brand(self, brand_id):
        """Delete brand"""
        reply = QMessageBox.question(
            self,
            'Marka Sil',
            'Bu markayı silmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                brand = session.query(Brand).get(brand_id)
                if brand:
                    session.delete(brand)
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Marka silindi!')
                    self.load_brands()
            
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'Marka silinemedi: {str(e)}')
            
            finally:
                session.close()


class CategoryDialog(QDialog):
    """Category add/edit dialog"""
    
    def __init__(self, parent, category_id=None):
        super().__init__(parent)
        self.category_id = category_id
        self.init_ui()
        
        if category_id:
            self.load_category()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Kategori Ekle' if not self.category_id else 'Kategori Düzenle')
        self.setMinimumWidth(400)
        
        layout = QFormLayout()
        
        # Name
        self.name_input = QLineEdit()
        layout.addRow('Kategori Adı:', self.name_input)
        
        # VAT rate
        self.vat_input = QDoubleSpinBox()
        self.vat_input.setRange(0, 100)
        self.vat_input.setValue(18)
        self.vat_input.setSuffix(' %')
        layout.addRow('KDV Oranı:', self.vat_input)
        
        # Description
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addRow('Açıklama:', self.desc_input)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton('💾 Kaydet')
        save_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        save_btn.clicked.connect(self.on_save)
        
        cancel_btn = QPushButton('❌ İptal')
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addRow(buttons_layout)
        
        self.setLayout(layout)
    
    def load_category(self):
        """Load category data"""
        session = db.get_session()
        try:
            category = session.query(Category).get(self.category_id)
            if category:
                self.name_input.setText(category.name)
                self.vat_input.setValue(category.vat_rate)
                if category.description:
                    self.desc_input.setText(category.description)
        finally:
            session.close()
    
    def on_save(self):
        """Save category"""
        if not self.name_input.text():
            QMessageBox.warning(self, 'Hata', 'Kategori adı gereklidir!')
            return
        
        session = db.get_session()
        try:
            if self.category_id:
                category = session.query(Category).get(self.category_id)
            else:
                category = Category()
            
            category.name = self.name_input.text()
            category.vat_rate = self.vat_input.value()
            category.description = self.desc_input.toPlainText()
            
            if not self.category_id:
                session.add(category)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Kategori kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Kategori kaydedilemedi: {str(e)}')
        
        finally:
            session.close()


class BrandDialog(QDialog):
    """Brand add/edit dialog"""
    
    def __init__(self, parent, brand_id=None):
        super().__init__(parent)
        self.brand_id = brand_id
        self.init_ui()
        
        if brand_id:
            self.load_brand()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Marka Ekle' if not self.brand_id else 'Marka Düzenle')
        self.setMinimumWidth(400)
        
        layout = QFormLayout()
        
        # Name
        self.name_input = QLineEdit()
        layout.addRow('Marka Adı:', self.name_input)
        
        # Description
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addRow('Açıklama:', self.desc_input)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton('💾 Kaydet')
        save_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        save_btn.clicked.connect(self.on_save)
        
        cancel_btn = QPushButton('❌ İptal')
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addRow(buttons_layout)
        
        self.setLayout(layout)
    
    def load_brand(self):
        """Load brand data"""
        session = db.get_session()
        try:
            brand = session.query(Brand).get(self.brand_id)
            if brand:
                self.name_input.setText(brand.name)
                if brand.description:
                    self.desc_input.setText(brand.description)
        finally:
            session.close()
    
    def on_save(self):
        """Save brand"""
        if not self.name_input.text():
            QMessageBox.warning(self, 'Hata', 'Marka adı gereklidir!')
            return
        
        session = db.get_session()
        try:
            if self.brand_id:
                brand = session.query(Brand).get(self.brand_id)
            else:
                brand = Brand()
            
            brand.name = self.name_input.text()
            brand.description = self.desc_input.toPlainText()
            
            if not self.brand_id:
                session.add(brand)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Marka kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Marka kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
