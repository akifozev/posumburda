# 🛒 Market POS - Masaüstü Uygulaması

Modern, tam özellikli PyQt6 market POS (Point of Sale) masaüstü uygulaması.

## ⚡ Hızlı Başlangıç

### Windows Kullanıcıları için:

```bash
# 1. Bağımlılıkları yükle
pip install -r requirements.txt

# 2. Çift tıkla
BASLAT.bat
```

### Diğer İşletim Sistemleri:

```bash
# 1. Bağımlılıkları yükle  
pip install -r requirements.txt

# 2. Veritabanını oluştur
python init_db.py

# 3. Uygulamayı başlat
python main.py
```

**Giriş:** `admin` / `123456`

---

## 🚀 Özellikler

### ✅ Temel Özellikler
- 🔐 Kullanıcı girişi ve yetkilendirme (Admin, Kasiyer, Depo, Muhasebe)
- 📊 Dashboard - Anlık satış ve stok özeti
- 🛒 POS Satış ekranı - Barkod okuma, sepet yönetimi
- 💰 Çoklu ödeme yöntemleri (Nakit, Kart, Veresiye)
- 📦 Ürün yönetimi - CRUD işlemleri
- 📁 Kategori ve marka yönetimi
- 📈 Stok takibi ve hareket logları
- 🏭 Tedarikçi yönetimi
- 🚚 Satın alma ve sipariş takibi
- 👥 Müşteri yönetimi ve sadakat programı
- 💳 Veresiye hesap takibi
- 🎁 Kampanya yönetimi (İndirim, 2al1öde, Kupon)
- ↩️ İade ve değişim işlemleri
- 💰 Kasa açılış/kapanış yönetimi
- 💸 Gider yönetimi
- 📊 Raporlama ve analiz
- 🔔 Bildirimler (Kritik stok, SKT uyarısı)
- 📋 İşlem geçmişi ve denetim kaydı
- ⚙️ Sistem ayarları

## 📋 Gereksinimler

- Python 3.9+
- PyQt6
- SQLAlchemy
- Windows 10/11 (veya Linux/Mac)

## 🔧 Kurulum

### 1. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 2. Veritabanını Başlatın

```bash
python init_db.py
```

Bu komut:
- SQLite veritabanını oluşturur (`data/pos.db`)
- Tüm tabloları oluşturur
- Örnek verileri ekler (kullanıcılar, ürünler, kategoriler vb.)

### 3. Uygulamayı Çalıştırın

```bash
python main.py
```

## 👤 Giriş Bilgileri

Örnek kullanıcılar:

| Kullanıcı Adı | Şifre   | Rol       |
|---------------|---------|-----------|
| admin         | 123456  | Admin     |
| kasiyer1      | 123456  | Kasiyer   |
| depo1         | 123456  | Depo      |
| muhasebe1     | 123456  | Muhasebe  |

## 📁 Proje Yapısı

```
pos_desktop/
├── data/                   # Veritabanı dosyaları
├── resources/              
│   ├── icons/             # Ikon dosyaları
│   └── styles/            # QSS stil dosyaları
├── src/
│   ├── models/            # Veritabanı modelleri
│   ├── ui/
│   │   ├── windows/       # Ana pencereler
│   │   ├── dialogs/       # Dialog pencereleri
│   │   └── widgets/       # Özel widget'lar
│   └── utils/             # Yardımcı fonksiyonlar
├── main.py                # Ana uygulama
├── init_db.py             # Veritabanı başlatma
└── requirements.txt       # Python bağımlılıkları
```

## 🎯 Kullanım

### POS Satış Ekranı
1. Barkod okuyucuyla ürün okutun veya manuel girin
2. Sepete eklenen ürünlerin miktarını düzenleyin
3. Ödeme yöntemini seçin (Nakit/Kart/Veresiye)
4. Satışı tamamlayın

### Ürün Yönetimi
- Yeni ürün ekleyin
- Stok miktarlarını güncelleyin
- Fiyat değişiklikleri yapın
- Kritik stok seviyesi belirleyin

### Raporlar
- Günlük satış raporları
- Aylık performans analizi
- En çok satan ürünler
- Stok değer raporu
- Kasiyer performansı

## 🔒 Roller ve Yetkiler

### Admin
- Tüm modüllere erişim
- Kullanıcı yönetimi
- Sistem ayarları

### Kasiyer
- POS satış
- Müşteri işlemleri
- Veresiye tahsilatı
- İade işlemleri

### Depo
- Ürün yönetimi
- Stok işlemleri
- Tedarikçi yönetimi
- Satın alma

### Muhasebe
- Raporlar
- Gider yönetimi
- İşlem geçmişi

## 📦 Exe Dosyası Oluşturma

PyInstaller ile tek .exe dosyası oluşturmak için:

```bash
pyinstaller --name="MarketPOS" --windowed --onefile --icon=resources/icons/app.ico main.py
```

## 🛠️ Geliştirme

### Yeni Modül Eklemek
1. `src/ui/windows/` altına yeni pencere dosyası ekleyin
2. `main_window.py` içinde menüye ekleyin
3. `add_pages()` metoduna widget'ı ekleyin

### Veritabanı Değişiklikleri
1. `src/models/` altında model dosyasını düzenleyin
2. `init_db.py` ile veritabanını yeniden oluşturun

## 📝 Notlar

- Veritabanı SQLite kullanır (kolay yedekleme)
- Çoklu kasa desteği
- Barkod okuyucu ile uyumlu
- Termal yazıcı desteği (geliştirilecek)
- Offline çalışır

## 🤝 Destek

Sorularınız için:
- Email: support@pos.com
- Dokümantasyon: docs/

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## 🎉 Teşekkürler

Market POS sistemini kullandığınız için teşekkür ederiz!
