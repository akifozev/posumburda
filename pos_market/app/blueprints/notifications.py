from flask import Blueprint, render_template, redirect, url_for, jsonify, request
from flask_login import login_required
from ..models import db, Notification
from .users import role_required

notifications_bp = Blueprint('notifications', __name__, url_prefix='/notifications')


@notifications_bp.route('/')
@login_required
def index():
    notifs = Notification.query.order_by(Notification.created_at.desc()).limit(100).all()
    return render_template('notifications/index.html', notifications=notifs)


@notifications_bp.route('/read/<int:nid>', methods=['POST'])
@login_required
def mark_read(nid):
    n = Notification.query.get_or_404(nid)
    n.is_read = True
    db.session.commit()
    return jsonify({'success': True})


@notifications_bp.route('/read-all', methods=['POST'])
@login_required
def mark_all_read():
    Notification.query.filter_by(is_read=False).update({'is_read': True})
    db.session.commit()
    return redirect(url_for('notifications.index'))


@notifications_bp.route('/unread-count')
@login_required
def unread_count():
    count = Notification.query.filter_by(is_read=False).count()
    return jsonify({'count': count})
