"""Dashboard Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                            QFrame, QGridLayout, QScrollArea)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime, timedelta
from ...models.database import db
from ...models.sale import Sale
from ...models.product import Product
from ...models.customer import Customer
from sqlalchemy import func


class DashboardWindow(QWidget):
    """Dashboard with KPIs and statistics"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Welcome header
        header = QLabel(f'Hoş Geldiniz, {self.current_user.full_name}')
        header_font = QFont('Segoe UI', 24, QFont.Weight.Bold)
        header.setFont(header_font)
        header.setStyleSheet('color: rgb(44, 62, 80); margin-bottom: 10px;')
        layout.addWidget(header)
        
        # Subtitle
        subtitle = QLabel('Satış ve stok durumu özeti')
        subtitle.setStyleSheet('color: rgb(127, 140, 141); font-size: 14px; margin-bottom: 20px;')
        layout.addWidget(subtitle)
        
        # KPI Cards Grid
        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(15)
        
        self.today_sales_card = self.create_kpi_card('Bugünkü Satış', '0 ₺', '#3498DB', '📊')
        self.today_count_card = self.create_kpi_card('Bugünkü İşlem', '0 Adet', '#2ECC71', '🛒')
        self.monthly_sales_card = self.create_kpi_card('Aylık Satış', '0 ₺', '#9B59B6', '📈')
        self.products_card = self.create_kpi_card('Toplam Ürün', '0 Adet', '#E67E22', '📦')
        self.critical_stock_card = self.create_kpi_card('Kritik Stok', '0 Ürün', '#E74C3C', '⚠️')
        self.customers_card = self.create_kpi_card('Müşteriler', '0 Kişi', '#1ABC9C', '👥')
        
        kpi_grid.addWidget(self.today_sales_card, 0, 0)
        kpi_grid.addWidget(self.today_count_card, 0, 1)
        kpi_grid.addWidget(self.monthly_sales_card, 0, 2)
        kpi_grid.addWidget(self.products_card, 1, 0)
        kpi_grid.addWidget(self.critical_stock_card, 1, 1)
        kpi_grid.addWidget(self.customers_card, 1, 2)
        
        layout.addLayout(kpi_grid)
        
        # Recent activity section
        activity_label = QLabel('Son Satışlar')
        activity_font = QFont('Segoe UI', 18, QFont.Weight.Bold)
        activity_label.setFont(activity_font)
        activity_label.setStyleSheet('color: rgb(44, 62, 80); margin-top: 20px; margin-bottom: 10px;')
        layout.addWidget(activity_label)
        
        self.activity_frame = QFrame()
        self.activity_frame.setStyleSheet('''
            QFrame {
                background-color: white;
                border-radius: 8px;
                border: 1px solid rgb(221, 221, 221);
            }
        ''')
        self.activity_layout = QVBoxLayout()
        self.activity_layout.setContentsMargins(15, 15, 15, 15)
        self.activity_frame.setLayout(self.activity_layout)
        
        layout.addWidget(self.activity_frame)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def create_kpi_card(self, title, value, color, icon):
        """Create KPI card widget"""
        card = QFrame()
        
        # Convert hex to RGB
        color_map = {
            '#3498DB': 'rgb(52, 152, 219)',
            '#2ECC71': 'rgb(46, 204, 113)',
            '#9B59B6': 'rgb(155, 89, 182)',
            '#E67E22': 'rgb(230, 126, 34)',
            '#E74C3C': 'rgb(231, 76, 60)',
            '#1ABC9C': 'rgb(26, 188, 156)',
        }
        rgb_color = color_map.get(color, color)
        
        card.setStyleSheet(f'''
            QFrame {{
                background-color: {rgb_color};
                border-radius: 8px;
                padding: 20px;
            }}
        ''')
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setStyleSheet('color: white; font-size: 36px;')
        icon_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(icon_label)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet('color: rgba(255,255,255,0.95); font-size: 14px; font-weight: 600;')
        layout.addWidget(title_label)
        
        # Value
        value_label = QLabel(value)
        value_label.setStyleSheet('color: white; font-size: 28px; font-weight: bold;')
        value_label.setProperty('value_label', True)  # For updating later
        layout.addWidget(value_label)
        
        card.setLayout(layout)
        card.value_label = value_label  # Store reference
        return card
    
    def load_data(self):
        """Load dashboard data"""
        session = db.get_session()
        try:
            # Today's sales
            today = datetime.now().date()
            today_sales = session.query(func.sum(Sale.total_amount), func.count(Sale.id)).filter(
                func.date(Sale.sale_date) == today,
                Sale.status == 'completed'
            ).first()
            
            today_total = today_sales[0] or 0
            today_count = today_sales[1] or 0
            
            # Update cards
            self.today_sales_card.value_label.setText(f'{today_total:,.2f} ₺')
            self.today_count_card.value_label.setText(f'{today_count} Adet')
            
            # Monthly sales
            month_start = today.replace(day=1)
            monthly_sales = session.query(func.sum(Sale.total_amount)).filter(
                Sale.sale_date >= month_start,
                Sale.status == 'completed'
            ).scalar() or 0
            
            self.monthly_sales_card.value_label.setText(f'{monthly_sales:,.2f} ₺')
            
            # Products count
            products_count = session.query(func.count(Product.id)).filter(
                Product.is_active == True
            ).scalar() or 0
            
            self.products_card.value_label.setText(f'{products_count} Adet')
            
            # Critical stock
            critical_count = session.query(func.count(Product.id)).filter(
                Product.is_active == True,
                Product.stock_quantity <= Product.critical_stock_level
            ).scalar() or 0
            
            self.critical_stock_card.value_label.setText(f'{critical_count} Ürün')
            
            # Customers count
            customers_count = session.query(func.count(Customer.id)).filter(
                Customer.is_active == True
            ).scalar() or 0
            
            self.customers_card.value_label.setText(f'{customers_count} Kişi')
            
            # Recent sales
            recent_sales = session.query(Sale).filter(
                Sale.status == 'completed'
            ).order_by(Sale.sale_date.desc()).limit(5).all()
            
            for sale in recent_sales:
                sale_widget = self.create_sale_item(sale)
                self.activity_layout.addWidget(sale_widget)
            
            if not recent_sales:
                no_data = QLabel('Henüz satış kaydı yok')
                no_data.setStyleSheet('color: rgb(153, 153, 153); padding: 20px;')
                no_data.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.activity_layout.addWidget(no_data)
        
        except Exception as e:
            print(f"Dashboard data load error: {e}")
        
        finally:
            session.close()
    
    def create_sale_item(self, sale):
        """Create recent sale item widget"""
        item = QFrame()
        item.setStyleSheet('background-color: rgb(249, 249, 249); border-radius: 4px; padding: 10px; margin-bottom: 5px;')
        
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 5, 10, 5)
        
        # Sale info
        info_layout = QVBoxLayout()
        
        sale_label = QLabel(f'🧾 Fiş No: {sale.sale_number}')
        sale_label.setStyleSheet('font-weight: bold; color: rgb(44, 62, 80); font-size: 13px;')
        info_layout.addWidget(sale_label)
        
        date_label = QLabel(sale.sale_date.strftime('📅 %d.%m.%Y  🕐 %H:%M'))
        date_label.setStyleSheet('color: rgb(127, 140, 141); font-size: 12px;')
        info_layout.addWidget(date_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
        
        # Amount
        amount_label = QLabel(f'{sale.total_amount:,.2f} ₺')
        amount_label.setStyleSheet('font-size: 16px; font-weight: bold; color: rgb(46, 204, 113);')
        layout.addWidget(amount_label)
        
        item.setLayout(layout)
        return item
