"""Credit Management Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QMessageBox, QHeaderView, QComboBox,
                            QDoubleSpinBox, QTextEdit, QTabWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime
from sqlalchemy import func
from ...models.database import db
from ...models.credit import CreditTransaction
from ...models.customer import Customer


class CreditWindow(QWidget):
    """Credit management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel('Veresiye Hesap Yönetimi')
        title_font = QFont('Segoe UI', 20, QFont.Weight.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Tabs
        tabs = QTabWidget()
        
        # Transactions tab
        transactions_widget = self.create_transactions_tab()
        tabs.addTab(transactions_widget, 'İşlemler')
        
        # Customers tab
        customers_widget = self.create_customers_tab()
        tabs.addTab(customers_widget, 'Müşteri Bazlı')
        
        layout.addWidget(tabs)
        
        self.setLayout(layout)
    
    def create_transactions_tab(self):
        """Create transactions tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Summary cards
        summary_layout = QHBoxLayout()
        
        session = db.get_session()
        try:
            total_debt = session.query(func.sum(CreditTransaction.amount)).filter(
                CreditTransaction.transaction_type == 'debt'
            ).scalar() or 0
            
            total_payment = session.query(func.sum(CreditTransaction.amount)).filter(
                CreditTransaction.transaction_type == 'payment'
            ).scalar() or 0
            
            balance = total_debt - total_payment
        finally:
            session.close()
        
        debt_card = self.create_summary_card('Toplam Borç', f'{total_debt:.2f} ₺', 'rgb(231, 76, 60)')
        summary_layout.addWidget(debt_card)
        
        payment_card = self.create_summary_card('Toplam Ödeme', f'{total_payment:.2f} ₺', 'rgb(46, 204, 113)')
        summary_layout.addWidget(payment_card)
        
        balance_card = self.create_summary_card('Kalan Bakiye', f'{balance:.2f} ₺', 'rgb(52, 152, 219)')
        summary_layout.addWidget(balance_card)
        
        layout.addLayout(summary_layout)
        
        # Filters
        filter_layout = QHBoxLayout()
        
        self.trans_search_input = QLineEdit()
        self.trans_search_input.setPlaceholderText('Müşteri veya fiş ara...')
        self.trans_search_input.setMinimumWidth(300)
        self.trans_search_input.textChanged.connect(self.load_transactions)
        filter_layout.addWidget(self.trans_search_input)
        
        self.trans_type_filter = QComboBox()
        self.trans_type_filter.addItems(['Tümü', 'Borç', 'Ödeme'])
        self.trans_type_filter.currentTextChanged.connect(self.load_transactions)
        filter_layout.addWidget(self.trans_type_filter)
        
        filter_layout.addStretch()
        
        payment_btn = QPushButton('+ Ödeme Al')
        payment_btn.setStyleSheet('background-color: rgb(46, 204, 113); min-height: 45px;')
        payment_btn.clicked.connect(self.on_add_payment)
        filter_layout.addWidget(payment_btn)
        
        layout.addLayout(filter_layout)
        
        # Transactions table
        self.trans_table = QTableWidget()
        self.trans_table.setColumnCount(7)
        self.trans_table.setHorizontalHeaderLabels([
            'Tarih', 'Müşteri', 'Tip', 'Tutar', 'Fiş No', 'Açıklama', 'Kullanıcı'
        ])
        self.trans_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.trans_table)
        
        self.load_transactions()
        
        widget.setLayout(layout)
        return widget
    
    def create_customers_tab(self):
        """Create customers tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Search
        search_layout = QHBoxLayout()
        
        self.cust_search_input = QLineEdit()
        self.cust_search_input.setPlaceholderText('Müşteri ara...')
        self.cust_search_input.setMinimumWidth(300)
        self.cust_search_input.textChanged.connect(self.load_customers_credit)
        search_layout.addWidget(self.cust_search_input)
        
        search_layout.addStretch()
        
        layout.addLayout(search_layout)
        
        # Customers table
        self.cust_table = QTableWidget()
        self.cust_table.setColumnCount(6)
        self.cust_table.setHorizontalHeaderLabels([
            'Müşteri', 'Telefon', 'Toplam Borç', 'Toplam Ödeme', 'Bakiye', 'İşlemler'
        ])
        self.cust_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.cust_table)
        
        self.load_customers_credit()
        
        widget.setLayout(layout)
        return widget
    
    def create_summary_card(self, title, value, color):
        """Create summary card"""
        card = QWidget()
        card.setStyleSheet(f'background-color: white; border-left: 4px solid {color}; border-radius: 4px;')
        card.setMinimumHeight(100)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        
        title_label = QLabel(title)
        title_label.setStyleSheet('font-size: 14px; color: rgb(127, 140, 141);')
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f'font-size: 24px; font-weight: bold; color: {color};')
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        card.setLayout(layout)
        return card
    
    def load_transactions(self):
        """Load credit transactions"""
        session = db.get_session()
        try:
            query = session.query(CreditTransaction).join(Customer)
            
            search_text = self.trans_search_input.text()
            if search_text:
                pattern = f'%{search_text}%'
                query = query.filter(
                    (Customer.name.ilike(pattern)) |
                    (Customer.phone.ilike(pattern)) |
                    (CreditTransaction.notes.ilike(pattern))
                )
            
            trans_type = self.trans_type_filter.currentText()
            if trans_type == 'Borç':
                query = query.filter(CreditTransaction.transaction_type == 'debt')
            elif trans_type == 'Ödeme':
                query = query.filter(CreditTransaction.transaction_type == 'payment')
            
            transactions = query.order_by(CreditTransaction.transaction_date.desc()).limit(200).all()
            self.trans_table.setRowCount(len(transactions))
            
            for row, trans in enumerate(transactions):
                date_str = trans.transaction_date.strftime('%d.%m.%Y %H:%M')
                self.trans_table.setItem(row, 0, QTableWidgetItem(date_str))
                self.trans_table.setItem(row, 1, QTableWidgetItem(trans.customer.name))
                
                trans_type_label = 'Borç' if trans.transaction_type == 'debt' else 'Ödeme'
                type_item = QTableWidgetItem(trans_type_label)
                if trans.transaction_type == 'debt':
                    type_item.setForeground(Qt.GlobalColor.red)
                else:
                    type_item.setForeground(Qt.GlobalColor.darkGreen)
                self.trans_table.setItem(row, 2, type_item)
                
                amount_str = f'{trans.amount:.2f} ₺'
                self.trans_table.setItem(row, 3, QTableWidgetItem(amount_str))
                self.trans_table.setItem(row, 4, QTableWidgetItem(str(trans.sale_id or '-')))
                self.trans_table.setItem(row, 5, QTableWidgetItem(trans.notes or '-'))
                self.trans_table.setItem(row, 6, QTableWidgetItem(trans.user.full_name))
        
        finally:
            session.close()
    
    def load_customers_credit(self):
        """Load customers with credit balance"""
        session = db.get_session()
        try:
            query = session.query(Customer).filter(Customer.credit_limit > 0)
            
            search_text = self.cust_search_input.text()
            if search_text:
                pattern = f'%{search_text}%'
                query = query.filter(
                    (Customer.name.ilike(pattern)) |
                    (Customer.phone.ilike(pattern))
                )
            
            customers = query.order_by(Customer.name).all()
            self.cust_table.setRowCount(len(customers))
            
            for row, customer in enumerate(customers):
                self.cust_table.setItem(row, 0, QTableWidgetItem(customer.name))
                self.cust_table.setItem(row, 1, QTableWidgetItem(customer.phone or '-'))
                
                # Calculate totals
                debt_total = session.query(func.sum(CreditTransaction.amount)).filter(
                    CreditTransaction.customer_id == customer.id,
                    CreditTransaction.transaction_type == 'debt'
                ).scalar() or 0
                
                payment_total = session.query(func.sum(CreditTransaction.amount)).filter(
                    CreditTransaction.customer_id == customer.id,
                    CreditTransaction.transaction_type == 'payment'
                ).scalar() or 0
                
                balance = debt_total - payment_total
                
                self.cust_table.setItem(row, 2, QTableWidgetItem(f'{debt_total:.2f} ₺'))
                self.cust_table.setItem(row, 3, QTableWidgetItem(f'{payment_total:.2f} ₺'))
                
                balance_item = QTableWidgetItem(f'{balance:.2f} ₺')
                if balance > 0:
                    balance_item.setForeground(Qt.GlobalColor.red)
                self.cust_table.setItem(row, 4, balance_item)
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                
                view_btn = QPushButton('Hesap Özeti')
                view_btn.clicked.connect(lambda checked, c=customer: self.on_view_statement(c.id))
                
                pay_btn = QPushButton('Ödeme Al')
                pay_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
                pay_btn.clicked.connect(lambda checked, c=customer: self.on_add_payment(c.id))
                pay_btn.setEnabled(balance > 0)
                
                actions_layout.addWidget(view_btn)
                actions_layout.addWidget(pay_btn)
                actions_widget.setLayout(actions_layout)
                
                self.cust_table.setCellWidget(row, 5, actions_widget)
        
        finally:
            session.close()
    
    def on_add_payment(self, customer_id=None):
        """Add payment dialog"""
        dialog = PaymentDialog(self, customer_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_transactions()
            self.load_customers_credit()
    
    def on_view_statement(self, customer_id):
        """View customer statement"""
        dialog = StatementDialog(self, customer_id)
        dialog.exec()


class PaymentDialog(QDialog):
    """Payment dialog"""
    
    def __init__(self, parent, customer_id=None):
        super().__init__(parent)
        self.customer_id = customer_id
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Ödeme Al')
        self.setMinimumWidth(450)
        
        layout = QFormLayout()
        
        self.customer_combo = QComboBox()
        self.load_customers()
        if self.customer_id:
            index = self.customer_combo.findData(self.customer_id)
            if index >= 0:
                self.customer_combo.setCurrentIndex(index)
        layout.addRow('Müşteri:', self.customer_combo)
        
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 1000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(' ₺')
        layout.addRow('Tutar:', self.amount_spin)
        
        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(80)
        layout.addRow('Açıklama:', self.description_input)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton('Kaydet')
        save_btn.setStyleSheet('background-color: rgb(46, 204, 113); min-height: 45px;')
        save_btn.clicked.connect(self.on_save)
        
        cancel_btn = QPushButton('İptal')
        cancel_btn.setStyleSheet('background-color: rgb(231, 76, 60); min-height: 45px;')
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addRow(buttons_layout)
        
        self.setLayout(layout)
    
    def load_customers(self):
        """Load customers with credit"""
        session = db.get_session()
        try:
            customers = session.query(Customer).filter(Customer.credit_limit > 0).all()
            for customer in customers:
                self.customer_combo.addItem(f'{customer.name} - {customer.phone}', customer.id)
        finally:
            session.close()
    
    def on_save(self):
        """Save payment"""
        if not self.customer_combo.currentData():
            QMessageBox.warning(self, 'Hata', 'Müşteri seçiniz!')
            return
        
        if self.amount_spin.value() <= 0:
            QMessageBox.warning(self, 'Hata', 'Geçerli bir tutar giriniz!')
            return
        
        session = db.get_session()
        try:
            customer = session.query(Customer).get(self.customer_combo.currentData())
            if not customer:
                QMessageBox.warning(self, 'Hata', 'Müşteri bulunamadı!')
                return

            previous_balance = customer.credit_balance or 0.0
            new_balance = max(0.0, previous_balance - self.amount_spin.value())

            transaction = CreditTransaction()
            transaction.customer_id = customer.id
            transaction.transaction_type = 'payment'
            transaction.amount = self.amount_spin.value()
            transaction.previous_balance = previous_balance
            transaction.new_balance = new_balance
            transaction.notes = self.description_input.toPlainText() or None
            transaction.user_id = self.parent().current_user.id
            transaction.payment_method = 'cash'

            customer.credit_balance = new_balance

            session.add(transaction)
            session.commit()
            # #region agent log
            import json, time
            with open(r'c:\Users\Win11\Desktop\posumburda\debug-57168b.log','a',encoding='utf-8') as _f:
                _f.write(json.dumps({'sessionId':'57168b','runId':'post-fix','hypothesisId':'H2','location':'credit_window.py:on_save','message':'payment saved','data':{'previous_balance':previous_balance,'new_balance':new_balance},'timestamp':int(time.time()*1000)},ensure_ascii=False)+'\n')
            # #endregion

            QMessageBox.information(self, 'Başarılı', 'Ödeme kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Ödeme kaydedilemedi: {str(e)}')
        
        finally:
            session.close()


class StatementDialog(QDialog):
    """Customer statement dialog"""
    
    def __init__(self, parent, customer_id):
        super().__init__(parent)
        self.customer_id = customer_id
        self.init_ui()
        self.load_statement()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Hesap Özeti')
        self.setMinimumSize(700, 500)
        
        layout = QVBoxLayout()
        
        # Customer info
        self.info_label = QLabel()
        self.info_label.setStyleSheet('font-size: 16px; font-weight: bold; padding: 10px;')
        layout.addWidget(self.info_label)
        
        # Balance
        self.balance_label = QLabel()
        self.balance_label.setStyleSheet('font-size: 18px; font-weight: bold; padding: 10px;')
        layout.addWidget(self.balance_label)
        
        # Transactions table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            'Tarih', 'Tip', 'Tutar', 'Fiş No', 'Açıklama'
        ])
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        # Close button
        close_btn = QPushButton('Kapat')
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)
    
    def load_statement(self):
        """Load customer statement"""
        session = db.get_session()
        try:
            customer = session.query(Customer).get(self.customer_id)
            if not customer:
                return
            
            self.info_label.setText(f'Müşteri: {customer.name} - {customer.phone or ""}')
            
            # Calculate balance
            debt_total = session.query(func.sum(CreditTransaction.amount)).filter(
                CreditTransaction.customer_id == customer.id,
                CreditTransaction.transaction_type == 'debt'
            ).scalar() or 0
            
            payment_total = session.query(func.sum(CreditTransaction.amount)).filter(
                CreditTransaction.customer_id == customer.id,
                CreditTransaction.transaction_type == 'payment'
            ).scalar() or 0
            
            balance = debt_total - payment_total
            
            balance_color = 'rgb(231, 76, 60)' if balance > 0 else 'rgb(46, 204, 113)'
            self.balance_label.setText(f'Bakiye: {balance:.2f} ₺')
            self.balance_label.setStyleSheet(f'font-size: 18px; font-weight: bold; color: {balance_color}; padding: 10px;')
            
            # Load transactions
            transactions = session.query(CreditTransaction).filter(
                CreditTransaction.customer_id == customer.id
            ).order_by(CreditTransaction.transaction_date.desc()).all()
            
            self.table.setRowCount(len(transactions))
            
            for row, trans in enumerate(transactions):
                date_str = trans.transaction_date.strftime('%d.%m.%Y %H:%M')
                self.table.setItem(row, 0, QTableWidgetItem(date_str))
                
                trans_type = 'Borç' if trans.transaction_type == 'debt' else 'Ödeme'
                type_item = QTableWidgetItem(trans_type)
                if trans.transaction_type == 'debt':
                    type_item.setForeground(Qt.GlobalColor.red)
                else:
                    type_item.setForeground(Qt.GlobalColor.darkGreen)
                self.table.setItem(row, 1, type_item)
                
                self.table.setItem(row, 2, QTableWidgetItem(f'{trans.amount:.2f} ₺'))
                self.table.setItem(row, 3, QTableWidgetItem(str(trans.sale_id or '-')))
                self.table.setItem(row, 4, QTableWidgetItem(trans.notes or '-'))
        
        finally:
            session.close()
