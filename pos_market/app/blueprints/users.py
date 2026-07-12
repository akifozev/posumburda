from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from ..models import db, User, AuditLog, LoginLog
from datetime import datetime

users_bp = Blueprint('users', __name__, url_prefix='/users')


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
                return redirect(url_for('dashboard.index'))
            return f(*args, **kwargs)
        return decorated
    return decorator


@users_bp.route('/')
@login_required
@role_required('admin')
def index():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('users/index.html', users=users)


@users_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add():
    if request.method == 'POST':
        username  = request.form.get('username', '').strip()
        email     = request.form.get('email', '').strip() or None
        full_name = request.form.get('full_name', '').strip()
        role      = request.form.get('role', 'cashier')
        password  = request.form.get('password', '')

        if User.query.filter_by(username=username).first():
            flash('Bu kullanıcı adı zaten kullanılıyor.', 'danger')
            return render_template('users/form.html', action='add')

        user = User(username=username, email=email, full_name=full_name, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        _audit('user_add', 'User', user.id, new=username)
        flash('Kullanıcı başarıyla eklendi.', 'success')
        return redirect(url_for('users.index'))

    return render_template('users/form.html', action='add', user=None)


@users_bp.route('/edit/<int:uid>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def edit(uid):
    user = User.query.get_or_404(uid)
    if request.method == 'POST':
        old_role = user.role
        user.full_name = request.form.get('full_name', '').strip()
        user.email     = request.form.get('email', '').strip() or None
        user.role      = request.form.get('role', user.role)
        user.is_active = request.form.get('is_active') == 'on'
        new_pw = request.form.get('new_password', '').strip()
        if new_pw:
            user.set_password(new_pw)
        db.session.commit()
        _audit('user_edit', 'User', user.id, old={'role': old_role}, new={'role': user.role})
        flash('Kullanıcı güncellendi.', 'success')
        return redirect(url_for('users.index'))

    return render_template('users/form.html', action='edit', user=user)


@users_bp.route('/delete/<int:uid>', methods=['POST'])
@login_required
@role_required('admin')
def delete(uid):
    user = User.query.get_or_404(uid)
    if user.id == current_user.id:
        flash('Kendi hesabınızı silemezsiniz.', 'danger')
        return redirect(url_for('users.index'))
    user.is_active = False
    db.session.commit()
    _audit('user_deactivate', 'User', user.id)
    flash('Kullanıcı devre dışı bırakıldı.', 'warning')
    return redirect(url_for('users.index'))


@users_bp.route('/login-logs')
@login_required
@role_required('admin')
def login_logs():
    logs = LoginLog.query.order_by(LoginLog.timestamp.desc()).limit(500).all()
    return render_template('users/login_logs.html', logs=logs)


def _audit(action, entity, entity_id, old=None, new=None):
    log = AuditLog(
        user_id=current_user.id,
        action=action,
        entity=entity,
        entity_id=entity_id,
        old_value=str(old) if old else None,
        new_value=str(new) if new else None,
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
