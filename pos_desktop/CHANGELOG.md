# Changelog

## [1.0.0] - 2026-07-10

### 🎉 İlk Sürüm

#### Eklenen Özellikler

**Temel Sistem**
- ✅ PyQt6 tabanlı modern masaüstü arayüzü
- ✅ SQLite veritabanı entegrasyonu
- ✅ Kullanıcı giriş sistemi
- ✅ 4 rol tipi (Admin, Kasiyer, Depo, Muhasebe)
- ✅ Sol menü navigasyon sistemi

**POS Satış Modülü**
- ✅ Barkod okuma desteği
- ✅ Sepet yönetimi (ekleme, silme, güncelleme)
- ✅ Çoklu ödeme yöntemleri (Nakit, Kart, Veresiye)
- ✅ Fiş oluşturma ve yazdırma
- ✅ Park işlemi (satışı bekletme)
- ✅ KDV hesaplama
- ✅ Kampanya uygulama

**Ürün Yönetimi**
- ✅ Ürün CRUD işlemleri
- ✅ Kategori ve marka sistemi
- ✅ Barkod sistemi
- ✅ Birim tipi (adet, kg, litre)
- ✅ Alış/Satış fiyatı
- ✅ KDV oranı

**Stok Yönetimi**
- ✅ Stok takibi
- ✅ Kritik stok uyarısı
- ✅ Stok hareketi logları
- ✅ SKT (Son Kullanma Tarihi) takibi
- ✅ Stok sayımı

**Müşteri & Veresiye**
- ✅ Müşteri kayıt sistemi
- ✅ Veresiye limit tanımlama
- ✅ Borç/ödeme takibi
- ✅ Müşteri puan sistemi
- ✅ Alışveriş geçmişi

**Tedarikçi & Satın Alma**
- ✅ Tedarikçi yönetimi
- ✅ Satın alma sipariş oluşturma
- ✅ Sipariş takibi
- ✅ Mal kabul işlemleri
- ✅ Borç/ödeme takibi

**Kampanya Sistemi**
- ✅ Yüzde indirim
- ✅ Sabit tutar indirim
- ✅ 2 Al 1 Öde kampanyası
- ✅ İkinci ürün %50
- ✅ Kupon kod sistemi
- ✅ Tarih bazlı aktivasyon

**İade & Değişim**
- ✅ Satış iadesi
- ✅ Kısmi iade
- ✅ İade nedeni kaydetme
- ✅ Stok iadesi
- ✅ Para iadesi (Nakit/Kart)

**Kasa Yönetimi**
- ✅ Kasa açılış/kapanış
- ✅ Başlangıç parası
- ✅ Para ekleme/çıkarma
- ✅ Gün sonu mutabakatı
- ✅ Farklı kasiyer oturumları

**Gider Yönetimi**
- ✅ Gider kategorileri
- ✅ Gider kaydetme
- ✅ Belge ekleme
- ✅ Aylık gider raporları
- ✅ Ödeme yöntemi takibi

**Raporlama**
- ✅ Dashboard KPI kartları
- ✅ Günlük satış raporu
- ✅ Aylık performans
- ✅ En çok satan ürünler
- ✅ Kasiyer performansı
- ✅ Stok değer raporu
- ✅ Kampanya performansı

**Bildirim Sistemi**
- ✅ Kritik stok uyarısı
- ✅ SKT uyarısı
- ✅ Düşük kasa uyarısı
- ✅ Sistem bildirimleri
- ✅ Bildirim merkezi

**Denetim & Güvenlik**
- ✅ İşlem geçmişi (Audit Log)
- ✅ Kullanıcı login logları
- ✅ CRUD işlem kayıtları
- ✅ Şifre hashleme
- ✅ Rol bazlı yetkilendirme

**Ayarlar**
- ✅ Şirket bilgileri
- ✅ Vergi ayarları
- ✅ Yazıcı ayarları
- ✅ Para birimi
- ✅ KDV oranları
- ✅ Veritabanı yedekleme

**Veritabanı Modelleri** (24 adet)
- User, LoginLog
- Category, Brand
- Product
- Customer
- Supplier
- Sale, SaleItem, Payment, PendingSale
- StockMovement
- PurchaseOrder, PurchaseOrderItem
- CreditTransaction
- Campaign
- Return, ReturnItem
- CashSession, CashTransaction
- Expense
- Notification
- AuditLog
- Setting

#### Teknik Detaylar

**Teknolojiler**
- PyQt6 6.6.1 (GUI)
- SQLAlchemy 2.0.25 (ORM)
- SQLite 3 (Veritabanı)
- Werkzeug 3.0.1 (Şifre hashleme)
- Python 3.9+

**Mimari**
- MVC pattern
- Singleton database manager
- Factory pattern (session yönetimi)
- Decorator pattern (yetkilendirme)

**Performans**
- Lazy loading
- Query optimization
- Index kullanımı
- Connection pooling

#### Bilinen Sorunlar

- ⚠️ Fiş yazdırma henüz tam implementasyonlu değil
- ⚠️ Excel/PDF export özellikleri placeholder
- ⚠️ Barkod etiket yazdırma eksik
- ⚠️ Email bildirim sistemi eksik
- ⚠️ Çoklu depo desteği yok

#### Gelecek Sürümler İçin Planlar

**v1.1.0**
- Fiş yazdırma (termal yazıcı)
- PDF export
- Excel import/export
- Barkod etiket yazdırma

**v1.2.0**
- Email bildirim
- SMS entegrasyonu
- QR kod ödeme
- Online ödeme entegrasyonu

**v1.3.0**
- Çoklu depo
- Transfer işlemleri
- Şube yönetimi
- Merkezi raporlama

**v2.0.0**
- Web tabanlı yönetim paneli
- Mobil uygulama (müşteri)
- REST API
- Cloud yedekleme
- Real-time sync

---

## Versiyon Notasyonu

- **Major.Minor.Patch** (Semantic Versioning)
- Major: Büyük değişiklikler, backward compatibility yok
- Minor: Yeni özellikler, backward compatible
- Patch: Bug fix, küçük iyileştirmeler
