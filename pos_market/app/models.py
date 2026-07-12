from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# ─────────────────────────────────────────────
# KULLANICI ve YETKİLENDİRME
# ─────────────────────────────────────────────
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name     = db.Column(db.String(120))
    role          = db.Column(db.String(30), default='cashier')
    # roles: admin, cashier, warehouse, accountant
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    last_login    = db.Column(db.DateTime)
    last_logout   = db.Column(db.DateTime)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class LoginLog(db.Model):
    __tablename__ = 'login_logs'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'))
    action     = db.Column(db.String(20))   # login / logout / failed
    ip_address = db.Column(db.String(50))
    timestamp  = db.Column(db.DateTime, default=datetime.utcnow)
    user       = db.relationship('User', backref='login_logs')

# ─────────────────────────────────────────────
# KATEGORİ ve MARKA
# ─────────────────────────────────────────────
class Category(db.Model):
    __tablename__ = 'categories'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False, unique=True)
    parent_id   = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    description = db.Column(db.Text)
    vat_rate    = db.Column(db.Float, default=18.0)
    discount    = db.Column(db.Float, default=0.0)
    is_active   = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    children    = db.relationship('Category', backref=db.backref('parent', remote_side=[id]))
    products    = db.relationship('Product', backref='category', lazy='dynamic')


class Brand(db.Model):
    __tablename__ = 'brands'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    is_active   = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    products    = db.relationship('Product', backref='brand', lazy='dynamic')


# ─────────────────────────────────────────────
# TEDARİKÇİ
# ─────────────────────────────────────────────
class Supplier(db.Model):
    __tablename__ = 'suppliers'
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(150), nullable=False)
    company_name  = db.Column(db.String(200))
    contact_person = db.Column(db.String(100))
    phone         = db.Column(db.String(30))
    email         = db.Column(db.String(120))
    address       = db.Column(db.Text)
    tax_number    = db.Column(db.String(30))
    tax_office    = db.Column(db.String(80))
    debt_balance  = db.Column(db.Float, default=0.0)   # borç bakiyesi
    is_active     = db.Column(db.Boolean, default=True)
    notes         = db.Column(db.Text)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    products      = db.relationship('Product', backref='supplier', lazy='dynamic')
    purchase_orders = db.relationship('PurchaseOrder', backref='supplier', lazy='dynamic')

# ─────────────────────────────────────────────
# ÜRÜN
# ─────────────────────────────────────────────
class Product(db.Model):
    __tablename__ = 'products'
    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(200), nullable=False, index=True)
    barcode         = db.Column(db.String(50), unique=True, nullable=False, index=True)
    stock_code      = db.Column(db.String(50), unique=True, index=True)
    category_id     = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    brand_id        = db.Column(db.Integer, db.ForeignKey('brands.id'), nullable=True)
    supplier_id     = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=True)
    unit            = db.Column(db.String(20), default='adet')  # adet, kg, litre, metre
    purchase_price  = db.Column(db.Float, default=0.0)
    sale_price      = db.Column(db.Float, nullable=False)
    vat_rate        = db.Column(db.Float, default=18.0)
    stock_quantity  = db.Column(db.Float, default=0.0)
    critical_stock  = db.Column(db.Float, default=10.0)
    shelf_number    = db.Column(db.String(20))
    expiry_date     = db.Column(db.Date, nullable=True)
    image           = db.Column(db.String(200))
    description     = db.Column(db.Text)
    is_active       = db.Column(db.Boolean, default=True)
    is_featured     = db.Column(db.Boolean, default=False)  # sık satılan
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at      = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def is_critical_stock(self):
        """Check if stock is below critical level"""
        return self.stock_quantity <= self.critical_stock

    @property
    def is_out_of_stock(self):
        """Check if product is out of stock"""
        return self.stock_quantity <= 0

    def price_with_vat(self):
        return round(self.sale_price * (1 + self.vat_rate / 100), 2)

    def __repr__(self):
        return f'<Product {self.name}>'

