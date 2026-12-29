# 4/7 — Four of Seven

**Her gün yapmak zorunda değilsin. Haftanın çoğunda yapman yeterli.**

4/7, küçük alışkanlıkları günlük kusursuzluk baskısından çıkarıp haftalık devamlılığa odaklayan, ücretsiz, açık kaynaklı bir kişisel takip uygulamasıdır.

> 🌐 **[4/7'yi aç ve kullan](https://cisey.github.io/4-7/)** · [Diğer projeler](https://cisey.github.io/) · [APK sürümleri ve yayın notları](https://github.com/cisey/4-7/releases)
>
> 📱 **[Güncel Android 0.7.4 pilot APK indir](https://github.com/cisey/4-7/releases/download/v0.7.4-pilot/4-7-android-0.7.4-pilot-9645103.apk)** · [Sürüm notları, SHA-256 ve ekran görüntüleri](https://github.com/cisey/4-7/releases/tag/v0.7.4-pilot). API35 emülatöründe doğrulandı; 29 Aralık 2026 fiziksel telefonda doğrudan widget işaretleme olumlu. Bu bir ön sürümdür.
>
> [Önceki 0.6.0 pilot](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot) — fiziksel telefon geri bildirimi olumlu, kaynak ana dalda. **Yeni pilotu kurmadan önce JSON yedek al; farklı imza varsa eski APK'yı kaldırman gerekir.**

## Ekran görüntüleri

**Web uygulaması:** Haftalık (açık/koyu), aylık ve yıllık görünümler. [Canlı kullan](https://cisey.github.io/4-7/).

<p>
  <img src="docs/screenshots/web-haftalik-acik.png" width="200" alt="Web, haftalık açık tema">
  <img src="docs/screenshots/web-haftalik-koyu.png" width="200" alt="Web, haftalık koyu tema">
  <img src="docs/screenshots/web-aylik.png" width="200" alt="Web, aylık görünüm">
  <img src="docs/screenshots/web-yillik.png" width="200" alt="Web, yıllık görünüm">
</p>

**Android 0.7.4 pilot:** Widget üzerinde doğrudan işaretleme, iki widget aynı anda güncellenirken ve Mercan tema. Gerçek Android AppWidgetHost test ekranlarıdır; fiziksel telefon resmi değildir.

<p>
  <img src="docs/screenshots/android-074-iki-widget.png" width="200" alt="Android 0.7.4, iki widget anında güncellenir">
  <img src="docs/screenshots/android-074-bugun.png" width="200" alt="Android 0.7.4, Mercan tema, bugün doğrudan işaretlendi">
  <img src="docs/screenshots/android-074-gecmis.png" width="200" alt="Android 0.7.4, geçmiş işareti geri al ve farklı satırı işaretle">
</p>

Görseller otomatik Chromium/API35 testlerinde yapay alışkanlık verileriyle çekilmiştir. [Görsel kaynakları ve kanıtlar](docs/screenshots/README.md).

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
- İlk sürüm hedefi küçük tutulur; Android kabuğu ve doğrudan işaretlenebilir ana ekran widget'ı ayrı pilot olarak geliştirilir.

## Yayındaki PWA pilotunun özellikleri

| Özellik | Yaklaşım |
| --- | --- |
| Alışkanlıklar | Ekle, adlandır, birim/süreyi not et, arşivle |
| Haftalık, aylık ve yıllık görünüm | Haftalar arasında serbest gezinme; aylık işaretler, yıllık hedef haftaları ve ayrıntılar |
| Hedef | 1–7 gün; bu hafta hemen veya gelecek hafta için düzenle, geçmiş ve sonraki planları koru |
| Başlangıç günü | Pazartesi veya pazar seçimi |
| İlerleme | 4/7 gibi net sayaç, hedefe göre ince doluluk çubuğu, başarılı haftalar ve haftalık geçmiş |
| Gün işaretleri | İlk hedef haftasından itibaren unutulan geçmiş günler; gelecek günler kapalı |
| Duraklatma | Mevcut hedef haftasını duraklat veya sürdür, işaretleri koru |
| Yedek | Yerel dışa/içe aktar; mevcut/yedek karşılaştırması ve indirme isteği zamanı (tarayıcı indirmeyi gerçekten kaydetti mi doğrulanamaz) |

Örnek alışkanlıklar kişiye göre değişir: okuma, yabancı dil, yürüyüş, yazma, egzersiz.

Web/PWA ve Android ortak model/JSON v2 kullanır (v1 yedekleri de okunabilir); otomatik eşitleme veya Android'e özgü widget, SAF ve başlatıcı ayarları web'de yoktur. Yayındaki Android APK ayrı, sabit kaynaklı ön sürümdür.

## İlham ve teşekkür

Bu fikir Burak Tamaç'ın **[4/7 yöntemi ile atomik alışkanlıklara tutunmak](https://btamac.substack.com/p/47-yontemi-ile-atomik-alskanlklara)** (27 Aralık 2026) yazısından ilham aldı. Yazarın haftalık esneklik yaklaşımını ve deneyimini paylaşmasına teşekkür ederiz.

Bu bağımsız proje, yazıda anlatılan yöntemi Android odaklı bir deneyime dönüştürmeyi araştırmaktadır. Kaynak yazının metni, görselleri veya Scriptable kodu bu depoya kopyalanmamıştır. Bu proje kaynak yazarın resmî uygulaması değildir; üçüncü taraf materyallerin hakları kendi sahiplerine aittir.

## Kullanım

1. [Uygulamayı aç](https://cisey.github.io/4-7/), **+ Alışkanlık** ile bir hedef ekle.
2. Yaptığın günleri işaretle; 4/7 varsayılan hedefi haftalık olarak takip et.
3. Telefonda tarayıcı menüsünden **Ana ekrana ekle** veya **Uygulamayı yükle** seçeneğini kullan. İlk yüklemeden sonra çevrimdışı çalışabilir.

Kayıtlar cihazındaki tarayıcıda kalır. Ayarlar ve yedek bölümünden JSON dosyanı saklayabilirsin.

## Android 0.7.4 güncel pilotu

[0.7.4 ön sürümü](https://github.com/cisey/4-7/releases/tag/v0.7.4-pilot) Android 7+ (API 24) içindir. Bugünün ve takip edilen geçmiş günlerin kutularına dokunarak uygulamayı açmadan işaretle veya geri al. Gelecek ve takip öncesi kutuları hiçbir işlem yapmaz. Tüm widget'lar ve sayaçlar anında güncellenir; kayıtlar cihazda saklanır ve uygulama açıldığında mevcut kayıtlara eşitlenir. 0.7.3 kısa kutuları, Mercan tema, ilerleme çubukları ve JSON yedek biçimi korunur.

**Doğrulama:** [API35 emülatörü](https://github.com/cisey/4-7/actions/runs/52603190098) ve [36 model testi + Chromium](https://github.com/cisey/4-7/actions/runs/52603190239) başarılı. Fiziksel telefonda doğrudan widget işaretleme 29 Aralık 2026'da olumlu doğrulandı; diğer işlevler için emülatör kapsamı geçerlidir. [PR #18](https://github.com/cisey/4-7/pull/18) pilot dalına birleştirildi. APK sabit kaynak `96451039da0c8a6e94148589eae96a01fae98dac`, 92.959 bayt; SHA-256 `68e1a4b728bb02788e8038ac133c3320e1911685febc3a65904f0ebf70465ec8`. Web ana dalı korunur. [Test edilen Android kaynak ve derleme ayrıntıları](https://github.com/cisey/4-7/blob/v0.7.4-pilot/android/README.md).

## Android önceki 0.7.2 pilotu

Önceki [ön sürüm](https://github.com/cisey/4-7/releases/tag/v0.7.2-pilot) (APK 88.863 bayt) Android 7+ içindir. İnce hedef doluluk çubuğu uygulama ve widget'ta; üçten fazla alışkanlık için boyuta göre satırlar, Mercan tema, geçmiş gün düzeltme ve bu hafta/gelecek hafta hedef seçimi. Android API35 emülatöründe [CI](https://github.com/cisey/4-7/actions/runs/52585594501) başarılı; fiziksel telefon geri bildirimi widget görünümüyle sınırlı kaldı. [PR #13](https://github.com/cisey/4-7/pull/13) açık ve ana dala birleştirilmemiştir. SHA-256 `5f529d3f2fac4c0224e6b2a3760570f9f0bc06089b51733e9c401c1b2a71e7ff`.

## Android önceki pilot (0.6.0-pilot)
Android 7+ (API 24), güncel WebView gerekli. APK ücretsiz, çevrimdışı, hesap/reklam/ağ ve ek izin yok; uygulama kayıtları yerelde kalır. Web ile otomatik eşitleme yok.

- Haftalık kompakt matris: gün/tarih başlıkları bir kere, alışkanlık başına isim ve gerçekleşen/hedef üstte, yedi doğrudan işaretleme alanı altta. 320/390 CSS pikselde 44×48 hedef; uzun adlar erişilebilir, ayrıntıda not, kalan ve başarılı haftalar, hedef, duraklatma ve arşiv bulunur.
- Haftalık/aylık/yıllık gezinme; kayıt öncesi ve gelecekteki dönemler tarafsız, Bugün güncel döneme döndürür.
- Ana ekran widget'ı: bir widget'ta 1–3 aktif alışkanlık, bağımsız seçim, ayrık yuvarlak gün kutuları, kısa adlara ayrılan dar sütun, uygun yükseklik. Salt okunur; ilgili satır uygulamayı açar. Eski görüntü geçersizleşir, çok küçük yükseklikte +N ile ek satır belirtilir.
- JSON yedek biçimi 2, biçim 1 kayıpsız okunur; eski v1 PWA, v2 dosyasını açamaz. Son başarılı kayıt tarihi ve gerçek APK sürümü Ayarlar ve yedek'te görünür.
- Pilot APK imzası her CI derlemesinde geçicidir. Farklı imzalı pilot yüklemeden önce önceki kurulum kaldırılmalıdır; normal kayıtların korunması isteniyorsa önce JSON yedek alın. Kalıcı imza ve mağaza yayını ayrıca kararlaştırılır.

[Android derleme ve kullanım ayrıntıları](android/README.md) · [Değişiklik günlüğü](docs/CHANGELOG.md) · [0.6 pilot PR](https://github.com/cisey/4-7/pull/9) · [APK ve SHA-256](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot)

## Yerel geliştirme

Depo klasöründe `python -m http.server 8080` çalıştır, tarayıcıda `http://localhost:8080/` adresini aç. HTTPS veya localhost gerekir; ilk başarılı yükleme çevrimdışı kurulumu hazırlar. Tarayıcı üzerinden ana ekrana eklenebilir; gerçek Android cihaz kurulumu ayrıca sınanmalıdır.

- Varsayılan 4/7, günler seçilebilir; ilk haftanın önceki günleri de işaretlenebilir. Gelecek tarihler kapalıdır.
- Başka hafta seç, tarihlerini düzenle. Hedef düzenlemesinde bu hafta veya gelecek haftayı seç. Hafta başlangıcı farklı seçilirse geçmiş başarıların yeniden hesaplanması için açık onay gerekir.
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

**English summary:** 4/7 is a small, offline-first habit tracker. [Open the live app](https://cisey.github.io/4-7/). Reach a flexible weekly target (four distinct days by default), rather than requiring an unbroken daily streak. Android-friendly, no accounts, ads, paid services, or tracking. The MIT-licensed PWA is live on GitHub Pages. [Download the current Android 0.7.4 pilot](https://github.com/cisey/4-7/releases/tag/v0.7.4-pilot), verified in an Android API35 emulator. Direct widget day marking was confirmed on a physical phone. Other functions are covered by the automated tests. This is a pre-release, not a store release.
