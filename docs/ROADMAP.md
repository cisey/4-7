# Geliştirme yol haritası

Durum: **PWA yayında; Android 0.6.0-pilot ana dalda ve [GitHub ön sürümünde](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot)** (29 Aralık 2026). Fiziksel kullanıcı testi ve yayın onayı alındı. Mağaza yayını ve kalıcı imza ayrıca değerlendirilir.

## 1. Kullanım tasarımı ve kapsam

- Android 0.6 ana ekran: tek gün/tarih başlığı, alışkanlık adı ve hedef ilerlemesi, alt satırda yedi 44×48 CSS px dokunma alanı; kalan, not, hedef ve başarılı haftalar ayrıntıda. PWA yayımdaki özgün görünümünü korur.
- Hedef varsayılan 4; her alışkanlık için 1–7 arası ayarlanabilir. Aynı gün tekrar işaretlemek hedefi iki artırmaz.
- Alışkanlığın adı, isteğe bağlı minimum süre veya açıklama. Süre takip cihazı değil, kullanıcı beyanı.
- Yanlış işareti geri al; geçmişe bakabil; yeni haftayı otomatik belirle.
- Haftanın ilk günü ayarlanabilir. 24–48 gibi düzensiz çalışma için sabit günlerde yapmak zorunlu değildir.
- Kullanım akışı: 1) alışkanlık ekle, 2) gün tamamlandığında dokun, 3) haftayı değerlendir.

## Ortak görsel standart

