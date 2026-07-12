from flask import Blueprint, render_template, request
from flask_login import login_required
from ..models import AuditLog, User
from .users import role_required

audit_bp = Blueprint('audit', __name__, url_prefix='/audit')


@audit_bp.route('/')
@login_required
@role_required('admin')
def index():
    page    = request.args.get('page', 1, type=int)
    user_id = request.args.get('user_id', type=int)
    action  = request.args.get('action', '')
    entity  = request.args.get('entity', '')
    date_from = request.args.get('date_from', '')
    date_to   = request.args.get('date_to', '')

    query = AuditLog.query
    if user_id:
        query = query.filter_by(user_id=user_id)
    if action:
        query = query.filter(AuditLog.action.ilike(f'%{action}%'))
    if entity:
        query = query.filter_by(entity=entity)
    if date_from:
        query = query.filter(AuditLog.created_at >= date_from)
    if date_to:
        query = query.filter(AuditLog.created_at <= date_to + ' 23:59:59')

    logs  = query.order_by(AuditLog.created_at.desc()).paginate(page=page, per_page=30)
    users = User.query.order_by(User.full_name).all()
    return render_template('audit/index.html', logs=logs, users=users,
                           user_id=user_id, action=action, entity=entity,
                           date_from=date_from, date_to=date_to)
