import os
from flask import Flask
from flask_login import LoginManager
from .models import db, User, Notification, Setting

login_manager = LoginManager()


def create_app(config_name='default'):
    app = Flask(__name__, instance_relative_config=True)

    # Config yükle
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    from config import config as cfg_map
    app.config.from_object(cfg_map[config_name])

    # Klasörleri oluştur
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['BACKUP_FOLDER'], exist_ok=True)
    os.makedirs(app.instance_path, exist_ok=True)

    # Uzantıları başlat
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Bu sayfayı görmek için giriş yapmalısınız.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Blueprint kayıtları
    from .blueprints.auth        import auth_bp
    from .blueprints.users       import users_bp
    from .blueprints.dashboard   import dashboard_bp
    from .blueprints.products    import products_bp
    from .blueprints.categories  import categories_bp
    from .blueprints.stock       import stock_bp
    from .blueprints.suppliers   import suppliers_bp
    from .blueprints.purchases   import purchases_bp
    from .blueprints.customers   import customers_bp
    from .blueprints.credit      import credit_bp
    from .blueprints.campaigns   import campaigns_bp
    from .blueprints.pos         import pos_bp
    from .blueprints.returns     import returns_bp
    from .blueprints.cash        import cash_bp
    from .blueprints.expenses    import expenses_bp
    from .blueprints.reports     import reports_bp
    from .blueprints.notifications import notifications_bp
    from .blueprints.audit       import audit_bp
    from .blueprints.settings    import settings_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(stock_bp)
    app.register_blueprint(suppliers_bp)
    app.register_blueprint(purchases_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(credit_bp)
    app.register_blueprint(campaigns_bp)
    app.register_blueprint(pos_bp)
    app.register_blueprint(returns_bp)
    app.register_blueprint(cash_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(audit_bp)
    app.register_blueprint(settings_bp)

    # Context processor: tüm şablonlarda kullanılacak veriler
    @app.context_processor
    def inject_globals():
        unread_count = 0
        store_name = 'POS Market'
        try:
            unread_count = Notification.query.filter_by(is_read=False).count()
            store_name = Setting.get('store_name', 'POS Market')
        except Exception:
            pass
        return dict(unread_notif_count=unread_count, store_name=store_name)

    return app
