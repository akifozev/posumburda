"""Returns Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QMessageBox, QHeaderView, QSpinBox,
                            QDoubleSpinBox, QTextEdit, QComboBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime
from ...models.database import db
from ...models.return_sale import Return, ReturnItem
from ...models.sale import Sale, SaleItem
from ...models.product import Product


class ReturnsWindow(QWidget):
    """Returns management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_returns()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel('İade & Değişim Yönetimi')
        title_font = QFont('Segoe UI', 20, QFont.Weight.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Top bar
        top_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('İade No veya Fiş No ara...')
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search)
        top_layout.addWidget(self.search_input)
        
        self.type_filter = QComboBox()
        self.type_filter.addItems(['Tümü', 'İade', 'Değişim'])
        self.type_filter.currentTextChanged.connect(self.on_search)
        top_layout.addWidget(self.type_filter)
        
        top_layout.addStretch()
        
        add_btn = QPushButton('+ Yeni İade/Değişim')
        add_btn.setStyleSheet('background-color: rgb(231, 76, 60); min-height: 45px; font-size: 14px;')
        add_btn.clicked.connect(self.on_add_return)
        top_layout.addWidget(add_btn)
        
        layout.addLayout(top_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'İade No', 'Fiş No', 'Tip', 'Tarih', 'Müşteri', 'Toplam', 'Kullanıcı', 'İşlemler'
        ])
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_returns(self, search_text='', type_filter='Tümü'):
        """Load returns"""
        session = db.get_session()
        try:
            query = session.query(Return).join(Sale)
            
            if search_text:
                pattern = f'%{search_text}%'
                query = query.filter(
                    (Return.return_number.ilike(pattern)) |
                    (Sale.sale_number.ilike(pattern))
                )
            
            if type_filter == 'İade':
                query = query.filter(Return.refund_method == 'cash')
            elif type_filter == 'Değişim':
                query = query.filter(Return.refund_method == 'card')
            
            returns = query.order_by(Return.return_date.desc()).all()
            self.table.setRowCount(len(returns))
            
            for row, ret in enumerate(returns):
                self.table.setItem(row, 0, QTableWidgetItem(ret.return_number))
                self.table.setItem(row, 1, QTableWidgetItem(ret.original_sale.sale_number))
                
                ret_type = 'İade' if ret.refund_method == 'cash' else 'Değişim'
                self.table.setItem(row, 2, QTableWidgetItem(ret_type))
                
                date_str = ret.return_date.strftime('%d.%m.%Y %H:%M')
                self.table.setItem(row, 3, QTableWidgetItem(date_str))
                
                customer_name = ret.original_sale.customer.name if ret.original_sale.customer else 'Misafir'
                self.table.setItem(row, 4, QTableWidgetItem(customer_name))
                
                total = f'{ret.total_amount:.2f} ₺'
                self.table.setItem(row, 5, QTableWidgetItem(total))
                
                self.table.setItem(row, 6, QTableWidgetItem(ret.cashier.full_name))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                
                view_btn = QPushButton('👁️')
                view_btn.setMaximumWidth(35)
                view_btn.clicked.connect(lambda checked, r=ret: self.on_view_return(r.id))
                
                actions_layout.addWidget(view_btn)
                actions_widget.setLayout(actions_layout)
                
                self.table.setCellWidget(row, 7, actions_widget)
        
        finally:
            session.close()
    
    def on_search(self):
        self.load_returns(self.search_input.text(), self.type_filter.currentText())
    
    def on_add_return(self):
        dialog = ReturnDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_returns()
    
    def on_view_return(self, return_id):
        dialog = ReturnDialog(self, return_id, view_only=True)
        dialog.exec()


