"""Reports Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit,
                            QComboBox, QFrame, QGridLayout)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime, timedelta
from ...models.database import db
from ...models.sale import Sale
from ...models.product import Product
from ...models.expense import Expense
from sqlalchemy import func


class ReportsWindow(QWidget):
    """Reports and analytics interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_summary()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Date range selector
        date_layout = QHBoxLayout()
        
        date_label = QLabel('Tarih Aralığı:')
        date_label.setStyleSheet('font-size: 14px; font-weight: 600;')
        date_layout.addWidget(date_label)
        
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.start_date.setCalendarPopup(True)
        date_layout.addWidget(self.start_date)
        
        date_layout.addWidget(QLabel('-'))
        
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        date_layout.addWidget(self.end_date)
        
        refresh_btn = QPushButton('🔄 Yenile')
        refresh_btn.setStyleSheet('background-color: rgb(52, 152, 219);')
        refresh_btn.clicked.connect(self.load_summary)
        date_layout.addWidget(refresh_btn)
        
        export_btn = QPushButton('📊 Excel Dışa Aktar')
        export_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        export_btn.clicked.connect(self.on_export)
        date_layout.addWidget(export_btn)
        
        date_layout.addStretch()
        
        layout.addLayout(date_layout)
        
        # Summary cards
        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)
        
        self.sales_card = self.create_summary_card('Toplam Satış', '0 ₺', 'rgb(52, 152, 219)')
        self.count_card = self.create_summary_card('İşlem Sayısı', '0', 'rgb(46, 204, 113)')
        self.avg_card = self.create_summary_card('Ortalama Sepet', '0 ₺', 'rgb(155, 89, 182)')
        self.expense_card = self.create_summary_card('Toplam Gider', '0 ₺', 'rgb(231, 76, 60)')
        self.profit_card = self.create_summary_card('Net Kâr', '0 ₺', 'rgb(26, 188, 156)')
        
        cards_layout.addWidget(self.sales_card, 0, 0)
        cards_layout.addWidget(self.count_card, 0, 1)
        cards_layout.addWidget(self.avg_card, 0, 2)
        cards_layout.addWidget(self.expense_card, 1, 0)
        cards_layout.addWidget(self.profit_card, 1, 1)
        
        layout.addLayout(cards_layout)
        
        # Top products table
        top_label = QLabel('En Çok Satan Ürünler')
        top_label.setStyleSheet('font-size: 16px; font-weight: bold; margin-top: 10px;')
        layout.addWidget(top_label)
        
        self.top_table = QTableWidget()
        self.top_table.setColumnCount(5)
        self.top_table.setHorizontalHeaderLabels([
            'Sıra', 'Ürün Adı', 'Satış Adedi', 'Toplam Tutar', 'Oran'
        ])
        self.top_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.top_table.setMaximumHeight(300)
        layout.addWidget(self.top_table)
        
        layout.addStretch()
        
        self.setLayout(layout)
    
    def create_summary_card(self, title, value, color):
        """Create summary card"""
        card = QFrame()
        card.setStyleSheet(f'''
            QFrame {{
                background-color: {color};
                border-radius: 8px;
                padding: 20px;
            }}
        ''')
        
        layout = QVBoxLayout()
        
        title_label = QLabel(title)
        title_label.setStyleSheet('color: rgba(255,255,255,0.9); font-size: 13px;')
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet('color: white; font-size: 24px; font-weight: bold;')
        value_label.setProperty('value_label', True)
        layout.addWidget(value_label)
        
        card.setLayout(layout)
        card.value_label = value_label
        
        return card
    
    def load_summary(self):
        """Load summary data"""
        session = db.get_session()
        try:
            start = self.start_date.date().toPyDate()
            end = self.end_date.date().toPyDate()
            
            # Sales summary
            sales_data = session.query(
                func.sum(Sale.total_amount),
                func.count(Sale.id),
                func.avg(Sale.total_amount)
            ).filter(
                Sale.status == 'completed',
                func.date(Sale.sale_date) >= start,
                func.date(Sale.sale_date) <= end
            ).first()
            
            total_sales = sales_data[0] or 0
            count = sales_data[1] or 0
            avg = sales_data[2] or 0
            
            # Expenses
            total_expense = session.query(func.sum(Expense.amount)).filter(
                func.date(Expense.expense_date) >= start,
                func.date(Expense.expense_date) <= end
            ).scalar() or 0
            
            # Profit (simplified)
            profit = total_sales - total_expense
            
            # Update cards
            self.sales_card.value_label.setText(f'{total_sales:,.2f} ₺')
            self.count_card.value_label.setText(f'{count:,}')
            self.avg_card.value_label.setText(f'{avg:,.2f} ₺')
            self.expense_card.value_label.setText(f'{total_expense:,.2f} ₺')
            self.profit_card.value_label.setText(f'{profit:,.2f} ₺')
            
            # Top products
            from ...models.sale import SaleItem
            
            top_products = session.query(
                Product.name,
                func.sum(SaleItem.quantity).label('total_qty'),
                func.sum(SaleItem.line_total).label('total_amount')
            ).join(
                SaleItem, Product.id == SaleItem.product_id
            ).join(
                Sale, SaleItem.sale_id == Sale.id
            ).filter(
                Sale.status == 'completed',
                func.date(Sale.sale_date) >= start,
                func.date(Sale.sale_date) <= end
            ).group_by(
                Product.name
            ).order_by(
                func.sum(SaleItem.line_total).desc()
            ).limit(10).all()
            
            self.top_table.setRowCount(len(top_products))
            
            for row, (name, qty, amount) in enumerate(top_products):
                self.top_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
                self.top_table.setItem(row, 1, QTableWidgetItem(name))
                self.top_table.setItem(row, 2, QTableWidgetItem(f'{qty:.0f}'))
                self.top_table.setItem(row, 3, QTableWidgetItem(f'{amount:,.2f} ₺'))
                
                percentage = (amount / total_sales * 100) if total_sales > 0 else 0
                self.top_table.setItem(row, 4, QTableWidgetItem(f'%{percentage:.1f}'))
        
        except Exception as e:
            print(f"Error loading reports: {e}")
        
        finally:
            session.close()
    
    def on_export(self):
        """Export to Excel"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(self, 'Bilgi', 'Excel dışa aktarma özelliği yakında eklenecek...')
