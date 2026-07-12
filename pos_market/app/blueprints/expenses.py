import os, uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from ..models import db, Expense
from .users import role_required
from datetime import date

expenses_bp = Blueprint('expenses', __name__, url_prefix='/expenses')

CATEGORIES = [
    ('electricity', 'Elektrik'),
    ('water',       'Su'),
    ('rent',        'Kira'),
    ('staff',       'Personel'),
    ('shipping',    'Nakliye'),
    ('food',        'Yemek'),
    ('maintenance', 'Bakım & Onarım'),
    ('other',       'Diğer'),
]


@expenses_bp.route('/')
@login_required
@role_required('admin', 'accountant')
def index():
    page       = request.args.get('page', 1, type=int)
    month      = request.args.get('month', date.today().strftime('%Y-%m'))
    category   = request.args.get('category', '')

    query = Expense.query
    if month:
        y, m = month.split('-')
        query = query.filter(
            db.extract('year', Expense.expense_date) == int(y),
            db.extract('month', Expense.expense_date) == int(m)
        )
    if category:
        query = query.filter_by(category=category)

    expenses = query.order_by(Expense.expense_date.desc()).paginate(page=page, per_page=25)
    total    = sum(e.amount for e in query.all())
    return render_template('expenses/index.html', expenses=expenses,
                           categories=CATEGORIES, category=category,
                           month=month, total=total)


@expenses_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'accountant')
def add():
    if request.method == 'POST':
        doc_file = request.files.get('document')
        doc_name = None
        if doc_file and doc_file.filename:
            ext = doc_file.filename.rsplit('.', 1)[-1].lower()
            fname = f"{uuid.uuid4().hex}.{ext}"
            doc_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], fname))
            doc_name = fname

        exp_date = request.form.get('expense_date')
        e = Expense(
            user_id=current_user.id,
            category=request.form.get('category', 'other'),
            description=request.form.get('description', ''),
            amount=float(request.form.get('amount') or 0),
            payment_type=request.form.get('payment_type', 'cash'),
            document=doc_name,
            expense_date=date.fromisoformat(exp_date) if exp_date else date.today()
        )
        db.session.add(e)
        db.session.commit()
        flash('Gider kaydedildi.', 'success')
        return redirect(url_for('expenses.index'))

    return render_template('expenses/form.html', categories=CATEGORIES, today=date.today())


@expenses_bp.route('/delete/<int:eid>', methods=['POST'])
@login_required
@role_required('admin')
def delete(eid):
    e = Expense.query.get_or_404(eid)
    db.session.delete(e)
    db.session.commit()
    flash('Gider silindi.', 'warning')
    return redirect(url_for('expenses.index'))
