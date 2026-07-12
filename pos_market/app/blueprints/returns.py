from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from ..models import (db, Sale, SaleItem, Return, ReturnItem, Product,
                      StockMovement, AuditLog, Notification, Payment)
from .users import role_required

returns_bp = Blueprint('returns', __name__, url_prefix='/returns')


def _next_return_number():
    prefix = datetime.utcnow().strftime('RET%Y%m%d')
    last = Return.query.filter(Return.return_number.like(f'{prefix}%'))\
                       .order_by(Return.id.desc()).first()
    seq = int(last.return_number[-4:]) + 1 if last else 1
    return f'{prefix}{seq:04d}'


@returns_bp.route('/')
@login_required
def index():
    page    = request.args.get('page', 1, type=int)
    returns = Return.query.order_by(Return.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('returns/index.html', returns=returns)


@returns_bp.route('/find-sale', methods=['GET', 'POST'])
@login_required
def find_sale():
    sale = None
    if request.method == 'POST':
        sale_no = request.form.get('sale_number', '').strip()
        sale = Sale.query.filter_by(sale_number=sale_no, status='completed').first()
        if not sale:
            flash('Satış bulunamadı veya iade edilemez durumda.', 'danger')
    return render_template('returns/find_sale.html', sale=sale)


@returns_bp.route('/create/<int:sale_id>', methods=['GET', 'POST'])
@login_required
def create(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    if request.method == 'POST':
        reason        = request.form.get('reason', '')
        refund_method = request.form.get('refund_method', 'cash')
        item_ids      = request.form.getlist('item_id')
        quantities    = request.form.getlist('return_qty')

        ret = Return(
            return_number=_next_return_number(),
            sale_id=sale.id,
            user_id=current_user.id,
            reason=reason,
            refund_method=refund_method,
            status='completed'
        )
        db.session.add(ret)
        db.session.flush()

        total = 0.0
        for iid, qty in zip(item_ids, quantities):
            qty = float(qty or 0)
            if qty <= 0:
                continue
            si = SaleItem.query.get(int(iid))
            if not si:
                continue

            unit_price = si.unit_price
            line_total = round(qty * unit_price, 2)
            total += line_total

            ri = ReturnItem(return_id=ret.id, product_id=si.product_id,
                            quantity=qty, unit_price=unit_price, line_total=line_total)
            db.session.add(ri)

            # Stoğa geri ekle
            p = Product.query.get(si.product_id)
            if p:
                before = p.stock_quantity
                p.stock_quantity = round(p.stock_quantity + qty, 4)
                mv = StockMovement(product_id=p.id, user_id=current_user.id,
                                   type='return', quantity=qty,
                                   before_qty=before, after_qty=p.stock_quantity,
                                   reference=ret.return_number, note=reason)
                db.session.add(mv)

        ret.total = round(total, 2)

        al = AuditLog(user_id=current_user.id, action='return_created',
                      entity='Return', entity_id=ret.id,
                      new_value=f'İade: {ret.return_number} / {total:.2f} TL',
                      ip_address=request.remote_addr)
        db.session.add(al)

        # Fazla iade uyarısı
        today_returns = Return.query.filter(
            Return.user_id == current_user.id,
            db.func.date(Return.created_at) == datetime.utcnow().date()
        ).count()
        if today_returns >= 10:
            notif = Notification(type='excess_return',
                                 title='Fazla İade Uyarısı',
                                 message=f'{current_user.full_name} bugün {today_returns} iade yaptı.')
            db.session.add(notif)

        db.session.commit()
        flash(f'İade işlemi tamamlandı. Tutar: {total:.2f} TL', 'success')
        return redirect(url_for('returns.receipt', rid=ret.id))

    return render_template('returns/create.html', sale=sale)


@returns_bp.route('/receipt/<int:rid>')
@login_required
def receipt(rid):
    ret = Return.query.get_or_404(rid)
    from ..models import Setting
    store = {
        'name': Setting.get('store_name', 'POS Market'),
        'address': Setting.get('store_address', ''),
        'phone': Setting.get('store_phone', ''),
    }
    return render_template('returns/receipt.html', ret=ret, store=store)
