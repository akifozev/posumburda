from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import db, Customer, CreditTransaction, Notification, AuditLog
from .users import role_required

credit_bp = Blueprint('credit', __name__, url_prefix='/credit')


@credit_bp.route('/')
@login_required
@role_required('admin', 'cashier', 'accountant')
def index():
    overdue_days = 30
    warn_date    = date.today() - timedelta(days=overdue_days)
    customers = Customer.query.filter(
        Customer.credit_balance > 0,
        Customer.is_active == True
    ).order_by(Customer.credit_balance.desc()).all()
    return render_template('credit/index.html', customers=customers, today=date.today())


@credit_bp.route('/pay/<int:cid>', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'cashier', 'accountant')
def pay(cid):
    c = Customer.query.get_or_404(cid)
    if request.method == 'POST':
        amount   = float(request.form.get('amount') or 0)
        due_date = request.form.get('due_date') or None
        note     = request.form.get('note', '')

        if amount <= 0:
            flash('Geçerli bir tutar girin.', 'danger')
            return redirect(url_for('credit.pay', cid=cid))

        amount  = min(amount, c.credit_balance)
        c.credit_balance = round(c.credit_balance - amount, 2)

        ct = CreditTransaction(
            customer_id=c.id, user_id=current_user.id,
            type='payment', amount=amount,
            balance=c.credit_balance,
            due_date=date.fromisoformat(due_date) if due_date else None,
            note=note
        )
        db.session.add(ct)
        al = AuditLog(user_id=current_user.id, action='credit_payment',
                      entity='Customer', entity_id=c.id,
                      new_value=f'{amount:.2f} TL ödeme',
                      ip_address=request.remote_addr)
        db.session.add(al)
        db.session.commit()
        flash(f'{amount:.2f} TL ödeme alındı.', 'success')
        return redirect(url_for('credit.index'))

    txns = CreditTransaction.query.filter_by(customer_id=cid)\
           .order_by(CreditTransaction.created_at.desc()).all()
    return render_template('credit/pay.html', customer=c, txns=txns)


@credit_bp.route('/statement/<int:cid>')
@login_required
@role_required('admin', 'accountant')
def statement(cid):
    c    = Customer.query.get_or_404(cid)
    txns = CreditTransaction.query.filter_by(customer_id=cid)\
           .order_by(CreditTransaction.created_at).all()
    return render_template('credit/statement.html', customer=c, txns=txns)
