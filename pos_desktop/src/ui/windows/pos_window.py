"""POS Sales Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QLineEdit, QTableWidget, QTableWidgetItem, QFrame, QMessageBox,
                            QHeaderView, QSpinBox, QDoubleSpinBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from datetime import datetime
from ...models.database import db
from ...models.product import Product
from ...models.sale import Sale, SaleItem, Payment
from ...models.stock import StockMovement
from ...models.cash import CashSession
from decimal import Decimal


class POSWindow(QWidget):
    """POS Sales interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.cart_items = []
        self.init_ui()
        self.check_cash_session()
    
    def init_ui(self):
        """Initialize UI"""
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Left panel - Product search and cart
        left_panel = QVBoxLayout()
        left_panel.setSpacing(15)
        
        # Barcode search
        search_layout = QHBoxLayout()
        search_label = QLabel('Ürün Ara:')
        search_label.setStyleSheet('color: rgb(44, 62, 80); font-size: 14px; font-weight: 600; min-width: 80px;')
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText('Barkod okutun veya ürün adı girin...')
        self.barcode_input.setMinimumHeight(45)
        self.barcode_input.returnPressed.connect(self.on_barcode_entered)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.barcode_input, 1)
        left_panel.addLayout(search_layout)
        
        # Cart table
        cart_label = QLabel('Sepet')
        cart_font = QFont('Segoe UI', 16, QFont.Weight.Bold)
        cart_label.setFont(cart_font)
        cart_label.setStyleSheet('color: rgb(44, 62, 80); margin-top: 15px; margin-bottom: 10px;')
        left_panel.addWidget(cart_label)
        
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(6)
        self.cart_table.setHorizontalHeaderLabels(['Ürün', 'Birim Fiyat', 'Miktar', 'KDV', 'Toplam', ''])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cart_table.setStyleSheet('''
            QTableWidget {
                background-color: white;
                border: 1px solid rgb(221, 221, 221);
                border-radius: 4px;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: rgb(52, 73, 94);
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        ''')
        left_panel.addWidget(self.cart_table)
        
        # Cart actions
        cart_actions = QHBoxLayout()
        
        self.clear_cart_btn = QPushButton('🗑️ Sepeti Temizle')
        self.clear_cart_btn.clicked.connect(self.clear_cart)
        self.clear_cart_btn.setMinimumHeight(40)
        
        self.park_sale_btn = QPushButton('⏸️ Park Et')
        self.park_sale_btn.clicked.connect(self.park_sale)
        self.park_sale_btn.setMinimumHeight(40)
        
        cart_actions.addWidget(self.clear_cart_btn)
        cart_actions.addWidget(self.park_sale_btn)
        left_panel.addLayout(cart_actions)
        
        main_layout.addLayout(left_panel, 2)
        
        # Right panel - Totals and payment
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, 1)
        
        self.setLayout(main_layout)
        
        # Set focus to barcode input
        self.barcode_input.setFocus()
    
    def create_right_panel(self):
        """Create right panel with totals"""
        panel = QFrame()
        panel.setStyleSheet('''
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid rgb(221, 221, 221);
            }
        ''')
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel('Ödeme Ekranı')
        title_font = QFont('Segoe UI', 18, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet('color: rgb(44, 62, 80); margin-bottom: 15px;')
        layout.addWidget(title)
        
        # Totals section
        totals_frame = QFrame()
        totals_frame.setStyleSheet('background-color: rgb(245, 245, 245); border-radius: 4px; padding: 15px;')
        totals_layout = QVBoxLayout()
        
        self.subtotal_label = self.create_total_row('Ara Toplam:', '0.00 ₺')
        self.vat_label = self.create_total_row('KDV:', '0.00 ₺')
        self.discount_label = self.create_total_row('İndirim:', '0.00 ₺')
        
        # Total with larger font
        total_layout = QHBoxLayout()
        total_title = QLabel('TOPLAM:')
        total_title.setStyleSheet('color: rgb(44, 62, 80); font-size: 20px; font-weight: bold;')
        self.total_label = QLabel('0.00 ₺')
        self.total_label.setStyleSheet('font-size: 32px; font-weight: bold; color: rgb(46, 204, 113);')
        total_layout.addWidget(total_title)
        total_layout.addStretch()
        total_layout.addWidget(self.total_label)
        
        totals_layout.addLayout(self.subtotal_label)
        totals_layout.addLayout(self.vat_label)
        totals_layout.addLayout(self.discount_label)
        totals_layout.addWidget(QLabel())  # Spacer
        totals_layout.addLayout(total_layout)
        
        totals_frame.setLayout(totals_layout)
        layout.addWidget(totals_frame)
        
        layout.addSpacing(20)
        
        # Payment buttons
        self.cash_btn = QPushButton('💵 NAKİT')
        self.cash_btn.setMinimumHeight(60)
        self.cash_btn.setStyleSheet('''
            QPushButton {
                background-color: rgb(46, 204, 113);
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: rgb(39, 174, 96);
            }
        ''')
        self.cash_btn.clicked.connect(lambda: self.complete_sale('cash'))
        layout.addWidget(self.cash_btn)
        
        self.card_btn = QPushButton('💳 KART')
        self.card_btn.setMinimumHeight(60)
        self.card_btn.setStyleSheet('''
            QPushButton {
                background-color: rgb(52, 152, 219);
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: rgb(41, 128, 185);
            }
        ''')
        self.card_btn.clicked.connect(lambda: self.complete_sale('card'))
        layout.addWidget(self.card_btn)
        
        self.credit_btn = QPushButton('📝 VERESİYE')
        self.credit_btn.setMinimumHeight(60)
        self.credit_btn.setStyleSheet('''
            QPushButton {
                background-color: rgb(230, 126, 34);
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: rgb(211, 84, 0);
            }
        ''')
        self.credit_btn.clicked.connect(lambda: self.complete_sale('credit'))
        layout.addWidget(self.credit_btn)
        
        layout.addStretch()
        
        panel.setLayout(layout)
        return panel
    
    def create_total_row(self, label_text, value_text):
        """Create total row layout"""
        layout = QHBoxLayout()
        label = QLabel(label_text)
        label.setStyleSheet('color: rgb(44, 62, 80); font-size: 15px; font-weight: 600;')
        value = QLabel(value_text)
        value.setStyleSheet('color: rgb(44, 62, 80); font-size: 15px; font-weight: bold;')
        value.setProperty('value_label', True)
        
        layout.addWidget(label)
        layout.addStretch()
        layout.addWidget(value)
        
        # Store reference
        if 'Ara Toplam' in label_text:
            self.subtotal_value = value
        elif 'KDV' in label_text:
            self.vat_value = value
        elif 'İndirim' in label_text:
            self.discount_value = value
        
        return layout
    
    def check_cash_session(self):
        """Check if cash session is open"""
        session = db.get_session()
        try:
            open_session = session.query(CashSession).filter_by(
                cashier_id=self.current_user.id,
                status='open'
            ).first()
            
            if not open_session:
                QMessageBox.warning(
                    self,
                    'Kasa Kapalı',
                    'Satış yapabilmek için önce kasayı açmalısınız!'
                )
        
        finally:
            session.close()
    
    def on_barcode_entered(self):
        """Handle barcode/product search"""
        search_text = self.barcode_input.text().strip()
        if not search_text:
            return
        
        session = db.get_session()
        try:
            # Search by barcode or name
            product = session.query(Product).filter(
                Product.is_active == True
            ).filter(
                (Product.barcode == search_text) | 
                (Product.name.ilike(f'%{search_text}%'))
            ).first()
            
            if product:
                if product.stock_quantity <= 0:
                    QMessageBox.warning(self, 'Hata', 'Ürün stokta yok!')
                    self.barcode_input.clear()
                    return
                
                self.add_to_cart(product)
                self.barcode_input.clear()
            else:
                QMessageBox.warning(self, 'Hata', 'Ürün bulunamadı!')
                self.barcode_input.clear()
        
        except Exception as e:
            QMessageBox.critical(self, 'Hata', f'Ürün arama hatası: {str(e)}')
        
        finally:
            session.close()
    
    def add_to_cart(self, product):
        """Add product to cart"""
        # Check if already in cart
        for item in self.cart_items:
            if item['product_id'] == product.id:
                item['quantity'] += 1
                self.update_cart_display()
                return
        
        # Add new item
        self.cart_items.append({
            'product_id': product.id,
            'name': product.name,
            'price': float(product.sale_price),
            'quantity': 1,
            'vat_rate': float(product.vat_rate),
            'unit_type': product.unit_type
        })
        
        self.update_cart_display()
    
    def update_cart_display(self):
        """Update cart table and totals"""
        self.cart_table.setRowCount(len(self.cart_items))
        
        subtotal = 0
        vat_total = 0
        
        for row, item in enumerate(self.cart_items):
            # Product name
            self.cart_table.setItem(row, 0, QTableWidgetItem(item['name']))
            
            # Unit price
            self.cart_table.setItem(row, 1, QTableWidgetItem(f"{item['price']:.2f} ₺"))
            
            # Quantity (editable)
            qty_item = QTableWidgetItem(str(item['quantity']))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 2, qty_item)
            
            # VAT
            self.cart_table.setItem(row, 3, QTableWidgetItem(f"%{item['vat_rate']:.0f}"))
            
            # Line total
            line_total = item['price'] * item['quantity']
            vat_amount = line_total * (item['vat_rate'] / 100)
            
            self.cart_table.setItem(row, 4, QTableWidgetItem(f"{line_total:.2f} ₺"))
            
            # Delete button
            delete_btn = QPushButton('🗑️')
            delete_btn.clicked.connect(lambda checked, r=row: self.remove_from_cart(r))
            self.cart_table.setCellWidget(row, 5, delete_btn)
            
            subtotal += line_total
            vat_total += vat_amount
        
        # Update totals
        total = subtotal + vat_total
        
        self.subtotal_value.setText(f'{subtotal:.2f} ₺')
        self.vat_value.setText(f'{vat_total:.2f} ₺')
        self.discount_value.setText('0.00 ₺')
        self.total_label.setText(f'{total:.2f} ₺')
    
    def remove_from_cart(self, row):
        """Remove item from cart"""
        if 0 <= row < len(self.cart_items):
            del self.cart_items[row]
            self.update_cart_display()
    
    def clear_cart(self):
        """Clear all cart items"""
        if not self.cart_items:
            return
        
        reply = QMessageBox.question(
            self,
            'Sepeti Temizle',
            'Sepetteki tüm ürünleri silmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.cart_items.clear()
            self.update_cart_display()
    
    def park_sale(self):
        """Park current sale for later"""
        if not self.cart_items:
            QMessageBox.warning(self, 'Hata', 'Sepet boş!')
            return
        
        QMessageBox.information(self, 'Bilgi', 'Park işlemi yakında eklenecek...')
    
    def complete_sale(self, payment_method):
        """Complete the sale"""
        if not self.cart_items:
            QMessageBox.warning(self, 'Hata', 'Sepet boş!')
            return
        
        session = db.get_session()
        try:
            # Calculate totals
            subtotal = sum(item['price'] * item['quantity'] for item in self.cart_items)
            vat_total = sum(item['price'] * item['quantity'] * (item['vat_rate'] / 100) for item in self.cart_items)
            total = subtotal + vat_total
            
            # Generate sale number
            sale_number = f'S{datetime.now().strftime("%Y%m%d%H%M%S")}'
            
            # Get cash session
            cash_session = session.query(CashSession).filter_by(
                cashier_id=self.current_user.id,
                status='open'
            ).first()
            
            # Create sale
            sale = Sale(
                sale_number=sale_number,
                cashier_id=self.current_user.id,
                cash_session_id=cash_session.id if cash_session else None,
                subtotal=subtotal,
                vat_total=vat_total,
                total_amount=total,
                paid_amount=total,
                status='completed',
                sale_date=datetime.utcnow()
            )
            session.add(sale)
            session.flush()
            
            # Add sale items and update stock
            for item in self.cart_items:
                sale_item = SaleItem(
                    sale_id=sale.id,
                    product_id=item['product_id'],
                    product_name=item['name'],
                    quantity=item['quantity'],
                    unit_price=item['price'],
                    vat_rate=item['vat_rate'],
                    line_total=item['price'] * item['quantity']
                )
                session.add(sale_item)
                
                # Update product stock
                product = session.query(Product).get(item['product_id'])
                if product:
                    old_qty = product.stock_quantity
                    product.stock_quantity -= item['quantity']
                    
                    # Log stock movement
                    movement = StockMovement(
                        product_id=product.id,
                        user_id=self.current_user.id,
                        movement_type='out',
                        quantity=item['quantity'],
                        previous_quantity=old_qty,
                        new_quantity=product.stock_quantity,
                        reference_type='sale',
                        reference_id=sale.id,
                        movement_date=datetime.utcnow()
                    )
                    session.add(movement)
            
            # Add payment
            payment = Payment(
                sale_id=sale.id,
                payment_method=payment_method,
                amount=total,
                payment_date=datetime.utcnow()
            )
            session.add(payment)
            
            session.commit()
            
            QMessageBox.information(
                self,
                'Başarılı',
                f'Satış tamamlandı!\nFiş No: {sale_number}\nToplam: {total:.2f} ₺'
            )
            
            # Clear cart
            self.cart_items.clear()
            self.update_cart_display()
            self.barcode_input.setFocus()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Satış kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
