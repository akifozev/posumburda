from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from ..models import db, User, LoginLog, AuditLog

auth_bp = Blueprint('auth', __name__)


def log_audit(action, entity=None, entity_id=None, old=None, new=None):
    entry = AuditLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        action=action,
        entity=entity,
        entity_id=entity_id,
        old_value=str(old) if old is not None else None,
        new_value=str(new) if new is not None else None,
        ip_address=request.remote_addr
    )
    db.session.add(entry)
    db.session.commit()


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            if not user.is_active:
                flash('Hesabınız devre dışı bırakılmıştır.', 'danger')
                _log_login(user.id, 'failed')
                return render_template('auth/login.html')

            login_user(user, remember=remember)
            user.last_login = datetime.utcnow()
            db.session.commit()
            _log_login(user.id, 'login')
            flash(f'Hoş geldiniz, {user.full_name or user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.index'))
        else:
            if user:
                _log_login(user.id, 'failed')
            flash('Kullanıcı adı veya şifre hatalı.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    current_user.last_logout = datetime.utcnow()
    db.session.commit()
    _log_login(current_user.id, 'logout')
    logout_user()
    flash('Başarıyla çıkış yapıldı.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        current_pw = request.form.get('current_password')
        new_pw = request.form.get('new_password')
        confirm_pw = request.form.get('confirm_password')

        if not current_user.check_password(current_pw):
            flash('Mevcut şifre yanlış.', 'danger')
        elif new_pw != confirm_pw:
            flash('Yeni şifreler eşleşmiyor.', 'danger')
        elif len(new_pw) < 6:
            flash('Şifre en az 6 karakter olmalıdır.', 'danger')
        else:
            current_user.set_password(new_pw)
            db.session.commit()
            log_audit('password_change', 'User', current_user.id)
            flash('Şifreniz başarıyla değiştirildi.', 'success')
            return redirect(url_for('dashboard.index'))

    return render_template('auth/change_password.html')


def _log_login(user_id, action):
    log = LoginLog(user_id=user_id, action=action, ip_address=request.remote_addr)
    db.session.add(log)
    db.session.commit()
