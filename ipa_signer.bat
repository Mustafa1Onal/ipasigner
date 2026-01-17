@echo off
chcp 65001 >nul
REM IPA Dosya İmzalayıcı - Windows Batch Dosyası

if "%~1"=="" (
    echo.
    echo IPA Dosya İmzalayıcı
    echo ====================
    echo.
    echo Kullanım: ipa_signer.bat ^<ipa_dosyası^> [seçenekler]
    echo.
    echo Seçenekler:
    echo   -p, --profile ^<dosya^>     Provisioning profile yolu
    echo   -b, --bundle-id ^<id^>      Yeni Bundle ID
    echo   -n, --display-name ^<isim^> Yeni uygulama adı
    echo   -o, --output ^<dosya^>      Çıktı dosyası
    echo.
    echo Örnek:
    echo   ipa_signer.bat app.ipa --profile profile.mobileprovision
    echo.
    exit /b 1
)

python ipa_signer.py %*
if errorlevel 1 (
    echo.
    echo Hata oluştu!
    pause
    exit /b 1
)
