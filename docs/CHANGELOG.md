# Değişiklik günlüğü

Bu kayıt geliştirme pilotlarını tanımlar; uygulama mağazası sürüm listesi değildir. Yayımdaki PWA ve birleşmemiş Android pilotları ayrıdır.

## Android 0.6.0-pilot — aday (PR #9)
- Haftalık kompakt matris: ortak gün ve tarih başlıkları; isim/hedef ve yedi 44×48 dokunma alanı; uzun erişilebilir adlar. Kalan, başarılı hafta, not, hedef, duraklatma ve arşiv ayrıntıda.
- Widget: kısa adlar için dar sütun, ayrık yuvarlak gün hücreleri, daha hafif gelecek günler, ana ekran yüksekliğine uyum; yetersiz alan +N. Doğrudan işaretleme yapılmaz.
- Widget'tan açıldığında form odağı korunur; açık formdan odak çalınmaz. VersionCode 6, versionName 0.6.0-pilot.
- 30 model testi iki saat diliminde, 320/390 kompakt matris ve mevcut PWA/Android tarayıcı regresyonları [başarılı](https://github.com/cisey/4-7/actions/runs/52392223265). Gerçek Android emülatör ve fiziksel 0.6 kabulü [PR #9](https://github.com/cisey/4-7/pull/9) kontrollerinde takip edilir; ana dal/mağaza yayını yok.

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
