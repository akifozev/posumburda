import os, uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from ..models import db, Product, Category, Brand, Supplier, StockMovement, AuditLog
from .users import role_required

products_bp = Blueprint('products', __name__, url_prefix='/products')

ALLOWED = {'png', 'jpg', 'jpeg', 'gif'}


def _save_image(file):
    ext = file.filename.rsplit('.', 1)[-1].lower()
    if ext not in ALLOWED:
        return None
    fname = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], fname)
    file.save(path)
    return fname


@products_bp.route('/')
@login_required
def index():
    page     = request.args.get('page', 1, type=int)
    q        = request.args.get('q', '')
    cat_id   = request.args.get('category_id', type=int)
    brand_id = request.args.get('brand_id', type=int)
    status   = request.args.get('status', 'active')

    query = Product.query
    if q:
        query = query.filter(
            (Product.name.ilike(f'%{q}%')) |
            (Product.barcode.ilike(f'%{q}%')) |
            (Product.stock_code.ilike(f'%{q}%'))
        )
    if cat_id:
        query = query.filter_by(category_id=cat_id)
    if brand_id:
        query = query.filter_by(brand_id=brand_id)
    if status == 'active':
        query = query.filter_by(is_active=True)
    elif status == 'passive':
        query = query.filter_by(is_active=False)
    elif status == 'low_stock':
        query = query.filter(Product.stock_quantity <= Product.critical_stock, Product.is_active == True)

    products   = query.order_by(Product.name).paginate(page=page, per_page=30)
    categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()
    brands     = Brand.query.filter_by(is_active=True).order_by(Brand.name).all()
    return render_template('products/index.html', products=products,
                           categories=categories, brands=brands,
                           q=q, cat_id=cat_id, brand_id=brand_id, status=status)


@products_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'warehouse')
def add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('Ürün adı zorunludur.', 'danger')
            return _render_form()

        barcode    = request.form.get('barcode', '').strip() or None
        stock_code = request.form.get('stock_code', '').strip() or None

        if barcode and Product.query.filter_by(barcode=barcode).first():
            flash('Bu barkod zaten kullanılıyor.', 'danger')
            return _render_form()

        image = None
        if 'image' in request.files and request.files['image'].filename:
            image = _save_image(request.files['image'])

        p = Product(
            name=name, barcode=barcode, stock_code=stock_code,
            category_id=request.form.get('category_id', type=int) or None,
            brand_id=request.form.get('brand_id', type=int) or None,
            supplier_id=request.form.get('supplier_id', type=int) or None,
            unit=request.form.get('unit', 'adet'),
            purchase_price=float(request.form.get('purchase_price') or 0),
            sale_price=float(request.form.get('sale_price') or 0),
            vat_rate=float(request.form.get('vat_rate') or 18),
            stock_quantity=float(request.form.get('stock_quantity') or 0),
            critical_stock=float(request.form.get('critical_stock') or 5),
            shelf_number=request.form.get('shelf_number', '').strip() or None,
            description=request.form.get('description', ''),
            is_active=request.form.get('is_active') == 'on',
            is_featured=request.form.get('is_featured') == 'on',
            image=image
        )
        expiry = request.form.get('expiry_date')
        if expiry:
            from datetime import date
            p.expiry_date = date.fromisoformat(expiry)

        db.session.add(p)
        db.session.flush()

        # İlk stok hareketi
        if p.stock_quantity > 0:
            mv = StockMovement(product_id=p.id, user_id=current_user.id,
                               type='purchase', quantity=p.stock_quantity,
                               before_qty=0, after_qty=p.stock_quantity,
                               note='Başlangıç stoğu')
            db.session.add(mv)

        _audit('product_add', p.id, new=p.name)
        db.session.commit()
        flash('Ürün başarıyla eklendi.', 'success')
        return redirect(url_for('products.index'))

    return _render_form()


@products_bp.route('/edit/<int:pid>', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'warehouse')
def edit(pid):
    p = Product.query.get_or_404(pid)
    if request.method == 'POST':
        old_price = p.sale_price
        p.name         = request.form.get('name', p.name).strip()
        p.barcode      = request.form.get('barcode', '').strip() or None
        p.stock_code   = request.form.get('stock_code', '').strip() or None
        p.category_id  = request.form.get('category_id', type=int) or None
        p.brand_id     = request.form.get('brand_id', type=int) or None
        p.supplier_id  = request.form.get('supplier_id', type=int) or None
        p.unit         = request.form.get('unit', p.unit)
        p.purchase_price = float(request.form.get('purchase_price') or p.purchase_price)
        p.sale_price   = float(request.form.get('sale_price') or p.sale_price)
        p.vat_rate     = float(request.form.get('vat_rate') or p.vat_rate)
        p.critical_stock = float(request.form.get('critical_stock') or p.critical_stock)
        p.shelf_number = request.form.get('shelf_number', '').strip() or None
        p.description  = request.form.get('description', '')
        p.is_active    = request.form.get('is_active') == 'on'
        p.is_featured  = request.form.get('is_featured') == 'on'

        expiry = request.form.get('expiry_date')
        if expiry:
            from datetime import date
            p.expiry_date = date.fromisoformat(expiry)

        if 'image' in request.files and request.files['image'].filename:
            p.image = _save_image(request.files['image'])

        if old_price != p.sale_price:
            _audit('price_change', p.id, old=old_price, new=p.sale_price)
        else:
            _audit('product_edit', p.id, new=p.name)

        db.session.commit()
        flash('Ürün güncellendi.', 'success')
        return redirect(url_for('products.index'))

    return _render_form(product=p)


@products_bp.route('/delete/<int:pid>', methods=['POST'])
@login_required
@role_required('admin')
def delete(pid):
    p = Product.query.get_or_404(pid)
    p.is_active = False
    _audit('product_deactivate', p.id, old='active', new='passive')
    db.session.commit()
    flash('Ürün pasife alındı.', 'warning')
    return redirect(url_for('products.index'))


@products_bp.route('/detail/<int:pid>')
@login_required
def detail(pid):
    p = Product.query.get_or_404(pid)
    movements = StockMovement.query.filter_by(product_id=pid)\
                .order_by(StockMovement.created_at.desc()).limit(50).all()
    return render_template('products/detail.html', product=p, movements=movements)


def _render_form(product=None):
    categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()
    brands     = Brand.query.filter_by(is_active=True).order_by(Brand.name).all()
    suppliers  = Supplier.query.filter_by(is_active=True).order_by(Supplier.name).all()
    return render_template('products/form.html', product=product,
                           categories=categories, brands=brands, suppliers=suppliers)


def _audit(action, entity_id, old=None, new=None):
    log = AuditLog(user_id=current_user.id, action=action,
                   entity='Product', entity_id=entity_id,
                   old_value=str(old) if old is not None else None,
                   new_value=str(new) if new is not None else None,
                   ip_address=request.remote_addr)
    db.session.add(log)
