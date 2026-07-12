"""Database Initialization Script"""

import sys
from datetime import datetime, timedelta
from src.models.database import db
from src.models import *


def create_sample_data():
    """Create sample data for testing"""
    session = db.get_session()
    
    try:
        print("Creating sample data...")
        
        # Check if data already exists
        if session.query(User).count() > 0:
            print("Data already exists, skipping...")
            return
        
        # Users
        admin = User(
            username='admin',
            full_name='Yönetici',
            role='admin',
            email='admin@pos.com',
            is_active=True
        )
        admin.set_password('123456')
        session.add(admin)
        
        cashier = User(
            username='kasiyer1',
            full_name='Ahmet Yılmaz',
            role='cashier',
            email='ahmet@pos.com',
            is_active=True
        )
        cashier.set_password('123456')
        session.add(cashier)
        
        warehouse = User(
            username='depo1',
            full_name='Mehmet Demir',
            role='warehouse',
            email='mehmet@pos.com',
            is_active=True
        )
        warehouse.set_password('123456')
        session.add(warehouse)
        
        accountant = User(
            username='muhasebe1',
            full_name='Ayşe Kaya',
            role='accountant',
            email='ayse@pos.com',
            is_active=True
        )
        accountant.set_password('123456')
        session.add(accountant)
        
        session.flush()
        print("[OK] Users created")
        
        # Categories
        category1 = Category(name='Gıda', vat_rate=8.0, is_active=True)
        category2 = Category(name='İçecek', vat_rate=18.0, is_active=True)
        category3 = Category(name='Temizlik', vat_rate=18.0, is_active=True)
        category4 = Category(name='Kişisel Bakım', vat_rate=18.0, is_active=True)
        
        session.add_all([category1, category2, category3, category4])
        session.flush()
        print("[OK] Categories created")
        
        # Brands
        brand1 = Brand(name='Marka A', is_active=True)
        brand2 = Brand(name='Marka B', is_active=True)
        brand3 = Brand(name='Marka C', is_active=True)
        
        session.add_all([brand1, brand2, brand3])
        session.flush()
        print("[OK] Brands created")
        
        # Suppliers
        supplier1 = Supplier(
            name='Tedarikçi 1',
            company_name='Gıda A.Ş.',
            phone='0212-555-0001',
            email='info@gida.com',
            is_active=True
        )
        supplier2 = Supplier(
            name='Tedarikçi 2',
            company_name='İçecek Ltd.',
            phone='0212-555-0002',
            email='info@icecek.com',
            is_active=True
        )
        
        session.add_all([supplier1, supplier2])
        session.flush()
        print("[OK] Suppliers created")
        
        # Products
        products_data = [
            ('8690000000001', 'Ekmek 500g', category1, brand1, supplier1, 2.50, 5.00, 'piece', 100),
            ('8690000000002', 'Süt 1L', category1, brand1, supplier1, 8.00, 15.00, 'piece', 50),
            ('8690000000003', 'Peynir 500g', category1, brand2, supplier1, 25.00, 45.00, 'kg', 30),
            ('8690000000004', 'Kola 1L', category2, brand2, supplier2, 10.00, 18.00, 'piece', 80),
            ('8690000000005', 'Meyve Suyu 1L', category2, brand2, supplier2, 12.00, 20.00, 'piece', 60),
            ('8690000000006', 'Çamaşır Deterjanı', category3, brand3, supplier2, 30.00, 55.00, 'piece', 40),
            ('8690000000007', 'Bulaşık Deterjanı', category3, brand3, supplier2, 15.00, 28.00, 'piece', 35),
            ('8690000000008', 'Şampuan 400ml', category4, brand3, supplier2, 20.00, 38.00, 'piece', 45),
            ('8690000000009', 'Diş Macunu', category4, brand3, supplier2, 12.00, 22.00, 'piece', 55),
            ('8690000000010', 'Sabun', category4, brand3, supplier2, 8.00, 15.00, 'piece', 70),
        ]
        
        for barcode, name, cat, brand, supp, purchase, sale, unit, stock in products_data:
            product = Product(
                barcode=barcode,
                stock_code=barcode[-6:],
                name=name,
                category_id=cat.id,
                brand_id=brand.id,
                supplier_id=supp.id,
                purchase_price=purchase,
                sale_price=sale,
                vat_rate=cat.vat_rate,
                unit_type=unit,
                stock_quantity=stock,
                critical_stock_level=10,
                is_active=True
            )
            session.add(product)
        
        session.flush()
        print("[OK] Products created")
        
        # Customers
        customer1 = Customer(
            name='Müşteri 1',
            phone='0532-111-1111',
            email='musteri1@email.com',
            credit_limit=5000.0,
            is_active=True
        )
        customer2 = Customer(
            name='Müşteri 2',
            phone='0532-222-2222',
            email='musteri2@email.com',
            credit_limit=3000.0,
            is_active=True
        )
        
        session.add_all([customer1, customer2])
        session.flush()
        print("[OK] Customers created")
        
        # Cash Session
        cash_session = CashSession(
            session_number=f'CS{datetime.now().strftime("%Y%m%d")}001',
            cashier_id=cashier.id,
            opening_balance=1000.0,
            opening_time=datetime.now(),
            status='open'
        )
        session.add(cash_session)
        session.flush()
        print("[OK] Cash session created")
        
        # Settings
        settings_data = [
            ('company_name', 'Market POS', 'general', 'Şirket Adı'),
            ('company_address', 'İstanbul, Türkiye', 'general', 'Şirket Adresi'),
            ('company_phone', '0212-555-0000', 'general', 'Şirket Telefonu'),
            ('tax_office', 'İstanbul VD', 'tax', 'Vergi Dairesi'),
            ('tax_number', '1234567890', 'tax', 'Vergi Numarası'),
            ('receipt_footer', 'Tekrar bekleriz!', 'printer', 'Fiş Alt Yazı'),
            ('currency', 'TL', 'general', 'Para Birimi'),
        ]
        
        for key, value, category, desc in settings_data:
            setting = Setting(key=key, value=value, category=category, description=desc)
            session.add(setting)
        
        session.flush()
        print("[OK] Settings created")
        
        # Campaigns
        campaign = Campaign(
            name='Hoş Geldin İndirimi',
            campaign_type='percent_discount',
            discount_percent=10.0,
            start_date=datetime.now(),
            end_date=datetime.now() + timedelta(days=30),
            is_active=True,
            description='Tüm ürünlerde %10 indirim'
        )
        session.add(campaign)
        session.flush()
        print("[OK] Campaign created")
        
        session.commit()
        print("\n[OK] Sample data created successfully!")
        print("\nLogin credentials:")
        print("  Admin: admin / 123456")
        print("  Kasiyer: kasiyer1 / 123456")
        print("  Depo: depo1 / 123456")
        print("  Muhasebe: muhasebe1 / 123456")
    
    except Exception as e:
        session.rollback()
        print(f"\n[ERROR] Error creating sample data: {e}")
        raise
    
    finally:
        session.close()


def main():
    """Main initialization function"""
    print("=" * 50)
    print("POS Database Initialization")
    print("=" * 50)
    
    # Initialize database
    print("\nInitializing database...")
    db.initialize('data/pos.db')
    
    # Create tables
    print("Creating tables...")
    db.create_all()
    print("[OK] Tables created")
    
    # Create sample data
    create_sample_data()
    
    print("\n" + "=" * 50)
    print("Database initialization complete!")
    print("=" * 50)


if __name__ == '__main__':
    main()
