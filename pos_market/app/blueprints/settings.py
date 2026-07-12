import os, shutil
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
from ..models import db, Setting
from .users import role_required

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')

DEFAULT_SETTINGS = [
    ('store_name',    'POS Market',  'Market Adı'),
    ('store_address', '',            'Adres'),
    ('store_phone',   '',            'Telefon'),
    ('store_email',   '',            'E-posta'),
    ('store_tax_no',  '',            'Vergi Numarası'),
    ('currency',      'TRY',         'Para Birimi'),
    ('vat_rate',      '18',          'Varsayılan KDV Oranı (%)'),
    ('critical_stock','5',           'Kritik Stok Seviyesi'),
    ('theme',         'light',       'Tema (light/dark)'),
    ('language',      'tr',          'Dil'),
    ('receipt_footer','Teşekkür ederiz!', 'Fiş Alt Notu'),
    ('points_ratio',  '100',         'Puan Kazanım Oranı (X TL = 1 puan)'),
]


@settings_bp.route('/', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def index():
    if request.method == 'POST':
        for key, _, _ in DEFAULT_SETTINGS:
            val = request.form.get(key, '')
            Setting.set(key, val)
        # Logo yükleme
        logo = request.files.get('logo')
        if logo and logo.filename:
            ext   = logo.filename.rsplit('.', 1)[-1].lower()
            fname = f'logo.{ext}'
            logo.save(os.path.join(current_app.config['UPLOAD_FOLDER'], fname))
            Setting.set('logo', fname)
        flash('Ayarlar kaydedildi.', 'success')
        return redirect(url_for('settings.index'))

    settings = {}
    for key, default, _ in DEFAULT_SETTINGS:
        settings[key] = Setting.get(key, default)
    settings['logo'] = Setting.get('logo', '')
    return render_template('settings/index.html', settings=settings, fields=DEFAULT_SETTINGS)


@settings_bp.route('/backup')
@login_required
@role_required('admin')
def backup():
    db_path     = current_app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
    backup_dir  = current_app.config['BACKUP_FOLDER']
    timestamp   = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(backup_dir, f'backup_{timestamp}.db')
    shutil.copy2(db_path, backup_file)
    flash(f'Yedek alındı: backup_{timestamp}.db', 'success')
    backups = _list_backups(backup_dir)
    return render_template('settings/backup.html', backups=backups)


@settings_bp.route('/backup/download/<filename>')
@login_required
@role_required('admin')
def download_backup(filename):
    backup_dir = current_app.config['BACKUP_FOLDER']
    path       = os.path.join(backup_dir, filename)
    return send_file(path, as_attachment=True)


@settings_bp.route('/backup/restore/<filename>', methods=['POST'])
@login_required
@role_required('admin')
def restore_backup(filename):
    backup_dir = current_app.config['BACKUP_FOLDER']
    db_path    = current_app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
    src = os.path.join(backup_dir, filename)
    if os.path.exists(src):
        shutil.copy2(src, db_path)
        flash(f'{filename} dosyasından geri yüklendi. Uygulamayı yeniden başlatın.', 'warning')
    return redirect(url_for('settings.backup'))


def _list_backups(backup_dir):
    if not os.path.exists(backup_dir):
        return []
    files = []
    for f in sorted(os.listdir(backup_dir), reverse=True):
        if f.endswith('.db'):
            path = os.path.join(backup_dir, f)
            files.append({'name': f, 'size': os.path.getsize(path),
                          'modified': datetime.fromtimestamp(os.path.getmtime(path))})
    return files
