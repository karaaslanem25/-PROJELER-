# İstanbul Koordinasyon

**Hazırlayan Data ANALYTCS Emirhan KARAASLAN**

İstanbul’un 39 ilçesi için sivil olay kayıtları, çevresel göstergeler ve AFAD deprem verilerini bir araya getiren yerel Python prototipi.

## Başlatma

Python 3.9 veya üzeri gerekir. Ek paket gerekmez.

~~~powershell
py -3 server.py
~~~

Terminalde görünen Panel adresini tarayıcıda açın. Varsayılan port 8765 kullanılamazsa işletim sisteminden boş bir port istenir. Sunucu açık kalmalıdır. Ayrı masaüstü istemcisi için ikinci terminalde

~~~powershell
py -3 desktop.py
~~~

Masaüstündeki adres alanına terminaldeki panel adresini yazın. start-web.bat ve start-desktop.bat dosyaları da kullanılabilir.

## Özellikler

- 39 ilçe için yaklaşık merkez noktaları ve ilçe seçimi. Harita idari sınırları veya sokakları göstermez.
- Open-Meteo İstanbul merkez noktası hava ve hava kalitesi model değerleri.
- AFAD Deprem Dairesi bölgesel deprem kayıtları. En fazla son 100 kayıt alınır ve son 24 saat görünümü hesaplanır.
- Operatörün oluşturduğu olay bildirimleri, ilçe filtresi ve kapatma işlemi.
- Yerel SQLite kayıt defteri ve isteğe bağlı sesli bildirim. Sesi aç düğmesine basıldıktan sonra yeni yerel kayıt görüldüğünde ses çalar.
- Panel 5 saniyede bir yerel sunucuyu sorgular. Meteoroloji 300, hava kalitesi 900, AFAD 15 saniyede bir sorgulanır. Kaynakların kendi yayın sıklığı farklı olabilir.
- Kaynak hatasında son başarılı sorgu zamanı korunur. İlk bağlantıda veri yoksa gösterge boş kalır.

## Kaynaklar

- AFAD Deprem Dairesi https://deprem.afad.gov.tr/event-service
- Open-Meteo https://open-meteo.com/en/docs
- Open-Meteo hava kalitesi https://open-meteo.com/en/docs/air-quality-api

İnternet erişimi gereklidir. Sağlayıcıların kullanım koşullarını kurumsal veya ticari kullanımdan önce inceleyin.

## Kapsam

Bu paket kamera görüntüsü toplamaz, EDS sistemlerine bağlanmaz ve kişileri görüntülerinden sınıflandırmaz. Yalnızca yerel sivil koordinasyon prototipidir. Resmî acil durum uyarı sistemi değildir. Olay açıklamalarına kişisel bilgi yazmayın. Kayıtlar proje klasöründeki coordination.sqlite3 dosyasında tutulur.

## Test

~~~powershell
py -3 -m unittest -v
~~~

Testler geçici veritabanı ve taklit edilmiş kaynak yanıtları kullanır. Uygulamada örnek olay oluşturulmaz. Canlı kaynak erişimi internet bağlantılı çalıştırma ortamında doğrulanmalıdır.
