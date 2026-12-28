# Geliştirme yol haritası

Durum: **İlk pilot** (28 Aralık 2026). PWA tercih edildi; ilk GitHub Pages pilotu ve MIT lisansı kullanıcı tarafından onaylandı. Fiziksel Android kabulü ayrı.

## 1. Kullanım tasarımı ve kapsam

- Ana ekran: her alışkanlık için bir satır veya kart; haftanın 7 günü, tamamlananların sayısı ve hedefe kaç gün kaldığı.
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

Widget kesin gerekliyse ikinci seçenek ayrı pilot olarak seçilir. İzin vermeden bildirim planlama, ağ erişimi, kullanıcı hesabı veya ücretli servis yok.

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
- Uzun süre açılmayan uygulama ve kaçırılan haftalar; geçmiş, başarılı hafta ve en iyi seri doğru.
- Yerel veri kalıcılığı, offline yenileme, güvenli yedekleme ve geri yükleme, eski sürümden geçiş.
- 320/390 px mobil ve masaüstü, açık/koyu tema, 44 px dokunma hedefleri, klavye ve ekran okuyucu.
- Android gerçek telefon kabulü. Widget'a geçilirse farklı Android sürümlerinde ekleme, yeniden başlatma ve güncelleme; gereksiz izin veya internet yok.

## 5. Daha sonra, ihtiyaç olursa

- Android ana ekran widget'ı, isteğe bağlı yerel hatırlatma, haftalık kısa değerlendirme.
- Veriyi yalnız kullanıcı başlatınca dışa aktarma.
- Kişisel Asistan ile entegrasyon ancak ayrı değerlendirme ve izinle. Bu proje kendi başına çalışabilmeli.

## Yayın ve lisans

İlk pilot kodu bağımsızdır ve [MIT lisansına](../LICENSE) tabidir (© 2026 Cihan Kahveci). Kullanıcı ilk GitHub Pages pilot yayınına onay verdi. Fiziksel Android cihazı kurulumu ve kabulü henüz doğrulanmadı; kararlı sürüm olarak değerlendirilmez. Kaynak yazının Scriptable uygulaması kopyalanmadı; dış materyaller bu lisansın kapsamına girmez. Tüm çalışma ücretsiz servis sınırlarında kalacak.

## Pilot kararları

- İlk haftada önceki günlerin işaretlenmesine izin verilir; gelecek tarihler kapalıdır. Hatırlatıcı veya otomatik tamamlanma yoktur.
- Hedef değişikliği gelecek hafta başlar; hafta başlangıcı değişikliğinde geçmiş haftalık hesapların etkisi açıkça belirtilip onay alınır.
- Başarılı hafta toplamı var; günlük/haftalık seri baskısı ve en iyi seri göstergesi ilk pilotta yok. Geçmişe önceki/sonraki hafta gezinmesiyle ulaşılır.
- Arşivleme geri alınabilir, silme eklenmez. JSON yükleme sürüm ve kayıt doğrulamasından sonra, açıkça mevcut verinin yerini alacak biçimde onay ister. Bozuk yerel veri üzerine yazılmaz. Tarayıcı depolaması engellenirse işlem başarısız olarak bildirilir.
- Tarayıcılar arası veya cihazlar arası otomatik eşitleme yok; açık sekmelerde sürüm kontrolü, desteklenen tarayıcılarda Web Locks ile yazmalar sıralanır.
- İngilizce arayüz, yerel APK, widget, bildirim ve zamanlayıcı bu pilotta yok. Kullanıcı testiyle ayrı değerlendirilecek.

### Veri koruma düzeltmesi (pilot PR)

- Hafta başlangıcı değişse bile hedef kayıtlarının tarihleri saklanır; yeni takvimde tarihine eşit veya sonraki ilk hafta sınırında uygulanır. Yaklaşan hedef ve tarih gösterilir. Ad/not değişikliği tüm hedef kayıtlarını aynen korur; açık hedef değişikliği yalnız sıradaki kaydı değiştirir veya iptal eder.
- Yedekten yükleme, dosya seçicisi açılmadan önceki yerel sürümü (doğrudan dosya seçiminde okumadan önceki sürümü) yakalar. Başka sekmenin araya giren yazımı varsa işlem güvenle reddedilir; kullanıcı tekrar deneyebilir.

- Geçmiş hedefler takvim grubu değişse de geçmişte kalır; sıradaki düzenleme geçmiş kaydı silemez. Cihaz tarihi alışkanlığın oluşturulmasından veya son işaretlemeden geriye alınmışsa hedef değişikliği güvenle reddedilir; ad/not güncellenebilir.
