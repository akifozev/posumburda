from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import db, Customer, Sale, CreditTransaction
from .users import role_required

customers_bp = Blueprint('customers', __name__, url_prefix='/customers')


@customers_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    q    = request.args.get('q', '')
    query = Customer.query
    if q:
        query = query.filter(
            (Customer.name.ilike(f'%{q}%')) |
            (Customer.phone.ilike(f'%{q}%')) |
            (Customer.email.ilike(f'%{q}%'))
        )
    customers = query.filter_by(is_active=True).order_by(Customer.name).paginate(page=page, per_page=25)
    return render_template('customers/index.html', customers=customers, q=q)


@customers_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        c = Customer(
            name=request.form.get('name', '').strip(),
            phone=request.form.get('phone', '').strip() or None,
            email=request.form.get('email', '').strip() or None,
            address=request.form.get('address', '').strip() or None,
            tax_number=request.form.get('tax_number', '').strip() or None,
            tax_office=request.form.get('tax_office', '').strip() or None,
            credit_limit=float(request.form.get('credit_limit') or 0),
            custom_discount=float(request.form.get('custom_discount') or 0),
        )
        bd = request.form.get('birth_date')
        if bd:
            from datetime import date
            c.birth_date = date.fromisoformat(bd)
        db.session.add(c)
        db.session.commit()
        flash('Müşteri eklendi.', 'success')
        return redirect(url_for('customers.index'))
    return render_template('customers/form.html', customer=None)


@customers_bp.route('/edit/<int:cid>', methods=['GET', 'POST'])
@login_required
def edit(cid):
    c = Customer.query.get_or_404(cid)
    if request.method == 'POST':
        c.name           = request.form.get('name', c.name).strip()
        c.phone          = request.form.get('phone', '').strip() or None
        c.email          = request.form.get('email', '').strip() or None
        c.address        = request.form.get('address', '').strip() or None
        c.tax_number     = request.form.get('tax_number', '').strip() or None
        c.tax_office     = request.form.get('tax_office', '').strip() or None
        c.credit_limit   = float(request.form.get('credit_limit') or c.credit_limit)
        c.custom_discount= float(request.form.get('custom_discount') or c.custom_discount)
        c.is_blacklisted = request.form.get('is_blacklisted') == 'on'
        c.is_active      = request.form.get('is_active') == 'on'
        bd = request.form.get('birth_date')
        if bd:
            from datetime import date
            c.birth_date = date.fromisoformat(bd)
        db.session.commit()
        flash('Müşteri güncellendi.', 'success')
        return redirect(url_for('customers.index'))
    return render_template('customers/form.html', customer=c)


@customers_bp.route('/detail/<int:cid>')
@login_required
def detail(cid):
    c = Customer.query.get_or_404(cid)
    sales = Sale.query.filter_by(customer_id=cid, status='completed')\
            .order_by(Sale.created_at.desc()).limit(20).all()
    credit_txns = CreditTransaction.query.filter_by(customer_id=cid)\
                  .order_by(CreditTransaction.created_at.desc()).all()
    total_spent = sum(s.total for s in c.sales.filter_by(status='completed'))
    return render_template('customers/detail.html', customer=c,
                           sales=sales, credit_txns=credit_txns, total_spent=total_spent)
