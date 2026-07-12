from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import db, Supplier, PurchaseOrder, AuditLog
from .users import role_required

suppliers_bp = Blueprint('suppliers', __name__, url_prefix='/suppliers')


@suppliers_bp.route('/')
@login_required
@role_required('admin', 'warehouse', 'accountant')
def index():
    suppliers = Supplier.query.filter_by(is_active=True).order_by(Supplier.name).all()
    return render_template('suppliers/index.html', suppliers=suppliers)


@suppliers_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'warehouse')
def add():
    if request.method == 'POST':
        s = Supplier(
            name=request.form.get('name', '').strip(),
            company_name=request.form.get('company_name', '').strip() or None,
            contact_person=request.form.get('contact_person', '').strip() or None,
            phone=request.form.get('phone', '').strip() or None,
            email=request.form.get('email', '').strip() or None,
            address=request.form.get('address', '').strip() or None,
            tax_number=request.form.get('tax_number', '').strip() or None,
            tax_office=request.form.get('tax_office', '').strip() or None,
        )
        db.session.add(s)
        db.session.commit()
        flash('Tedarikçi eklendi.', 'success')
        return redirect(url_for('suppliers.index'))
    return render_template('suppliers/form.html', supplier=None)


@suppliers_bp.route('/edit/<int:sid>', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'warehouse')
def edit(sid):
    s = Supplier.query.get_or_404(sid)
    if request.method == 'POST':
        s.name           = request.form.get('name', s.name).strip()
        s.company_name   = request.form.get('company_name', '').strip() or None
        s.contact_person = request.form.get('contact_person', '').strip() or None
        s.phone          = request.form.get('phone', '').strip() or None
        s.email          = request.form.get('email', '').strip() or None
        s.address        = request.form.get('address', '').strip() or None
        s.tax_number     = request.form.get('tax_number', '').strip() or None
        s.tax_office     = request.form.get('tax_office', '').strip() or None
        s.is_active      = request.form.get('is_active') == 'on'
        db.session.commit()
        flash('Tedarikçi güncellendi.', 'success')
        return redirect(url_for('suppliers.index'))
    return render_template('suppliers/form.html', supplier=s)


@suppliers_bp.route('/detail/<int:sid>')
@login_required
@role_required('admin', 'warehouse', 'accountant')
def detail(sid):
    s = Supplier.query.get_or_404(sid)
    orders = PurchaseOrder.query.filter_by(supplier_id=sid)\
             .order_by(PurchaseOrder.created_at.desc()).limit(20).all()
    return render_template('suppliers/detail.html', supplier=s, orders=orders)


@suppliers_bp.route('/pay/<int:sid>', methods=['POST'])
@login_required
@role_required('admin', 'accountant')
def pay(sid):
    s      = Supplier.query.get_or_404(sid)
    amount = float(request.form.get('amount') or 0)
    if amount > 0:
        s.debt_balance = max(0, s.debt_balance - amount)
        db.session.commit()
        flash(f'{amount:.2f} TL ödeme kaydedildi.', 'success')
    return redirect(url_for('suppliers.detail', sid=sid))
