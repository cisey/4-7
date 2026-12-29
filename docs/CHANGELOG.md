# Değişiklik günlüğü

Bu kayıt geliştirme pilotlarını tanımlar; uygulama mağazası sürüm listesi değildir. PWA ve Android pilotu ayrı dağıtım yollarıdır.

## Android 0.7.4-pilot (aday)
- Gerçek cihaz geri bildirimi: widget günü doğrudan işaretleme/geri alma; tüm widget sayaçları anında güncellenir, gün kutusu uygulamayı başlatmaz. Gelecek/takip öncesi günler işlemsiz; ad/satır uygulamayı açar.
- Atomik geçici işaret günlüğü: mutlak işaret değeri asıl kayıtlar yazıldıktan sonra onaylanır; kesinti veya tekrar eşitleme işareti iki kez çeviremez. Geçmiş ve JSON yedek şeması korunur.
- 0.7.3 kutu ölçüsü değişmedi. Fiziksel telefon onayı bekleniyor.

## Android 0.7.3-pilot (aday)
- Gerçek telefon geri bildirimi: widget gün kutuları dikey uzamaz; genişliğe göre 20–28 dp, eski API 24 dp. Satırın gerçek dokunma alanı ve hedef sayacı korunur. 320/390, 3/4/5 satır ve temalar için gerçek AppWidgetHost geometrisi testi eklendi. Fiziksel telefon kabulü bekleniyor.

## Android 0.7.2-pilot (aday)

- Onaylanan örnek tasarım: haftalık kartta 3 px, PWA kartında 4 px; ana ekran widget'ında alışkanlık adının altında 3 dp doluluk çubuğu. Sayısal hedef, yedi gün hücresi ve dokunma alanları korunur.
- Hedefi aşan işaretlerde çubuk %100 ile sınırlı; duraklatılan haftanın çubuğu gizlenir. Temalar mevcut paletleri korur, yeni bağımlılık veya veri şeması değişikliği yok. VersionCode 9; gerçek telefon kabulü beklenir.

## Android 0.7.1-pilot (aday)

- Kullanıcı telefonunda hedef değişikliği ilk bakışta sonraki haftaya kalıyordu. Düzenleme artık varsayılan olarak bu haftadan itibaren, isteğe bağlı olarak gelecek haftadan itibaren uygulanır.
- Önceki haftaların verisi, tamamlanan işaretler ve planlanmış sonraki hedefler korunur. Ana ekran widget'ı bu haftaki yeni hedefi hemen gösterir.
- Eski ve yeni kapsam senaryoları, hafta/yıl geçişi, saat geri alma, yeniden gruplama model ve gerçek giriş testlerinde kontrol edilir. VersionCode 8; fiziksel telefon kabulü yoksa yayın yok.

## Android 0.7.0-pilot (aday)

- Telefon geri bildirimi: yeni alışkanlıkta aynı hedef haftasında unutulan gün geriye dönük düzeltilebilir; ilk hedef haftası öncesi ve gelecek tarihler kapalı.
- Widget'ta otomatik seçim, elle seçim ve çizimde sabit üç satır sınırı kaldırıldı. Gerçek yüksekliğe göre sığan satırlar, +N, yeniden genişletmede seçim korunur.
- [16 kullanım senaryosu](USAGE_SCENARIOS.md); beş alışkanlıklı gerçek Android AppWidgetHost ve gece yarısı Chromium regresyonu eklendi.

- İsteğe bağlı Mercan widget teması: antrasit, mercan, beyaz; ayrı widget tercihi. Mevcut tema korunur.
- Her widget için tema ayarının saklanması ve farklı widget'ların bağımsızlığı emülatör kabul senaryosuna eklendi.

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

**0.7 ek kullanıcı kabulü:** widget ayar ekranı sistem çubukları/çentikten güvenli boşluk alır; uygulamanın açık/koyu paleti ve yerel onay kutuları korunur. Güncel olmayan widget yapılandırması eski seçime yazamaz. Yedek yükleme mevcut/gelen alışkanlık sayısı ve son işaret tarihini karşılaştırır; oluşturulma tarihi varsayılmaz. SAF dönüşünde yazma işlemi kesilmişse yeni yedek gerektiği bildirilir; başarılı yedek tarihi değiştirilmez. Yıllık görünümde dokunmatik açılan, salt-okunur hafta ayrıntıları bulunur.
