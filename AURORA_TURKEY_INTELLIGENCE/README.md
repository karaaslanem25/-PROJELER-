# AURORA TURKEY INTELLIGENCE
### Türkiye Odaklı Çok Alanlı Gerçek Veri Analiz Platformu

**Prepared by: Data ANALYST Emirhan KARAASLAN**

AURORA; Türkiye'ye ilişkin ekonomi, nüfus, eğitim, tarım, istihdam, dijitalleşme ve çevre göstergelerini kamuya açık veri kaynakları üzerinden incelemek için hazırlanmış modüler bir Python projesidir.

## Gerçek veri nasıl geliyor?
- **World Bank Indicators API:** Projede çalışan, ücretsiz ve anahtarsız API bağlantısı bulunur. Ülke kodu `TUR` ile Türkiye'nin yıllık göstergelerini çeker.
- **TÜİK:** Veri Portalı; nüfus, fiyatlar, istihdam, tarım ve bölgesel tablolar. Resmî dosyaları indirip Dosya Analizi sekmesine yükleyebilirsin.
- **TCMB EVDS:** Ekonomik ve finansal zaman serileri. EVDS portalından güncel servis dokümanı ve erişim koşullarını kontrol ederek entegrasyon eklenebilir.
- **YÖK / MEB / AFAD / USOM / BTK / İŞKUR / Tarım ve Orman / UAB:** Resmî yayın ve veri portalları; indirilen tablolar dosya analiz modülünden işlenebilir.

> Önemli: Her kurumun açık ve kararlı bir API sunduğu varsayılmaz. Gerçek zamanlı olmayan yıllık veriler gerçek zamanlı gibi sunulmaz. İl düzeyinde değerler kaynak dosyada bulunmuyorsa uydurulmaz.

## Modüller
1. Türkiye göstergeleri: API üzerinden gerçek veri çekme.
2. Zaman serisi grafikleri: seçilen göstergenin yıllık değişimi.
3. Dosya analizi: TÜİK, YÖK, MEB ve diğer kurumların CSV/XLSX dosyaları.
4. Veri kalitesi: eksik değer ve tekrar profili.
5. SQLite: veri saklama.
6. Resmî kaynak kataloğu: kurum, alan, URL ve erişim notları.
7. CSV dışa aktarma.

## Kurulum – Windows PowerShell
Proje klasöründe terminal aç. PowerShell aktivasyonu zorunlu değildir.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Tarayıcıda `http://localhost:8501` açılır.

## Kaynaklar
- World Bank Türkiye: https://data.worldbank.org/country/turkiye
- World Bank API: https://api.worldbank.org/v2/country/TUR/indicator/SP.POP.TOTL?format=json
- TÜİK Veri Portalı: https://veriportali.tuik.gov.tr/
- TÜİK kullanım kılavuzu: https://veriportali.tuik.gov.tr/tr/manual
- TCMB EVDS3: https://evds3.tcmb.gov.tr/
- YÖK: https://istatistik.yok.gov.tr/
- MEB: https://sgb.meb.gov.tr/www/resmi-istatistikler/icerik/64
- Tarım ve Orman Bakanlığı: https://www.tarimorman.gov.tr/
- USOM: https://www.usom.gov.tr/
- BTK: https://www.btk.gov.tr/
- AFAD: https://www.afad.gov.tr/
- Ulaştırma ve Altyapı Bakanlığı: https://www.uab.gov.tr/
- İŞKUR: https://www.iskur.gov.tr/
- Türkiye Açık Veri Portalı: https://acikveri.gov.tr/

## İlk çalıştırma
1. Bağımlılıkları yükle.
2. `streamlit run app.py` komutunu çalıştır.
3. Türkiye Göstergeleri sekmesinde göstergeleri seç.
4. “Gerçek Türkiye verilerini getir” butonuna bas.
5. İstersen TÜİK veya diğer kurumlardan indirdiğin CSV/XLSX dosyasını Dosya Analizi sekmesinden yükle.

## GitHub
`.env`, veritabanı ve kişisel dosyalar GitHub'a gönderilmez. API anahtarlarını paylaşma.

```powershell
git init
git add .
git commit -m "AURORA Turkey Intelligence v3"
git branch -M main
git remote add origin https://github.com/USERNAME/AURORA_TURKEY_INTELLIGENCE.git
git push -u origin main
```

## Sınırlar ve sorumlu kullanım
- World Bank verileri yıllık olabilir; en yeni yılın boş olması veri yayımlama gecikmesinden kaynaklanabilir.
- TÜİK ve kurum dosyalarında referans dönemi, tanım ve birim kontrol edilmelidir.
- Ulusal göstergeler doğrudan il bazına indirgenemez.
- Siber güvenlik alanı kamuya açık savunma duyuruları içindir; operasyonel saldırı hedefleme veya canlı saldırı lokasyonu sunmaz.
- Bu proje ilgili kamu kurumları tarafından onaylanmış resmî bir ürün değildir.
