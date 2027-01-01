# 4/7 — Four of Seven

**Dil / Language:** [Türkçe](#tr) | [English](#en)

---

<a id="tr"></a>

## Türkçe

**Her gün yapmak zorunda değilsin. Haftanın çoğunda yapman yeterli.**

4/7, küçük alışkanlıkları günlük kusursuzluk baskısından çıkarıp haftalık devamlılığa odaklayan, ücretsiz, açık kaynaklı bir kişisel takip uygulamasıdır.

> 🌐 **[4/7'yi aç ve kullan](https://cisey.github.io/4-7/)** · [Diğer projeler](https://cisey.github.io/) · [APK sürümleri ve yayın notları](https://github.com/cisey/4-7/releases)
>
> 📱 **[Android 0.7.6 APK indir](https://github.com/cisey/4-7/releases/download/v0.7.6/4-7-v0.7.6.apk)** · [Kararlı sürüm ve SHA-256](https://github.com/cisey/4-7/releases/tag/v0.7.6). 31 Aralık 2026 fiziksel telefonda widget kullanımı onaylandı; gün/hafta geçişi emülatörde doğrulandı.
>
> [Önceki 0.6.0 pilot](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot) — fiziksel telefon geri bildirimi olumlu, kaynak ana dalda. **Farklı imzalı APK’ya geçmeden önce JSON yedek al; eski APK’yı kaldırman gerekebilir.**

### Ekran görüntüleri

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

**Android 0.7.9 pilot adayı:** Haftalık görünüm (açık/koyu), widget, tema/opaklık ve ayrı yedekleme ayarları.

<p>
  <img src="docs/screenshots/android-079-weekly-light.png" width="200" alt="Android 0.7.9, haftalık açık tema">
  <img src="docs/screenshots/android-079-weekly-dark.png" width="200" alt="Android 0.7.9, haftalık koyu tema">
  <img src="docs/screenshots/android-079-backup.png" width="200" alt="Android 0.7.9, ayrı hafta ve yedekleme ayarları">
  <img src="docs/screenshots/android-079-widget-config.png" width="200" alt="Android 0.7.9, widget ayarları">
</p>

<p>
  <img src="docs/screenshots/android-079-widget.png" width="390" alt="Android 0.7.9, Mercan widget">
  <img src="docs/screenshots/android-079-goal-filled.png" width="310" alt="Hedef tamamlandı: dolu mercan alev">
  <img src="docs/screenshots/android-079-goal-hollow.png" width="310" alt="İşaret geri alındı: boş alev">
</p>

[Android ekran görüntüleri galerisi](https://cisey.github.io/4-7/screenshots.html). Görseller otomatik Chromium/API35 testlerinde yapay alışkanlık verileriyle çekilmiştir; fiziksel cihaz görüntüsü değildir. [Görsel kaynakları ve kanıtlar](docs/screenshots/README.md).

### Temel yöntem

- Bir alışkanlık için varsayılan hedef: haftanın yedi farklı gününden dördünde tamamlamak.
- Günlerin arka arkaya gelmesi gerekmez; yoğun veya nöbetli günler için esneklik sağlar.
- Hedefe ulaştığında haftayı başarılı say; yeni haftada günlük işaretler temizlenir, geçmiş korunur.
- Örneğin haftada dört gün 15 dakika dil çalışmak veya 30 dakika yürümek. Süreyi, alışkanlığı ve hedefi kişi seçer.

Haftada dört gün, 52 hafta boyunca tutturulursa yaklaşık 208 tekrar eder. Bu bir hesap örneğidir; kişisel sağlık veya öğrenme sonucu garantisi değildir.

### Ürün ilkeleri

- Android telefonlarda işlevsel, hızlı ve sade; düşük donanımlı cihazlar da düşünülür.
- Çevrimdışı, hesapsız, reklamsız, takip yazılımı ve ücretli servis olmadan.
- Kişisel alışkanlık verileri varsayılan olarak cihazda kalır.
- Ortak tasarım standardı v1.0: açık/koyu tema, sistem yazı tipi, yuvarlatılmış kartlar, erişilebilir durumlar ve dokunmatik kullanıma uygun kontroller.
- Kısıtlayıcı günlük seri yerine haftalık hedef ve geçmiş; başaramadığı haftada suçlayıcı bir dil yok.
- İlk sürüm hedefi küçük tutulur; Android kabuğu ve doğrudan işaretlenebilir ana ekran widget'ı ayrı pilot olarak geliştirilir.

### Yayındaki PWA pilotunun özellikleri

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

Web/PWA ve Android ortak model/JSON v2 kullanır (v1 yedekleri de okunabilir); otomatik eşitleme veya Android'e özgü widget, SAF ve başlatıcı ayarları web'de yoktur. Yayındaki Android APK ayrı, sabit kaynaklı 0.7.6 kararlı sürümüdür.

### İlham ve teşekkür

Bu fikir Burak Tamaç'ın **[4/7 yöntemi ile atomik alışkanlıklara tutunmak](https://btamac.substack.com/p/47-yontemi-ile-atomik-alskanlklara)** (27 Aralık 2026) yazısından ilham aldı. Yazarın haftalık esneklik yaklaşımını ve deneyimini paylaşmasına teşekkür ederiz.

Bu bağımsız proje, yazıda anlatılan yöntemi Android odaklı bir deneyime dönüştürmeyi araştırmaktadır. Kaynak yazının metni, görselleri veya Scriptable kodu bu depoya kopyalanmamıştır. Bu proje kaynak yazarın resmî uygulaması değildir; üçüncü taraf materyallerin hakları kendi sahiplerine aittir.

### Kullanım

1. [Uygulamayı aç](https://cisey.github.io/4-7/), **+ Alışkanlık** ile bir hedef ekle.
2. Yaptığın günleri işaretle; 4/7 varsayılan hedefi haftalık olarak takip et.
3. Telefonda tarayıcı menüsünden **Ana ekrana ekle** veya **Uygulamayı yükle** seçeneğini kullan. İlk yüklemeden sonra çevrimdışı çalışabilir.

Kayıtlar cihazındaki tarayıcıda kalır. Ayarlar ve yedek bölümünden JSON dosyanı saklayabilirsin.

### Android 0.7.6 kararlı sürümü

[0.7.6](https://github.com/cisey/4-7/releases/tag/v0.7.6) Android 7+ (API 24) içindir. Widget için otomatik gün/hafta geçişi, tek Kaydet işlemi, tüm aktif veya seçili alışkanlıklar, yedi tema, %30–100 arka plan opaklığı ve haftalık hedefin tamamlandığını gösteren görünüm eklendi. Önceki alışkanlık verileri, çevrimdışı çalışma ve doğrudan widget işaretleme korunur. Yeni izin yoktur.

**Doğrulama:** [API35 emülatör](https://github.com/cisey/4-7/actions/runs/53024953738) ve [37 model testi](https://github.com/cisey/4-7/actions/runs/53024953811) başarılı. Fiziksel telefonda widget kullanımı 31 Aralık 2026'da kullanıcı tarafından onaylandı; gün/hafta geçişinin fiziksel cihazda ayrıca doğrulandığı iddia edilmez. APK, onaylanan dosyanın aynısıdır (201.259 bayt; SHA-256 `e1e48be49d6ebc78e61598bc3531e95edaeb8265d50075f936ea9c50a03d5698`). Paket içi pilot sürüm etiketi ve CI imzası korunmuştur. Farklı imzalı önceki APK'yı kaldırmadan önce JSON yedek al. Çalışan 0.7.6 adayını yeniden kurman gerekmez.

### Android önceki 0.7.4 pilotu

[0.7.4 ön sürümü](https://github.com/cisey/4-7/releases/tag/v0.7.4-pilot) Android 7+ (API 24) içindir. Bugünün ve takip edilen geçmiş günlerin kutularına dokunarak uygulamayı açmadan işaretle veya geri al. Gelecek ve takip öncesi kutuları hiçbir işlem yapmaz. Tüm widget'lar ve sayaçlar anında güncellenir; kayıtlar cihazda saklanır ve uygulama açıldığında mevcut kayıtlara eşitlenir. 0.7.3 kısa kutuları, Mercan tema, ilerleme çubukları ve JSON yedek biçimi korunur.

**Doğrulama:** [API35 emülatörü](https://github.com/cisey/4-7/actions/runs/52603190098) ve [36 model testi + Chromium](https://github.com/cisey/4-7/actions/runs/52603190239) başarılı. Fiziksel telefonda doğrudan widget işaretleme 29 Aralık 2026'da olumlu doğrulandı; diğer işlevler için emülatör kapsamı geçerlidir. [PR #18](https://github.com/cisey/4-7/pull/18) pilot dalına birleştirildi. APK sabit kaynak `96451039da0c8a6e94148589eae96a01fae98dac`, 92.959 bayt; SHA-256 `68e1a4b728bb02788e8038ac133c3320e1911685febc3a65904f0ebf70465ec8`. Bu önceki pilotun web ana dalı korunmuştur. [Test edilen Android kaynak ve derleme ayrıntıları](https://github.com/cisey/4-7/blob/v0.7.4-pilot/android/README.md).

### Android önceki 0.7.2 pilotu

Önceki [ön sürüm](https://github.com/cisey/4-7/releases/tag/v0.7.2-pilot) (APK 88.863 bayt) Android 7+ içindir. İnce hedef doluluk çubuğu uygulama ve widget'ta; üçten fazla alışkanlık için boyuta göre satırlar, Mercan tema, geçmiş gün düzeltme ve bu hafta/gelecek hafta hedef seçimi. Android API35 emülatöründe [CI](https://github.com/cisey/4-7/actions/runs/52585594501) başarılı; fiziksel telefon geri bildirimi widget görünümüyle sınırlı kaldı. [PR #13](https://github.com/cisey/4-7/pull/13) o tarihte açık ve ana dala birleştirilmemişti. SHA-256 `5f529d3f2fac4c0224e6b2a3760570f9f0bc06089b51733e9c401c1b2a71e7ff`.

### Android önceki pilot (0.6.0-pilot)
Android 7+ (API 24), güncel WebView gerekli. APK ücretsiz, çevrimdışı, hesap/reklam/ağ ve ek izin yok; uygulama kayıtları yerelde kalır. Web ile otomatik eşitleme yok.

- Haftalık kompakt matris: gün/tarih başlıkları bir kere, alışkanlık başına isim ve gerçekleşen/hedef üstte, yedi doğrudan işaretleme alanı altta. 320/390 CSS pikselde 44×48 hedef; uzun adlar erişilebilir, ayrıntıda not, kalan ve başarılı haftalar, hedef, duraklatma ve arşiv bulunur.
- Haftalık/aylık/yıllık gezinme; kayıt öncesi ve gelecekteki dönemler tarafsız, Bugün güncel döneme döndürür.
- Ana ekran widget'ı: bir widget'ta 1–3 aktif alışkanlık, bağımsız seçim, ayrık yuvarlak gün kutuları, kısa adlara ayrılan dar sütun, uygun yükseklik. Salt okunur; ilgili satır uygulamayı açar. Eski görüntü geçersizleşir, çok küçük yükseklikte +N ile ek satır belirtilir.
- JSON yedek biçimi 2, biçim 1 kayıpsız okunur; eski v1 PWA, v2 dosyasını açamaz. Son başarılı kayıt tarihi ve gerçek APK sürümü Ayarlar ve yedek'te görünür.
- Pilot APK imzası her CI derlemesinde geçicidir. Farklı imzalı pilot yüklemeden önce önceki kurulum kaldırılmalıdır; normal kayıtların korunması isteniyorsa önce JSON yedek alın. Kalıcı imza ve mağaza yayını ayrıca kararlaştırılır.

[Android derleme ve kullanım ayrıntıları](android/README.md) · [Değişiklik günlüğü](docs/CHANGELOG.md) · [0.6 pilot PR](https://github.com/cisey/4-7/pull/9) · [APK ve SHA-256](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot)

### Yerel geliştirme

Depo klasöründe `python -m http.server 8080` çalıştır, tarayıcıda `http://localhost:8080/` adresini aç. HTTPS veya localhost gerekir; ilk başarılı yükleme çevrimdışı kurulumu hazırlar. Tarayıcı üzerinden ana ekrana eklenebilir; gerçek Android cihaz kurulumu ayrıca sınanmalıdır.

- Varsayılan 4/7, günler seçilebilir; ilk haftanın önceki günleri de işaretlenebilir. Gelecek tarihler kapalıdır.
- Başka hafta seç, tarihlerini düzenle. Hedef düzenlemesinde bu hafta veya gelecek haftayı seç. Hafta başlangıcı farklı seçilirse geçmiş başarıların yeniden hesaplanması için açık onay gerekir.
- JSON yedek bu cihaza aittir, yüklemeden önce mevcut kayıtları indir. Arşiv, tarihleri saklar ve geri alınabilir.
- Hesap, sunucu, harici ağ isteği veya takip yok. Tarayıcı depolaması temizlenirse yedek gerekir.

### Doğrulama

İlk pilot için [otomatik testler](https://github.com/cisey/4-7/actions/runs/52311610845) başarılı: 14 model testi iki saat diliminde; 320, 390 ve 1366 px, açık/koyu tema, yedek ve çevrimdışı yeniden açma. Android 0.5 adayında [CI](https://github.com/cisey/4-7/actions/runs/52387405247) gerçek API35 emülatöründe başarılı oldu; kullanıcı fiziksel telefonda denedi ve daha kompakt tasarım istedi. 0.6 sürümünün 30 model testi iki saat diliminde, 320/390 tarayıcı kontrolleri [başarılı](https://github.com/cisey/4-7/actions/runs/52394146813); [API35 emülatör testleri](https://github.com/cisey/4-7/actions/runs/52394146740) başarılı. Fiziksel telefonda kompakt görünüm, iki tema, widget ve tarih okları olumlu doğrulandı. [PR #10](https://github.com/cisey/4-7/pull/10) ile ana dala birleştirildi; test edilen APK [ön sürüm olarak yayınlandı](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot).

### Lisans

Özgün uygulama kodu ve kendi varlıkları [MIT lisansı](LICENSE) kapsamındadır (© 2026 Cihan Kahveci). Bu lisans üçüncü tarafın yazısını, kodunu veya materyallerini kapsamaz; bunlar depoya kopyalanmamıştır.

### Belgeler

- [Yol haritası ve teknik kararlar](docs/ROADMAP.md)
- [Kısa araştırma ve kaynaklar](docs/RESEARCH.md)
- [Değişiklik günlüğü](docs/CHANGELOG.md)

---

<a id="en"></a>

## English

**You don’t have to do it every day. Most days of the week are enough.**

4/7 is a free, open-source personal habit tracker that shifts the focus from daily perfection to weekly consistency.

> 🌐 **[Open and use 4/7](https://cisey.github.io/4-7/)** · [Other projects](https://cisey.github.io/) · [APK releases and release notes](https://github.com/cisey/4-7/releases)
>
> 📱 **[Download Android 0.7.6 APK](https://github.com/cisey/4-7/releases/download/v0.7.6/4-7-v0.7.6.apk)** · [Stable release and SHA-256](https://github.com/cisey/4-7/releases/tag/v0.7.6). Widget use was accepted on a physical phone on 31 December 2026; day/week rollover was verified in the emulator.
>
> [Earlier 0.6.0 pilot](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot) — positive feedback on a physical phone, source on main. **Export a JSON backup before switching to a differently signed APK; you may need to uninstall the previous APK.**

### Screenshots

**Web app:** Weekly (light/dark), monthly and yearly views. [Use the live app](https://cisey.github.io/4-7/).

<p>
  <img src="docs/screenshots/web-haftalik-acik.png" width="200" alt="Web, weekly light theme">
  <img src="docs/screenshots/web-haftalik-koyu.png" width="200" alt="Web, weekly dark theme">
  <img src="docs/screenshots/web-aylik.png" width="200" alt="Web, monthly view">
  <img src="docs/screenshots/web-yillik.png" width="200" alt="Web, yearly view">
</p>

**Android 0.7.4 pilot:** Direct marking in the widget, two widgets updating together, and the Coral theme. These are actual Android AppWidgetHost test screenshots, not photographs of a physical phone.

<p>
  <img src="docs/screenshots/android-074-iki-widget.png" width="200" alt="Android 0.7.4, two widgets update immediately">
  <img src="docs/screenshots/android-074-bugun.png" width="200" alt="Android 0.7.4, Coral theme, today marked directly">
  <img src="docs/screenshots/android-074-gecmis.png" width="200" alt="Android 0.7.4, undo past marking and mark another row">
</p>

**Android 0.7.9 pilot candidate:** Weekly light/dark views, widget, theme/opacity and separated backup settings.

<p>
  <img src="docs/screenshots/android-079-weekly-light.png" width="200" alt="Android 0.7.9, weekly light theme">
  <img src="docs/screenshots/android-079-weekly-dark.png" width="200" alt="Android 0.7.9, weekly dark theme">
  <img src="docs/screenshots/android-079-backup.png" width="200" alt="Android 0.7.9, separate week and backup settings">
  <img src="docs/screenshots/android-079-widget-config.png" width="200" alt="Android 0.7.9, widget configuration">
</p>

<p>
  <img src="docs/screenshots/android-079-widget.png" width="390" alt="Android 0.7.9, Coral widget">
  <img src="docs/screenshots/android-079-goal-filled.png" width="310" alt="Target reached: solid coral flame">
  <img src="docs/screenshots/android-079-goal-hollow.png" width="310" alt="Mark undone: hollow flame">
</p>

[Android screenshot gallery](https://cisey.github.io/4-7/screenshots.html). The images were captured in automated Chromium/API35 tests using synthetic habit data; they are not physical device screenshots. [Screenshot sources and evidence](docs/screenshots/README.md).

### Core method

- Default target for a habit: complete it on four different days out of seven.
- Days need not be consecutive; this offers flexibility for busy days or shifts.
- When the target is reached, count the week as successful; daily marks reset for a new week while history is preserved.
- For example, study a language for 15 minutes or walk for 30 minutes on four days a week. Duration, habit and target are chosen by the person.

Four days a week over 52 weeks would produce about 208 repetitions. This is an illustrative calculation, not a guarantee of personal health or learning outcomes.

### Product principles

- Functional, fast and simple on Android phones, including lower-end hardware.
- Offline, no account, advertisements, tracking software or paid service.
- Personal habit data stays on the device by default.
- Shared design standard v1.0: light/dark themes, system fonts, rounded cards, accessible states and touch-friendly controls.
- Weekly targets and history instead of a restrictive daily streak; no judgmental language for weeks when a target is missed.
- The initial scope is deliberately small; the Android shell and a directly markable home-screen widget are developed as a separate pilot.

### Published PWA pilot features

| Feature | Approach |
| --- | --- |
| Habits | Add, name, note unit/duration, archive |
| Weekly, monthly and yearly view | Free navigation between weeks; monthly marks, yearly target weeks and details |
| Target | 1–7 days; change for this week immediately or from next week, preserving history and subsequent plans |
| Start day | Choose Monday or Sunday |
| Progress | Clear counter such as 4/7, thin target progress bar, successful weeks and weekly history |
| Day marks | Forgotten past days from the first target week onwards; future days disabled |
| Pause | Pause or resume the current target week, preserving marks |
| Backup | Local import/export; comparison of current and backup data, and timestamp of download request (actual browser save cannot be verified) |

Examples vary by person: reading, foreign languages, walking, writing and exercise.

Web/PWA and Android use a shared model/JSON v2 (v1 backups can also be read); automatic sync and Android-specific widget, SAF and launcher settings are not available on the web. The published Android APK is a separate fixed-source stable 0.7.6 release.

### Inspiration and acknowledgements

This idea was inspired by Burak Tamaç’s article **[4/7 yöntemi ile atomik alışkanlıklara tutunmak](https://btamac.substack.com/p/47-yontemi-ile-atomik-alskanlklara)** (27 December 2026). Thanks to the author for sharing his weekly flexibility approach and experience.

This independent project explores adapting the method described in the article to an Android-oriented experience. The source article’s text, images and Scriptable code have not been copied into this repository. It is not an official app by the original author; third-party materials belong to their respective owners.

### Usage

1. [Open the app](https://cisey.github.io/4-7/) and add a goal with **+ Alışkanlık** (Habit).
2. Mark completed days; track the default 4/7 target weekly.
3. On a phone, use **Ana ekrana ekle** (Add to home screen) or **Uygulamayı yükle** (Install app) from the browser menu. After the first load, it can work offline.

Records remain in the browser on your device. Save your JSON file from the settings and backup section.

### Android 0.7.6 stable release

[0.7.6](https://github.com/cisey/4-7/releases/tag/v0.7.6) is for Android 7+ (API 24). The widget adds automatic day/week rollover, a single Save action, all-active or selected habits, seven themes, 30–100% background opacity and a completed weekly target indicator. Existing habit data, offline operation and direct widget marking are preserved. No new permissions.

**Verification:** [API35 emulator](https://github.com/cisey/4-7/actions/runs/53024953738) and [37 model tests](https://github.com/cisey/4-7/actions/runs/53024953811) passed. Widget use was accepted by the user on a physical phone on 31 December 2026; physical-device day/week rollover is not claimed to have been separately verified. The APK is the exact accepted file (201,259 bytes; SHA-256 `e1e48be49d6ebc78e61598bc3531e95edaeb8265d50075f936ea9c50a03d5698`). The package retains its internal pilot version label and CI signature. Export a JSON backup before uninstalling a differently signed previous APK. There is no need to reinstall the working 0.7.6 candidate.

### Android earlier 0.7.4 pilot

The [0.7.4 pre-release](https://github.com/cisey/4-7/releases/tag/v0.7.4-pilot) is for Android 7+ (API 24). Tap the boxes for today and tracked past days to mark or undo without opening the app. Future and pre-tracking boxes perform no action. All widgets and counters update immediately; records are stored on the device and synchronized with existing records when the app opens. The short boxes from 0.7.3, Coral theme, progress bars and JSON backup format are preserved.

**Verification:** [API35 emulator](https://github.com/cisey/4-7/actions/runs/52603190098) and [36 model tests + Chromium](https://github.com/cisey/4-7/actions/runs/52603190239) passed. Direct widget marking was confirmed on a physical phone on 29 December 2026; other functions are covered by emulator tests. [PR #18](https://github.com/cisey/4-7/pull/18) was merged to the pilot branch. APK fixed source `96451039da0c8a6e94148589eae96a01fae98dac`, 92,959 bytes; SHA-256 `68e1a4b728bb02788e8038ac133c3320e1911685febc3a65904f0ebf70465ec8`. The web main branch of this earlier pilot was preserved. [Tested Android source and build details](https://github.com/cisey/4-7/blob/v0.7.4-pilot/android/README.md).

### Android earlier 0.7.2 pilot

The earlier [pre-release](https://github.com/cisey/4-7/releases/tag/v0.7.2-pilot) (88,863-byte APK) is for Android 7+. Thin target progress bar in the app and widget; rows adapt to size for more than three habits, Coral theme, past-day corrections and target choice for this/next week. [CI](https://github.com/cisey/4-7/actions/runs/52585594501) passed in the Android API35 emulator; physical-phone feedback was limited to widget appearance. [PR #13](https://github.com/cisey/4-7/pull/13) was open and not merged to main at that point. SHA-256 `5f529d3f2fac4c0224e6b2a3760570f9f0bc06089b51733e9c401c1b2a71e7ff`.

### Android earlier pilot (0.6.0-pilot)

Android 7+ (API 24), current WebView required. APK is free, offline, without accounts, ads, network access or additional permissions; app records remain local. No automatic synchronization with web.

- Compact weekly matrix: day/date headers shown once, habit name and achieved/target above, seven direct marking areas below. 44×48 targets at 320/390 CSS pixels; long names remain accessible, while details contain notes, remaining and successful weeks, target, pause and archive.
- Weekly/monthly/yearly navigation; periods before records and in the future are neutral; Today returns to the current period.
- Home-screen widget: 1–3 active habits per widget, independent selection, separate rounded day boxes, a narrow column for short names and suitable height. Read-only; the relevant row opens the app. The old display expires; very short heights indicate additional rows with +N.
- JSON backup format 2; format 1 is read without loss, but the old v1 PWA cannot open v2 files. The last successful save date and actual APK version are shown in Settings and backup.
- Pilot APK signing is temporary for each CI build. Before installing a differently signed pilot, uninstall the previous installation; export a JSON backup first if you want to preserve normal records. Permanent signing and store publication are separate decisions.

[Android build and usage details](android/README.md) · [Changelog](docs/CHANGELOG.md) · [0.6 pilot PR](https://github.com/cisey/4-7/pull/9) · [APK and SHA-256](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot)

### Local development

Run `python -m http.server 8080` in the repository folder, then open `http://localhost:8080/` in the browser. HTTPS or localhost is required; the first successful load prepares offline installation. Add to home screen through the browser; installation on a physical Android device requires separate testing.

- Default 4/7, selectable days; prior days in the first week can also be marked. Future dates are disabled.
- Choose another week and edit its dates. For target changes, choose this week or next week. Changing the week start requires explicit approval to recalculate past successes.
- JSON backup belongs to this device; download current records before importing a backup. Archive preserves dates and can be undone.
- No account, server, external network request or tracking. A backup is required if browser storage is cleared.

### Verification

The initial pilot passed [automated tests](https://github.com/cisey/4-7/actions/runs/52311610845): 14 model tests in two time zones; 320, 390 and 1366 px, light/dark themes, backups and offline reopening. Android 0.5 candidate [CI](https://github.com/cisey/4-7/actions/runs/52387405247) passed in an actual API35 emulator; the user tested a physical phone and requested a more compact design. Version 0.6 passed 30 model tests in two time zones and [320/390 browser checks](https://github.com/cisey/4-7/actions/runs/52394146813); [API35 emulator tests](https://github.com/cisey/4-7/actions/runs/52394146740) passed. Compact layout, two themes, widget and date arrows were confirmed on a physical phone. [PR #10](https://github.com/cisey/4-7/pull/10) was merged to main; the tested APK was [published as a pre-release](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot).

### License

The original application code and its own assets are under the [MIT license](LICENSE) (© 2026 Cihan Kahveci). The license does not cover the third party’s article, code or materials; these have not been copied into the repository.

### Documents

- [Roadmap and technical decisions](docs/ROADMAP.md)
- [Short research and sources](docs/RESEARCH.md)
- [Changelog](docs/CHANGELOG.md)