Uygulama, [cisey Tasarım Sistemi v1.0](https://github.com/cisey/cisey/blob/main/DESIGN_SYSTEM.md) kılavuzuna uygun geliştirilecek. 4/7 için: sistem fontu, sıcak nötr açık ve koyu yüzeyler, anlamlı tek vurgu rengi, 8 px aralık ritmi, webde 12 px kart/10 px kontrol köşesi, mobilde en az 44 × 44 CSS px dokunma hedefi, görünür klavye odağı, renk dışında gün durumu ve metin/ikon işareti, AA kontrastı. 320/390/1366 px ekran boyutunda iki tema ve gerçek ekran görüntüleriyle kabul. Native Android seçilirse platform kontrolleri ve düşük kaynak tüketimi öncelikli olup gerekçeli sapmalar belgelenir. Arayüz tasarımı başlamadan güncel kılavuz yeniden okunur; değişiklikler ayrı pilot/PR ve testlerle ilerler.

## 2. İlk prototip

**Varsayılan öneri:** Android ve masaüstü tarayıcıda çalışan, kurulum yapılabilen statik PWA. Kullanıcı hesabı ve sunucu gerekmez. Başlamadan önce native Android ile karşılaştırılacak.

| Seçenek | Artı | Sınır |
| --- | --- | --- |
| PWA | Küçük, ücretsiz yayın, telefon/PC erişimi, çevrimdışı çalışabilir | Android sistem ana ekran widget'ı sunmaz; anlık yerel erişim tarayıcıyla sınırlı |
| Native Android | Ana ekran widget'ı ve yerel bildirim daha iyi bütünleşir | APK, imza, Android sürümleri ve gerçek cihaz testi gerekir |

Native Android ayrı pilot olarak seçildi; Android 7+ Java/WebView kabuğu aracı yerel verilerle çalışır. Widget 0.2’den itibaren salt okunur; 0.5’te en fazla üç alışkanlık, 0.6’da kompakt ve uyarlanır hücre düzeni. 0.7.4 ile bugünün/takipli geçmiş günün doğrudan widget işaretlemesi eklendi; asıl JSON kayıtlarıyla yerel, idempotent eşitleme kullanılır. İzin vermeden bildirim planlama, ağ erişimi, kullanıcı hesabı veya ücretli servis yok.

## 3. Verilerin yerelde korunması

- Değişmez alışkanlık kimliği, ad, hedef, arşiv durumu; tarih bazlı tamamlanma kayıtları.
- Yerel takvim günleri esas alınır. Haftalık anahtar, seçili hafta başlangıcından türetilir; UTC tarih karışıklığına dikkat.
- Haftanın kapanması geçmişi silmez. Hedef başarılı olunan farklı günlerin sayısıyla hesaplanır.
- Hafta başlangıcı/hedef değişikliği geçmiş başarıyı sessizce yeniden yazmamalı; yeni haftada yürürlüğe alma veya açık kullanıcı onayı.
- JSON yedekleme ve geri yükleme, şema sürümü, bozuk/çakışan dosya doğrulaması. Silme/geri alma davranışı açık olmalı.
- Çevrimdışı kullanım, tarayıcı depolaması sınırları ve telefon değiştirme sırasında yedek ihtiyacı açıkça anlatılmalı.

## 4. Kabul testleri (ilk sürüm)

- 0/7, 3/7, 4/7 ve 7/7; hedef 1 ve 7 sınırları; aynı günü tekrar işaretleme ve geri alma.
- Ay/yıl geçişi, artık gün, pazar/pazartesi başlangıcı, saat dilimi değişimi.
- Uzun süre açılmayan uygulama ve kaçırılan haftalar; geçmiş ve başarılı hafta sayısı doğru; seri baskısı yok.
- Yerel veri kalıcılığı, offline yenileme, güvenli yedekleme ve geri yükleme, eski sürümden geçiş.
- 320/390 px mobil ve masaüstü, açık/koyu tema, 44 px dokunma hedefleri, klavye ve ekran okuyucu.
- Android gerçek telefon kabulü. Widget'a geçilirse farklı Android sürümlerinde ekleme, yeniden başlatma ve güncelleme; gereksiz izin veya internet yok.

## 5. Daha sonra, ihtiyaç olursa

- Kalıcı Android imzası ve gerekirse ayrı mağaza yayın kararı. 0.6 pilotundan gerçek kullanım geri bildirimi gelmedikçe yeni özellik eklenmez.
- Doğrudan widget işaretleme ancak tek güvenli veri kaynağı korunursa ayrıca değerlendirilecek; isteğe bağlı yerel hatırlatma ve haftalık değerlendirme de ayrı istek gerektirir.
- Veriyi yalnız kullanıcı başlatınca dışa aktarma.
- Kişisel Asistan ile entegrasyon ancak ayrı değerlendirme ve izinle. Bu proje kendi başına çalışabilmeli.

## Yayın ve lisans

İlk pilot kodu bağımsızdır ve [MIT lisansına](../LICENSE) tabidir (© 2026 Cihan Kahveci). Kullanıcı ilk GitHub Pages pilot yayınına onay verdi. Fiziksel Android 0.6 kullanıcı kabulü alındı; [PR #10](https://github.com/cisey/4-7/pull/10) birleştirildi ve APK GitHub'da ön sürüm olarak yayınlandı; kararlı mağaza sürümü değildir. Kaynak yazının Scriptable uygulaması kopyalanmadı; dış materyaller bu lisansın kapsamına girmez. Tüm çalışma ücretsiz servis sınırlarında kalacak.

## Pilot kararları

- Yayımdaki PWA ilk haftanın önceki günlerini işaretlemeye izin verir; Android 0.6'da oluşturulmadan önceki günler kapalıydı; 0.7 adayı ilk hedef haftasının başlangıcından bugüne kadar düzeltmeye izin verir. Gelecek tarihler tümünde kapalıdır. Hatırlatıcı veya otomatik tamamlanma yoktur.
- 0.7.1 adayında hedef değişikliği varsayılan bu hafta, isteğe bağlı gelecek hafta başlar; hafta başlangıcı değişikliğinde geçmiş haftalık hesapların etkisi açıkça belirtilip onay alınır.
- Başarılı hafta toplamı var; günlük/haftalık seri baskısı ve en iyi seri göstergesi ilk pilotta yok. Geçmişe önceki/sonraki hafta gezinmesiyle ulaşılır.
- Arşivleme geri alınabilir, silme eklenmez. JSON yükleme sürüm ve kayıt doğrulamasından sonra, açıkça mevcut verinin yerini alacak biçimde onay ister. Bozuk yerel veri üzerine yazılmaz. Tarayıcı depolaması engellenirse işlem başarısız olarak bildirilir.
- Tarayıcılar arası veya cihazlar arası otomatik eşitleme yok; açık sekmelerde sürüm kontrolü, desteklenen tarayıcılarda Web Locks ile yazmalar sıralanır.
- Yerel APK ve widget Android pilot sürümünde mevcut; PWA ayrı kullanım yoludur. İngilizce arayüz, bildirim, zamanlayıcı, veri eşitleme ve doğrudan widget işaretleme yok. Kullanıcı testiyle ayrı değerlendirilecek.

### Veri koruma düzeltmesi (pilot PR)

- Hafta başlangıcı değişse bile hedef kayıtlarının tarihleri saklanır; yeni takvimde tarihine eşit veya sonraki ilk hafta sınırında uygulanır. Yaklaşan hedef ve tarih gösterilir. Ad/not değişikliği tüm hedef kayıtlarını aynen korur; açık hedef değişikliği yalnız sıradaki kaydı değiştirir veya iptal eder.
- Yedekten yükleme, dosya seçicisi açılmadan önceki yerel sürümü (doğrudan dosya seçiminde okumadan önceki sürümü) yakalar. Başka sekmenin araya giren yazımı varsa işlem güvenle reddedilir; kullanıcı tekrar deneyebilir.

- Geçmiş hedefler takvim grubu değişse de geçmişte kalır; sıradaki düzenleme geçmiş kaydı silemez. Cihaz tarihi alışkanlığın oluşturulmasından veya son işaretlemeden geriye alınmışsa hedef değişikliği güvenle reddedilir; ad/not güncellenebilir.


## Güncel Android pilot aşamaları

- 0.1–0.4: Android yerel kabuk, SAF yedek, widget, ay/yıl geçmişi, haftalık duraklatma ve son başarılı yedek tarihi.
- 0.5: Haftalık/aylık/yıllık önceki/sonraki okları; sürüm bilgisi, bağımsız 1–3 widget alışkanlığı; [API35 emülatör CI](https://github.com/cisey/4-7/actions/runs/52387405247) başarılı. Fiziksel kullanıcı testiyle ekran yoğunluğu geri bildirimi alındı.
- 0.6 [PR #9](https://github.com/cisey/4-7/pull/9): kompakt haftalık matris, ayrıntıya alınan açıklamalar, ayrık yuvarlak widget hücreleri, kısa adlar ve ana ekran boyutuna uyarlanır düzen. [Model/tarayıcı CI](https://github.com/cisey/4-7/actions/runs/52394146813) ve [API35 Android CI](https://github.com/cisey/4-7/actions/runs/52394146740) başarılı. Fiziksel telefonda üç alışkanlık, haftalık/aylık görünüm, iki tema, widget ve tarih okları olumlu. [APK yayınlandı](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot).

[Ayrıntılı değişiklik günlüğü](CHANGELOG.md)

- 0.7 adayı: sabit 3 widget satırı yerine yüksekliğe uyarlanan görünüm ve [gerçek kullanım kabul listesi](USAGE_SCENARIOS.md). 0.7.4 doğrudan widget işaretleme fiziksel telefonda olumlu doğrulandı; sabit APK ön sürüm olarak yayımlandı. Diğer özellikler için otomatik test kapsamı ayrıca belirtilir.
