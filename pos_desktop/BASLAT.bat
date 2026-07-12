@echo off
echo ========================================
echo Market POS Masaustu Uygulamasi
echo ========================================
echo.
echo Bagimliliklari kontrol ediliyor...
python -c "import PyQt6, sqlalchemy, werkzeug" 2>nul
if errorlevel 1 (
    echo.
    echo UYARI: Gerekli kutuphaneler yuklu degil!
    echo Yuklemek icin asagidaki komutu calistirin:
    echo    pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

echo.
echo Veritabani kontrol ediliyor...
if not exist "data\pos.db" (
    echo Veritabani bulunamadi, olusturuluyor...
    python init_db.py
    if errorlevel 1 (
        echo.
        echo HATA: Veritabani olusturulamadi!
        pause
        exit /b 1
    )
)

echo.
echo Uygulama baslatiliyor...
echo.
python main.py

pause
