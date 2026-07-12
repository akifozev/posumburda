from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from ..models import db, Product, StockMovement, Notification, AuditLog
from .users import role_required

stock_bp = Blueprint('stock', __name__, url_prefix='/stock')


@stock_bp.route('/')
@login_required
@role_required('admin', 'warehouse')
def index():
    page    = request.args.get('page', 1, type=int)
    q       = request.args.get('q', '')
    filter_ = request.args.get('filter', 'all')

    query = Product.query.filter_by(is_active=True)
    if q:
        query = query.filter(Product.name.ilike(f'%{q}%'))
    if filter_ == 'low':
        query = query.filter(Product.stock_quantity <= Product.critical_stock)
    elif filter_ == 'out':
        query = query.filter(Product.stock_quantity <= 0)
    elif filter_ == 'expiry':
        warn_date = date.today() + timedelta(days=30)
        query = query.filter(Product.expiry_date != None, Product.expiry_date <= warn_date)

    products = query.order_by(Product.name).paginate(page=page, per_page=30)
    from datetime import date
    return render_template('stock/index.html', products=products, q=q, filter=filter_, today=date.today())


@stock_bp.route('/adjust/<int:pid>', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'warehouse')
def adjust(pid):
    p = Product.query.get_or_404(pid)
    if request.method == 'POST':
        type_   = request.form.get('type', 'adjustment')
        qty     = float(request.form.get('quantity') or 0)
        note    = request.form.get('note', '')
        before  = p.stock_quantity

        if type_ in ('sale', 'waste', 'damaged', 'transfer_out'):
            p.stock_quantity = round(p.stock_quantity - qty, 4)
        else:
            p.stock_quantity = round(p.stock_quantity + qty, 4)

        mv = StockMovement(
            product_id=p.id, user_id=current_user.id, type=type_,
            quantity=qty if type_ not in ('sale', 'waste', 'damaged', 'transfer_out') else -qty,
            before_qty=before, after_qty=p.stock_quantity, note=note
        )
        db.session.add(mv)

        al = AuditLog(user_id=current_user.id, action='stock_change',
                      entity='Product', entity_id=p.id,
                      old_value=str(before), new_value=str(p.stock_quantity),
                      ip_address=request.remote_addr)
        db.session.add(al)

        if p.stock_quantity <= p.critical_stock:
            notif = Notification(
                type='low_stock' if p.stock_quantity > 0 else 'out_of_stock',
                title='Kritik Stok' if p.stock_quantity > 0 else 'Stok Bitti',
                message=f'{p.name} - Kalan: {p.stock_quantity} {p.unit}'
            )
            db.session.add(notif)

        db.session.commit()
        flash('Stok güncellendi.', 'success')
        return redirect(url_for('stock.index'))

    return render_template('stock/adjust.html', product=p)


@stock_bp.route('/movements')
@login_required
@role_required('admin', 'warehouse')
def movements():
    page       = request.args.get('page', 1, type=int)
    product_id = request.args.get('product_id', type=int)
    type_      = request.args.get('type', '')
    date_from  = request.args.get('date_from', '')
    date_to    = request.args.get('date_to', '')

    query = StockMovement.query
    if product_id:
        query = query.filter_by(product_id=product_id)
    if type_:
        query = query.filter_by(type=type_)
    if date_from:
        query = query.filter(StockMovement.created_at >= date_from)
    if date_to:
        query = query.filter(StockMovement.created_at <= date_to + ' 23:59:59')

    movements = query.order_by(StockMovement.created_at.desc()).paginate(page=page, per_page=30)
    products  = Product.query.filter_by(is_active=True).order_by(Product.name).all()
    return render_template('stock/movements.html', movements=movements,
                           products=products, product_id=product_id,
                           type=type_, date_from=date_from, date_to=date_to)


@stock_bp.route('/expiry-warning')
@login_required
@role_required('admin', 'warehouse')
def expiry_warning():
    warn_date = date.today() + timedelta(days=30)
    products = Product.query.filter(
        Product.expiry_date != None,
        Product.expiry_date <= warn_date,
        Product.is_active == True
    ).order_by(Product.expiry_date).all()
    return render_template('stock/expiry.html', products=products, today=date.today())
