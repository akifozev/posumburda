from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from ..models import db, PurchaseOrder, PurchaseOrderItem, Product, Supplier, StockMovement, AuditLog
from .users import role_required

purchases_bp = Blueprint('purchases', __name__, url_prefix='/purchases')


def _next_order_number():
    prefix = datetime.utcnow().strftime('PO%Y%m%d')
    last = PurchaseOrder.query.filter(PurchaseOrder.order_number.like(f'{prefix}%'))\
                              .order_by(PurchaseOrder.id.desc()).first()
    seq = int(last.order_number[-4:]) + 1 if last else 1
    return f'{prefix}{seq:04d}'


@purchases_bp.route('/')
@login_required
@role_required('admin', 'warehouse', 'accountant')
def index():
    page   = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    query  = PurchaseOrder.query
    if status:
        query = query.filter_by(status=status)
    orders = query.order_by(PurchaseOrder.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('purchases/index.html', orders=orders, status=status)


@purchases_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'warehouse')
def add():
    if request.method == 'POST':
        supplier_id = request.form.get('supplier_id', type=int)
        note        = request.form.get('note', '')
        exp_date    = request.form.get('expected_date') or None

        order = PurchaseOrder(
            order_number=_next_order_number(),
            supplier_id=supplier_id,
            user_id=current_user.id,
            note=note,
            expected_date=datetime.strptime(exp_date, '%Y-%m-%d').date() if exp_date else None
        )
        db.session.add(order)
        db.session.flush()

        product_ids = request.form.getlist('product_id')
        quantities  = request.form.getlist('quantity')
        unit_prices = request.form.getlist('unit_price')

        total = 0.0
        for pid, qty, up in zip(product_ids, quantities, unit_prices):
            qty  = float(qty or 0)
            up   = float(up or 0)
            if qty <= 0:
                continue
            lt = round(qty * up, 2)
            total += lt
            item = PurchaseOrderItem(
                order_id=order.id, product_id=int(pid),
                quantity=qty, unit_price=up, line_total=lt
            )
            db.session.add(item)

        order.total = round(total, 2)
        db.session.commit()
        flash('Sipariş oluşturuldu.', 'success')
        return redirect(url_for('purchases.detail', oid=order.id))

    suppliers = Supplier.query.filter_by(is_active=True).order_by(Supplier.name).all()
    products  = Product.query.filter_by(is_active=True).order_by(Product.name).all()
    return render_template('purchases/form.html', suppliers=suppliers, products=products)


@purchases_bp.route('/detail/<int:oid>')
@login_required
@role_required('admin', 'warehouse', 'accountant')
def detail(oid):
    order = PurchaseOrder.query.get_or_404(oid)
    return render_template('purchases/detail.html', order=order)


@purchases_bp.route('/receive/<int:oid>', methods=['POST'])
@login_required
@role_required('admin', 'warehouse')
def receive(oid):
    order = PurchaseOrder.query.get_or_404(oid)
    if order.status in ('received', 'cancelled'):
        flash('Bu sipariş zaten teslim alınmış veya iptal edilmiş.', 'warning')
        return redirect(url_for('purchases.detail', oid=oid))

    item_ids  = request.form.getlist('item_id')
    rec_qtys  = request.form.getlist('received_qty')

    all_received = True
    for iid, rq in zip(item_ids, rec_qtys):
        item = PurchaseOrderItem.query.get(int(iid))
        if not item:
            continue
        rq = float(rq or 0)
        item.received_qty = rq
        if rq < item.quantity:
            all_received = False

        if rq > 0:
            p = Product.query.get(item.product_id)
            if p:
                before = p.stock_quantity
                p.stock_quantity = round(p.stock_quantity + rq, 4)
                mv = StockMovement(
                    product_id=p.id, user_id=current_user.id,
                    type='purchase', quantity=rq,
                    before_qty=before, after_qty=p.stock_quantity,
                    reference=order.order_number
                )
                db.session.add(mv)
                # Alış fiyatını güncelle
                p.purchase_price = item.unit_price

    order.status = 'received' if all_received else 'partial'
    order.received_at = datetime.utcnow()

    # Tedarikçi borç
    supplier = Supplier.query.get(order.supplier_id)
    if supplier:
        supplier.debt_balance += order.total

    al = AuditLog(user_id=current_user.id, action='purchase_receive',
                  entity='PurchaseOrder', entity_id=order.id,
                  new_value=order.status, ip_address=request.remote_addr)
    db.session.add(al)
    db.session.commit()
    flash('Ürünler stoğa eklendi.', 'success')
    return redirect(url_for('purchases.detail', oid=oid))


@purchases_bp.route('/cancel/<int:oid>', methods=['POST'])
@login_required
@role_required('admin')
def cancel(oid):
    order = PurchaseOrder.query.get_or_404(oid)
    order.status = 'cancelled'
    db.session.commit()
    flash('Sipariş iptal edildi.', 'warning')
    return redirect(url_for('purchases.index'))
