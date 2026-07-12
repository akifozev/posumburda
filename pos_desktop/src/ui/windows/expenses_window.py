"""Expenses Window - DB uyumlu versiyon"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QDialog,
                            QFormLayout, QMessageBox, QHeaderView, QComboBox,
                            QDoubleSpinBox, QDateEdit, QTextEdit)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime, date
from sqlalchemy import func
from ...models.database import db
from ...models.expense import Expense, ExpenseCategory


class ExpensesWindow(QWidget):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel('Gider Yönetimi')
        title.setFont(QFont('Segoe UI', 20, QFont.Weight.Bold))
        layout.addWidget(title)

        # Özet kartlar
        summary = self.build_summary()
        layout.addLayout(summary)

        # Filtreler
        filter_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Gider ara...')
        self.search_input.setMinimumWidth(280)
        self.search_input.textChanged.connect(self.load_expenses)
        filter_row.addWidget(self.search_input)

        self.cat_filter = QComboBox()
        self.cat_filter.addItem('Tüm Kategoriler', None)
        self.load_category_filter()
        self.cat_filter.currentIndexChanged.connect(self.load_expenses)
        filter_row.addWidget(self.cat_filter)

        filter_row.addStretch()

        add_btn = QPushButton('+ Yeni Gider')
        add_btn.setStyleSheet('background-color: rgb(231, 76, 60); min-height: 45px; font-size: 14px;')
        add_btn.clicked.connect(self.on_add)
        filter_row.addWidget(add_btn)

        add_cat_btn = QPushButton('+ Kategori')
        add_cat_btn.setStyleSheet('background-color: rgb(46, 204, 113); min-height: 45px;')
        add_cat_btn.clicked.connect(self.on_add_category)
        filter_row.addWidget(add_cat_btn)

        layout.addLayout(filter_row)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(['Tarih', 'Kategori', 'Açıklama', 'Tutar', 'Ödeme', 'Ödenen', 'İşlemler'])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_expenses()

    def build_summary(self):
        session = db.get_session()
        try:
            today = date.today()
            today_total = session.query(func.sum(Expense.amount)).filter(
                func.date(Expense.expense_date) == today.isoformat()
            ).scalar() or 0

            month_total = session.query(func.sum(Expense.amount)).filter(
                func.strftime('%Y-%m', Expense.expense_date) == today.strftime('%Y-%m')
            ).scalar() or 0

            year_total = session.query(func.sum(Expense.amount)).filter(
                func.strftime('%Y', Expense.expense_date) == str(today.year)
            ).scalar() or 0
        finally:
            session.close()

        row = QHBoxLayout()
        for label, val, color in [
            ('Bugün', today_total, 'rgb(231,76,60)'),
            ('Bu Ay', month_total, 'rgb(230,126,34)'),
            ('Bu Yıl', year_total, 'rgb(52,152,219)'),
        ]:
            card = QWidget()
            card.setStyleSheet(f'background:white; border-left:4px solid {color}; border-radius:4px;')
            card.setMinimumHeight(80)
            cl = QVBoxLayout()
            cl.setContentsMargins(12, 10, 12, 10)
            cl.addWidget(QLabel(label))
            v = QLabel(f'{val:.2f} ₺')
            v.setStyleSheet(f'font-size:22px; font-weight:bold; color:{color};')
            cl.addWidget(v)
            card.setLayout(cl)
            row.addWidget(card)
        return row

    def load_category_filter(self):
        session = db.get_session()
        try:
            cats = session.query(ExpenseCategory).order_by(ExpenseCategory.name).all()
            for c in cats:
                self.cat_filter.addItem(c.name, c.id)
        finally:
            session.close()

    def load_expenses(self):
        session = db.get_session()
        try:
            query = session.query(Expense)
            s = self.search_input.text().strip()
            if s:
                query = query.filter(Expense.description.ilike(f'%{s}%'))
            cat_id = self.cat_filter.currentData()
            if cat_id:
                query = query.filter(Expense.category_id == cat_id)

            expenses = query.order_by(Expense.expense_date.desc()).limit(200).all()
            self.table.setRowCount(len(expenses))

            for row, e in enumerate(expenses):
                d = e.expense_date
                date_str = d.strftime('%d.%m.%Y') if hasattr(d, 'strftime') else str(d)
                self.table.setItem(row, 0, QTableWidgetItem(date_str))
                cat_name = e.category.name if e.category else '-'
                self.table.setItem(row, 1, QTableWidgetItem(cat_name))
                self.table.setItem(row, 2, QTableWidgetItem(e.description or '-'))
                self.table.setItem(row, 3, QTableWidgetItem(f'{e.amount:.2f} ₺'))
                pay_map = {'cash': 'Nakit', 'card': 'Kart', 'bank': 'Banka'}
                self.table.setItem(row, 4, QTableWidgetItem(pay_map.get(e.payment_method, e.payment_method or '-')))
                self.table.setItem(row, 5, QTableWidgetItem(e.paid_to or '-'))

                w = QWidget()
                wl = QHBoxLayout()
                wl.setContentsMargins(4, 2, 4, 2)
                wl.setSpacing(4)
                eb = QPushButton('✏️')
                eb.setMaximumWidth(32)
                eb.clicked.connect(lambda _, eid=e.id: self.on_edit(eid))
                db_btn = QPushButton('🗑️')
                db_btn.setMaximumWidth(32)
                db_btn.setStyleSheet('background-color:rgb(231,76,60);')
                db_btn.clicked.connect(lambda _, eid=e.id: self.on_delete(eid))
                wl.addWidget(eb)
                wl.addWidget(db_btn)
                w.setLayout(wl)
                self.table.setCellWidget(row, 6, w)
        finally:
            session.close()

    def on_add(self):
        d = ExpenseDialog(self)
        if d.exec() == QDialog.DialogCode.Accepted:
            self.load_expenses()

    def on_edit(self, eid):
        d = ExpenseDialog(self, eid)
        if d.exec() == QDialog.DialogCode.Accepted:
            self.load_expenses()

    def on_delete(self, eid):
        if QMessageBox.question(self, 'Sil', 'Bu gideri silmek istiyor musunuz?',
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            session = db.get_session()
            try:
                e = session.query(Expense).get(eid)
                if e:
                    session.delete(e)
                    session.commit()
                self.load_expenses()
            except Exception as ex:
                session.rollback()
                QMessageBox.critical(self, 'Hata', str(ex))
            finally:
                session.close()

    def on_add_category(self):
        d = CategoryDialog(self)
        if d.exec() == QDialog.DialogCode.Accepted:
            self.cat_filter.clear()
            self.cat_filter.addItem('Tüm Kategoriler', None)
            self.load_category_filter()


class ExpenseDialog(QDialog):
    def __init__(self, parent, eid=None):
        super().__init__(parent)
        self.eid = eid
        self.setWindowTitle('Gider Ekle' if not eid else 'Gider Düzenle')
        self.setMinimumWidth(450)
        self.init_ui()
        if eid:
            self.load()

    def init_ui(self):
        layout = QFormLayout()

        # Kategori - metin olarak saklıyor
        self.cat_combo = QComboBox()
        self.load_cats()
        layout.addRow('Kategori:', self.cat_combo)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 999999)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(' ₺')
        layout.addRow('Tutar:', self.amount_spin)

        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        layout.addRow('Tarih:', self.date_edit)

        self.payment_combo = QComboBox()
        self.payment_combo.addItems(['Nakit', 'Kart', 'Banka'])
        layout.addRow('Ödeme Yöntemi:', self.payment_combo)

        self.paid_to_input = QLineEdit()
        self.paid_to_input.setPlaceholderText('Ödeme yapılan kişi/kurum...')
        layout.addRow('Ödenen:', self.paid_to_input)

        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addRow('Açıklama:', self.desc_input)

        btns = QHBoxLayout()
        s = QPushButton('Kaydet')
        s.setStyleSheet('background-color:rgb(231,76,60); min-height:40px;')
        s.clicked.connect(self.on_save)
        c = QPushButton('İptal')
        c.setStyleSheet('background-color:rgb(127,140,141); min-height:40px;')
        c.clicked.connect(self.reject)
        btns.addWidget(s)
        btns.addWidget(c)
        layout.addRow(btns)
        self.setLayout(layout)

    def load_cats(self):
        session = db.get_session()
        try:
            self.cat_combo.addItem('-- Kategori Seç --', '')
            cats = session.query(ExpenseCategory).order_by(ExpenseCategory.name).all()
            for c in cats:
                self.cat_combo.addItem(c.name, c.name)
        finally:
            session.close()

    def load(self):
        session = db.get_session()
        try:
            e = session.query(Expense).get(self.eid)
            if e:
                cat_name = e.category.name if e.category else ''
                idx = self.cat_combo.findData(cat_name)
                if idx >= 0:
                    self.cat_combo.setCurrentIndex(idx)
                self.amount_spin.setValue(e.amount)
                if e.expense_date:
                    d = e.expense_date
                    if hasattr(d, 'year'):
                        self.date_edit.setDate(QDate(d.year, d.month, d.day))
                pay_map = {'cash': 'Nakit', 'card': 'Kart', 'bank': 'Banka'}
                idx2 = self.payment_combo.findText(pay_map.get(e.payment_method, 'Nakit'))
                if idx2 >= 0:
                    self.payment_combo.setCurrentIndex(idx2)
                if e.paid_to:
                    self.paid_to_input.setText(e.paid_to)
                if e.description:
                    self.desc_input.setText(e.description)
        finally:
            session.close()

    def on_save(self):
        if not self.cat_combo.currentData():
            QMessageBox.warning(self, 'Hata', 'Kategori seçiniz!')
            return
        if self.amount_spin.value() <= 0:
            QMessageBox.warning(self, 'Hata', 'Tutar geçersiz!')
            return
        session = db.get_session()
        try:
            e = session.query(Expense).get(self.eid) if self.eid else Expense()
            cat_name = self.cat_combo.currentData()
            cat = session.query(ExpenseCategory).filter_by(name=cat_name).first()
            if not cat:
                QMessageBox.warning(self, 'Hata', 'Geçerli bir kategori seçiniz!')
                return
            e.category_id = cat.id
            e.amount = self.amount_spin.value()
            qd = self.date_edit.date()
            e.expense_date = date(qd.year(), qd.month(), qd.day())
            pm = {'Nakit': 'cash', 'Kart': 'card', 'Banka': 'bank'}
            e.payment_method = pm[self.payment_combo.currentText()]
            e.paid_to = self.paid_to_input.text() or None
            e.description = self.desc_input.toPlainText() or None
            e.user_id = self.parent().current_user.id
            if not self.eid:
                session.add(e)
            session.commit()
            # #region agent log
            import json, time
            with open(r'c:\Users\Win11\Desktop\posumburda\debug-57168b.log','a',encoding='utf-8') as _f:
                _f.write(json.dumps({'sessionId':'57168b','runId':'post-fix','hypothesisId':'H1','location':'expenses_window.py:on_save','message':'expense saved','data':{'category_id':e.category_id,'has_paid_to':bool(e.paid_to)},'timestamp':int(time.time()*1000)},ensure_ascii=False)+'\n')
            # #endregion
            self.accept()
        except Exception as ex:
            session.rollback()
            QMessageBox.critical(self, 'Hata', str(ex))
        finally:
            session.close()


class CategoryDialog(QDialog):
    def __init__(self, parent, cid=None):
        super().__init__(parent)
        self.cid = cid
        self.setWindowTitle('Kategori Ekle' if not cid else 'Kategori Düzenle')
        self.setMinimumWidth(380)
        layout = QFormLayout()
        self.name_input = QLineEdit()
        self.desc_input = QLineEdit()
        layout.addRow('Ad:', self.name_input)
        layout.addRow('Açıklama:', self.desc_input)
        btns = QHBoxLayout()
        s = QPushButton('Kaydet')
        s.setStyleSheet('background-color:rgb(46,204,113); min-height:40px;')
        s.clicked.connect(self.on_save)
        c = QPushButton('İptal')
        c.clicked.connect(self.reject)
        btns.addWidget(s)
        btns.addWidget(c)
        layout.addRow(btns)
        self.setLayout(layout)
        if cid:
            self.load()

    def load(self):
        session = db.get_session()
        try:
            cat = session.query(ExpenseCategory).get(self.cid)
            if cat:
                self.name_input.setText(cat.name)
                if cat.description:
                    self.desc_input.setText(cat.description)
        finally:
            session.close()

    def on_save(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, 'Hata', 'Ad gereklidir!')
            return
        session = db.get_session()
        try:
            cat = session.query(ExpenseCategory).get(self.cid) if self.cid else ExpenseCategory()
            cat.name = self.name_input.text().strip()
            cat.description = self.desc_input.text() or None
            if not self.cid:
                session.add(cat)
            session.commit()
            self.accept()
        except Exception as ex:
            session.rollback()
            QMessageBox.critical(self, 'Hata', str(ex))
        finally:
            session.close()
