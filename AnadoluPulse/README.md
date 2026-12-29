# Anadolu Pulse

**Hazırlayan Data ANALYTCS Emirhan KARAASLAN**

Türkiye odaklı, açık çevresel verileri bir araya getiren Python analitik platformu. Web paneli, masaüstü istemcisi ve düzenlenebilir PowerPoint sunumu içerir.

## Neler çalışır?

- Open-Meteo üzerinden altı şehir için güncel model sıcaklığı, nem, yağış ve rüzgâr alınır. Web panelinde sıcaklık karşılaştırması ve seçilen şehir için 24 saatlik tahmin eğrisi bulunur.
- USGS kataloğundan tanımlı coğrafi dikdörtgende son 24 saatin deprem kayıtları alınır. Bu alan Türkiye sınırlarıyla birebir örtüşmez. En fazla 2.000 kayıt sayılır ve tabloda en son 30 kayıt gösterilir.
- Kaynak sorguları 90 saniyelik önbellekle yapılır. Web ve masaüstü yaklaşık iki dakikada bir yeniler. Kaynak hatasında önceki veri varsa zamanıyla gösterilir. Önceki veri yoksa boş durum gösterilir.
- Sayfa açılışları SQLite içinde tutulur. Anlık açık oturum, son 90 saniyede sinyal gönderen panel sekmelerinin sayısıdır. Bu sayı tekil kişi sayısı değildir. Toplam açılışlara yenilemeler ve otomatik ziyaretler de dahil olabilir.
- Masaüstü istemcisi Tkinter ile web sunucusunun verisini gösterir. Ayrı sunucu adresi girilebilir.

## Windows üzerinde çalıştırma

Python 3.9 veya üzeri kurulu olmalıdır. İnternet bağlantısı kaynak sorguları için gereklidir.

~~~powershell
py -3 -m pip install -r requirements.txt
py -3 app.py
~~~

Tarayıcıda http://127.0.0.1:8000 adresini açın. Ayrı bir terminalde:

~~~powershell
py -3 desktop.py
~~~

Kurulumdan sonra start-web.bat ve start-desktop.bat dosyaları da kullanılabilir. Masaüstü uygulaması bir Python uygulamasıdır, bağımsız EXE olarak paketlenmemiştir.

## İnternette yayınlama

Bu paket tek başına herkese açık bir internet sitesi oluşturmaz. Kalıcı erişim için bir barındırma hesabı, sürekli çalışan uygulama ve tercihen alan adı gerekir. Ücretler ve sağlayıcı seçimi yayın sahibine aittir.

1. Paketi Python web uygulaması çalıştırabilen bir barındırma hizmetine yükleyin.
2. Bağımlılıkları requirements.txt üzerinden kurun. Başlatma komutu Procfile içinde yer alır. Hizmetiniz farklı bir port veriyorsa waitress komutundaki 8000 değerini o porta göre değiştirin.
3. SQLite dosyasının bulunduğu dizin için kalıcı disk sağlayın. Bu sürüm tek uygulama örneği için tasarlanmıştır. Birden fazla sunucu için ortak veri deposu ve ortak önbellek gerekir.
4. Alan adını hizmete bağlayın. PUBLIC_BASE_URL ortam değişkenine herkese açık tam adresi yazın. Örnek biçim https://alanadiniz.com şeklindedir. Bu değer sitemap.xml ve robots.txt için kullanılır.
5. Google Search Console üzerinden alan adı sahipliğini doğrulayın, sitemap.xml dosyasını gönderin ve dizine eklenme durumunu izleyin. Google görünürlüğü, sıralama ve kalıcılık garanti edilemez. Google’ın tarama ve dizine ekleme kararı kendisine aittir.

## Doğrulama

~~~powershell
py -3 -m unittest -v
~~~

Testler sayfaları, sayaçları ve kaynak hatası davranışını kontrol eder. Kaynak hatası testi yalnızca test sırasında taklit edilmiş hata kullanır. Uygulama gerçek veri yerine üretilmiş örnek değer göstermez. Canlı kaynaklara erişim dağıtım ortamında ayrıca doğrulanmalıdır.

## Kapsam

Platform genel çevresel farkındalık, afet hazırlığı ve sağlıkta çevresel değerlendirme için bir başlangıçtır. Askeri ve emniyet kurumları açısından yalnızca genel çevresel bilgi ve sivil koordinasyon bağlamı hedeflenir. Kişisel sağlık verisi, kurum içi kayıtlar ve resmi acil durum uyarısı içermez. Kurumsal kullanım için ihtiyaçlar ve veri izinleri kurumlarla ayrıca değerlendirilmelidir.

Bu çalışmanın Türkiye’de ilk veya benzersiz olduğu doğrulanmamıştır. Özgün değer önerisi, kaynak zamanlarını, analitik görünümü ve iki istemciyi aynı açık veri akışında birleştirmesidir.

## Kaynaklar

- Open-Meteo dokümantasyonu https://open-meteo.com/en/docs
- USGS deprem API https://earthquake.usgs.gov/fdsnws/event/1/
- Google dizine ekleme açıklaması https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl

Veri sağlayıcılarının kullanım ve ticari kullanım koşullarını yayın öncesinde inceleyin.
