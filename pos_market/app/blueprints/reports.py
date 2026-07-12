from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from datetime import date, timedelta, datetime
from sqlalchemy import func
from ..models import (db, Sale, SaleItem, Product, Category, Customer,
                      Expense, Return, Payment, User, Campaign)
from .users import role_required

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


def _sales_in_range(start, end):
    return Sale.query.filter(
        Sale.created_at >= start,
        Sale.created_at <= end,
        Sale.status == 'completed'
    )


@reports_bp.route('/')
@login_required
@role_required('admin', 'accountant')
def index():
    today = date.today()
    return render_template('reports/index.html', today=today)


@reports_bp.route('/daily')
@login_required
@role_required('admin', 'accountant')
def daily():
    target = request.args.get('date', date.today().isoformat())
    d      = date.fromisoformat(target)
    start  = datetime.combine(d, datetime.min.time())
    end    = datetime.combine(d, datetime.max.time())

    sales    = _sales_in_range(start, end).all()
    total    = sum(s.total for s in sales)
    count    = len(sales)
    returns_ = Return.query.filter(
        Return.created_at >= start, Return.created_at <= end
    ).all()
    return_total = sum(r.total for r in returns_)

    # Ödeme yöntemi dağılımı
    pay_summary = db.session.query(Payment.method, func.sum(Payment.amount))\
        .join(Sale).filter(Sale.created_at >= start, Sale.created_at <= end,
                           Sale.status == 'completed')\
        .group_by(Payment.method).all()

    expenses = db.session.query(func.sum(Expense.amount)).filter(
        Expense.expense_date == d
    ).scalar() or 0.0

    return render_template('reports/daily.html',
        sales=sales, total=total, count=count,
        return_total=return_total, pay_summary=pay_summary,
        expenses=expenses, target_date=d)


@reports_bp.route('/monthly')
@login_required
@role_required('admin', 'accountant')
def monthly():
    month  = request.args.get('month', date.today().strftime('%Y-%m'))
    y, m   = month.split('-')
    start  = datetime(int(y), int(m), 1)
    if int(m) == 12:
        end = datetime(int(y)+1, 1, 1) - timedelta(seconds=1)
    else:
        end = datetime(int(y), int(m)+1, 1) - timedelta(seconds=1)

    sales   = _sales_in_range(start, end).all()
    revenue = sum(s.total for s in sales)
    exp_total = db.session.query(func.sum(Expense.amount)).filter(
        db.extract('year', Expense.expense_date) == int(y),
        db.extract('month', Expense.expense_date) == int(m)
    ).scalar() or 0.0

    # Günlük satış grafiği
    chart_labels, chart_data = [], []
    import calendar
    days_in_month = calendar.monthrange(int(y), int(m))[1]
    for day in range(1, days_in_month + 1):
        chart_labels.append(str(day))
        ds = datetime(int(y), int(m), day)
        de = datetime(int(y), int(m), day, 23, 59, 59)
        day_rev = db.session.query(func.sum(Sale.total)).filter(
            Sale.created_at >= ds, Sale.created_at <= de,
            Sale.status == 'completed'
        ).scalar() or 0.0
        chart_data.append(round(day_rev, 2))

    # En çok satılan ürünler
    top_products = db.session.query(
        Product.name, func.sum(SaleItem.quantity).label('qty'),
        func.sum(SaleItem.line_total).label('rev')
    ).join(SaleItem).join(Sale)\
     .filter(Sale.created_at >= start, Sale.created_at <= end, Sale.status == 'completed')\
     .group_by(Product.id).order_by(func.sum(SaleItem.line_total).desc()).limit(10).all()

    # Kategori bazlı
    cat_sales = db.session.query(
        Category.name, func.sum(SaleItem.line_total).label('rev')
    ).join(Product, Product.category_id == Category.id)\
     .join(SaleItem, SaleItem.product_id == Product.id)\
     .join(Sale, Sale.id == SaleItem.sale_id)\
     .filter(Sale.created_at >= start, Sale.created_at <= end, Sale.status == 'completed')\
     .group_by(Category.id).order_by(func.sum(SaleItem.line_total).desc()).all()

    # Kasiyer performansı
    cashier_perf = db.session.query(
        User.full_name, func.count(Sale.id).label('cnt'),
        func.sum(Sale.total).label('rev')
    ).join(Sale, Sale.user_id == User.id)\
     .filter(Sale.created_at >= start, Sale.created_at <= end, Sale.status == 'completed')\
     .group_by(User.id).order_by(func.sum(Sale.total).desc()).all()

    return render_template('reports/monthly.html',
        sales=sales, revenue=revenue, exp_total=exp_total,
        chart_labels=chart_labels, chart_data=chart_data,
        top_products=top_products, cat_sales=cat_sales,
        cashier_perf=cashier_perf, month=month, y=y, m=m)


@reports_bp.route('/stock-value')
@login_required
@role_required('admin', 'accountant')
def stock_value():
    products = Product.query.filter_by(is_active=True).all()
    total_cost  = sum(p.purchase_price * p.stock_quantity for p in products)
    total_value = sum(p.sale_price * p.stock_quantity for p in products)
    return render_template('reports/stock_value.html',
        products=products, total_cost=total_cost, total_value=total_value)


@reports_bp.route('/campaign-performance')
@login_required
@role_required('admin', 'accountant')
def campaign_performance():
    campaigns = Campaign.query.order_by(Campaign.usage_count.desc()).all()
    return render_template('reports/campaign_perf.html', campaigns=campaigns)
