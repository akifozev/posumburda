from flask import Blueprint, render_template
from flask_login import login_required, current_user
from datetime import datetime, date, timedelta
from sqlalchemy import func
from ..models import db, Sale, SaleItem, Product, Customer, Expense, Notification, CashSession

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    today = date.today()
    week_ago = today - timedelta(days=7)
    month_start = today.replace(day=1)

    # Bugünkü satışlar
    today_sales = Sale.query.filter(
        func.date(Sale.created_at) == today,
        Sale.status == 'completed'
    ).all()
    today_revenue = sum(s.total for s in today_sales)
    today_count   = len(today_sales)

    # Bu ayki satışlar
    month_sales = Sale.query.filter(
        Sale.created_at >= month_start,
        Sale.status == 'completed'
    ).all()
    month_revenue = sum(s.total for s in month_sales)

    # Kritik stok ürünler
    low_stock = Product.query.filter(
        Product.is_active == True,
        Product.stock_quantity <= Product.critical_stock
    ).count()

    # Aktif müşteri sayısı
    customer_count = Customer.query.filter_by(is_active=True).count()

    # Bu ay giderler
    month_expenses = db.session.query(func.sum(Expense.expense_date)).filter(
        Expense.expense_date >= month_start
    ).scalar() or 0

    month_expense_total = db.session.query(func.sum(Expense.amount)).filter(
        Expense.expense_date >= month_start
    ).scalar() or 0.0

    # Açık kasa
    open_session = CashSession.query.filter_by(status='open').order_by(CashSession.opened_at.desc()).first()

    # Son 7 günlük satış grafiği verisi
    chart_labels = []
    chart_data   = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        chart_labels.append(d.strftime('%d/%m'))
        day_total = db.session.query(func.sum(Sale.total)).filter(
            func.date(Sale.created_at) == d,
            Sale.status == 'completed'
        ).scalar() or 0.0
        chart_data.append(round(day_total, 2))

    # Okunmamış bildirimler
    notifications = Notification.query.filter_by(is_read=False).order_by(
        Notification.created_at.desc()
    ).limit(10).all()

    # En çok satılan 5 ürün (bu ay)
    top_products = db.session.query(
        Product.name,
        func.sum(SaleItem.quantity).label('total_qty')
    ).join(SaleItem, SaleItem.product_id == Product.id)\
     .join(Sale, Sale.id == SaleItem.sale_id)\
     .filter(Sale.created_at >= month_start, Sale.status == 'completed')\
     .group_by(Product.id)\
     .order_by(func.sum(SaleItem.quantity).desc())\
     .limit(5).all()

    return render_template('dashboard/index.html',
        today_revenue=today_revenue,
        today_count=today_count,
        month_revenue=month_revenue,
        month_expense_total=month_expense_total,
        low_stock=low_stock,
        customer_count=customer_count,
        open_session=open_session,
        chart_labels=chart_labels,
        chart_data=chart_data,
        notifications=notifications,
        top_products=top_products,
        today=today
    )
