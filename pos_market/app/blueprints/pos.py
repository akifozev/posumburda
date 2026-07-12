import json
from datetime import datetime, date
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from ..models import (db, Product, Sale, SaleItem, Payment, PendingSale,
                      Customer, Campaign, StockMovement, CashSession,
                      Notification, AuditLog, CreditTransaction)

pos_bp = Blueprint('pos', __name__, url_prefix='/pos')


def _next_sale_number():
    prefix = datetime.utcnow().strftime('%Y%m%d')
    last = Sale.query.filter(Sale.sale_number.like(f'{prefix}%'))\
                     .order_by(Sale.id.desc()).first()
    seq = int(last.sale_number[-4:]) + 1 if last else 1
    return f'{prefix}{seq:04d}'


def _log_stock(product, qty, type_, ref, user_id, note=''):
    before = product.stock_quantity
    product.stock_quantity = round(product.stock_quantity - qty, 4)
    mv = StockMovement(
        product_id=product.id, user_id=user_id, type=type_,
        quantity=-qty, before_qty=before, after_qty=product.stock_quantity,
        reference=ref, note=note
    )
    db.session.add(mv)


def _apply_campaigns(items, customer_id):
    """Her satır için geçerli kampanyaları uygula, toplam indirimi döndür."""
    now = datetime.utcnow()
    active = Campaign.query.filter(
        Campaign.is_active == True,
        (Campaign.start_date == None) | (Campaign.start_date <= now),
        (Campaign.end_date == None)   | (Campaign.end_date >= now),
    ).all()

    total_discount = 0.0
    for item in items:
        for c in active:
            if c.usage_limit and c.usage_count >= c.usage_limit:
                continue
            # Müşteriye özel
            if c.customer_id and c.customer_id != customer_id:
                continue
            # Ürün bazlı
            if c.product_id and c.product_id != item['product_id']:
                continue
            # Kategori bazlı
            if c.category_id:
                prod = Product.query.get(item['product_id'])
                if not prod or prod.category_id != c.category_id:
                    continue
            # Saatlik
            if c.start_hour is not None and c.end_hour is not None:
                cur_hour = now.hour
                if not (c.start_hour <= cur_hour < c.end_hour):
                    continue

            line_total = item['unit_price'] * item['quantity']
            disc = 0.0
            if c.type == 'percent':
                disc = line_total * c.discount_value / 100
            elif c.type == 'fixed':
                disc = min(c.discount_value, line_total)
            elif c.type == 'buy2get1' and item['quantity'] >= 3:
                free = int(item['quantity'] // 3)
                disc = free * item['unit_price']
            elif c.type == 'second_half' and item['quantity'] >= 2:
                disc = item['unit_price'] * 0.5

            if disc > 0:
                item['discount_amount'] = item.get('discount_amount', 0) + disc
                total_discount += disc
    return total_discount


@pos_bp.route('/')
@login_required
def index():
    open_session = CashSession.query.filter_by(status='open').first()
    featured = Product.query.filter_by(is_active=True, is_featured=True).limit(20).all()
    pending  = PendingSale.query.filter_by(user_id=current_user.id).all()
    customers = Customer.query.filter_by(is_active=True).order_by(Customer.name).all()
    from ..models import Category
    categories = Category.query.filter_by(is_active=True, parent_id=None).all()
    return render_template('pos/index.html',
        open_session=open_session, featured=featured,
        pending=pending, customers=customers, categories=categories)


@pos_bp.route('/search-product')
@login_required
def search_product():
    q = request.args.get('q', '').strip()
    cat = request.args.get('category_id', type=int)
    query = Product.query.filter_by(is_active=True)
    if q:
        query = query.filter(
            (Product.name.ilike(f'%{q}%')) |
            (Product.barcode == q) |
            (Product.stock_code.ilike(f'%{q}%'))
        )
    if cat:
        query = query.filter_by(category_id=cat)
    products = query.limit(30).all()
    result = []
    for p in products:
        result.append({
            'id': p.id, 'name': p.name, 'barcode': p.barcode or '',
            'price': p.sale_price, 'vat_rate': p.vat_rate,
            'unit': p.unit, 'stock': p.stock_quantity,
            'image': p.image or ''
        })
    return jsonify(result)

@pos_bp.route('/complete-sale', methods=['POST'])
@login_required
def complete_sale():
    data = request.get_json()
    items       = data.get('items', [])
    payments    = data.get('payments', [])
    customer_id = data.get('customer_id') or None
    discount    = float(data.get('basket_discount', 0))
    note        = data.get('note', '')

    if not items:
        return jsonify({'success': False, 'message': 'Sepet boş.'})
    if not payments:
        return jsonify({'success': False, 'message': 'Ödeme yöntemi seçilmedi.'})

    # Stok kontrolü
    for item in items:
        p = Product.query.get(item['product_id'])
        if not p:
            return jsonify({'success': False, 'message': f'Ürün bulunamadı: {item["product_id"]}'})
        if p.unit == 'adet' and p.stock_quantity < item['quantity']:
            return jsonify({'success': False, 'message': f'Stok yetersiz: {p.name} (Mevcut: {p.stock_quantity})'})

    # Kampanya uygula
    _apply_campaigns(items, customer_id)

    # Satış oluştur
    subtotal = sum(i['unit_price'] * i['quantity'] for i in items)
    item_disc = sum(i.get('discount_amount', 0) for i in items)
    total_disc = item_disc + discount
    taxable = subtotal - total_disc
    vat_amount = sum(
        (i['unit_price'] * i['quantity'] - i.get('discount_amount', 0)) * i.get('vat_rate', 18) / 100
        for i in items
    )
    total = round(taxable + vat_amount, 2)

    open_session = CashSession.query.filter_by(status='open').first()
    sale = Sale(
        sale_number=_next_sale_number(),
        customer_id=customer_id,
        user_id=current_user.id,
        cash_session_id=open_session.id if open_session else None,
        subtotal=round(subtotal, 2),
        discount_amount=round(total_disc, 2),
        vat_amount=round(vat_amount, 2),
        total=total,
        status='completed',
        note=note
    )
    db.session.add(sale)
    db.session.flush()   # ID al

    # Satış kalemleri + stok düş
    for item in items:
        p = Product.query.get(item['product_id'])
        si = SaleItem(
            sale_id=sale.id,
            product_id=p.id,
            quantity=item['quantity'],
            unit_price=item['unit_price'],
            vat_rate=item.get('vat_rate', p.vat_rate),
            discount_amount=round(item.get('discount_amount', 0), 2),
            line_total=round(item['unit_price'] * item['quantity'] - item.get('discount_amount', 0), 2),
            note=item.get('note', '')
        )
        db.session.add(si)
        _log_stock(p, item['quantity'], 'sale', sale.sale_number, current_user.id)

    # Ödemeler
    payment_total = 0.0
    for pay in payments:
        method = pay['method']
        amount = float(pay['amount'])
        payment_total += amount
        change = round(payment_total - total, 2) if payment_total > total else 0.0
        pmt = Payment(sale_id=sale.id, method=method, amount=amount,
                      change_amount=change if method == 'cash' else 0.0,
                      reference=pay.get('reference', ''), status='success')
        db.session.add(pmt)

        # Veresiye kaydı
        if method == 'credit_account' and customer_id:
            cust = Customer.query.get(customer_id)
            if cust:
                cust.credit_balance += amount
                ct = CreditTransaction(
                    customer_id=customer_id, sale_id=sale.id,
                    user_id=current_user.id, type='debt',
                    amount=amount, balance=cust.credit_balance,
                    note=f'Satış: {sale.sale_number}'
                )
                db.session.add(ct)

    # Müşteri puan (100 TL = 1 puan)
    if customer_id:
        cust = Customer.query.get(customer_id)
        if cust:
            cust.points_balance += round(total / 100, 2)

    # Audit log
    al = AuditLog(user_id=current_user.id, action='sale_complete',
                  entity='Sale', entity_id=sale.id,
                  new_value=f'Satış: {sale.sale_number} / Tutar: {total}',
                  ip_address=request.remote_addr)
    db.session.add(al)

    # Kritik stok bildirimi
    for item in items:
        p = Product.query.get(item['product_id'])
        if p and p.stock_quantity <= p.critical_stock:
            notif = Notification(
                type='low_stock' if p.stock_quantity > 0 else 'out_of_stock',
                title='Kritik Stok' if p.stock_quantity > 0 else 'Stok Bitti',
                message=f'{p.name} - Kalan: {p.stock_quantity} {p.unit}'
            )
            db.session.add(notif)

    db.session.commit()
    change_amount = round(payment_total - total, 2) if payment_total > total else 0.0
    return jsonify({'success': True, 'sale_id': sale.id,
                    'sale_number': sale.sale_number, 'change': change_amount})

@pos_bp.route('/cancel-sale/<int:sale_id>', methods=['POST'])
@login_required
def cancel_sale(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    if sale.status == 'cancelled':
        return jsonify({'success': False, 'message': 'Satış zaten iptal edilmiş.'})

    sale.status = 'cancelled'
    # Stokları geri al
    for item in sale.items:
        p = Product.query.get(item.product_id)
        if p:
            before = p.stock_quantity
            p.stock_quantity += item.quantity
            mv = StockMovement(product_id=p.id, user_id=current_user.id,
                               type='return', quantity=item.quantity,
                               before_qty=before, after_qty=p.stock_quantity,
                               reference=sale.sale_number, note='Satış iptali')
            db.session.add(mv)

    al = AuditLog(user_id=current_user.id, action='sale_cancel',
                  entity='Sale', entity_id=sale.id,
                  old_value='completed', new_value='cancelled',
                  ip_address=request.remote_addr)
    db.session.add(al)

    # Şüpheli iptal bildirimi
    cancel_today = Sale.query.filter(
        Sale.status == 'cancelled',
        Sale.user_id == current_user.id,
        db.func.date(Sale.created_at) == date.today()
    ).count()
    if cancel_today >= 5:
        notif = Notification(type='suspicious_cancel',
                             title='Şüpheli İptal Uyarısı',
                             message=f'{current_user.full_name} bugün {cancel_today} satış iptal etti.')
        db.session.add(notif)

    db.session.commit()
    return jsonify({'success': True})


@pos_bp.route('/park-sale', methods=['POST'])
@login_required
def park_sale():
    data  = request.get_json()
    label = data.get('label', f'Bekleyen {datetime.utcnow().strftime("%H:%M")}')
    pending = PendingSale(user_id=current_user.id, label=label,
                          data_json=json.dumps(data.get('items', [])))
    db.session.add(pending)
    db.session.commit()
    return jsonify({'success': True, 'id': pending.id})


@pos_bp.route('/resume-sale/<int:pid>')
@login_required
def resume_sale(pid):
    pending = PendingSale.query.get_or_404(pid)
    db.session.delete(pending)
    db.session.commit()
    return jsonify({'success': True, 'items': json.loads(pending.data_json), 'label': pending.label})


@pos_bp.route('/delete-pending/<int:pid>', methods=['POST'])
@login_required
def delete_pending(pid):
    pending = PendingSale.query.get_or_404(pid)
    db.session.delete(pending)
    db.session.commit()
    return jsonify({'success': True})


@pos_bp.route('/receipt/<int:sale_id>')
@login_required
def receipt(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    from ..models import Setting
    store = {
        'name':    Setting.get('store_name', 'POS Market'),
        'address': Setting.get('store_address', ''),
        'phone':   Setting.get('store_phone', ''),
        'tax_no':  Setting.get('store_tax_no', ''),
    }
    return render_template('pos/receipt.html', sale=sale, store=store)


@pos_bp.route('/history')
@login_required
def history():
    page    = request.args.get('page', 1, type=int)
    q       = request.args.get('q', '')
    status  = request.args.get('status', '')
    date_from = request.args.get('date_from', '')
    date_to   = request.args.get('date_to', '')

    query = Sale.query
    if q:
        query = query.filter(Sale.sale_number.ilike(f'%{q}%'))
    if status:
        query = query.filter_by(status=status)
    if date_from:
        query = query.filter(Sale.created_at >= date_from)
    if date_to:
        query = query.filter(Sale.created_at <= date_to + ' 23:59:59')

    sales = query.order_by(Sale.created_at.desc()).paginate(page=page, per_page=25)
    return render_template('pos/history.html', sales=sales, q=q, status=status,
                           date_from=date_from, date_to=date_to)