# ─────────────────────────────────────────────
# MÜŞTERİ
# ─────────────────────────────────────────────
class Customer(db.Model):
    __tablename__ = 'customers'
    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(150), nullable=False)
    phone           = db.Column(db.String(30))
    email           = db.Column(db.String(120))
    address         = db.Column(db.Text)
    tax_number      = db.Column(db.String(30))
    tax_office      = db.Column(db.String(80))
    birth_date      = db.Column(db.Date, nullable=True)
    points_balance  = db.Column(db.Float, default=0.0)
    total_spent     = db.Column(db.Float, default=0.0)
    credit_balance  = db.Column(db.Float, default=0.0)  # veresiye borcu
    credit_limit    = db.Column(db.Float, default=0.0)
    custom_discount = db.Column(db.Float, default=0.0)
    is_blacklisted  = db.Column(db.Boolean, default=False)
    is_active       = db.Column(db.Boolean, default=True)
    notes           = db.Column(db.Text)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at      = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    sales           = db.relationship('Sale', backref='customer', lazy='dynamic')
    credit_transactions = db.relationship('CreditTransaction', backref='customer', lazy='dynamic')

    @property
    def remaining_credit(self):
        """Calculate remaining credit limit"""
        return self.credit_limit - self.credit_balance


# ─────────────────────────────────────────────
# SATIŞ
# ─────────────────────────────────────────────
class Sale(db.Model):
    __tablename__ = 'sales'
    id              = db.Column(db.Integer, primary_key=True)
    sale_number     = db.Column(db.String(30), unique=True, nullable=False)
    customer_id     = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=True)
    user_id         = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    cash_session_id = db.Column(db.Integer, db.ForeignKey('cash_sessions.id'), nullable=True)
    subtotal        = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    vat_amount      = db.Column(db.Float, default=0.0)
    total           = db.Column(db.Float, default=0.0)
    status          = db.Column(db.String(20), default='completed')
    # completed, cancelled, pending, returned
    note            = db.Column(db.Text)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    items           = db.relationship('SaleItem', backref='sale', lazy='dynamic', cascade='all, delete-orphan')
    payments        = db.relationship('Payment', backref='sale', lazy='dynamic', cascade='all, delete-orphan')
    cashier         = db.relationship('User', backref='sales')

class SaleItem(db.Model):
    __tablename__ = 'sale_items'
    id              = db.Column(db.Integer, primary_key=True)
    sale_id         = db.Column(db.Integer, db.ForeignKey('sales.id'), nullable=False)
    product_id      = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity        = db.Column(db.Float, default=1.0)
    unit_price      = db.Column(db.Float, nullable=False)
    vat_rate        = db.Column(db.Float, default=18.0)
    discount_rate   = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    line_total      = db.Column(db.Float, default=0.0)
    note            = db.Column(db.String(200))
    product         = db.relationship('Product', backref='sale_items')


class Payment(db.Model):
    __tablename__ = 'payments'
    id          = db.Column(db.Integer, primary_key=True)
    sale_id     = db.Column(db.Integer, db.ForeignKey('sales.id'), nullable=False)
    method      = db.Column(db.String(30), nullable=False)
    # cash, card_credit, card_debit, qr, credit_account, gift_voucher, points
    amount      = db.Column(db.Float, nullable=False)
    change_amount = db.Column(db.Float, default=0.0)
    reference   = db.Column(db.String(100))   # kart/qr referans no
    status      = db.Column(db.String(20), default='success')
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)


# Bekleyen satışlar (park edilmiş)
class PendingSale(db.Model):
    __tablename__ = 'pending_sales'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'))
    label      = db.Column(db.String(100))
    data_json  = db.Column(db.Text)   # sepet verisi JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─────────────────────────────────────────────
# KASA
# ─────────────────────────────────────────────
class CashSession(db.Model):
    __tablename__ = 'cash_sessions'
    id              = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey('users.id'))
    opening_amount  = db.Column(db.Float, default=0.0)
    closing_amount  = db.Column(db.Float, nullable=True)
    expected_amount = db.Column(db.Float, nullable=True)
    difference      = db.Column(db.Float, nullable=True)
    opened_at       = db.Column(db.DateTime, default=datetime.utcnow)
    closed_at       = db.Column(db.DateTime, nullable=True)
    status          = db.Column(db.String(20), default='open')  # open / closed
    notes           = db.Column(db.Text)
    cashier         = db.relationship('User', backref='cash_sessions')
    transactions    = db.relationship('CashTransaction', backref='session', lazy='dynamic')


