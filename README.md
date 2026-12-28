# 4/7 — Four of Seven

**Her gün yapmak zorunda değilsin. Haftanın çoğunda yapman yeterli.**

4/7, küçük alışkanlıkları günlük kusursuzluk baskısından çıkarıp haftalık devamlılığa odaklayan, ücretsiz, açık kaynaklı bir kişisel takip uygulamasıdır.

> 🌐 **[4/7'yi aç ve kullan](https://cisey.github.io/4-7/)**
>
> İlk PWA pilotu yayında. Kaynak kodu MIT lisanslı; fiziksel Android cihazında kurulum ve kabul testi ayrıca bekliyor. APK değildir.

## Temel yöntem

- Bir alışkanlık için varsayılan hedef: haftanın yedi farklı gününden dördünde tamamlamak.
- Günlerin arka arkaya gelmesi gerekmez; yoğun veya nöbetli günler için esneklik sağlar.
- Hedefe ulaştığında haftayı başarılı say; yeni haftada günlük işaretler temizlenir, geçmiş korunur.
- Örneğin haftada dört gün 15 dakika dil çalışmak veya 30 dakika yürümek. Süreyi, alışkanlığı ve hedefi kişi seçer.

Haftada dört gün, 52 hafta boyunca tutturulursa yaklaşık 208 tekrar eder. Bu bir hesap örneğidir; kişisel sağlık veya öğrenme sonucu garantisi değildir.

## Ürün ilkeleri

- Android telefonlarda işlevsel, hızlı ve sade; düşük donanımlı cihazlar da düşünülür.
- Çevrimdışı, hesapsız, reklamsız, takip yazılımı ve ücretli servis olmadan.
- Kişisel alışkanlık verileri varsayılan olarak cihazda kalır.
- [Ortak tasarım standardı v1.0](https://github.com/cisey/cisey/blob/main/DESIGN_SYSTEM.md): açık/koyu tema, sistem yazı tipi, yuvarlatılmış kartlar, erişilebilir durumlar ve dokunmatik kullanıma uygun kontroller.
- Kısıtlayıcı günlük seri yerine haftalık hedef ve geçmiş; başaramadığı haftada suçlayıcı bir dil yok.
- İlk sürüm hedefi küçük tutulur; widget ve platform seçimi ayrı değerlendirilir.

## İlk pilotun özellikleri

| Özellik | Yaklaşım |
| --- | --- |
| Alışkanlıklar | Ekle, adlandır, birim/süreyi not et, arşivle |
| Haftalık görünüm | Yedi tarih kutusu, dokunarak tamamla veya yanlış işareti geri al |
| Hedef | Varsayılan 4/7; tercihen 1–7 gün arası seçilebilir |
| Başlangıç günü | Pazartesi veya pazar seçimi |
| İlerleme | 4/7 gibi net sayaç, başarılı haftalar ve haftalık geçmiş |
| Yedek | Yerel dışa/içe aktarma, doğrulama ve kayıp önleme |

Örnek alışkanlıklar kişiye göre değişir: okuma, yabancı dil, yürüyüş, yazma, egzersiz.

## İlham ve teşekkür

Bu fikir Burak Tamaç'ın **[4/7 yöntemi ile atomik alışkanlıklara tutunmak](https://btamac.substack.com/p/47-yontemi-ile-atomik-alskanlklara)** (27 Aralık 2026) yazısından ilham aldı. Yazarın haftalık esneklik yaklaşımını ve deneyimini paylaşmasına teşekkür ederiz.

Bu bağımsız proje, yazıda anlatılan yöntemi Android odaklı bir deneyime dönüştürmeyi araştırmaktadır. Kaynak yazının metni, görselleri veya Scriptable kodu bu depoya kopyalanmamıştır. Bu proje kaynak yazarın resmî uygulaması değildir; üçüncü taraf materyallerin hakları kendi sahiplerine aittir.

## Kullanım

1. [Uygulamayı aç](https://cisey.github.io/4-7/), **+ Alışkanlık** ile bir hedef ekle.
2. Yaptığın günleri işaretle; 4/7 varsayılan hedefi haftalık olarak takip et.
3. Telefonda tarayıcı menüsünden **Ana ekrana ekle** veya **Uygulamayı yükle** seçeneğini kullan. İlk yüklemeden sonra çevrimdışı çalışabilir.

Kayıtlar cihazındaki tarayıcıda kalır. Ayarlar ve yedek bölümünden JSON dosyanı saklayabilirsin.

## Yerel geliştirme

Depo klasöründe `python -m http.server 8080` çalıştır, tarayıcıda `http://localhost:8080/` adresini aç. HTTPS veya localhost gerekir; ilk başarılı yükleme çevrimdışı kurulumu hazırlar. Tarayıcı üzerinden ana ekrana eklenebilir; gerçek Android cihaz kurulumu ayrıca sınanmalıdır.

- Varsayılan 4/7, günler seçilebilir; ilk haftanın önceki günleri de işaretlenebilir. Gelecek tarihler kapalıdır.
- Başka hafta seç, tarihlerini düzenle. Hedef düzenlemesi sonraki hafta işler. Hafta başlangıcı farklı seçilirse geçmiş başarıların yeniden hesaplanması için açık onay gerekir.
- JSON yedek bu cihaza aittir, yüklemeden önce mevcut kayıtları indir. Arşiv, tarihleri saklar ve geri alınabilir.
- Hesap, sunucu, harici ağ isteği veya takip yok. Tarayıcı depolaması temizlenirse yedek gerekir.

## Doğrulama

İlk pilot için [otomatik testler](https://github.com/cisey/4-7/actions/runs/52311610845) başarılı: 14 model testi iki saat diliminde; 320, 390 ve 1366 px, açık/koyu tema, yedek ve çevrimdışı yeniden açma. Gerçek Android cihaz kurulumu ayrı bir kabul adımıdır.

## Lisans

Özgün uygulama kodu ve kendi varlıkları [MIT lisansı](LICENSE) kapsamındadır (© 2026 Cihan Kahveci). Bu lisans üçüncü tarafın yazısını, kodunu veya materyallerini kapsamaz; bunlar depoya kopyalanmamıştır.

## Belgeler

- [Yol haritası ve teknik kararlar](docs/ROADMAP.md)
- [Kısa araştırma ve kaynaklar](docs/RESEARCH.md)

---

**English summary:** 4/7 is a small, offline-first habit tracker. [Open the live app](https://cisey.github.io/4-7/). Reach a flexible weekly target (four distinct days by default), rather than requiring an unbroken daily streak. Android-friendly, no accounts, ads, paid services, or tracking. The MIT-licensed first PWA pilot is live on GitHub Pages; physical Android installation and device acceptance are still pending.
