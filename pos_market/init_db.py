"""
Veritabanını oluşturur ve örnek verilerle doldurur.
Kullanım: python init_db.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.models import (db, User, Category, Brand, Supplier, Product,
                        Setting, Notification)

app = create_app('development')

DEFAULT_SETTINGS = [
    ('store_name',    'POS Market Demo'),
    ('store_address', 'Atatürk Cad. No:1 İstanbul'),
    ('store_phone',   '0212 000 00 00'),
    ('store_email',   'info@posmarket.com'),
    ('store_tax_no',  '1234567890'),
    ('currency',      'TRY'),
    ('vat_rate',      '18'),
    ('critical_stock','5'),
    ('theme',         'light'),
    ('language',      'tr'),
    ('receipt_footer','Teşekkür ederiz! Tekrar bekleriz.'),
    ('points_ratio',  '100'),
]

def init():
    with app.app_context():
        print("Tablolar oluşturuluyor...")
        db.create_all()

        # ── KULLANICILAR ────────────────────────
        if not User.query.first():
            print("Kullanıcılar oluşturuluyor...")
            users = [
                User(username='admin',     full_name='Sistem Yöneticisi', role='admin',     email='admin@pos.com',     is_active=True),
                User(username='kasiyer1',  full_name='Ayşe Kaya',         role='cashier',   email='ayse@pos.com',      is_active=True),
                User(username='depo1',     full_name='Mehmet Demir',      role='warehouse', email='mehmet@pos.com',    is_active=True),
                User(username='muhasebe1', full_name='Fatma Çelik',       role='accountant',email='fatma@pos.com',     is_active=True),
            ]
            for u in users:
                u.set_password('123456')
                db.session.add(u)
            db.session.commit()
            print("  ✓ 4 kullanıcı oluşturuldu (şifre: 123456)")

        # ── AYARLAR ─────────────────────────────
        if not Setting.query.first():
            print("Ayarlar yükleniyor...")
            for key, value in DEFAULT_SETTINGS:
                db.session.add(Setting(key=key, value=value))
            db.session.commit()
            print("  ✓ Varsayılan ayarlar yüklendi")

        # ── KATEGORİLER ─────────────────────────
        if not Category.query.first():
            print("Kategoriler oluşturuluyor...")
            cats = {
                'Gıda':       Category(name='Gıda',       vat_rate=8),
                'İçecek':     Category(name='İçecek',     vat_rate=8),
                'Temizlik':   Category(name='Temizlik',   vat_rate=18),
                'Elektronik': Category(name='Elektronik', vat_rate=20),
                'Kırtasiye':  Category(name='Kırtasiye',  vat_rate=18),
            }
            for c in cats.values():
                db.session.add(c)
            db.session.flush()

            # Alt kategoriler
            subcats = [
                Category(name='Süt Ürünleri',  parent_id=cats['Gıda'].id,   vat_rate=8),
                Category(name='Atıştırmalık',  parent_id=cats['Gıda'].id,   vat_rate=8),
                Category(name='Temel Gıda',    parent_id=cats['Gıda'].id,   vat_rate=8),
                Category(name='Gazlı İçecek',  parent_id=cats['İçecek'].id, vat_rate=8),
                Category(name='Meyve Suyu',    parent_id=cats['İçecek'].id, vat_rate=8),
            ]
            for s in subcats:
                db.session.add(s)
            db.session.commit()
            print(f"  ✓ {len(cats) + len(subcats)} kategori oluşturuldu")

        # ── MARKALAR ────────────────────────────
        if not Brand.query.first():
            print("Markalar oluşturuluyor...")
            brands = ['Ülker', 'Eti', 'Nestle', 'Danone', 'Coca-Cola', 'Pepsi', 'Arçelik', 'Samsung', 'Generic']
            for b in brands:
                db.session.add(Brand(name=b))
            db.session.commit()
            print(f"  ✓ {len(brands)} marka oluşturuldu")

        # ── TEDARİKÇİLER ────────────────────────
        if not Supplier.query.first():
            print("Tedarikçiler oluşturuluyor...")
            suppliers = [
                Supplier(name='ABC Gıda Dağıtım A.Ş.',   company_name='ABC Gıda Dağıtım A.Ş.',   contact_person='Ali Bey',   phone='0212 111 11 11', email='abc@gida.com',   tax_number='1111111111'),
                Supplier(name='XYZ Elektronik Ltd.',      company_name='XYZ Elektronik Ltd.',      contact_person='Veli Bey',  phone='0216 222 22 22', email='xyz@elekt.com',  tax_number='2222222222'),
                Supplier(name='Temiz-Pak Temizlik San.',  company_name='Temiz-Pak Temizlik San.',  contact_person='Ayşe Hanım',phone='0212 333 33 33', email='temiz@pak.com',  tax_number='3333333333'),
            ]
            for s in suppliers:
                db.session.add(s)
            db.session.commit()
            print(f"  ✓ {len(suppliers)} tedarikçi oluşturuldu")

        # ── ÜRÜNLER ─────────────────────────────
        if not Product.query.first():
            print("Örnek ürünler oluşturuluyor...")
            cat_gida = Category.query.filter_by(name='Gıda').first()
            cat_icecek = Category.query.filter_by(name='İçecek').first()
            cat_temizlik = Category.query.filter_by(name='Temizlik').first()
            brand_ulker = Brand.query.filter_by(name='Ülker').first()
            brand_eti = Brand.query.filter_by(name='Eti').first()
            sup1 = Supplier.query.first()

            sample_products = [
                Product(name='Sütlü Çikolata 80g',   barcode='8690526037484', category_id=cat_gida.id,      brand_id=brand_ulker.id, supplier_id=sup1.id, unit='adet', purchase_price=8.50,  sale_price=14.90, vat_rate=8,  stock_quantity=150, critical_stock=20, shelf_number='A-01', is_featured=True),
                Product(name='Pötibör Bisküvi 400g',  barcode='8690526060178', category_id=cat_gida.id,      brand_id=brand_eti.id,   supplier_id=sup1.id, unit='adet', purchase_price=12.00, sale_price=19.90, vat_rate=8,  stock_quantity=80,  critical_stock=15, shelf_number='A-02', is_featured=True),
                Product(name='Kola 1L',               barcode='5449000131805', category_id=cat_icecek.id,    brand_id=None,           supplier_id=sup1.id, unit='adet', purchase_price=15.00, sale_price=24.90, vat_rate=8,  stock_quantity=200, critical_stock=30, shelf_number='B-01', is_featured=True),
                Product(name='Meyve Suyu 200ml',      barcode='8690506030011', category_id=cat_icecek.id,    brand_id=None,           supplier_id=sup1.id, unit='adet', purchase_price=4.50,  sale_price=8.90,  vat_rate=8,  stock_quantity=300, critical_stock=50, shelf_number='B-02', is_featured=True),
                Product(name='Bulaşık Deterjanı 750ml',barcode='8690588010019',category_id=cat_temizlik.id,  brand_id=None,           supplier_id=sup1.id, unit='adet', purchase_price=20.00, sale_price=34.90, vat_rate=18, stock_quantity=60,  critical_stock=10, shelf_number='C-01'),
                Product(name='Tuz 1kg',               barcode='8699525010152', category_id=cat_gida.id,      brand_id=None,           supplier_id=sup1.id, unit='adet', purchase_price=3.00,  sale_price=5.90,  vat_rate=1,  stock_quantity=4,   critical_stock=10, shelf_number='A-05'),
                Product(name='Peynir (kg)',            barcode='8690001001234', category_id=cat_gida.id,      brand_id=None,           supplier_id=sup1.id, unit='kg',   purchase_price=120.0, sale_price=180.0, vat_rate=8,  stock_quantity=15,  critical_stock=5,  shelf_number='D-01', is_featured=True),
                Product(name='Zeytinyağı 1L',         barcode='8690504076514', category_id=cat_gida.id,      brand_id=None,           supplier_id=sup1.id, unit='adet', purchase_price=80.00, sale_price=129.90,vat_rate=8,  stock_quantity=45,  critical_stock=8,  shelf_number='A-03'),
            ]
            for p in sample_products:
                db.session.add(p)
            db.session.commit()
            print(f"  ✓ {len(sample_products)} örnek ürün oluşturuldu")

        # ── HOŞGELDİN BİLDİRİMİ ─────────────────
        if not Notification.query.first():
            db.session.add(Notification(
                type='low_stock',
                title='Sistem Hazır',
                message='POS Market başarıyla kuruldu. Giriş: admin / 123456'
            ))
            db.session.commit()

        print("\n" + "="*50)
        print("✅ Veritabanı başarıyla oluşturuldu!")
        print("="*50)
        print("\nGiriş bilgileri:")
        print("  Yönetici  : admin      / 123456")
        print("  Kasiyer   : kasiyer1   / 123456")
        print("  Depo      : depo1      / 123456")
        print("  Muhasebe  : muhasebe1  / 123456")
        print("\nUygulamayı başlatmak için:")
        print("  cd pos_market")
        print("  python run.py")
        print("  http://localhost:5000\n")


if __name__ == '__main__':
    init()