class CashTransaction(db.Model):
    __tablename__ = 'cash_transactions'
    id          = db.Column(db.Integer, primary_key=True)
    session_id  = db.Column(db.Integer, db.ForeignKey('cash_sessions.id'))
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'))
    type        = db.Column(db.String(20))   # in / out / expense
    amount      = db.Column(db.Float)
    description = db.Column(db.String(200))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

# ─────────────────────────────────────────────
# STOK HAREKETLERİ
# ─────────────────────────────────────────────
class StockMovement(db.Model):
    __tablename__ = 'stock_movements'
    id          = db.Column(db.Integer, primary_key=True)
    product_id  = db.Column(db.Integer, db.ForeignKey('products.id'))
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'))
    type        = db.Column(db.String(30))
    # sale, purchase, return, adjustment, transfer, waste, damaged
    quantity    = db.Column(db.Float)
    before_qty  = db.Column(db.Float)
    after_qty   = db.Column(db.Float)
    reference   = db.Column(db.String(100))   # satış no, sipariş no vs.
    note        = db.Column(db.String(200))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    product     = db.relationship('Product', backref='stock_movements')
    user        = db.relationship('User', backref='stock_movements')


# ─────────────────────────────────────────────
# SATIN ALMA / SİPARİŞ
# ─────────────────────────────────────────────
class PurchaseOrder(db.Model):
    __tablename__ = 'purchase_orders'
    id           = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(30), unique=True, nullable=False)
    supplier_id  = db.Column(db.Integer, db.ForeignKey('suppliers.id'))
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'))
    status       = db.Column(db.String(30), default='pending')
    # pending, approved, received, partial, cancelled
    total        = db.Column(db.Float, default=0.0)
    note         = db.Column(db.Text)
    expected_date= db.Column(db.Date, nullable=True)
    received_at  = db.Column(db.DateTime, nullable=True)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    items        = db.relationship('PurchaseOrderItem', backref='order', lazy='dynamic', cascade='all, delete-orphan')
    created_by   = db.relationship('User', backref='purchase_orders')


class PurchaseOrderItem(db.Model):
    __tablename__ = 'purchase_order_items'
    id              = db.Column(db.Integer, primary_key=True)
    order_id        = db.Column(db.Integer, db.ForeignKey('purchase_orders.id'))
    product_id      = db.Column(db.Integer, db.ForeignKey('products.id'))
    quantity        = db.Column(db.Float)
    received_qty    = db.Column(db.Float, default=0.0)
    unit_price      = db.Column(db.Float)
    line_total      = db.Column(db.Float, default=0.0)
    product         = db.relationship('Product', backref='purchase_items')

# ─────────────────────────────────────────────
# VERESİYE
# ─────────────────────────────────────────────
class CreditTransaction(db.Model):
    __tablename__ = 'credit_transactions'
    id          = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'))
    sale_id     = db.Column(db.Integer, db.ForeignKey('sales.id'), nullable=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'))
    type        = db.Column(db.String(20))   # debt / payment
    amount      = db.Column(db.Float)
    balance     = db.Column(db.Float)        # işlem sonrası bakiye
    due_date    = db.Column(db.Date, nullable=True)
    note        = db.Column(db.String(200))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    sale        = db.relationship('Sale', backref='credit_transaction')
    user        = db.relationship('User', backref='credit_transactions')


# ─────────────────────────────────────────────
# KAMPANYA
# ─────────────────────────────────────────────
class Campaign(db.Model):
    __tablename__ = 'campaigns'
    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(150), nullable=False)
    type            = db.Column(db.String(30))
    # percent, fixed, buy2get1, second_half, min_amount, category, product, hourly, daily, customer, coupon
    discount_value  = db.Column(db.Float, default=0.0)
    min_amount      = db.Column(db.Float, default=0.0)
    coupon_code     = db.Column(db.String(50), nullable=True)
    usage_limit     = db.Column(db.Integer, nullable=True)
    usage_count     = db.Column(db.Integer, default=0)
    start_date      = db.Column(db.DateTime, nullable=True)
    end_date        = db.Column(db.DateTime, nullable=True)
    start_hour      = db.Column(db.Integer, nullable=True)
    end_hour        = db.Column(db.Integer, nullable=True)
    category_id     = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    product_id      = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    customer_id     = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=True)
    is_active       = db.Column(db.Boolean, default=True)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