class ReturnDialog(QDialog):
    """Return/exchange dialog"""
    
    def __init__(self, parent, return_id=None, view_only=False):
        super().__init__(parent)
        self.return_id = return_id
        self.view_only = view_only
        self.sale = None
        self.return_items = []
        self.init_ui()
        
        if return_id:
            self.load_return()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('İade Detayı' if self.view_only else 'Yeni İade/Değişim')
        self.setMinimumSize(800, 600)
        
        layout = QVBoxLayout()
        
        # Sale search
        if not self.return_id:
            search_layout = QHBoxLayout()
            
            self.receipt_input = QLineEdit()
            self.receipt_input.setPlaceholderText('Fiş numarası...')
            search_layout.addWidget(self.receipt_input)
            
            search_btn = QPushButton('🔍 Ara')
            search_btn.clicked.connect(self.on_search_sale)
            search_layout.addWidget(search_btn)
            
            layout.addLayout(search_layout)
        
        # Sale info
        self.sale_info = QLabel('Fiş bilgisi burada görünecek')
        self.sale_info.setStyleSheet('padding: 10px; background-color: rgb(236, 240, 241); border-radius: 4px;')
        layout.addWidget(self.sale_info)
        
        # Return type
        if not self.view_only:
            type_layout = QHBoxLayout()
            type_layout.addWidget(QLabel('İşlem Tipi:'))
            
            self.return_type_combo = QComboBox()
            self.return_type_combo.addItems(['İade', 'Değişim'])
            type_layout.addWidget(self.return_type_combo)
            type_layout.addStretch()
            
            layout.addLayout(type_layout)
        
        # Items
        items_label = QLabel('İade Edilecek Ürünler')
        items_label.setStyleSheet('font-size: 16px; font-weight: bold; margin-top: 10px;')
        layout.addWidget(items_label)
        
        self.items_table = QTableWidget()
        cols = 5 if not self.view_only else 4
        self.items_table.setColumnCount(cols)
        headers = ['Ürün', 'Satılan Adet', 'İade Adedi', 'Birim Fiyat']
        if not self.view_only:
            headers.append('İşlem')
        self.items_table.setHorizontalHeaderLabels(headers)
        self.items_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.items_table)
        
        # Reason
        reason_layout = QFormLayout()
        self.reason_input = QTextEdit()
        self.reason_input.setMaximumHeight(80)
        reason_layout.addRow('İade Nedeni:', self.reason_input)
        layout.addLayout(reason_layout)
        
        # Total
        self.total_label = QLabel('İade Tutarı: 0.00 ₺')
        self.total_label.setStyleSheet('font-size: 18px; font-weight: bold; color: rgb(231, 76, 60);')
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.total_label)
        
        # Buttons
        if not self.view_only:
            buttons_layout = QHBoxLayout()
            
            save_btn = QPushButton('Kaydet')
            save_btn.setStyleSheet('background-color: rgb(231, 76, 60); min-height: 45px;')
            save_btn.clicked.connect(self.on_save)
            
            cancel_btn = QPushButton('İptal')
            cancel_btn.setStyleSheet('background-color: rgb(127, 140, 141); min-height: 45px;')
            cancel_btn.clicked.connect(self.reject)
            
            buttons_layout.addWidget(save_btn)
            buttons_layout.addWidget(cancel_btn)
            
            layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
        if self.view_only:
            self.reason_input.setEnabled(False)
    
    def on_search_sale(self):
        """Search for sale"""
        receipt_number = self.receipt_input.text().strip()
        if not receipt_number:
            QMessageBox.warning(self, 'Hata', 'Fiş numarası giriniz!')
            return
        
        session = db.get_session()
        try:
            sale = session.query(Sale).filter_by(sale_number=receipt_number).first()
            
            if not sale:
                QMessageBox.warning(self, 'Bulunamadı', 'Fiş bulunamadı!')
                return
            
            self.sale = sale
            self.load_sale_items()
        
        finally:
            session.close()
    
    def load_sale_items(self):
        """Load sale items"""
        if not self.sale:
            return
        
        customer_name = self.sale.customer.name if self.sale.customer else 'Misafir'
        date_str = self.sale.sale_date.strftime('%d.%m.%Y %H:%M')
        
        self.sale_info.setText(
            f'Fiş: {self.sale.sale_number} | Tarih: {date_str} | '
            f'Müşteri: {customer_name} | Toplam: {self.sale.total_amount:.2f} ₺'
        )
        
        session = db.get_session()
        try:
            items = session.query(SaleItem).filter_by(sale_id=self.sale.id).all()
            self.items_table.setRowCount(len(items))
            
            for row, item in enumerate(items):
                self.items_table.setItem(row, 0, QTableWidgetItem(item.product.name))
                self.items_table.setItem(row, 1, QTableWidgetItem(str(item.quantity)))
                
                # Return quantity spinner
                qty_spin = QSpinBox()
                qty_spin.setRange(0, item.quantity)
                qty_spin.setValue(0)
                qty_spin.valueChanged.connect(self.on_quantity_changed)
                self.items_table.setCellWidget(row, 2, qty_spin)
                
                self.items_table.setItem(row, 3, QTableWidgetItem(f'{item.unit_price:.2f} ₺'))
                
                if not self.view_only:
                    select_btn = QPushButton('Seç')
                    select_btn.clicked.connect(lambda checked, r=row: self.on_select_item(r))
                    self.items_table.setCellWidget(row, 4, select_btn)
        
        finally:
            session.close()
    
    def on_quantity_changed(self):
        """Handle quantity change"""
        self.calculate_total()
    
    def on_select_item(self, row):
        """Select item for return"""
        qty_spin = self.items_table.cellWidget(row, 2)
        if qty_spin:
            qty_spin.setValue(qty_spin.maximum())
    
    def calculate_total(self):
        """Calculate total return amount"""
        total = 0
        for row in range(self.items_table.rowCount()):
            qty_spin = self.items_table.cellWidget(row, 2)
            if qty_spin and qty_spin.value() > 0:
                price_text = self.items_table.item(row, 3).text().replace(' ₺', '')
                price = float(price_text)
                total += qty_spin.value() * price
        
        self.total_label.setText(f'İade Tutarı: {total:.2f} ₺')
    
    def load_return(self):
        """Load return data"""
        session = db.get_session()
        try:
            ret = session.query(Return).get(self.return_id)
            if ret:
                self.sale = ret.original_sale
                self.load_sale_items()
                
                if ret.reason:
                    self.reason_input.setText(ret.reason)
                
                # Set return quantities
                for ret_item in ret.items:
                    for row in range(self.items_table.rowCount()):
                        product_name = self.items_table.item(row, 0).text()
                        if product_name == ret_item.product.name:
                            qty_spin = self.items_table.cellWidget(row, 2)
                            if qty_spin:
                                qty_spin.setValue(ret_item.quantity)
                            break
                
                self.calculate_total()
        finally:
            session.close()
    
    def on_save(self):
        """Save return"""
        if not self.sale:
            QMessageBox.warning(self, 'Hata', 'Önce fiş arama yapınız!')
            return
        
        # Collect items
        items = []
        for row in range(self.items_table.rowCount()):
            qty_spin = self.items_table.cellWidget(row, 2)
            if qty_spin and qty_spin.value() > 0:
                product_name = self.items_table.item(row, 0).text()
                price_text = self.items_table.item(row, 3).text().replace(' ₺', '')
                
                items.append({
                    'product_name': product_name,
                    'quantity': qty_spin.value(),
                    'unit_price': float(price_text)
                })
        
        if not items:
            QMessageBox.warning(self, 'Hata', 'En az bir ürün seçiniz!')
            return
        
        session = db.get_session()
        try:
            count = session.query(Return).count()
            ret = Return()
            ret.return_number = f'R{datetime.now().strftime("%Y%m%d%H%M%S")}{count + 1:04d}'
            ret.original_sale_id = self.sale.id
            ret.cashier_id = self.parent().current_user.id
            ret.customer_id = self.sale.customer_id
            
            ret.refund_method = 'cash' if self.return_type_combo.currentText() == 'İade' else 'card'
            
            ret.reason = self.reason_input.toPlainText() or None
            
            total = 0
            for item_data in items:
                sale_item = session.query(SaleItem).join(Product).filter(
                    SaleItem.sale_id == self.sale.id,
                    Product.name == item_data['product_name']
                ).first()
                
                if sale_item:
                    ret_item = ReturnItem()
                    ret_item.product_id = sale_item.product_id
                    ret_item.sale_item_id = sale_item.id
                    ret_item.product_name = item_data['product_name']
                    ret_item.quantity = item_data['quantity']
                    ret_item.unit_price = item_data['unit_price']
                    ret_item.line_total = item_data['quantity'] * item_data['unit_price']
                    ret.items.append(ret_item)
                    total += item_data['quantity'] * item_data['unit_price']
            
            ret.total_amount = total
            
            session.add(ret)
            session.commit()
            # #region agent log
            import json, time
            with open(r'c:\Users\Win11\Desktop\posumburda\debug-57168b.log','a',encoding='utf-8') as _f:
                _f.write(json.dumps({'sessionId':'57168b','runId':'post-fix','hypothesisId':'H4','location':'returns_window.py:on_save','message':'return saved','data':{'return_number':ret.return_number,'original_sale_id':ret.original_sale_id,'refund_method':ret.refund_method},'timestamp':int(time.time()*1000)},ensure_ascii=False)+'\n')
            # #endregion
            
            QMessageBox.information(self, 'Başarılı', 'İade kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'İade kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
