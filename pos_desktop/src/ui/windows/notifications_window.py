"""Notifications Window - DB uyumlu"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QComboBox,
                            QMessageBox, QHeaderView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from sqlalchemy import func
from ...models.database import db
from ...models.notification import Notification


class NotificationsWindow(QWidget):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()
        self.load_notifications()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel('Bildirimler')
        title.setFont(QFont('Segoe UI', 20, QFont.Weight.Bold))
        layout.addWidget(title)

        # Özet kartlar
        summary_row = QHBoxLayout()
        session = db.get_session()
        try:
            unread = session.query(Notification).filter_by(is_read=False).count()
            total = session.query(Notification).count()
        finally:
            session.close()

        for label, val, color in [
            ('Toplam', total, 'rgb(52,152,219)'),
            ('Okunmamış', unread, 'rgb(231,76,60)'),
        ]:
            card = QWidget()
            card.setStyleSheet(f'background:white; border-left:4px solid {color}; border-radius:4px; padding:5px;')
            card.setMinimumHeight(80)
            cl = QVBoxLayout()
            cl.addWidget(QLabel(label))
            v = QLabel(str(val))
            v.setStyleSheet(f'font-size:28px; font-weight:bold; color:{color};')
            cl.addWidget(v)
            card.setLayout(cl)
            summary_row.addWidget(card)
        summary_row.addStretch()
        layout.addLayout(summary_row)

        # Filtreler
        filter_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Ara...')
        self.search_input.setMinimumWidth(250)
        self.search_input.textChanged.connect(self.load_notifications)
        filter_row.addWidget(self.search_input)

        self.type_filter = QComboBox()
        self.type_filter.addItems(['Tümü', 'info', 'warning', 'error', 'success'])
        self.type_filter.currentTextChanged.connect(self.load_notifications)
        filter_row.addWidget(self.type_filter)

        self.status_filter = QComboBox()
        self.status_filter.addItems(['Tümü', 'Okunmamış', 'Okundu'])
        self.status_filter.currentTextChanged.connect(self.load_notifications)
        filter_row.addWidget(self.status_filter)

        filter_row.addStretch()

        mark_btn = QPushButton('Tümünü Okundu İşaretle')
        mark_btn.setStyleSheet('background-color:rgb(46,204,113); min-height:42px;')
        mark_btn.clicked.connect(self.on_mark_all)
        filter_row.addWidget(mark_btn)

        del_btn = QPushButton('Tümünü Sil')
        del_btn.setStyleSheet('background-color:rgb(231,76,60); min-height:42px;')
        del_btn.clicked.connect(self.on_delete_all)
        filter_row.addWidget(del_btn)

        layout.addLayout(filter_row)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['Tarih', 'Tip', 'Başlık', 'Mesaj', 'İşlemler'])
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def load_notifications(self):
        session = db.get_session()
        try:
            query = session.query(Notification)
            s = self.search_input.text().strip()
            if s:
                query = query.filter(
                    Notification.title.ilike(f'%{s}%') | Notification.message.ilike(f'%{s}%')
                )
            tf = self.type_filter.currentText()
            if tf != 'Tümü':
                query = query.filter(Notification.notification_type == tf)

            sf = self.status_filter.currentText()
            if sf == 'Okunmamış':
                query = query.filter(Notification.is_read == False)
            elif sf == 'Okundu':
                query = query.filter(Notification.is_read == True)

            items = query.order_by(Notification.created_at.desc()).limit(200).all()
            self.table.setRowCount(len(items))

            type_icons = {'info': '📢', 'warning': '⚠️', 'error': '❌', 'success': '✅'}
            type_colors = {
                'error': Qt.GlobalColor.red,
                'warning': Qt.GlobalColor.darkYellow,
                'success': Qt.GlobalColor.darkGreen,
            }

            for row, n in enumerate(items):
                date_str = n.created_at.strftime('%d.%m.%Y %H:%M') if n.created_at else '-'
                self.table.setItem(row, 0, QTableWidgetItem(date_str))

                icon = type_icons.get(n.notification_type, '📢')
                type_item = QTableWidgetItem(f'{icon} {n.notification_type}')
                if n.notification_type in type_colors:
                    type_item.setForeground(type_colors[n.notification_type])
                self.table.setItem(row, 1, type_item)

                title_item = QTableWidgetItem(n.title or '-')
                if not n.is_read:
                    f = title_item.font()
                    f.setBold(True)
                    title_item.setFont(f)
                self.table.setItem(row, 2, title_item)

                self.table.setItem(row, 3, QTableWidgetItem(n.message or '-'))

                w = QWidget()
                wl = QHBoxLayout()
                wl.setContentsMargins(4, 2, 4, 2)
                wl.setSpacing(4)
                if not n.is_read:
                    rb = QPushButton('✓')
                    rb.setMaximumWidth(32)
                    rb.setStyleSheet('background-color:rgb(46,204,113);')
                    rb.clicked.connect(lambda _, nid=n.id: self.on_read(nid))
                    wl.addWidget(rb)
                db_btn = QPushButton('🗑️')
                db_btn.setMaximumWidth(32)
                db_btn.setStyleSheet('background-color:rgb(231,76,60);')
                db_btn.clicked.connect(lambda _, nid=n.id: self.on_delete(nid))
                wl.addWidget(db_btn)
                w.setLayout(wl)
                self.table.setCellWidget(row, 4, w)
        finally:
            session.close()

    def on_read(self, nid):
        session = db.get_session()
        try:
            n = session.query(Notification).get(nid)
            if n:
                n.is_read = True
                session.commit()
            self.load_notifications()
        except Exception as e:
            session.rollback()
        finally:
            session.close()

    def on_delete(self, nid):
        session = db.get_session()
        try:
            n = session.query(Notification).get(nid)
            if n:
                session.delete(n)
                session.commit()
            self.load_notifications()
        except Exception as e:
            session.rollback()
        finally:
            session.close()

    def on_mark_all(self):
        session = db.get_session()
        try:
            session.query(Notification).filter_by(is_read=False).update({'is_read': True})
            session.commit()
            self.load_notifications()
        except Exception as e:
            session.rollback()
        finally:
            session.close()

    def on_delete_all(self):
        if QMessageBox.question(self, 'Sil', 'Tüm bildirimler silinsin mi?',
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                session.query(Notification).delete()
                session.commit()
                self.load_notifications()
            except Exception as e:
                session.rollback()
            finally:
                session.close()
