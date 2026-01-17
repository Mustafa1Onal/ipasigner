# IPA Dosya İmzalayıcı (PC/Windows)

iOS uygulama dosyalarını (IPA) PC/Windows üzerinde hazırlama ve düzenleme aracı.

## Özellikler

- ✅ IPA dosyalarını çıkarma ve yeniden paketleme
- ✅ Provisioning profile değiştirme
- ✅ Bundle ID güncelleme
- ✅ Uygulama adı güncelleme
- ✅ Windows/PC uyumlu

## Gereksinimler

- Python 3.6 veya üzeri
- Standard Python kütüphaneleri (zipfile, plistlib, shutil)

## Kurulum

```bash
# Python'un yüklü olduğundan emin olun
python --version

# Ekstra kurulum gerekmez, standart kütüphaneler kullanılır
```

## Kullanım

### Temel Kullanım

```bash
# IPA dosyasını çıkar ve yeniden paketle
python ipa_signer.py app.ipa
```

### Provisioning Profile Ekleme

```bash
python ipa_signer.py app.ipa --profile profile.mobileprovision
```

### Bundle ID Değiştirme

```bash
python ipa_signer.py app.ipa --bundle-id com.example.newapp
```

### Uygulama Adı Değiştirme

```bash
python ipa_signer.py app.ipa --display-name "Yeni Uygulama"
```

### Tüm Özellikler

```bash
python ipa_signer.py app.ipa \
    --profile profile.mobileprovision \
    --bundle-id com.example.newapp \
    --display-name "Yeni Uygulama" \
    --output signed_app.ipa
```

## Önemli Notlar

⚠️ **Windows'ta Gerçek Kod İmzalama**

Bu araç Windows'ta çalışır, ancak gerçek kod imzalama (codesign) işlemi macOS'a özgüdür. Windows'ta:

1. **IPA'yı hazırlayabilirsiniz** (provisioning profile ekleme, bundle ID değiştirme)
2. **Gerçek imzalama için bir Mac veya cloud signing servisi gereklidir**

### Windows'ta İmzalama Alternatifleri

1. **Cloud Signing Servisleri:**
   - AppSigner (online)
   - iOS App Signer (web-based)

2. **Sideloading Araçları:**
   - Sideloadly
   - AltStore
   - 3uTools

3. **Mac Gerektiren Araçlar:**
   - iOS App Signer (Mac uygulaması)
   - Xcode Command Line Tools

## Python Kodu İçinde Kullanım

```python
from ipa_signer import IPASigner

# İmzalayıcı oluştur
signer = IPASigner("app.ipa", "signed_app.ipa")

# İşlemi gerçekleştir
signer.process(
    profile_path="profile.mobileprovision",
    bundle_id="com.example.newapp",
    display_name="Yeni Uygulama"
)
```

## Hata Ayıklama

### IPA dosyası bulunamadı
- Dosya yolunun doğru olduğundan emin olun
- Dosya adında Türkçe karakter olmamalı

### Provisioning profile bulunamadı
- `.mobileprovision` uzantılı dosyayı kontrol edin
- Dosya yolunun doğru olduğundan emin olun

### Bundle ID hatası
- Bundle ID formatı: `com.example.appname`
- Nokta ile ayrılmış format kullanın

## Lisans

Bu araç eğitim amaçlıdır. Ticari kullanım için Apple Developer lisansı gereklidir.
