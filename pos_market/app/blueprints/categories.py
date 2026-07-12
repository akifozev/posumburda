from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from ..models import db, Category, Brand, AuditLog
from .users import role_required

categories_bp = Blueprint('categories', __name__, url_prefix='/categories')


@categories_bp.route('/')
@login_required
def index():
    roots = Category.query.filter_by(parent_id=None, is_active=True).order_by(Category.name).all()
    return render_template('categories/index.html', roots=roots)


@categories_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add():
    if request.method == 'POST':
        cat = Category(
            name=request.form.get('name', '').strip(),
            parent_id=request.form.get('parent_id', type=int) or None,
            vat_rate=float(request.form.get('vat_rate') or 18),
            discount=float(request.form.get('discount') or 0),
        )
        db.session.add(cat)
        db.session.commit()
        flash('Kategori eklendi.', 'success')
        return redirect(url_for('categories.index'))
    parents = Category.query.filter_by(parent_id=None, is_active=True).order_by(Category.name).all()
    return render_template('categories/form.html', category=None, parents=parents)


@categories_bp.route('/edit/<int:cid>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def edit(cid):
    cat = Category.query.get_or_404(cid)
    if request.method == 'POST':
        cat.name      = request.form.get('name', '').strip()
        cat.parent_id = request.form.get('parent_id', type=int) or None
        cat.vat_rate  = float(request.form.get('vat_rate') or 18)
        cat.discount  = float(request.form.get('discount') or 0)
        db.session.commit()
        flash('Kategori güncellendi.', 'success')
        return redirect(url_for('categories.index'))
    parents = Category.query.filter(Category.id != cid, Category.parent_id == None).all()
    return render_template('categories/form.html', category=cat, parents=parents)


@categories_bp.route('/delete/<int:cid>', methods=['POST'])
@login_required
@role_required('admin')
def delete(cid):
    cat = Category.query.get_or_404(cid)
    cat.is_active = False
    db.session.commit()
    flash('Kategori pasife alındı.', 'warning')
    return redirect(url_for('categories.index'))


# ─── MARKALAR ─────────────────────────────────
@categories_bp.route('/brands')
@login_required
def brands():
    all_brands = Brand.query.order_by(Brand.name).all()
    return render_template('categories/brands.html', brands=all_brands)


@categories_bp.route('/brands/add', methods=['POST'])
@login_required
@role_required('admin')
def brand_add():
    name = request.form.get('name', '').strip()
    if name:
        b = Brand(name=name)
        db.session.add(b)
        db.session.commit()
        flash('Marka eklendi.', 'success')
    return redirect(url_for('categories.brands'))


@categories_bp.route('/brands/edit/<int:bid>', methods=['POST'])
@login_required
@role_required('admin')
def brand_edit(bid):
    b = Brand.query.get_or_404(bid)
    b.name = request.form.get('name', b.name).strip()
    b.is_active = request.form.get('is_active') == 'on'
    db.session.commit()
    flash('Marka güncellendi.', 'success')
    return redirect(url_for('categories.brands'))
