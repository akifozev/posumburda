"""Main Application Window"""

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                            QLabel, QPushButton, QStackedWidget, QFrame, QMessageBox)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon
from datetime import datetime


class MainWindow(QMainWindow):
    """Main application window with navigation"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Market POS Sistemi')
        
        # Tam ekran aç
        self.showMaximized()
        
        # Minimum boyut
        self.setMinimumSize(1280, 720)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Left sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Right content area
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Top bar
        top_bar = self.create_top_bar()
        content_layout.addWidget(top_bar)
        
        # Stacked widget for pages
        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack)
        
        # Add pages
        self.add_pages()
        
        # Status bar
        self.statusBar().showMessage('Sistem hazır')
        
        content_widget = QWidget()
        content_widget.setLayout(content_layout)
        main_layout.addWidget(content_widget, 1)
        
        central_widget.setLayout(main_layout)
        
        # Apply styles
        self.apply_styles()
    
    def create_sidebar(self):
        """Create left navigation sidebar"""
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet('background-color: rgb(44, 62, 80);')
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Logo/Brand
        brand_widget = QWidget()
        brand_widget.setStyleSheet('background-color: rgb(26, 37, 47);')
        brand_layout = QVBoxLayout()
        brand_layout.setContentsMargins(0, 0, 0, 0)
        brand_layout.setSpacing(0)
        
        brand = QLabel('MARKET POS')
        brand.setStyleSheet('color: white; font-size: 20px; font-weight: bold; padding: 20px;')
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_layout.addWidget(brand)
        
        brand_widget.setLayout(brand_layout)
        brand_widget.setFixedHeight(70)
        layout.addWidget(brand_widget)
        
        # User info
        user_widget = QWidget()
        user_widget.setStyleSheet('background-color: rgb(52, 73, 94);')
        user_layout = QVBoxLayout()
        user_layout.setContentsMargins(10, 10, 10, 10)
        user_layout.setSpacing(5)
        
        user_name = QLabel(self.current_user.full_name)
        user_name.setStyleSheet('color: white; font-size: 13px; font-weight: 600;')
        user_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        user_name.setWordWrap(True)
        
        user_role = QLabel(self.current_user.role.upper())
        user_role.setStyleSheet('color: rgb(189, 195, 199); font-size: 11px;')
        user_role.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        user_layout.addWidget(user_name)
        user_layout.addWidget(user_role)
        
        user_widget.setLayout(user_layout)
        user_widget.setFixedHeight(65)
        layout.addWidget(user_widget)
        
        # Navigation buttons
        self.nav_buttons = []
        
        # Define menu items based on role
        menu_items = self.get_menu_items()
        
        for item in menu_items:
            btn = self.create_nav_button(item['icon'], item['text'], item['page_index'])
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        layout.addStretch()
        
        # Logout button
        logout_btn = QPushButton('Çıkış Yap')
        logout_btn.setFixedHeight(50)
        logout_btn.setStyleSheet('''
            QPushButton {
                color: white;
                background-color: rgb(231, 76, 60);
                border: none;
                padding: 15px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: rgb(192, 57, 43);
            }
        ''')
        logout_btn.clicked.connect(self.on_logout)
        layout.addWidget(logout_btn)
        
        sidebar.setLayout(layout)
        return sidebar
    
    def get_menu_items(self):
        """Get menu items based on user role"""
        base_items = [
            {'icon': '📊', 'text': 'Dashboard', 'page_index': 0},
            {'icon': '🛒', 'text': 'Satış (POS)', 'page_index': 1},
        ]
        
        admin_items = [
            {'icon': '📦', 'text': 'Ürünler', 'page_index': 2},
            {'icon': '📁', 'text': 'Kategoriler', 'page_index': 3},
            {'icon': '📈', 'text': 'Stok Yönetimi', 'page_index': 4},
            {'icon': '🏭', 'text': 'Tedarikçiler', 'page_index': 5},
            {'icon': '🚚', 'text': 'Satın Alma', 'page_index': 6},
            {'icon': '👥', 'text': 'Müşteriler', 'page_index': 7},
            {'icon': '💳', 'text': 'Veresiye Hesap', 'page_index': 8},
            {'icon': '🎁', 'text': 'Kampanyalar', 'page_index': 9},
            {'icon': '↩️', 'text': 'İade/Değişim', 'page_index': 10},
            {'icon': '💰', 'text': 'Kasa', 'page_index': 11},
            {'icon': '💸', 'text': 'Giderler', 'page_index': 12},
            {'icon': '📊', 'text': 'Raporlar', 'page_index': 13},
            {'icon': '🔔', 'text': 'Bildirimler', 'page_index': 14},
            {'icon': '📋', 'text': 'İşlem Geçmişi', 'page_index': 15},
            {'icon': '👤', 'text': 'Kullanıcılar', 'page_index': 16},
            {'icon': '⚙️', 'text': 'Ayarlar', 'page_index': 17},
        ]
        
        if self.current_user.role == 'admin':
            return base_items + admin_items
        elif self.current_user.role == 'cashier':
            return base_items + [
                {'icon': '👥', 'text': 'Müşteriler', 'page_index': 7},
                {'icon': '💳', 'text': 'Veresiye Hesap', 'page_index': 8},
                {'icon': '↩️', 'text': 'İade/Değişim', 'page_index': 10},
            ]
        elif self.current_user.role == 'warehouse':
            return [
                {'icon': '📦', 'text': 'Ürünler', 'page_index': 2},
                {'icon': '📈', 'text': 'Stok Yönetimi', 'page_index': 4},
                {'icon': '🏭', 'text': 'Tedarikçiler', 'page_index': 5},
                {'icon': '🚚', 'text': 'Satın Alma', 'page_index': 6},
            ]
        else:  # accountant
            return [
                {'icon': '📊', 'text': 'Dashboard', 'page_index': 0},
                {'icon': '💸', 'text': 'Giderler', 'page_index': 12},
                {'icon': '📊', 'text': 'Raporlar', 'page_index': 13},
                {'icon': '📋', 'text': 'İşlem Geçmişi', 'page_index': 15},
            ]
    
    def create_nav_button(self, icon, text, page_index):
        """Create navigation button"""
        btn = QPushButton(f'{icon}  {text}')
        btn.setCheckable(True)
        btn.setFixedHeight(45)
        btn.setStyleSheet('''
            QPushButton {
                color: rgb(236, 240, 241);
                background-color: transparent;
                border: none;
                padding: 12px 20px;
                text-align: left;
                font-size: 14px;
                font-weight: 500;
                border-left: 3px solid transparent;
            }
            QPushButton:hover {
                background-color: rgb(52, 73, 94);
                color: white;
                border-left: 3px solid rgb(52, 152, 219);
            }
            QPushButton:checked {
                background-color: rgba(52, 152, 219, 0.15);
                color: white;
                font-weight: 600;
                border-left: 3px solid rgb(52, 152, 219);
            }
        ''')
        btn.clicked.connect(lambda: self.on_nav_button_clicked(page_index))
        return btn
    
    def on_nav_button_clicked(self, page_index):
        """Handle navigation button click"""
        self.stack.setCurrentIndex(page_index)
        
        # Update button states
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == page_index)
    
    def create_top_bar(self):
        """Create top bar with title and info"""
        top_bar = QFrame()
        top_bar.setFixedHeight(70)
        top_bar.setStyleSheet('background-color: white; border-bottom: 2px solid rgb(236, 240, 241);')
        
        layout = QHBoxLayout()
        layout.setContentsMargins(25, 15, 25, 15)
        
        # Page title
        title_container = QVBoxLayout()
        title_container.setSpacing(2)
        
        self.page_title = QLabel('Dashboard')
        title_font = QFont('Segoe UI', 20, QFont.Weight.Bold)
        self.page_title.setFont(title_font)
        self.page_title.setStyleSheet('color: rgb(44, 62, 80);')
        title_container.addWidget(self.page_title)
        
        layout.addLayout(title_container)
        layout.addStretch()
        
        # Date/Time
        now = datetime.now()
        date_label = QLabel(now.strftime('%d.%m.%Y   %H:%M'))
        date_label.setStyleSheet('color: rgb(127, 140, 141); font-size: 14px; font-weight: 500;')
        layout.addWidget(date_label)
        
        top_bar.setLayout(layout)
        return top_bar
    
    def add_pages(self):
        """Add all pages to stack"""
        # Import windows
        from .dashboard_window import DashboardWindow
        from .pos_window import POSWindow
        from .products_window import ProductsWindow
        from .categories_window import CategoriesWindow
        from .customers_window import CustomersWindow
        from .suppliers_window import SuppliersWindow
        from .stock_window import StockWindow
        from .cash_window import CashWindow
        from .reports_window import ReportsWindow
        from .users_window import UsersWindow
        from .settings_window import SettingsWindow
        from .purchases_window import PurchasesWindow
        from .credit_window import CreditWindow
        from .campaigns_window import CampaignsWindow
        from .returns_window import ReturnsWindow
        from .expenses_window import ExpensesWindow
        from .notifications_window import NotificationsWindow
        from .audit_window import AuditWindow
        
        pages = [
            ('Dashboard', DashboardWindow(self.current_user)),
            ('Satış (POS)', POSWindow(self.current_user)),
            ('Ürünler', ProductsWindow(self.current_user)),
            ('Kategoriler', CategoriesWindow(self.current_user)),
            ('Stok', StockWindow(self.current_user)),
            ('Tedarikçiler', SuppliersWindow(self.current_user)),
            ('Satın Alma', PurchasesWindow(self.current_user)),
            ('Müşteriler', CustomersWindow(self.current_user)),
            ('Veresiye', CreditWindow(self.current_user)),
            ('Kampanyalar', CampaignsWindow(self.current_user)),
            ('İade', ReturnsWindow(self.current_user)),
            ('Kasa', CashWindow(self.current_user)),
            ('Giderler', ExpensesWindow(self.current_user)),
            ('Raporlar', ReportsWindow(self.current_user)),
            ('Bildirimler', NotificationsWindow(self.current_user)),
            ('İşlem Geçmişi', AuditWindow(self.current_user)),
            ('Kullanıcılar', UsersWindow(self.current_user)),
            ('Ayarlar', SettingsWindow(self.current_user)),
        ]
        
        for title, widget in pages:
            self.stack.addWidget(widget)
        
        # Set first button as checked
        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)
    
    def create_placeholder(self, title):
        """Create placeholder widget for unimplemented pages"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        label = QLabel(f'🚧 {title}\n\nBu sayfa yakında hazır olacak...')
        label.setStyleSheet('font-size: 18px; color: rgb(102, 102, 102);')
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        
        widget.setLayout(layout)
        return widget
    
    def on_logout(self):
        """Handle logout"""
        reply = QMessageBox.question(
            self,
            'Çıkış',
            'Çıkış yapmak istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.close()
    
    def apply_styles(self):
        """Apply global styles"""
        self.setStyleSheet('''
            QMainWindow {
                background-color: rgb(236, 240, 241);
            }
            QLabel {
                color: rgb(44, 62, 80);
            }
        ''')
