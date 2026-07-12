"""Login Window"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QWidget,
                            QLineEdit, QPushButton, QMessageBox, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QIcon
from datetime import datetime
from ...models.database import db
from ...models.user import User, LoginLog


class LoginWindow(QDialog):
    """Login dialog"""
    
    login_successful = pyqtSignal(object)  # Emits User object
    
    def __init__(self):
        super().__init__()
        self.current_user = None
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Market POS - Giriş')
        self.setFixedSize(900, 600)
        self.setModal(True)
        
        # Main horizontal layout (2 columns)
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left side - Brand/Image
        left_widget = QWidget()
        left_widget.setStyleSheet('''
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 rgb(52, 152, 219), 
                stop:1 rgb(41, 128, 185));
        ''')
        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Logo
        logo_label = QLabel('🛒')
        logo_label.setStyleSheet('color: white; font-size: 100px;')
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(logo_label)
        
        # Brand name
        brand_label = QLabel('MARKET POS')
        brand_font = QFont('Segoe UI', 36, QFont.Weight.Bold)
        brand_label.setFont(brand_font)
        brand_label.setStyleSheet('color: white; padding: 20px;')
        brand_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(brand_label)
        
        # Description
        desc_label = QLabel('Modern Satış Yönetim Sistemi')
        desc_label.setStyleSheet('color: rgba(255,255,255,0.9); font-size: 16px;')
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(desc_label)
        
        left_widget.setLayout(left_layout)
        main_layout.addWidget(left_widget, 1)
        
        # Right side - Login form
        right_widget = QWidget()
        right_widget.setStyleSheet('background-color: white;')
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(60, 80, 60, 80)
        right_layout.setSpacing(25)
        
        # Welcome text
        welcome_label = QLabel('Hoş Geldiniz')
        welcome_font = QFont('Segoe UI', 28, QFont.Weight.Bold)
        welcome_label.setFont(welcome_font)
        welcome_label.setStyleSheet('color: rgb(44, 62, 80);')
        right_layout.addWidget(welcome_label)
        
        # Subtitle
        subtitle = QLabel('Devam etmek için giriş yapın')
        subtitle.setStyleSheet('color: rgb(127, 140, 141); font-size: 14px; margin-bottom: 30px;')
        right_layout.addWidget(subtitle)
        
        right_layout.addSpacing(20)
        
        # Username field
        username_label = QLabel('KULLANICI ADI')
        username_label.setStyleSheet('color: rgb(127, 140, 141); font-size: 11px; font-weight: 600; letter-spacing: 1px;')
        right_layout.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('Kullanıcı adınızı girin')
        self.username_input.setMinimumHeight(50)
        self.username_input.setStyleSheet('''
            QLineEdit {
                border: 2px solid rgb(236, 240, 241);
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                background-color: rgb(250, 250, 250);
            }
            QLineEdit:focus {
                border: 2px solid rgb(52, 152, 219);
                background-color: white;
            }
        ''')
        self.username_input.returnPressed.connect(self.on_login)
        right_layout.addWidget(self.username_input)
        
        # Password field
        password_label = QLabel('ŞİFRE')
        password_label.setStyleSheet('color: rgb(127, 140, 141); font-size: 11px; font-weight: 600; letter-spacing: 1px; margin-top: 10px;')
        right_layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Şifrenizi girin')
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(50)
        self.password_input.setStyleSheet('''
            QLineEdit {
                border: 2px solid rgb(236, 240, 241);
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                background-color: rgb(250, 250, 250);
            }
            QLineEdit:focus {
                border: 2px solid rgb(52, 152, 219);
                background-color: white;
            }
        ''')
        self.password_input.returnPressed.connect(self.on_login)
        right_layout.addWidget(self.password_input)
        
        right_layout.addSpacing(10)
        
        # Login button
        self.login_btn = QPushButton('GİRİŞ YAP')
        self.login_btn.setMinimumHeight(55)
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgb(52, 152, 219), 
                    stop:1 rgb(41, 128, 185));
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgb(41, 128, 185), 
                    stop:1 rgb(31, 97, 141));
            }
            QPushButton:pressed {
                background: rgb(31, 97, 141);
            }
        """)
        self.login_btn.clicked.connect(self.on_login)
        right_layout.addWidget(self.login_btn)
        
        right_layout.addStretch()
        
        # Footer info
        info_label = QLabel('Demo Kullanıcılar: admin/123456 | kasiyer1/123456')
        info_label.setStyleSheet('color: rgb(189, 195, 199); font-size: 11px;')
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(info_label)
        
        right_widget.setLayout(right_layout)
        main_layout.addWidget(right_widget, 1)
        
        self.setLayout(main_layout)
        
        # Set focus to username
        self.username_input.setFocus()
    
    def on_login(self):
        """Handle login attempt"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, 'Hata', 'Kullanıcı adı ve şifre gereklidir!')
            return
        
        # Authenticate
        session = db.get_session()
        try:
            user = session.query(User).filter_by(username=username).first()
            
            if user and user.check_password(password) and user.is_active:
                # Successful login
                self.current_user = user
                
                # Log successful login
                log = LoginLog(
                    user_id=user.id,
                    username=username,
                    success=True,
                    timestamp=datetime.utcnow()
                )
                session.add(log)
                session.commit()
                
                self.login_successful.emit(user)
                self.accept()
            else:
                # Failed login
                log = LoginLog(
                    user_id=user.id if user else None,
                    username=username,
                    success=False,
                    timestamp=datetime.utcnow()
                )
                session.add(log)
                session.commit()
                
                QMessageBox.warning(self, 'Hata', 'Kullanıcı adı veya şifre hatalı!')
                self.password_input.clear()
                self.password_input.setFocus()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Giriş hatası: {str(e)}')
        
        finally:
            session.close()
