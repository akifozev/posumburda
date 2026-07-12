# POS Market Sistemi

Tam özellikli, Türkçe arayüzlü modern Satış Noktası (POS) yönetim sistemi. Hem masaüstü hem web tabanlı kullanım için iki ayrı uygulama içerir.

## 📋 İçindekiler

- [Özellikler](#-özellikler)
- [Teknolojiler](#-teknolojiler)
- [Kurulum](#-kurulum)
- [Kullanım](#-kullanım)
- [Ekran Görüntüleri](#-ekran-görüntüleri)
- [Proje Yapısı](#-proje-yapısı)
- [Kullanıcı Rolleri](#-kullanıcı-rolleri)
- [Veritabanı](#-veritabanı)
- [Katkıda Bulunma](#-katkıda-bulunma)
- [Lisans](#-lisans)

## ✨ Özellikler

### Genel Özellikler
- 🌐 **Web Tabanlı Arayüz** - Modern, responsive web uygulaması
- 🖥️ **Masaüstü Uygulaması** - PyQt6 ile güçlü masaüstü deneyimi
- 👥 **Çoklu Kullanıcı Desteği** - Rol tabanlı yetkilendirme sistemi
- 📊 **Detaylı Raporlama** - Satış, stok, mali raporlar
- 🔔 **Bildirim Sistemi** - Düşük stok, ödeme hatırlatıcıları
- 📦 **Stok Yönetimi** - Otomatik stok takibi ve sipariş sistemi
- 💳 **Çoklu Ödeme Yöntemi** - Nakit, kart, veresiye, puan
- 🎯 **Kampanya Yönetimi** - Esnek indirim ve promosyon sistemi
- 📱 **Müşteri Sadakat Programı** - Puan toplama ve harcama

### Modüller
- **Ürün Yönetimi** - Kategori, marka, barkod, fiyatlandırma
- **Tedarikçi Yönetimi** - Sipariş, borç takibi, ödemeler
- **Müşteri Yönetimi** - Veresiye, puan, sadakat programı
- **Satış Yönetimi** - POS arayüzü, fiş yazdırma, iadeler
- **Kasa Yönetimi** - Günlük kasa açma/kapama, nakit takibi
- **Stok Yönetimi** - Stok hareketleri, kritik seviye uyarıları
- **Raporlama** - Günlük/haftalık/aylık raporlar, Excel dışa aktarma
- **Denetim Logları** - Tüm işlemlerin kaydı ve takibi

## 🛠️ Teknolojiler

### pos_desktop (Masaüstü)
- **Python 3.8+**
- **PyQt6** - GUI framework
- **SQLAlchemy 2.0** - ORM
- **SQLite** - Veritabanı
- **Werkzeug** - Şifre hashleme
- **python-dateutil** - Tarih işlemleri
- **Pillow** - Görsel işlemler

### pos_market (Web)
- **Python 3.8+**
- **Flask 3.0** - Web framework
- **Flask-SQLAlchemy** - Veritabanı ORM
- **Flask-Login** - Oturum yönetimi
- **SQLite** - Veritabanı
- **Bootstrap 5** - CSS framework
- **ReportLab** - PDF raporlama
- **openpyxl** - Excel dışa aktarma

## 📦 Kurulum

### Gereksinimler
- Python 3.8 veya üzeri
- pip (Python paket yöneticisi)

### pos_desktop Kurulumu

```bash
# Masaüstü uygulaması dizinine gir
cd pos_desktop

# Gerekli paketleri yükle
pip install -r requirements.txt

# Veritabanını oluştur
python init_db.py

# Uygulamayı başlat
python main.py

# Veya Windows için
BASLAT.bat
```

### pos_market Kurulumu

```bash
# Web uygulaması dizinine gir
cd pos_market

# Gerekli paketleri yükle
pip install -r requirements.txt

# Veritabanını oluştur
python init_db.py

# Uygulamayı başlat
python run.py
```

Web tarayıcınızda `http://localhost:5000` adresinden erişebilirsiniz.

## 🚀 Kullanım

### Varsayılan Giriş Bilgileri

Her iki uygulama için aynı varsayılan kullanıcılar oluşturulur:

| Rol | Kullanıcı Adı | Şifre |
|-----|-------------|-------|
| Yönetici | admin | 123456 |
| Kasiyer | kasiyer1 | 123456 |
| Depo Sorumlusu | depo1 | 123456 |
| Muhasebe | muhasebe1 | 123456 |

### Masaüstü Uygulaması

1. `BASLAT.bat` dosyasını çalıştırın veya `python main.py` komutunu kullanın
2. Giriş ekranında kullanıcı bilgilerinizi girin
3. Ana menüden modüllere erişin:
   - **Satış** - POS arayüzü
   - **Ürünler** - Ürün ve kategori yönetimi
   - **Stok** - Stok hareketleri
   - **Raporlar** - Satış ve stok raporları
   - **Ayarlar** - Sistem ayarları

### Web Uygulaması

1. `python run.py` komutu ile sunucuyu başlatın
2. Tarayıcıda `http://localhost:5000` adresine gidin
3. Giriş yapın ve dashboard'dan modüllere erişin:
   - **Dashboard** - Genel özet ve istatistikler
   - **POS** - Satış arayüzü
   - **Ürünler** - Ürün yönetimi
   - **Stok** - Stok takibi
   - **Raporlar** - Detaylı raporlar
   - **Ayarlar** - Sistem yapılandırması

## 📁 Proje Yapısı

```
posumburda/
├── pos_desktop/              # Masaüstü uygulaması
│   ├── src/
│   │   ├── models/          # Veritabanı modelleri
│   │   ├── ui/              # PyQt6 arayüz bileşenleri
│   │   │   ├── windows/     # Ana pencereler
│   │   │   ├── dialogs/     # Dialog pencereler
│   │   │   └── widgets/     # Özel widget'lar
│   │   └── utils/           # Yardımcı fonksiyonlar
│   ├── data/                # Veritabanı dosyası
│   ├── resources/           # Kaynak dosyaları (ikonlar, stiller)
│   ├── main.py              # Uygulama giriş noktası
│   ├── init_db.py           # Veritabanı başlatma
│   ├── requirements.txt     # Python bağımlılıkları
│   └── BASLAT.bat           # Windows başlatma scripti
│
├── pos_market/              # Web uygulaması
│   ├── app/
│   │   ├── models.py        # Veritabanı modelleri
│   │   ├── blueprints/      # Flask blueprint'leri
│   │   │   ├── auth.py      # Kimlik doğrulama
│   │   │   ├── pos.py       # POS arayüzü
│   │   │   ├── products.py  # Ürün yönetimi
│   │   │   ├── stock.py     # Stok yönetimi
│   │   │   ├── customers.py # Müşteri yönetimi
│   │   │   ├── suppliers.py # Tedarikçi yönetimi
│   │   │   ├── reports.py   # Raporlama
│   │   │   └── ...
│   │   ├── templates/       # HTML şablonları
│   │   ├── static/          # Statik dosyalar (CSS, JS)
│   │   └── __init__.py      # Flask uygulaması
│   ├── instance/            # Veritabanı dosyası
│   ├── backups/             # Veritabanı yedekleri
│   ├── config.py            # Yapılandırma
│   ├── run.py               # Uygulama başlatma
│   ├── init_db.py           # Veritabanı başlatma
│   └── requirements.txt     # Python bağımlılıkları
│
└── README.md                # Bu dosya
```

## 👥 Kullanıcı Rolleri

### admin (Yönetici)
- Tüm modüllere tam erişim
- Kullanıcı yönetimi
- Sistem ayarları
- Rapor görüntüleme

### cashier (Kasiyer)
- Satış işlemleri
- Müşteri işlemleri
- Kasa açma/kapama
- Günlük raporlar

### warehouse (Depo Sorumlusu)
- Ürün yönetimi
- Stok işlemleri
- Tedarikçi siparişleri
- Stok raporları

### accountant (Muhasebe)
- Mali raporlar
- Tedarikçi ödemeleri
- Müşteri veresiye işlemleri
- Gider yönetimi

## 💾 Veritabanı

### Ana Tablolar
- **users** - Kullanıcılar ve yetkilendirme
- **products** - Ürün bilgileri
- **categories** - Ürün kategorileri
- **brands** - Markalar
- **customers** - Müşteriler
- **suppliers** - Tedarikçiler
- **sales** - Satış kayıtları
- **sale_items** - Satış kalemleri
- **payments** - Ödeme kayıtları
- **stock_movements** - Stok hareketleri
- **purchase_orders** - Tedarikçi siparişleri
- **credit_transactions** - Veresiye işlemleri
- **campaigns** - Kampanyalar
- **expenses** - Giderler
- **notifications** - Bildirimler
- **audit_logs** - Denetim logları
- **settings** - Sistem ayarları

### Veritabanı Yedekleme

```bash
# SQLite yedekleme
cp instance/pos_market.db backups/pos_market_$(date +%Y%m%d).db
```

## 🔧 Geliştirme

### Yeni Özellik Ekleme

1. İlgili modeli `models.py` dosyasına ekleyin
2. Blueprint oluşturun veya mevcuta ekleyin
3. HTML şablonlarını `templates/` dizinine ekleyin
4. Veritabanı migrasyonunu çalıştırın

### Kod Standartları
- PEP 8 uyumlu Python kodu
- Türkçe değişken ve fonksiyon isimleri
- Açıklayıcı docstring'ler
- Hata yönetimi ve logging

## 🤝 Katkıda Bulunma

Katkılarınızı bekliyoruz! Lütfen şu adımları izleyin:

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/AmazingFeature`)
3. Değişikliklerinizi commit edin (`git commit -m 'Add some AmazingFeature'`)
4. Branch'inizi push edin (`git push origin feature/AmazingFeature`)
5. Pull Request açın

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Daha fazla bilgi için [LICENSE](LICENSE) dosyasına bakın.

## 📞 İletişim

- **GitHub:** [@akifozev](https://github.com/akifozev)
- **Proje:** POS Market Sistemi

## 🙏 Teşekkürler

- PyQt6 ve Flask geliştirici toplulukları
- Bootstrap ve açık kaynak projeler
- Türkçe yazılım geliştirme topluluğu

---

**Not:** Bu proje geliştirme aşamasındadır. Production kullanımı için test edilmesi ve güvenlik ayarlarının yapılandırılması önerilir.
