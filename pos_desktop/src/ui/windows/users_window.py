"""Users Management Window"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QMessageBox, QHeaderView, QComboBox)
from PyQt6.QtCore import Qt
from ...models.database import db
from ...models.user import User


class UsersWindow(QWidget):
    """Users management interface"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_users()
    
    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Top bar
        top_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Kullanıcı ara...')
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search)
        top_layout.addWidget(self.search_input)
        
        top_layout.addStretch()
        
        add_btn = QPushButton('+ Yeni Kullanıcı')
        add_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        add_btn.clicked.connect(self.on_add_user)
        top_layout.addWidget(add_btn)
        
        layout.addLayout(top_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            'ID', 'Kullanıcı Adı', 'Ad Soyad', 'Rol', 'Email', 'Durum', 'İşlemler'
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def load_users(self, search_text=''):
        """Load users"""
        session = db.get_session()
        try:
            query = session.query(User)
            
            if search_text:
                pattern = f'%{search_text}%'
                query = query.filter(
                    (User.username.ilike(pattern)) |
                    (User.full_name.ilike(pattern))
                )
            
            users = query.order_by(User.created_at.desc()).all()
            self.table.setRowCount(len(users))
            
            for row, user in enumerate(users):
                self.table.setItem(row, 0, QTableWidgetItem(str(user.id)))
                self.table.setItem(row, 1, QTableWidgetItem(user.username))
                self.table.setItem(row, 2, QTableWidgetItem(user.full_name))
                self.table.setItem(row, 3, QTableWidgetItem(user.role.upper()))
                self.table.setItem(row, 4, QTableWidgetItem(user.email or '-'))
                
                status = '✓ Aktif' if user.is_active else '✗ Pasif'
                self.table.setItem(row, 5, QTableWidgetItem(status))
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout()
                actions_layout.setContentsMargins(5, 2, 5, 2)
                
                edit_btn = QPushButton('✏️')
                edit_btn.setMaximumWidth(30)
                edit_btn.clicked.connect(lambda checked, u=user: self.on_edit_user(u.id))
                
                delete_btn = QPushButton('🗑️')
                delete_btn.setMaximumWidth(30)
                delete_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
                delete_btn.clicked.connect(lambda checked, u=user: self.on_delete_user(u.id))
                delete_btn.setEnabled(user.id != self.current_user.id)  # Can't delete self
                
                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_widget.setLayout(actions_layout)
                
                self.table.setCellWidget(row, 6, actions_widget)
        
        finally:
            session.close()
    
    def on_search(self):
        self.load_users(self.search_input.text())
    
    def on_add_user(self):
        dialog = UserDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_users()
    
    def on_edit_user(self, user_id):
        dialog = UserDialog(self, user_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_users()
    
    def on_delete_user(self, user_id):
        reply = QMessageBox.question(
            self, 'Kullanıcı Sil',
            'Bu kullanıcıyı silmek istediğinizden emin misiniz?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                user = session.query(User).get(user_id)
                if user:
                    session.delete(user)
                    session.commit()
                    QMessageBox.information(self, 'Başarılı', 'Kullanıcı silindi!')
                    self.load_users()
            except Exception as e:
                session.rollback()
                QMessageBox.critical(self, 'Hata', f'Kullanıcı silinemedi: {str(e)}')
            finally:
                session.close()


class UserDialog(QDialog):
    """User add/edit dialog"""
    
    def __init__(self, parent, user_id=None):
        super().__init__(parent)
        self.user_id = user_id
        self.init_ui()
        
        if user_id:
            self.load_user()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle('Kullanıcı Ekle' if not self.user_id else 'Kullanıcı Düzenle')
        self.setMinimumWidth(450)
        
        layout = QFormLayout()
        
        self.username_input = QLineEdit()
        layout.addRow('Kullanıcı Adı:', self.username_input)
        
        self.fullname_input = QLineEdit()
        layout.addRow('Ad Soyad:', self.fullname_input)
        
        self.role_combo = QComboBox()
        self.role_combo.addItems(['admin', 'cashier', 'warehouse', 'accountant'])
        layout.addRow('Rol:', self.role_combo)
        
        self.email_input = QLineEdit()
        layout.addRow('Email:', self.email_input)
        
        self.phone_input = QLineEdit()
        layout.addRow('Telefon:', self.phone_input)
        
        if not self.user_id:
            self.password_input = QLineEdit()
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            layout.addRow('Şifre:', self.password_input)
        
        # Buttons
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton('💾 Kaydet')
        save_btn.setStyleSheet('background-color: rgb(46, 204, 113);')
        save_btn.clicked.connect(self.on_save)
        
        cancel_btn = QPushButton('❌ İptal')
        cancel_btn.setStyleSheet('background-color: rgb(231, 76, 60);')
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addRow(buttons_layout)
        
        self.setLayout(layout)
    
    def load_user(self):
        """Load user data"""
        session = db.get_session()
        try:
            user = session.query(User).get(self.user_id)
            if user:
                self.username_input.setText(user.username)
                self.username_input.setEnabled(False)  # Can't change username
                self.fullname_input.setText(user.full_name)
                
                index = self.role_combo.findText(user.role)
                if index >= 0:
                    self.role_combo.setCurrentIndex(index)
                
                if user.email:
                    self.email_input.setText(user.email)
                if user.phone:
                    self.phone_input.setText(user.phone)
        finally:
            session.close()
    
    def on_save(self):
        """Save user"""
        if not self.username_input.text():
            QMessageBox.warning(self, 'Hata', 'Kullanıcı adı gereklidir!')
            return
        
        if not self.fullname_input.text():
            QMessageBox.warning(self, 'Hata', 'Ad soyad gereklidir!')
            return
        
        if not self.user_id and not hasattr(self, 'password_input'):
            QMessageBox.warning(self, 'Hata', 'Şifre gereklidir!')
            return
        
        if not self.user_id and not self.password_input.text():
            QMessageBox.warning(self, 'Hata', 'Şifre gereklidir!')
            return
        
        session = db.get_session()
        try:
            if self.user_id:
                user = session.query(User).get(self.user_id)
            else:
                user = User()
                user.username = self.username_input.text()
                user.set_password(self.password_input.text())
            
            user.full_name = self.fullname_input.text()
            user.role = self.role_combo.currentText()
            user.email = self.email_input.text() or None
            user.phone = self.phone_input.text() or None
            
            if not self.user_id:
                session.add(user)
            
            session.commit()
            
            QMessageBox.information(self, 'Başarılı', 'Kullanıcı kaydedildi!')
            self.accept()
        
        except Exception as e:
            session.rollback()
            QMessageBox.critical(self, 'Hata', f'Kullanıcı kaydedilemedi: {str(e)}')
        
        finally:
            session.close()
