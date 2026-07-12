"""Settings Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QLineEdit, QFormLayout, QMessageBox, QTabWidget, QTextEdit,
                            QDoubleSpinBox, QFileDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime
import shutil
import os
from ...models.database import db
from ...models.setting import Setting


class SettingsWindow(QWidget):
    """Settings interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel('Sistem Ayarları')
        title_font = QFont('Segoe UI', 20, QFont.Weight.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Tabs
        tabs = QTabWidget()
        
        # General tab
        general_widget = self.create_general_tab()
        tabs.addTab(general_widget, '🏢 Genel Bilgiler')
        
        # Tax tab
        tax_widget = self.create_tax_tab()
        tabs.addTab(tax_widget, '💰 Vergi Ayarları')
        
        # Printer tab
        printer_widget = self.create_printer_tab()
        tabs.addTab(printer_widget, '🖨️ Yazıcı Ayarları')
        
        # Backup tab
        backup_widget = self.create_backup_tab()
        tabs.addTab(backup_widget, '💾 Yedekleme')
        
        layout.addWidget(tabs)
        
        # Save button
        save_btn = QPushButton('💾 Tüm Ayarları Kaydet')
        save_btn.setStyleSheet('background-color: rgb(46, 204, 113); min-height: 45px; font-size: 14px;')
        save_btn.clicked.connect(self.save_all_settings)
        layout.addWidget(save_btn)
        
        self.setLayout(layout)
    
    def create_general_tab(self):
        """Create general settings tab"""
        widget = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        self.company_name_input = QLineEdit()
        layout.addRow('Şirket Adı:', self.company_name_input)
        
        self.company_address_input = QTextEdit()
        self.company_address_input.setMaximumHeight(80)
        layout.addRow('Adres:', self.company_address_input)
        
        self.company_phone_input = QLineEdit()
        layout.addRow('Telefon:', self.company_phone_input)
        
        self.company_email_input = QLineEdit()
        layout.addRow('Email:', self.company_email_input)
        
        self.currency_input = QLineEdit()
        self.currency_input.setText('₺')
        layout.addRow('Para Birimi:', self.currency_input)
        
        widget.setLayout(layout)
        return widget
    
    def create_tax_tab(self):
        """Create tax settings tab"""
        widget = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        self.tax_office_input = QLineEdit()
        layout.addRow('Vergi Dairesi:', self.tax_office_input)
        
        self.tax_number_input = QLineEdit()
        layout.addRow('Vergi No:', self.tax_number_input)
        
        self.vat_rate_input = QDoubleSpinBox()
        self.vat_rate_input.setRange(0, 100)
        self.vat_rate_input.setValue(18)
        self.vat_rate_input.setSuffix(' %')
        layout.addRow('Varsayılan KDV:', self.vat_rate_input)
        
        widget.setLayout(layout)
        return widget
    
    def create_printer_tab(self):
        """Create printer settings tab"""
        widget = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        self.receipt_header_input = QTextEdit()
        self.receipt_header_input.setMaximumHeight(80)
        layout.addRow('Fiş Üst Yazı:', self.receipt_header_input)
        
        self.receipt_footer_input = QTextEdit()
        self.receipt_footer_input.setMaximumHeight(80)
        layout.addRow('Fiş Alt Yazı:', self.receipt_footer_input)
        
        self.printer_name_input = QLineEdit()
        layout.addRow('Yazıcı Adı:', self.printer_name_input)
        
        widget.setLayout(layout)
        return widget
    
    def create_backup_tab(self):
        """Create backup tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Info
        info = QLabel('Veritabanı yedekleme ve geri yükleme işlemleri')
        info.setStyleSheet('font-size: 14px; color: rgb(127, 140, 141);')
        layout.addWidget(info)
        
        # Backup button
        backup_btn = QPushButton('💾 Yedek Al')
        backup_btn.setStyleSheet('background-color: rgb(52, 152, 219); min-height: 45px;')
        backup_btn.clicked.connect(self.on_backup)
        layout.addWidget(backup_btn)
        
        # Restore button
        restore_btn = QPushButton('📥 Geri Yükle')
        restore_btn.setStyleSheet('background-color: rgb(230, 126, 34); min-height: 45px;')
        restore_btn.clicked.connect(self.on_restore)
        layout.addWidget(restore_btn)
        
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def load_settings(self):
        """Load settings from database"""
        session = db.get_session()
        try:
            settings = session.query(Setting).all()
            settings_dict = {s.key: s.value for s in settings}
            
            # General
            self.company_name_input.setText(settings_dict.get('company_name', ''))
            self.company_address_input.setText(settings_dict.get('company_address', ''))
            self.company_phone_input.setText(settings_dict.get('company_phone', ''))
            self.company_email_input.setText(settings_dict.get('company_email', ''))
            self.currency_input.setText(settings_dict.get('currency', '₺'))
            
            # Tax
            self.tax_office_input.setText(settings_dict.get('tax_office', ''))
            self.tax_number_input.setText(settings_dict.get('tax_number', ''))
            
            vat_rate = settings_dict.get('vat_rate', '18')
            try:
                self.vat_rate_input.setValue(float(vat_rate))
            except:
                self.vat_rate_input.setValue(18)
            
            # Printer
            self.receipt_header_input.setText(settings_dict.get('receipt_header', ''))
            self.receipt_footer_input.setText(settings_dict.get('receipt_footer', 'Tekrar bekleriz!'))
            self.printer_name_input.setText(settings_dict.get('printer_name', ''))
        
        finally:
            session.close()
    
    def save_all_settings(self):
        """Save all settings"""
        session = db.get_session()
        try:
            settings_data = {
                'company_name': self.company_name_input.text(),
                'company_address': self.company_address_input.toPlainText(),
                'company_phone': self.company_phone_input.text(),
                'company_email': self.company_email_input.text(),
                'currency': self.currency_input.text(),
                'tax_office': self.tax_office_input.text(),
                'tax_number': self.tax_number_input.text(),
                'vat_rate': str(self.vat_rate_input.value()),
                'receipt_header': self.receipt_header_input.toPlainText(),
                'receipt_footer': self.receipt_footer_input.toPlainText(),
                'printer_name': self.printer_name_input.text(),
            }
            
            for key, value in settings_data.items():
                setting = session.query(Setting).filter_by(key=key).first()
                if setting:
                    setting.value = value
                else:
                    setting = Setting(key=key, value=value, category='general')
                    session.add(setting)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Ayarlar kaydedildi!')
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Ayarlar kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
    
    def on_backup(self):
        """Create database backup"""
        try:
            filename, _ = QFileDialog.getSaveFileName(
                self,
                'Yedek Dosyası Kaydet',
                f'pos_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db',
                'Database Files (*.db)'
            )
            
            if filename:
                shutil.copy2('data/pos.db', filename)
                QMessageBox.information(self, 'Başarılı', 'Yedek oluşturuldu!')
        
        except Exception as e:
            QMessageBox.critical(self, 'Hata', f'Yedek oluşturulamadı: {str(e)}')
    
    def on_restore(self):
        """Restore database from backup"""
        reply = QMessageBox.question(
            self,
            'Geri Yükle',
            'Mevcut veritabanı silinecek! Emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                filename, _ = QFileDialog.getOpenFileName(
                    self,
                    'Yedek Dosyası Seç',
                    '',
                    'Database Files (*.db)'
                )
                
                if filename:
                    shutil.copy2(filename, 'data/pos.db')
                    QMessageBox.information(
                        self,
                        'Başarılı',
                        'Veritabanı geri yüklendi! Uygulamayı yeniden başlatın.'
                    )
            
            except Exception as e:
                QMessageBox.critical(self, 'Hata', f'Geri yükleme başarısız: {str(e)}')