# ─────────────────────────────────────────────
# İADE
# ─────────────────────────────────────────────
class Return(db.Model):
    __tablename__ = 'returns'
    id              = db.Column(db.Integer, primary_key=True)
    return_number   = db.Column(db.String(30), unique=True, nullable=False)
    sale_id         = db.Column(db.Integer, db.ForeignKey('sales.id'))
    user_id         = db.Column(db.Integer, db.ForeignKey('users.id'))
    approved_by     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    reason          = db.Column(db.String(200))
    total           = db.Column(db.Float, default=0.0)
    refund_method   = db.Column(db.String(30))   # cash / card / credit_account
    status          = db.Column(db.String(20), default='completed')
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    items           = db.relationship('ReturnItem', backref='return_obj', lazy='dynamic', cascade='all, delete-orphan')
    original_sale   = db.relationship('Sale', backref='returns')
    cashier         = db.relationship('User', foreign_keys=[user_id], backref='returns')
    approver        = db.relationship('User', foreign_keys=[approved_by])


class ReturnItem(db.Model):
    __tablename__ = 'return_items'
    id          = db.Column(db.Integer, primary_key=True)
    return_id   = db.Column(db.Integer, db.ForeignKey('returns.id'))
    product_id  = db.Column(db.Integer, db.ForeignKey('products.id'))
    quantity    = db.Column(db.Float)
    unit_price  = db.Column(db.Float)
    line_total  = db.Column(db.Float, default=0.0)
    product     = db.relationship('Product', backref='return_items')


# ─────────────────────────────────────────────
# GİDER
# ─────────────────────────────────────────────
class Expense(db.Model):
    __tablename__ = 'expenses'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'))
    category    = db.Column(db.String(50))
    # electricity, water, rent, staff, shipping, food, maintenance, other
    description = db.Column(db.String(200))
    amount      = db.Column(db.Float)
    payment_type= db.Column(db.String(30))   # cash / card / transfer
    document    = db.Column(db.String(200))  # yüklenen belge
    expense_date= db.Column(db.Date, default=datetime.utcnow)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    user        = db.relationship('User', backref='expenses')

# ─────────────────────────────────────────────
# BİLDİRİM
# ─────────────────────────────────────────────
class Notification(db.Model):
    __tablename__ = 'notifications'
    id          = db.Column(db.Integer, primary_key=True)
    type        = db.Column(db.String(50))
    # low_stock, out_of_stock, expiry, overdue_credit, undelivered_order,
    # cash_not_opened, suspicious_cancel, excess_return, large_discount
    title       = db.Column(db.String(200))
    message     = db.Column(db.Text)
    is_read     = db.Column(db.Boolean, default=False)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    user        = db.relationship('User', backref='notifications')


# ─────────────────────────────────────────────
# İŞLEM GEÇMİŞİ (AUDIT LOG)
# ─────────────────────────────────────────────
class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'))
    action      = db.Column(db.String(100))
    # user_login, product_add, price_change, sale_cancel, return_created, stock_change ...
    entity      = db.Column(db.String(50))   # Product, Sale, User ...
    entity_id   = db.Column(db.Integer)
    old_value   = db.Column(db.Text)
    new_value   = db.Column(db.Text)
    ip_address  = db.Column(db.String(50))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    user        = db.relationship('User', backref='audit_logs')


# ─────────────────────────────────────────────
# AYARLAR
# ─────────────────────────────────────────────
class Setting(db.Model):
    __tablename__ = 'settings'
    id      = db.Column(db.Integer, primary_key=True)
    key     = db.Column(db.String(80), unique=True, nullable=False)
    value   = db.Column(db.Text)
    label   = db.Column(db.String(150))

    @staticmethod
    def get(key, default=None):
        s = Setting.query.filter_by(key=key).first()
        return s.value if s else default

    @staticmethod
    def set(key, value):
        s = Setting.query.filter_by(key=key).first()
        if s:
            s.value = value
        else:
            s = Setting(key=key, value=value)
            db.session.add(s)
        db.session.commit()
