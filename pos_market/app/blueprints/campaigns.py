from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from ..models import db, Campaign, Category, Product, Customer
from .users import role_required

campaigns_bp = Blueprint('campaigns', __name__, url_prefix='/campaigns')

TYPES = [
    ('percent',     'Yüzde İndirim'),
    ('fixed',       'Sabit Tutar İndirim'),
    ('buy2get1',    '2 Al 1 Öde'),
    ('second_half', 'İkinci Ürün %50'),
    ('min_amount',  'Belirli Tutar Üzeri'),
    ('category',    'Kategori Bazlı'),
    ('product',     'Ürün Bazlı'),
    ('hourly',      'Saatlik Kampanya'),
    ('daily',       'Günlük Kampanya'),
    ('customer',    'Müşteriye Özel'),
    ('coupon',      'Kupon Kodu'),
]


@campaigns_bp.route('/')
@login_required
@role_required('admin')
def index():
    campaigns = Campaign.query.order_by(Campaign.created_at.desc()).all()
    return render_template('campaigns/index.html', campaigns=campaigns)


@campaigns_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add():
    if request.method == 'POST':
        c = _build_from_form(Campaign())
        db.session.add(c)
        db.session.commit()
        flash('Kampanya eklendi.', 'success')
        return redirect(url_for('campaigns.index'))
    return _render_form(None)


@campaigns_bp.route('/edit/<int:cid>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def edit(cid):
    campaign = Campaign.query.get_or_404(cid)
    if request.method == 'POST':
        _build_from_form(campaign)
        db.session.commit()
        flash('Kampanya güncellendi.', 'success')
        return redirect(url_for('campaigns.index'))
    return _render_form(campaign)


@campaigns_bp.route('/toggle/<int:cid>', methods=['POST'])
@login_required
@role_required('admin')
def toggle(cid):
    c = Campaign.query.get_or_404(cid)
    c.is_active = not c.is_active
    db.session.commit()
    flash('Kampanya durumu güncellendi.', 'info')
    return redirect(url_for('campaigns.index'))


@campaigns_bp.route('/delete/<int:cid>', methods=['POST'])
@login_required
@role_required('admin')
def delete(cid):
    c = Campaign.query.get_or_404(cid)
    db.session.delete(c)
    db.session.commit()
    flash('Kampanya silindi.', 'warning')
    return redirect(url_for('campaigns.index'))


def _build_from_form(c):
    c.name           = request.form.get('name', '').strip()
    c.type           = request.form.get('type', 'percent')
    c.discount_value = float(request.form.get('discount_value') or 0)
    c.min_amount     = float(request.form.get('min_amount') or 0)
    c.coupon_code    = request.form.get('coupon_code', '').strip() or None
    c.usage_limit    = request.form.get('usage_limit', type=int) or None
    c.category_id    = request.form.get('category_id', type=int) or None
    c.product_id     = request.form.get('product_id', type=int) or None
    c.customer_id    = request.form.get('customer_id', type=int) or None
    c.start_hour     = request.form.get('start_hour', type=int)
    c.end_hour       = request.form.get('end_hour', type=int)
    c.is_active      = request.form.get('is_active') == 'on'

    sd = request.form.get('start_date')
    ed = request.form.get('end_date')
    c.start_date = datetime.strptime(sd, '%Y-%m-%dT%H:%M') if sd else None
    c.end_date   = datetime.strptime(ed, '%Y-%m-%dT%H:%M') if ed else None
    return c


def _render_form(campaign):
    categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()
    products   = Product.query.filter_by(is_active=True).order_by(Product.name).all()
    customers  = Customer.query.filter_by(is_active=True).order_by(Customer.name).all()
    return render_template('campaigns/form.html', campaign=campaign,
                           categories=categories, products=products,
                           customers=customers, types=TYPES)
