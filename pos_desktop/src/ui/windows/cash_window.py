"""Cash Session Management Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
                            QMessageBox, QHeaderView, QDoubleSpinBox, QTextEdit)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime
from ...models.database import db
from ...models.cash import CashSession, CashTransaction


class CashWindow(QWidget):
    """Cash session management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_sessions()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Status bar
        status_layout = QHBoxLayout()
        
        self.status_label = QLabel('Kasa Durumu: Kontrol ediliyor...')
        status_font = QFont('Segoe UI', 14, QFont.Weight.Bold)
        self.status_label.setFont(status_font)
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.open_btn = QPushButton('🔓 Kasa Aç')
        self.open_btn.setStyleSheet('background-color: rgb(46, 204, 113); min-width: 120px;')
        self.open_btn.clicked.connect(self.on_open_cash)
        status_layout.addWidget(self.open_btn)
        
        self.close_btn = QPushButton('🔒 Kasa Kapat')
        self.close_btn.setStyleSheet('background-color: rgb(231, 76, 60); min-width: 120px;')
        self.close_btn.clicked.connect(self.on_close_cash)
        status_layout.addWidget(self.close_btn)
        
        layout.addLayout(status_layout)
        
        # Sessions table
        sessions_label = QLabel('Kasa Oturumları')
        sessions_label.setStyleSheet('font-size: 16px; font-weight: bold; margin-top: 20px;')
        layout.addWidget(sessions_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Oturum No', 'Kasiyer', 'Açılış', 'Kapanış', 'Başlangıç', 'Beklenen', 'Durum'
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        
        self.update_status()
    
    def update_status(self):
        """Update cash session status"""
        session = db.get_session()
        try:
            open_session = session.query(CashSession).filter_by(
                cashier_id=self.current_user.id,
                status='open'
            ).first()
            
            if open_session:
                self.status_label.setText(f'✓ Kasa Açık - Oturum: {open_session.session_number}')
                self.status_label.setStyleSheet('color: rgb(46, 204, 113); font-size: 14px; font-weight: bold;')
                self.open_btn.setEnabled(False)
                self.close_btn.setEnabled(True)
            else:
                self.status_label.setText('✗ Kasa Kapalı')
                self.status_label.setStyleSheet('color: rgb(231, 76, 60); font-size: 14px; font-weight: bold;')
                self.open_btn.setEnabled(True)
                self.close_btn.setEnabled(False)
        
        finally:
            session.close()
    
    def load_sessions(self):
        """Load cash sessions"""
        session = db.get_session()
        try:
            sessions = session.query(CashSession).order_by(
                CashSession.opening_time.desc()
            ).limit(50).all()
            
            self.table.setRowCount(len(sessions))
            
            for row, cash_session in enumerate(sessions):
                self.table.setItem(row, 0, QTableWidgetItem(str(cash_session.id)))
                self.table.setItem(row, 1, QTableWidgetItem(cash_session.session_number))
                self.table.setItem(row, 2, QTableWidgetItem(cash_session.cashier.full_name))
                self.table.setItem(row, 3, QTableWidgetItem(
                    cash_session.opening_time.strftime('%d.%m.%Y %H:%M')
                ))
                
                closing = cash_session.closing_time.strftime('%d.%m.%Y %H:%M') if cash_session.closing_time else '-'
                self.table.setItem(row, 4, QTableWidgetItem(closing))
                
                self.table.setItem(row, 5, QTableWidgetItem(f'{cash_session.opening_balance:.2f} ₺'))
                self.table.setItem(row, 6, QTableWidgetItem(f'{cash_session.expected_balance:.2f} ₺'))
                
                status_text = 'Açık' if cash_session.status == 'open' else 'Kapalı'
                status_item = QTableWidgetItem(status_text)
                if cash_session.status == 'open':
                    status_item.setForeground(Qt.GlobalColor.green)
                self.table.setItem(row, 7, status_item)
        
        finally:
            session.close()
    
    def on_open_cash(self):
        """Open cash session"""
        dialog = OpenCashDialog(self, self.current_user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.update_status()
            self.load_sessions()
    
    def on_close_cash(self):
        """Close cash session"""
        dialog = CloseCashDialog(self, self.current_user)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.update_status()
            self.load_sessions()


class OpenCashDialog(QDialog):
    """Open cash session dialog"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent)
        self.current_user = current_user
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Kasa Aç')
        self.setMinimumWidth(400)
        
        layout = QFormLayout()
        
        # Opening balance
        self.balance_input = QDoubleSpinBox()
        self.balance_input.setRange(0, 999999)
        self.balance_input.setDecimals(2)
        self.balance_input.setValue(1000)
        self.balance_input.setSuffix(' ₺')
        layout.addRow('Başlangıç Parası:', self.balance_input)
        
        # Notes
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        layout.addRow('Notlar:', self.notes_input)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton('✓ Kasa Aç')
        save_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        save_btn.clicked.connect(self.on_save)
        
        cancel_btn = QPushButton('✗ İptal')
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addRow(buttons_layout)
        
        self.setLayout(layout)
    
    def on_save(self):
        """Save and open cash session"""
        session = db.get_session()
        try:
            # Check if already open
            existing = session.query(CashSession).filter_by(
                cashier_id=self.current_user.id,
                status='open'
            ).first()
            
            if existing:
                QMessageBox.warning(self, 'Hata', 'Zaten açık bir kasa oturumunuz var!')
                return
            
            # Create session
            session_number = f'CS{datetime.now().strftime("%Y%m%d%H%M%S")}'
            
            cash_session = CashSession(
                session_number=session_number,
                cashier_id=self.current_user.id,
                opening_balance=self.balance_input.value(),
                opening_time=datetime.utcnow(),
                opening_notes=self.notes_input.toPlainText(),
                status='open'
            )
            
            session.add(cash_session)
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', f'Kasa açıldı!\nOturum: {session_number}')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Kasa açılamadı: {str(e)}')
        
        finally:
            session.close()


class CloseCashDialog(QDialog):
    """Close cash session dialog"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent)
        self.current_user = current_user
        self.cash_session = None
        self.init_ui()
        self.load_session()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Kasa Kapat')
        self.setMinimumWidth(400)
        
        layout = QFormLayout()
        
        # Session info
        self.session_label = QLabel()
        self.session_label.setStyleSheet('font-weight: bold;')
        layout.addRow('Oturum:', self.session_label)
        
        self.expected_label = QLabel()
        self.expected_label.setStyleSheet('font-size: 16px; color: rgb(52, 152, 219);')
        layout.addRow('Beklenen Bakiye:', self.expected_label)
        
        # Actual balance
        self.actual_input = QDoubleSpinBox()
        self.actual_input.setRange(0, 999999)
        self.actual_input.setDecimals(2)
        self.actual_input.setSuffix(' ₺')
        self.actual_input.valueChanged.connect(self.calculate_difference)
        layout.addRow('Sayılan Bakiye:', self.actual_input)
        
        # Difference
        self.diff_label = QLabel('0.00 ₺')
        self.diff_label.setStyleSheet('font-size: 16px; font-weight: bold;')
        layout.addRow('Fark:', self.diff_label)
        
        # Notes
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        layout.addRow('Notlar:', self.notes_input)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton('✓ Kasa Kapat')
        save_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
        save_btn.clicked.connect(self.on_save)
        
        cancel_btn = QPushButton('✗ İptal')
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addRow(buttons_layout)
        
        self.setLayout(layout)
    
    def load_session(self):
        """Load current session"""
        session = db.get_session()
        try:
            self.cash_session = session.query(CashSession).filter_by(
                cashier_id=self.current_user.id,
                status='open'
            ).first()
            
            if not self.cash_session:
                QMessageBox.warning(self, 'Hata', 'Açık kasa oturumu bulunamadı!')
                self.reject()
                return
            
            # Calculate expected
            from ...models.sale import Sale, Payment
            from sqlalchemy import func as sqla_func
            
            sales_total = session.query(sqla_func.sum(Payment.amount)).filter(
                Payment.payment_method == 'cash',
                Sale.cash_session_id == self.cash_session.id
            ).join(Sale).scalar() or 0
            
            expected = self.cash_session.opening_balance + sales_total
            self.cash_session.expected_balance = expected
            
            self.session_label.setText(self.cash_session.session_number)
            self.expected_label.setText(f'{expected:.2f} ₺')
            self.actual_input.setValue(expected)
        
        finally:
            session.close()
    
    def calculate_difference(self):
        """Calculate difference"""
        if self.cash_session:
            diff = self.actual_input.value() - self.cash_session.expected_balance
            self.diff_label.setText(f'{diff:.2f} ₺')
            
            if diff > 0:
                self.diff_label.setStyleSheet('font-size: 16px; font-weight: bold; color: rgb(46, 204, 113);')
            elif diff < 0:
                self.diff_label.setStyleSheet('font-size: 16px; font-weight: bold; color: rgb(231, 76, 60);')
            else:
                self.diff_label.setStyleSheet('font-size: 16px; font-weight: bold; color: rgb(127, 140, 141);')
    
    def on_save(self):
        """Close cash session"""
        session = db.get_session()
        try:
            cash_session = session.query(CashSession).get(self.cash_session.id)
            
            if not cash_session:
                QMessageBox.warning(self, 'Hata', 'Oturum bulunamadı!')
                return
            
            cash_session.actual_balance = self.actual_input.value()
            cash_session.difference = self.actual_input.value() - cash_session.expected_balance
            cash_session.closing_time = datetime.utcnow()
            cash_session.closing_notes = self.notes_input.toPlainText()
            cash_session.status = 'closed'
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Kasa kapatıldı!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Kasa kapatılamadı: {str(e)}')
        
        finally:
            session.close()
