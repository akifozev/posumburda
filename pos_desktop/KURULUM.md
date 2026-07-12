# Market POS Masaüstü Uygulaması - Kurulum Kılavuzu

## 📦 Hızlı Başlangıç

### 1. Bağımlılıkları Yükle

```bash
cd pos_desktop
pip install -r requirements.txt
```

### 2. Veritabanını Oluştur

```bash
python init_db.py
```

Bu komut:
- ✅ `data/pos.db` SQLite veritabanını oluşturur
- ✅ Tüm tabloları oluşturur
- ✅ Örnek verileri ekler (kullanıcılar, ürünler, kategoriler)

### 3. Uygulamayı Başlat

```bash
python main.py
```

## 🔑 Giriş Bilgileri

| Kullanıcı | Şifre  | Rol      | Yetkiler                          |
|-----------|--------|----------|-----------------------------------|
| admin     | 123456 | Admin    | Tüm modüller + ayarlar            |
| kasiyer1  | 123456 | Kasiyer  | Satış, müşteri, iade              |
| depo1     | 123456 | Depo     | Stok, ürün, tedarikçi, satın alma |
| muhasebe1 | 123456 | Muhasebe | Raporlar, giderler, işlem geçmişi |

## ⚙️ Sistem Gereksinimleri

- **İşletim Sistemi:** Windows 10/11, Linux, macOS
- **Python:** 3.9 veya üzeri
- **RAM:** Minimum 4 GB
- **Disk:** 500 MB boş alan
- **Ekran:** Minimum 1280x720 çözünürlük

## 📦 Bağımlılıklar

```
PyQt6==6.6.1          # GUI framework
SQLAlchemy==2.0.25    # ORM
Werkzeug==3.0.1       # Password hashing
python-dateutil==2.8.2
pillow==10.2.0
```

## 🏗️ Exe Dosyası Oluşturma

### Windows için tek .exe dosyası:

```bash
python build.py
```

veya manuel:

```bash
pyinstaller --name="MarketPOS" --windowed --onefile --clean main.py
```

Oluşturulan `MarketPOS.exe` dosyası `dist/` klasöründe olacaktır.

## 🗂️ Veritabanı Yedekleme

Veritabanınızı yedeklemek için:

```bash
# Windows
copy data\pos.db backup\pos_backup_%date%.db

# Linux/Mac
cp data/pos.db backup/pos_backup_$(date +%Y%m%d).db
```

## 🔧 Sorun Giderme

### Uygulama Açılmıyor

1. Python versiyonunu kontrol edin:
   ```bash
   python --version
   ```
   (3.9+ olmalı)

2. Bağımlılıkları yeniden yükleyin:
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

### Veritabanı Hatası

Veritabanını sıfırlayın:

```bash
# Eski veritabanını sil
del data\pos.db  # Windows
rm data/pos.db   # Linux/Mac

# Yeniden oluştur
python init_db.py
```

### "Module not found" Hatası

Eksik modülü yükleyin:

```bash
pip install <module_name>
```

### PyQt6 Kurulum Sorunu

Windows'ta:
```bash
pip install PyQt6 --upgrade
```

Linux'ta (Ubuntu/Debian):
```bash
sudo apt-get install python3-pyqt6
pip install PyQt6
```

## 📝 İlk Kullanım Adımları

1. **Kasa Aç**
   - Admin veya Kasiyer ile giriş yapın
   - "Kasa" modülüne gidin
   - "Kasa Aç" butonuna tıklayın
   - Başlangıç parasını girin

2. **Ürün Ekle**
   - "Ürünler" modülüne gidin
   - "Yeni Ürün" butonuna tıklayın
   - Ürün bilgilerini doldurun
   - Barkod mutlaka girin!

3. **Satış Yap**
   - "Satış (POS)" modülüne gidin
   - Barkodu okutun veya ürün adı girin
   - Ödeme yöntemini seçin
   - "Satışı Tamamla"

4. **Rapor Al**
   - "Raporlar" modülüne gidin
   - Tarih aralığı seçin
   - İstediğiniz raporu görüntüleyin

## 🎨 Özelleştirme

### Logo Değiştirme

`resources/icons/` klasörüne logo dosyanızı ekleyin.

### Şirket Bilgileri

"Ayarlar" modülünden:
- Şirket adı
- Adres
- Telefon
- Vergi bilgileri

### Fiş Alt Yazısı

"Ayarlar" > "Yazıcı" > "Fiş Alt Yazısı"

## 📞 Destek

- 📧 Email: support@pos.com
- 📚 Dokümantasyon: README.md
- 🐛 Hata Bildirimi: GitHub Issues

## 🔄 Güncelleme

Yeni versiyon çıktığında:

```bash
git pull origin main
pip install -r requirements.txt --upgrade
python main.py
```

## ⚠️ Önemli Notlar

- ✅ Düzenli yedekleme yapın!
- ✅ Şifreleri değiştirin!
- ✅ Demo verileri silin!
- ✅ Lisans şartlarına uyun!

## 🎉 Başarılar!

Market POS sistemini kullandığınız için teşekkür ederiz!
