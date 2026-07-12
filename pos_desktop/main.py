"""Main Application Entry Point"""

import sys
import os
from PyQt6.QtWidgets import QApplication, QMessageBox, QSplashScreen
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt, QTimer
from src.models.database import db, Base
from src.ui.windows.login_window import LoginWindow
from src.ui.windows.main_window import MainWindow


def init_database():
    """Initialize database and create tables"""
    try:
        # Initialize database
        db.initialize('data/pos.db')
        
        # Create all tables
        db.create_all()
        
        print("Database initialized successfully")
        return True
    
    except Exception as e:
        print(f"Database initialization error: {e}")
        return False


def main():
    """Main application function"""
    app = QApplication(sys.argv)
    app.setApplicationName('Market POS')
    app.setOrganizationName('MarketPOS')
    
    # Set default font
    font = QFont('Segoe UI', 10)
    app.setFont(font)
    
    # Apply global stylesheet
    app.setStyleSheet('''
        QWidget {
            font-family: 'Segoe UI', Arial, sans-serif;
            color: rgb(44, 62, 80);
        }
        QPushButton {
            padding: 10px 18px;
            border-radius: 4px;
            background-color: rgb(52, 152, 219);
            color: white;
            border: none;
            font-size: 13px;
            font-weight: 600;
        }
        QPushButton:hover {
            background-color: rgb(41, 128, 185);
        }
        QPushButton:pressed {
            background-color: rgb(31, 97, 141);
        }
        QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
            padding: 8px;
            border: 2px solid rgb(189, 195, 199);
            border-radius: 4px;
            background-color: white;
            color: rgb(44, 62, 80);
            font-size: 13px;
        }
        QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
            border: 2px solid rgb(52, 152, 219);
        }
        QTableWidget {
            border: 1px solid rgb(189, 195, 199);
            background-color: white;
            gridline-color: rgb(236, 240, 241);
            color: rgb(44, 62, 80);
        }
        QTableWidget::item {
            padding: 8px;
            color: rgb(44, 62, 80);
        }
        QTableWidget::item:selected {
            background-color: rgb(52, 152, 219);
            color: white;
        }
        QHeaderView::section {
            background-color: rgb(52, 73, 94);
            color: white;
            padding: 10px;
            border: none;
            font-weight: bold;
            font-size: 13px;
        }
        QMessageBox {
            background-color: white;
        }
        QLabel {
            color: rgb(44, 62, 80);
        }
    ''')
    
    # Initialize database
    if not init_database():
        QMessageBox.critical(
            None,
            'Veritabanı Hatası',
            'Veritabanı başlatılamadı! Uygulama kapatılıyor.'
        )
        return 1
    
    # Show login window
    login_window = LoginWindow()
    
    main_window = None
    
    def on_login_success(user):
        """Handle successful login"""
        nonlocal main_window
        main_window = MainWindow(user)
        main_window.show()
    
    login_window.login_successful.connect(on_login_success)
    
    if login_window.exec() != LoginWindow.DialogCode.Accepted:
        return 0
    
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
