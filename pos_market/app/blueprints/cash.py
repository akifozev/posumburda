from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func
from ..models import db, CashSession, CashTransaction, Sale, Payment, Notification, AuditLog
from .users import role_required

cash_bp = Blueprint('cash', __name__, url_prefix='/cash')


@cash_bp.route('/')
@login_required
@role_required('admin', 'cashier')
def index():
    sessions = CashSession.query.order_by(CashSession.opened_at.desc()).limit(30).all()
    open_session = CashSession.query.filter_by(status='open').first()
    return render_template('cash/index.html', sessions=sessions, open_session=open_session)


@cash_bp.route('/open', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'cashier')
def open_session():
    if CashSession.query.filter_by(status='open').first():
        flash('Zaten açık bir kasa oturumu var.', 'warning')
        return redirect(url_for('cash.index'))

    if request.method == 'POST':
        amount = float(request.form.get('opening_amount') or 0)
        sess   = CashSession(user_id=current_user.id, opening_amount=amount)
        db.session.add(sess)
        db.session.commit()
        flash('Kasa açıldı.', 'success')
        return redirect(url_for('cash.index'))

    return render_template('cash/open.html')


@cash_bp.route('/close/<int:sid>', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'cashier')
def close_session(sid):
    sess = CashSession.query.get_or_404(sid)
    if sess.status == 'closed':
        flash('Bu oturum zaten kapatılmış.', 'warning')
        return redirect(url_for('cash.index'))

    # Beklenen tutar hesapla
    cash_sales = db.session.query(func.sum(Payment.amount)).filter(
        Payment.method == 'cash',
        Payment.sale_id.in_(
            db.session.query(Sale.id).filter_by(cash_session_id=sid, status='completed')
        )
    ).scalar() or 0.0

    cash_in  = db.session.query(func.sum(CashTransaction.amount)).filter_by(
        session_id=sid, type='in').scalar() or 0.0
    cash_out = db.session.query(func.sum(CashTransaction.amount)).filter_by(
        session_id=sid, type='out').scalar() or 0.0
    expenses = db.session.query(func.sum(CashTransaction.amount)).filter_by(
        session_id=sid, type='expense').scalar() or 0.0

    expected = round(sess.opening_amount + cash_sales + cash_in - cash_out - expenses, 2)

    if request.method == 'POST':
        actual   = float(request.form.get('closing_amount') or 0)
        diff     = round(actual - expected, 2)
        sess.closing_amount  = actual
        sess.expected_amount = expected
        sess.difference      = diff
        sess.closed_at       = datetime.utcnow()
        sess.status          = 'closed'
        sess.notes           = request.form.get('notes', '')

        al = AuditLog(user_id=current_user.id, action='cash_close',
                      entity='CashSession', entity_id=sess.id,
                      new_value=f'Kapanış: {actual:.2f}, Fark: {diff:.2f}',
                      ip_address=request.remote_addr)
        db.session.add(al)
        db.session.commit()
        flash(f'Kasa kapatıldı. Fark: {diff:.2f} TL', 'success' if diff == 0 else 'warning')
        return redirect(url_for('cash.detail', sid=sid))

    return render_template('cash/close.html', session=sess, expected=expected)


@cash_bp.route('/detail/<int:sid>')
@login_required
@role_required('admin', 'cashier')
def detail(sid):
    sess  = CashSession.query.get_or_404(sid)
    sales = Sale.query.filter_by(cash_session_id=sid, status='completed').all()
    txns  = CashTransaction.query.filter_by(session_id=sid).order_by(CashTransaction.created_at).all()
    return render_template('cash/detail.html', session=sess, sales=sales, txns=txns)


@cash_bp.route('/transaction/<int:sid>', methods=['POST'])
@login_required
@role_required('admin', 'cashier')
def add_transaction(sid):
    sess = CashSession.query.get_or_404(sid)
    t = CashTransaction(
        session_id=sid,
        user_id=current_user.id,
        type=request.form.get('type', 'in'),
        amount=float(request.form.get('amount') or 0),
        description=request.form.get('description', '')
    )
    db.session.add(t)
    db.session.commit()
    flash('İşlem kaydedildi.', 'success')
    return redirect(url_for('cash.detail', sid=sid))
