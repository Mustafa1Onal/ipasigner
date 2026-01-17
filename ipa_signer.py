#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IPA Dosya İmzalayıcı (PC/Windows için)
iOS uygulama dosyalarını (IPA) imzalamak için araç
"""

import os
import sys
import zipfile
import shutil
import json
import plistlib
import subprocess
from pathlib import Path
from typing import Optional, Tuple

class IPASigner:
    def __init__(self, ipa_path: str, output_path: str = None):
        """
        IPA İmzalayıcı sınıfı
        
        Args:
            ipa_path: İmzalanacak IPA dosyasının yolu
            output_path: Çıktı dosyasının yolu (None ise otomatik)
        """
        self.ipa_path = Path(ipa_path)
        if not self.ipa_path.exists():
            raise FileNotFoundError(f"IPA dosyası bulunamadı: {ipa_path}")
        
        if output_path:
            self.output_path = Path(output_path)
        else:
            self.output_path = self.ipa_path.parent / f"{self.ipa_path.stem}_signed.ipa"
        
        self.work_dir = Path(self.ipa_path.parent) / f"_{self.ipa_path.stem}_temp"
        self.app_path = None
        
    def extract_ipa(self) -> Path:
        """IPA dosyasını geçici dizine çıkarır"""
        print(f"[*] IPA dosyası çıkarılıyor: {self.ipa_path.name}")
        
        if self.work_dir.exists():
            shutil.rmtree(self.work_dir)
        self.work_dir.mkdir(parents=True, exist_ok=True)
        
        with zipfile.ZipFile(self.ipa_path, 'r') as zip_ref:
            zip_ref.extractall(self.work_dir)
        
        # Payload klasörü içindeki .app klasörünü bul
        payload_dir = self.work_dir / "Payload"
        if not payload_dir.exists():
            raise ValueError("IPA dosyası geçerli değil: Payload klasörü bulunamadı")
        
        app_dirs = [d for d in payload_dir.iterdir() if d.is_dir() and d.suffix == ".app"]
        if not app_dirs:
            raise ValueError("IPA dosyası geçerli değil: .app klasörü bulunamadı")
        
        self.app_path = app_dirs[0]
        print(f"[+] Uygulama bulundu: {self.app_path.name}")
        return self.app_path
    
    def read_info_plist(self) -> dict:
        """Info.plist dosyasını okur"""
        plist_path = self.app_path / "Info.plist"
        if not plist_path.exists():
            raise FileNotFoundError("Info.plist dosyası bulunamadı")
        
        with open(plist_path, 'rb') as f:
            return plistlib.load(f)
    
    def write_info_plist(self, plist_data: dict):
        """Info.plist dosyasını yazar"""
        plist_path = self.app_path / "Info.plist"
        with open(plist_path, 'wb') as f:
            plistlib.dump(plist_data, f)
    
    def replace_provisioning_profile(self, profile_path: str):
        """Embedded provisioning profile'ı değiştirir"""
        profile_path = Path(profile_path)
        if not profile_path.exists():
            raise FileNotFoundError(f"Provisioning profile bulunamadı: {profile_path}")
        
        embedded_profile = self.app_path / "embedded.mobileprovision"
        shutil.copy2(profile_path, embedded_profile)
        print(f"[+] Provisioning profile güncellendi: {profile_path.name}")
    
    def update_bundle_id(self, new_bundle_id: str):
        """Bundle ID'yi günceller"""
        plist_data = self.read_info_plist()
        old_bundle_id = plist_data.get("CFBundleIdentifier", "")
        plist_data["CFBundleIdentifier"] = new_bundle_id
        self.write_info_plist(plist_data)
        print(f"[+] Bundle ID güncellendi: {old_bundle_id} -> {new_bundle_id}")
    
    def update_display_name(self, new_name: str):
        """Uygulama adını günceller"""
        plist_data = self.read_info_plist()
        plist_data["CFBundleDisplayName"] = new_name
        self.write_info_plist(plist_data)
        print(f"[+] Uygulama adı güncellendi: {new_name}")
    
    def sign_with_codesign(self, certificate_name: str, entitlements_path: str = None) -> bool:
        """
        codesign ile imzalar (MacOS gerektirir)
        Windows'ta bu fonksiyon çalışmaz, alternatif yöntemler kullanılmalı
        """
        if sys.platform == "win32":
            print("[!] codesign MacOS'a özgüdür. Windows'ta kullanılamaz.")
            print("[*] Alternatif imzalama yöntemleri kullanın:")
            print("    1. Cloud signing servisleri (AppSigner, etc.)")
            print("    2. iOS App Signer (Mac gerektirir)")
            print("    3. Sideloadly gibi araçlar")
            return False
        
        # MacOS için codesign komutu
        sign_cmd = [
            "codesign",
            "--force",
            "--sign", certificate_name,
            "--entitlements", entitlements_path if entitlements_path else "",
            str(self.app_path)
        ]
        
        if not entitlements_path:
            sign_cmd = [c for c in sign_cmd if c]
        
        try:
            result = subprocess.run(sign_cmd, capture_output=True, text=True, check=True)
            print(f"[+] Uygulama imzalandı: {certificate_name}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"[!] İmzalama hatası: {e.stderr}")
            return False
    
    def repackage_ipa(self):
        """İmzalanmış uygulamayı IPA olarak paketler"""
        print(f"[*] IPA dosyası oluşturuluyor: {self.output_path.name}")
        
        if self.output_path.exists():
            self.output_path.unlink()
        
        with zipfile.ZipFile(self.output_path, 'w', zipfile.ZIP_DEFLATED) as zip_ref:
            for root, dirs, files in os.walk(self.work_dir):
                for file in files:
                    file_path = Path(root) / file
                    arcname = file_path.relative_to(self.work_dir)
                    zip_ref.write(file_path, arcname)
        
        print(f"[+] IPA dosyası oluşturuldu: {self.output_path}")
    
    def cleanup(self):
        """Geçici dosyaları temizler"""
        if self.work_dir.exists():
            shutil.rmtree(self.work_dir)
            print("[*] Geçici dosyalar temizlendi")
    
    def process(self, 
                profile_path: str = None,
                bundle_id: str = None,
                display_name: str = None,
                sign: bool = True):
        """
        Tam işlem akışı
        
        Args:
            profile_path: Provisioning profile yolu
            bundle_id: Yeni bundle ID (opsiyonel)
            display_name: Yeni uygulama adı (opsiyonel)
            sign: İmzalama yapılsın mı (Windows'ta False olmalı)
        """
        try:
            # IPA'yı çıkar
            self.extract_ipa()
            
            # Provisioning profile değiştir
            if profile_path:
                self.replace_provisioning_profile(profile_path)
            
            # Bundle ID güncelle
            if bundle_id:
                self.update_bundle_id(bundle_id)
            
            # Display name güncelle
            if display_name:
                self.update_display_name(display_name)
            
            # İmzala (Windows'ta çalışmaz)
            if sign and sys.platform != "win32":
                print("[!] İmzalama atlanıyor (Windows'ta codesign kullanılamaz)")
            
            # Yeniden paketle
            self.repackage_ipa()
            
            print(f"\n[✓] İşlem tamamlandı!")
            print(f"[✓] Çıktı dosyası: {self.output_path}")
            
        finally:
            # Geçici dosyaları temizle
            self.cleanup()


def main():
    """Ana fonksiyon - Komut satırı arayüzü"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="IPA Dosya İmzalayıcı - PC/Windows için",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Örnekler:
  # Sadece IPA'yı çıkar ve yeniden paketle
  python ipa_signer.py app.ipa
  
  # Provisioning profile ekle
  python ipa_signer.py app.ipa --profile profile.mobileprovision
  
  # Bundle ID ve ad değiştir
  python ipa_signer.py app.ipa --bundle-id com.example.newapp --display-name "Yeni Uygulama"
        """
    )
    
    parser.add_argument("ipa", help="İmzalanacak IPA dosyasının yolu")
    parser.add_argument("-o", "--output", help="Çıktı IPA dosyası yolu")
    parser.add_argument("-p", "--profile", help="Provisioning profile yolu (.mobileprovision)")
    parser.add_argument("-b", "--bundle-id", help="Yeni Bundle ID")
    parser.add_argument("-n", "--display-name", help="Yeni uygulama adı")
    
    args = parser.parse_args()
    
    try:
        signer = IPASigner(args.ipa, args.output)
        signer.process(
            profile_path=args.profile,
            bundle_id=args.bundle_id,
            display_name=args.display_name,
            sign=False  # Windows'ta imzalama yapılamaz
        )
    except Exception as e:
        print(f"[!] Hata: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
