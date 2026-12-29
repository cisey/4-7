# 4/7 — Four of Seven

**Her gün yapmak zorunda değilsin. Haftanın çoğunda yapman yeterli.**

4/7, küçük alışkanlıkları günlük kusursuzluk baskısından çıkarıp haftalık devamlılığa odaklayan, ücretsiz, açık kaynaklı bir kişisel takip uygulamasıdır.

> 🌐 **[4/7'yi aç ve kullan](https://cisey.github.io/4-7/)**
>
> 📱 **[Android 0.6.0-pilot APK indir](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot)** — 29 Aralık 2026; fiziksel telefon geri bildirimi olumlu, kaynak ana dalda. Pilot ön sürümdür, mağaza sürümü değildir.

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
- İlk sürüm hedefi küçük tutulur; Android kabuğu ve salt okunur widget ayrı pilot olarak geliştirilir.

## Yayındaki PWA pilotunun özellikleri

| Özellik | Yaklaşım |
| --- | --- |
| Alışkanlıklar | Ekle, adlandır, birim/süreyi not et, arşivle |
| Haftalık görünüm | Yedi tarih kutusu, dokunarak tamamla veya yanlış işareti geri al |
| Hedef | Varsayılan 4/7; tercihen 1–7 gün arası seçilebilir |
| Başlangıç günü | Pazartesi veya pazar seçimi |
| İlerleme | 4/7 gibi net sayaç, hedefe göre ince doluluk çubuğu, başarılı haftalar ve haftalık geçmiş |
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

## Android 0.7.4 pilot adayı

Widget'ta bugünü veya takip edilen geçmiş günü doğrudan işaretle/geri al; gelecek tarihe dokunmak işlem yapmaz. Sayaçlar ve widget'lar uygulama açılmadan güncellenir, işaretler cihazda saklanır ve uygulama açılınca mevcut kayıtlarla eşitlenir. 0.7.3 görsel ölçüleri ve JSON yedek biçimi korunur. Fiziksel telefon kabulü beklenir.

## Android 0.7.3 pilot adayı

Widget gün kutularının yüksekliği mevcut genişliğe göre sınırlanır; satır dokunma alanı ve tüm alışkanlık/ilerleme verileri korunur. Fiziksel telefon kabulü beklenir.

## Android pilotu (0.6.0-pilot)
Android 7+ (API 24), güncel WebView gerekli. APK ücretsiz, çevrimdışı, hesap/reklam/ağ ve ek izin yok; uygulama kayıtları yerelde kalır. Web ile otomatik eşitleme yok.

- Haftalık kompakt matris: gün/tarih başlıkları bir kere, alışkanlık başına isim ve gerçekleşen/hedef üstte, yedi doğrudan işaretleme alanı altta. 320/390 CSS pikselde 44×48 hedef; uzun adlar erişilebilir, ayrıntıda not, kalan ve başarılı haftalar, hedef, duraklatma ve arşiv bulunur.
- Haftalık/aylık/yıllık gezinme; kayıt öncesi ve gelecekteki dönemler tarafsız, Bugün güncel döneme döndürür.
- Ana ekran widget'ı: bir widget'ta 1–3 aktif alışkanlık, bağımsız seçim, ayrık yuvarlak gün kutuları, kısa adlara ayrılan dar sütun, uygun yükseklik. Salt okunur; ilgili satır uygulamayı açar. Eski görüntü geçersizleşir, çok küçük yükseklikte +N ile ek satır belirtilir.
- JSON yedek biçimi 2, biçim 1 kayıpsız okunur; eski v1 PWA, v2 dosyasını açamaz. Son başarılı kayıt tarihi ve gerçek APK sürümü Ayarlar ve yedek'te görünür.
- Pilot APK imzası her CI derlemesinde geçicidir. Farklı imzalı pilot yüklemeden önce önceki kurulum kaldırılmalıdır; normal kayıtların korunması isteniyorsa önce JSON yedek alın. Kalıcı imza ve mağaza yayını ayrıca kararlaştırılır.

[Android derleme ve kullanım ayrıntıları](android/README.md) · [Değişiklik günlüğü](docs/CHANGELOG.md) · [0.6 pilot PR](https://github.com/cisey/4-7/pull/9) · [APK ve SHA-256](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot)

## Android 0.7 adayı (yayınlanmadı)

- Unutulan geçmiş günleri ilk hedef haftasından bugüne kadar işaretle veya geri al; geleceği işaretleme.
- Widget yüksekliğine göre üçten fazla alışkanlık göster; otomatik/elle seçim ve +N taşma bilgisi, bağımsız Mercan tema.
- [Gerçek kullanım senaryoları ve telefon kabul listesi](docs/USAGE_SCENARIOS.md).

## Yerel geliştirme

Depo klasöründe `python -m http.server 8080` çalıştır, tarayıcıda `http://localhost:8080/` adresini aç. HTTPS veya localhost gerekir; ilk başarılı yükleme çevrimdışı kurulumu hazırlar. Tarayıcı üzerinden ana ekrana eklenebilir; gerçek Android cihaz kurulumu ayrıca sınanmalıdır.

- Varsayılan 4/7, günler seçilebilir; ilk haftanın önceki günleri de işaretlenebilir. Gelecek tarihler kapalıdır.
- Başka hafta seç, tarihlerini düzenle. Hedef düzenlemesi sonraki hafta işler. Hafta başlangıcı farklı seçilirse geçmiş başarıların yeniden hesaplanması için açık onay gerekir.
- JSON yedek bu cihaza aittir, yüklemeden önce mevcut kayıtları indir. Arşiv, tarihleri saklar ve geri alınabilir.
- Hesap, sunucu, harici ağ isteği veya takip yok. Tarayıcı depolaması temizlenirse yedek gerekir.

## Doğrulama

İlk pilot için [otomatik testler](https://github.com/cisey/4-7/actions/runs/52311610845) başarılı: 14 model testi iki saat diliminde; 320, 390 ve 1366 px, açık/koyu tema, yedek ve çevrimdışı yeniden açma. Android 0.5 adayında [CI](https://github.com/cisey/4-7/actions/runs/52387405247) gerçek API35 emülatöründe başarılı oldu; kullanıcı fiziksel telefonda denedi ve daha kompakt tasarım istedi. 0.6 sürümünün 30 model testi iki saat diliminde, 320/390 tarayıcı kontrolleri [başarılı](https://github.com/cisey/4-7/actions/runs/52394146813); [API35 emülatör testleri](https://github.com/cisey/4-7/actions/runs/52394146740) başarılı. Fiziksel telefonda kompakt görünüm, iki tema, widget ve tarih okları olumlu doğrulandı. [PR #10](https://github.com/cisey/4-7/pull/10) ile ana dala birleştirildi; test edilen APK [ön sürüm olarak yayınlandı](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot).

## Lisans

Özgün uygulama kodu ve kendi varlıkları [MIT lisansı](LICENSE) kapsamındadır (© 2026 Cihan Kahveci). Bu lisans üçüncü tarafın yazısını, kodunu veya materyallerini kapsamaz; bunlar depoya kopyalanmamıştır.

## Belgeler

- [Yol haritası ve teknik kararlar](docs/ROADMAP.md)
- [Kısa araştırma ve kaynaklar](docs/RESEARCH.md)
- [Değişiklik günlüğü](docs/CHANGELOG.md)

---

**English summary:** 4/7 is a small, offline-first habit tracker. [Open the live app](https://cisey.github.io/4-7/). Reach a flexible weekly target (four distinct days by default), rather than requiring an unbroken daily streak. Android-friendly, no accounts, ads, paid services, or tracking. The MIT-licensed PWA is live on GitHub Pages. Android 0.6 was accepted for a pilot release after physical phone feedback. [Download the tested APK](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot); it is a pre-release, not a store release.

**0.7 ek kullanıcı kabulü:** widget ayar ekranı sistem çubukları/çentikten güvenli boşluk alır; uygulamanın açık/koyu paleti ve yerel onay kutuları korunur. Güncel olmayan widget yapılandırması eski seçime yazamaz. Yedek yükleme mevcut/gelen alışkanlık sayısı ve son işaret tarihini karşılaştırır; oluşturulma tarihi varsayılmaz. SAF dönüşünde yazma işlemi kesilmişse yeni yedek gerektiği bildirilir; başarılı yedek tarihi değiştirilmez. Yıllık görünümde dokunmatik açılan, salt-okunur hafta ayrıntıları bulunur.

**0.7.1 pilot:** Alışkanlığı düzenlerken **Bu haftadan itibaren** (varsayılan) veya **Gelecek haftadan itibaren** seçilebilir. İlk seçenekte mevcut haftanın hedefi hemen güncellenir (widget dahil); geçmiş haftaların tarihleri, hedefleri, işaretleri ve açıkça planlanmış sonraki hedefler değişmez. İkinci seçenek bugünkü hedefi korur. JSON şeması değişmedi. Android versionCode 8; önceki geçici CI anahtarı kayıtlı olmadığından yeni pilot farklı imza taşır, mevcut veri için doğrulanmış JSON yedeği gerekir. Fiziksel telefon kabulü beklenir.
