"""Campaigns Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QMessageBox, QHeaderView, QComboBox,
                            QDoubleSpinBox, QDateEdit, QSpinBox, QCheckBox)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime
from ...models.database import db
from ...models.campaign import Campaign
from ...models.product import Product


class CampaignsWindow(QWidget):
    """Campaigns management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_campaigns()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel('Kampanya Yönetimi')
        title_font = QFont('Segoe UI', 20, QFont.Weight.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Top bar
        top_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Kampanya ara...')
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search)
        top_layout.addWidget(self.search_input)
        
        self.type_filter = QComboBox()
        self.type_filter.addItems(['Tümü', 'İndirim %', 'Sabit İndirim', 'N Al M Öde', 'Hediye', 'Paket'])
        self.type_filter.currentTextChanged.connect(self.on_search)
        top_layout.addWidget(self.type_filter)
        
        self.status_filter = QComboBox()
        self.status_filter.addItems(['Tümü', 'Aktif', 'Pasif'])
        self.status_filter.currentTextChanged.connect(self.on_search)
        top_layout.addWidget(self.status_filter)
        
        top_layout.addStretch()
        
        add_btn = QPushButton('+ Yeni Kampanya')
        add_btn.setStyleSheet('background-color: rgb(46, 204, 113); min-height: 45px; font-size: 14px;')
        add_btn.clicked.connect(self.on_add_campaign)
        top_layout.addWidget(add_btn)
        
        layout.addLayout(top_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'Kampanya Adı', 'Tip', 'Başlangıç', 'Bitiş', 'Değer', 'Durum', 'Kullanım', 'İşlemler'
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_campaigns(self, search_text='', type_filter='Tümü', status_filter='Tümü'):
        """Load campaigns"""
        session = db.get_session()
        try:
            query = session.query(Campaign)
            
            if search_text:
                pattern = f'%{search_text}%'
                query = query.filter(Campaign.name.ilike(pattern))
            
            type_map = {
                'İndirim %': 'percentage',
                'Sabit İndirim': 'fixed',
                'N Al M Öde': 'buy_x_pay_y',
                'Hediye': 'gift',
                'Paket': 'bundle'
            }
            if type_filter in type_map:
                query = query.filter(Campaign.campaign_type == type_map[type_filter])
            
            if status_filter == 'Aktif':
                query = query.filter(Campaign.is_active == True)
            elif status_filter == 'Pasif':
                query = query.filter(Campaign.is_active == False)
            
            campaigns = query.order_by(Campaign.created_at.desc()).all()
            self.table.setRowCount(len(campaigns))
            
            for row, campaign in enumerate(campaigns):
                self.table.setItem(row, 0, QTableWidgetItem(campaign.name))
                
                type_names = {
                    'percentage': 'İndirim %',
                    'fixed': 'Sabit İndirim',
                    'buy_x_pay_y': 'N Al M Öde',
                    'gift': 'Hediye',
                    'bundle': 'Paket'
                }
                self.table.setItem(row, 1, QTableWidgetItem(type_names.get(campaign.campaign_type, campaign.campaign_type)))
                
                start_str = campaign.start_date.strftime('%d.%m.%Y')
                self.table.setItem(row, 2, QTableWidgetItem(start_str))
                
                end_str = campaign.end_date.strftime('%d.%m.%Y') if campaign.end_date else '∞'
                self.table.setItem(row, 3, QTableWidgetItem(end_str))
                
                if campaign.campaign_type == 'percentage':
                    value_str = f'%{campaign.discount_percentage}'
                elif campaign.campaign_type == 'fixed':
                    value_str = f'{campaign.discount_amount:.2f} ₺'
                elif campaign.campaign_type == 'buy_x_pay_y':
                    value_str = f'{campaign.buy_quantity} Al {campaign.pay_quantity} Öde'
                else:
                    value_str = '-'
                self.table.setItem(row, 4, QTableWidgetItem(value_str))
                
                status = '✓ Aktif' if campaign.is_active else '✗ Pasif'
                status_item = QTableWidgetItem(status)
                if campaign.is_active:
                    status_item.setForeground(Qt.GlobalColor.darkGreen)
                else:
                    status_item.setForeground(Qt.GlobalColor.red)
                self.table.setItem(row, 5, status_item)
                
                usage_str = f'{campaign.used_count} kullanım'
                if campaign.usage_limit:
                    usage_str += f' / {campaign.usage_limit}'
                self.table.setItem(row, 6, QTableWidgetItem(usage_str))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                actions_layout.setSpacing(5)
                
                edit_btn = QPushButton('✏️')
                edit_btn.setMaximumWidth(35)
                edit_btn.clicked.connect(lambda checked, c=campaign: self.on_edit_campaign(c.id))
                
                toggle_btn = QPushButton('⏸️' if campaign.is_active else '▶️')
                toggle_btn.setMaximumWidth(35)
                toggle_btn.setStyleSheet('background-color: rgb(52, 152, 219);')
                toggle_btn.clicked.connect(lambda checked, c=campaign: self.on_toggle_campaign(c.id))
                
                delete_btn = QPushButton('🗑️')
                delete_btn.setMaximumWidth(35)
                delete_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                delete_btn.clicked.connect(lambda checked, c=campaign: self.on_delete_campaign(c.id))
                
                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(toggle_btn)
                actions_layout.addWidget(delete_btn)
                actions_widget.setLayout(actions_layout)
                
                self.table.setCellWidget(row, 7, actions_widget)
        
        finally:
            session.close()
    
    def on_search(self):
        self.load_campaigns(self.search_input.text(), self.type_filter.currentText(), self.status_filter.currentText())
    
    def on_add_campaign(self):
        dialog = CampaignDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_campaigns()
    
    def on_edit_campaign(self, campaign_id):
        dialog = CampaignDialog(self, campaign_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_campaigns()
    
    def on_toggle_campaign(self, campaign_id):
        session = db.get_session()
        try:
            campaign = session.query(Campaign).get(campaign_id)
            if campaign:
                campaign.is_active = not campaign.is_active
                session.commit()
                self.load_campaigns()
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'İşlem başarısız: {str(e)}')
        finally:
            session.close()
    
    def on_delete_campaign(self, campaign_id):
        reply = QMessageBox.question(
            self, 'Kampanya Sil',
            'Bu kampanyayı silmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                campaign = session.query(Campaign).get(campaign_id)
                if campaign:
                    session.delete(campaign)
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Kampanya silindi!')
                    self.load_campaigns()
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'Kampanya silinemedi: {str(e)}')
            finally:
                session.close()


class CampaignDialog(QDialog):
    """Campaign add/edit dialog"""
    
    def __init__(self, parent, campaign_id=None):
        super().__init__(parent)
        self.campaign_id = campaign_id
        self.init_ui()
        
        if campaign_id:
            self.load_campaign()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Kampanya Ekle' if not self.campaign_id else 'Kampanya Düzenle')
        self.setMinimumWidth(550)
        
        layout = QFormLayout()
        
        self.name_input = QLineEdit()
        layout.addRow('Kampanya Adı:', self.name_input)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(['İndirim %', 'Sabit İndirim', 'N Al M Öde', 'Hediye', 'Paket'])
        self.type_combo.currentTextChanged.connect(self.on_type_changed)
        layout.addRow('Tip:', self.type_combo)
        
        # Type-specific fields
        self.percentage_spin = QDoubleSpinBox()
        self.percentage_spin.setRange(0, 100)
        self.percentage_spin.setDecimals(2)
        self.percentage_spin.setSuffix(' %')
        self.percentage_label = QLabel('İndirim Oranı:')
        layout.addRow(self.percentage_label, self.percentage_spin)
        
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0, 1000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(' ₺')
        self.amount_label = QLabel('İndirim Tutarı:')
        layout.addRow(self.amount_label, self.amount_spin)
        self.amount_label.hide()
        self.amount_spin.hide()
        
        buy_layout = QHBoxLayout()
        self.buy_spin = QSpinBox()
        self.buy_spin.setRange(1, 100)
        buy_layout.addWidget(QLabel('Al:'))
        buy_layout.addWidget(self.buy_spin)
        buy_layout.addWidget(QLabel('Öde:'))
        self.pay_spin = QSpinBox()
        self.pay_spin.setRange(1, 100)
        buy_layout.addWidget(self.pay_spin)
        self.buy_label = QLabel('N Al M Öde:')
        layout.addRow(self.buy_label, buy_layout)
        self.buy_label.hide()
        self.buy_spin.hide()
        self.pay_spin.hide()
        
        self.product_combo = QComboBox()
        self.load_products()
        layout.addRow('Ürün:', self.product_combo)
        
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate())
        self.start_date.setCalendarPopup(True)
        layout.addRow('Başlangıç:', self.start_date)
        
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate().addDays(30))
        self.end_date.setCalendarPopup(True)
        self.has_end_date = QCheckBox('Bitiş Tarihi')
        self.has_end_date.setChecked(True)
        self.has_end_date.toggled.connect(lambda checked: self.end_date.setEnabled(checked))
        layout.addRow(self.has_end_date, self.end_date)
        
        self.limit_spin = QSpinBox()
        self.limit_spin.setRange(0, 1000000)
        self.limit_spin.setSpecialValueText('Sınırsız')
        layout.addRow('Kullanım Limiti:', self.limit_spin)
        
        self.active_check = QCheckBox('Aktif')
        self.active_check.setChecked(True)
        layout.addRow('', self.active_check)
        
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
        self.on_type_changed(self.type_combo.currentText())
    
    def load_products(self):
        """Load products"""
        session = db.get_session()
        try:
            self.product_combo.addItem('Tüm Ürünler', None)
            products = session.query(Product).filter_by(is_active=True).all()
            for product in products:
                self.product_combo.addItem(f'{product.name} - {product.barcode}', product.id)
        finally:
            session.close()
    
    def on_type_changed(self, campaign_type):
        """Handle type change"""
        # Hide all
        self.percentage_label.hide()
        self.percentage_spin.hide()
        self.amount_label.hide()
        self.amount_spin.hide()
        self.buy_label.hide()
        self.buy_spin.hide()
        self.pay_spin.hide()
        
        # Show relevant
        if campaign_type == 'İndirim %':
            self.percentage_label.show()
            self.percentage_spin.show()
        elif campaign_type == 'Sabit İndirim':
            self.amount_label.show()
            self.amount_spin.show()
        elif campaign_type == 'N Al M Öde':
            self.buy_label.show()
            self.buy_spin.show()
            self.pay_spin.show()
    
    def load_campaign(self):
        """Load campaign data"""
        session = db.get_session()
        try:
            campaign = session.query(Campaign).get(self.campaign_id)
            if campaign:
                self.name_input.setText(campaign.name)
                
                type_map = {
                    'percentage': 'İndirim %',
                    'fixed': 'Sabit İndirim',
                    'buy_x_pay_y': 'N Al M Öde',
                    'gift': 'Hediye',
                    'bundle': 'Paket'
                }
                index = self.type_combo.findText(type_map.get(campaign.campaign_type, ''))
                if index >= 0:
                    self.type_combo.setCurrentIndex(index)
                
                if campaign.discount_percentage:
                    self.percentage_spin.setValue(campaign.discount_percentage)
                if campaign.discount_amount:
                    self.amount_spin.setValue(campaign.discount_amount)
                if campaign.buy_quantity:
                    self.buy_spin.setValue(campaign.buy_quantity)
                if campaign.pay_quantity:
                    self.pay_spin.setValue(campaign.pay_quantity)
                
                if campaign.product_id:
                    index = self.product_combo.findData(campaign.product_id)
                    if index >= 0:
                        self.product_combo.setCurrentIndex(index)
                
                self.start_date.setDate(QDate(campaign.start_date.year,
                                             campaign.start_date.month,
                                             campaign.start_date.day))
                
                if campaign.end_date:
                    self.has_end_date.setChecked(True)
                    self.end_date.setDate(QDate(campaign.end_date.year,
                                                campaign.end_date.month,
                                                campaign.end_date.day))
                else:
                    self.has_end_date.setChecked(False)
                
                if campaign.max_uses:
                    self.limit_spin.setValue(campaign.max_uses)
                
                self.active_check.setChecked(campaign.is_active)
        finally:
            session.close()
    
    def on_save(self):
        """Save campaign"""
        if not self.name_input.text():
            QMessageBox.warning(self, 'Hata', 'Kampanya adı gereklidir!')
            return
        
        session = db.get_session()
        try:
            if self.campaign_id:
                campaign = session.query(Campaign).get(self.campaign_id)
            else:
                campaign = Campaign()
            
            campaign.name = self.name_input.text()
            
            type_map = {
                'İndirim %': 'percentage',
                'Sabit İndirim': 'fixed',
                'N Al M Öde': 'buy_x_pay_y',
                'Hediye': 'gift',
                'Paket': 'bundle'
            }
            campaign.campaign_type = type_map[self.type_combo.currentText()]
            
            campaign.discount_percentage = self.percentage_spin.value() if self.type_combo.currentText() == 'İndirim %' else None
            campaign.discount_amount = self.amount_spin.value() if self.type_combo.currentText() == 'Sabit İndirim' else None
            campaign.buy_quantity = self.buy_spin.value() if self.type_combo.currentText() == 'N Al M Öde' else None
            campaign.pay_quantity = self.pay_spin.value() if self.type_combo.currentText() == 'N Al M Öde' else None
            
            campaign.product_id = self.product_combo.currentData()
            
            qdate = self.start_date.date()
            campaign.start_date = datetime(qdate.year(), qdate.month(), qdate.day())
            
            if self.has_end_date.isChecked():
                qdate = self.end_date.date()
                campaign.end_date = datetime(qdate.year(), qdate.month(), qdate.day())
            else:
                campaign.end_date = None
            
            campaign.usage_limit = self.limit_spin.value() if self.limit_spin.value() > 0 else 0
            campaign.is_active = self.active_check.isChecked()
            
            if not self.campaign_id:
                session.add(campaign)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Kampanya kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Kampanya kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
