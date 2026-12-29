# Değişiklik günlüğü

Bu kayıt geliştirme pilotlarını tanımlar; uygulama mağazası sürüm listesi değildir. PWA ve Android pilotu ayrı dağıtım yollarıdır.

## Android 0.7.4-pilot — 29 Aralık 2026 ([ön sürüm](https://github.com/cisey/4-7/releases/tag/v0.7.4-pilot))
- Widget üzerinde bugün ve geçmiş günleri doğrudan işaretle/geri al; sayaçlar ve diğer widget'lar uygulama açılmadan güncellenir. Gelecek/takip öncesi kutular işlemsiz; ad/satır uygulamayı açar. Atomik yerel işaret günlüğü asıl kayıtlara yazıldıktan sonra onaylanır; JSON biçimi ve 0.7.3 kutu ölçüleri korunur.
- [API35 CI](https://github.com/cisey/4-7/actions/runs/52603190098) ve [36 model testi/Chromium](https://github.com/cisey/4-7/actions/runs/52603190239) başarılı. Fiziksel telefonda doğrudan widget işaretleme olumlu; diğer işlevlere fiziksel kabul iddiası yok.
- [PR #18](https://github.com/cisey/4-7/pull/18) pilot dalına birleştirildi. Sürüm etiketi, test edilen kaynak `96451039da0c8a6e94148589eae96a01fae98dac` ile aynı; APK 92.959 bayt, SHA-256 `68e1a4b728bb02788e8038ac133c3320e1911685febc3a65904f0ebf70465ec8`. Web ana dalının sürümü ayrı korunur. README ve web alt bağlantı güncel ön sürüme yönelir.

## Android 0.7.3 pilotu — fiziksel görsel geri bildirim
- 20–28 dp genişliğe uygun kısa gün kutuları; önceki satır dokunma alanı korundu. [API35 CI](https://github.com/cisey/4-7/actions/runs/52590445387) 18 geometri durumunda başarılı. Fiziksel telefonda 3/4 alışkanlık görünümü olumlu; gün tıklamasının uygulamayı açması 0.7.4'te düzeltildi. Ayrı GitHub sürümü yayımlanmadı.

## Android 0.7.2-pilot — 29 Aralık 2026 ([ön sürüm](https://github.com/cisey/4-7/releases/tag/v0.7.2-pilot))

- Haftalık ilerleme çubuğu uygulama ve widget satırında; boş/ilerleyen hedef, açık/koyu ve Mercan tema, 320/390 px, gerçek AppWidgetHost, geçmiş gün düzeltme, bu/gelecek hafta hedefi, beş alışkanlıkla yeniden boyutlandırma, offline/SAF [API35 CI](https://github.com/cisey/4-7/actions/runs/52585594501) başarılı.
- APK 88.863 bayt, SHA-256 `5f529d3f2fac4c0224e6b2a3760570f9f0bc06089b51733e9c401c1b2a71e7ff`, kaynak `149b3981579c0b33756f41f312d2edb54157de07`. GitHub ön sürüm, fiziksel telefon kabulü bekleniyor; [PR #13](https://github.com/cisey/4-7/pull/13) birleştirilmedi.
- README güncel ekran görüntüleri: Chromium web ve Android API35 emülatör test görüntüleri. Önceki 0.6 pilot bağlantısı korunur.

## PWA ve Android ortak işlevleri

- Haftalık/aylık/yıllık görünüm ve Bugün; önceki/gelecek dönemler boş ve nötr, geçmiş işaretler ilk hedef haftasından düzenlenebilir. Aylık/yıllık salt okunur.
- Hedefi bu haftadan veya gelecek haftadan değiştir; bu haftayı duraklat/sürdür. İşaretler, önceki hedef tarihleri, sonraki planlar ve arşiv korunur.
- Yedek karşılaştırması, son indirme isteği, v1/v2 JSON uyumluluğu ve mevcut alt bağlantılar. Android widget/SAF gibi platforma özel özellikler dahil değildir; mevcut APK değişmedi.

## PWA alt bağlantılar

- Web alt alanında Projeler, GitHub, APK sürümleri ve yöntem kaynağı; kompakt, mobilde satır saran ve 44 px dokunma alanlı. Mevcut sürüm notları ve dış bağlantılar korunur.

## PWA haftalık ilerleme göstergesi

- Onaylanan örnek tasarım: alışkanlık kartında sayacın altında 4 px doluluk çubuğu; hedefe ulaşınca çubuk %100, fazla işaretler sayısal sayaçta görünmeye devam eder. Duraklatılan haftanın çubuğu gizlenir.
- Açık/koyu tema renkleri mevcut tasarım standardından; veri şeması, haftalık hedef hesabı, gün hücreleri, yedek ve çevrimdışı davranış değişmedi. Android uygulama/widget görünümü ayrı pilot dalındadır.

## Android 0.6.0-pilot — 29 Aralık 2026 ([ön sürüm](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot))
- Haftalık kompakt matris: ortak gün ve tarih başlıkları; isim/hedef ve yedi 44×48 dokunma alanı; uzun erişilebilir adlar. Kalan, başarılı hafta, not, hedef, duraklatma ve arşiv ayrıntıda.
- Widget: kısa adlar için dar sütun, ayrık yuvarlak gün hücreleri, daha hafif gelecek günler, ana ekran yüksekliğine uyum; yetersiz alan +N. Doğrudan işaretleme yapılmaz.
- Widget'tan açıldığında form odağı korunur; açık formdan odak çalınmaz. VersionCode 6, versionName 0.6.0-pilot.
- 30 model testi iki saat diliminde, 320/390 kompakt matris ve mevcut PWA/Android tarayıcı regresyonları [başarılı](https://github.com/cisey/4-7/actions/runs/52394146813); [API35 emülatör testi](https://github.com/cisey/4-7/actions/runs/52394146740) başarılı. Telefonda kompakt görünüm, iki tema, widget ve tarih okları olumlu. PR #9 ve #10 birleştirildi; APK 80.165 bayt ve SHA-256 `b6d5292d4b2087c717deefa8bfb8907f7bec348750ebec55f38d622e9ec53d26`. Mağaza yayını yok.

## Android 0.5.0-pilot — fiziksel geri bildirim alındı (PR #8)
- Geçmiş ve gelecek dönemlere serbest hafta/ay/yıl gezinmesi, Bugün, paket sürümü.
- Bağımsız 1–3 alışkanlık seçimi, yedi günlük widget hücreleri; satır ilgili alışkanlığı açar.
- [API35 emülatör CI](https://github.com/cisey/4-7/actions/runs/52387405247) başarılı; kullanıcı telefonunda denedi, daha kompakt haftalık ekran ve daha ferah widget istedi.

## Android 0.4.0-pilot (PR #7)
- Alışkanlığa özel haftalık duraklat/sürdür, işaretleri ve hedefleri koru; hedef toplamından çıkar.
- Son başarılı SAF JSON yedek tarihi; iptal/geri yükleme tarihi değiştirmez. JSON v2, v1 kayıpsız okunur.
- [API35 CI](https://github.com/cisey/4-7/actions/runs/52381195784) başarılı.

## Android 0.3.0-pilot (PR #6)
- Aylık günlük işaretler, yıllık kapalı hedef haftaları, haftalık geçmiş, iki tema.
- [API35 CI](https://github.com/cisey/4-7/actions/runs/52377505457) başarılı.

## Android 0.2 ve ilk APK (PR #5 / #4)
- Bağımsız widget seçimi, tarih/saat dilimi geçersizleştirme, arşiv güvenliği; yerel Java/WebView APK, çevrimdışı çalışma, SAF dosya seçici ve yedek.
- Test APK'ları geçici CI imzasıyla kurulur; farklı imzalı sürüme geçmeden önce yedek alınır.

## İlk PWA
- Ücretsiz GitHub Pages statik pilotu, haftalık 4/7 hedefi, yerel işaretler, arşiv, JSON yedek, açık/koyu tema, çevrimdışı. [MIT](../LICENSE).
- Hedef tarihleri ve başka sekme/import sırasında veri koruma düzeltmeleri ana dalda uygulandı.
