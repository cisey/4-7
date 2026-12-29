# Gerçek kullanım kabul senaryoları — Android 0.7 adayı

Bu liste günlük kullanımda yeni özellik aramaktan önce temel iş akışlarının eksiksiz çalıştığını ölçer. 0.7 adayında fiziksel telefon kabulü zorunludur; otomatik test sonucu gerçek kullanıcının başlatıcısı için garanti değildir.

| No | Kullanıcının yaptığı | Beklenen sonuç | Kanıt / kabul yöntemi |
|---|---|---|---|
| 01 | Salı günü kitap okuma alışkanlığı ekler; pazartesi okumuştur. | Pazartesi işaretlenebilir; 1/4. Yanlışsa ikinci dokunuş geri alır. İlk hedef haftasının başlangıcından önce düzenleme yok. | Android `usage_smoke.py`, Chromium `native_usage`, model |
| 02 | Dün yaptığını bugün hatırlar, önceki haftaya gider. | O tarihte takip edilen alışkanlık geri işaretlenir; bugünkü hafta değişmez. Gelecek günler kapalıdır. | Android `usage_smoke.py`, model |
| 03 | Ay/yıl değişim haftasında iki farklı günde yapar. | Haftalık hedef aynı hafta içinde hesaplanır; ayda tarih bazlı günler, yılda başlangıç yılına göre haftalar tek sayılır. | Model, Android `history_smoke.py` |
| 04 | Gece 23.59'da açık ekranla çalışır; 00.01 olur. | Yeni tarih açılır, dünkü kayıt düzenlenebilir; geleceğe veri yazılmaz. Widget tarihi uygulama açılınca güncellenir. | Chromium `native_usage`, cihaz kabulü |
| 05 | Dört-beş alışkanlık ekler, widget yüksekliğini artırır. | Sığan tüm otomatik alışkanlıklar görünür; daraltınca +N taşma bilgisi görünür; tekrar genişletince aynı satırlar gelir. | API35 gerçek AppWidgetHost `usage_smoke.py`; fiziksel başlatıcı |
| 06 | Widget'ta beş alışkanlığı elle seçer; küçültüp tekrar büyütür. | Seçim korunur; yer yetmediğinde +N, ekranı büyütünce hepsi; ikinci widget tercihi bağımsız. | Android `usage_smoke.py`, `smoke_widget.py`; fiziksel başlatıcı |
| 07 | Açık/koyu veya mercan teması seçer, uzun isimleri kullanır. | İşaret, bugün ve gelecek ayırt edilir; isim kesilse de erişilebilir etiket tamdır. | Android `compact_smoke.py`, `smoke_widget.py`; fiziksel 320/390 ve büyük yazı |
| 08 | Widget ad alanına veya satır boşluğuna dokunur. | Uygulama ve ilgili alışkanlık açılır; yanlışlıkla işaretleme olmaz. +N/durum alanı tüm uygulamayı açar. | Android `smoke_widget.py`; fiziksel başlatıcı |
| 09 | Haftada 4 gün hedefini tutturur, sonraki hafta hedefi 5 yapar. | Kapanmış haftanın 4 hedefi ve kayıtları korunur; yeni hedef sonraki hafta başlar. | Model, Chromium |
| 10 | Hastalık/yolculuk nedeniyle bu haftayı duraklatır, sonra sürdürür. | Tarihler kaybolmaz, hedef toplamına duraklayan dahil edilmez; sürdürünce geri gelir. | Model, Android `smoke.py` |
| 11 | Bir alışkanlığı arşivler, sonra geri alır. | Geçmiş korunur. Açıkça seçilen widget başka alışkanlığa dönmez. | Model, `smoke_widget.py` |
| 12 | Telefonu yeniden başlatır, çevrimdışı açar, başka bir saatte döner. | İşaretler kaybolmaz; eski widget özeti yanlış gün için gösterilmez. | Android `smoke.py`, `smoke_widget.py` |
| 13 | Yedeği alır, kendi kaydını değiştirir, eski yedeği geri yükler veya iptal eder. | Açık onayla eski kayıtlar yüklenir; iptal mevcut içeriği ve son yedek tarihini korur. | Model, gerçek Android belge seçici `smoke.py` |
| 14 | İki PWA sekmesi açıktır ve birinde eski yedek okur. | Diğer sekmenin yeni verisi sessizce ezilmez. | Chromium iki sekme testi |
| 15 | Haftanın başlangıcını değiştirir veya farklı saat diliminden yedek getirir. | Ham takvim tarihleri korunur, hafta yeniden gruplanır ancak hedef geçmişi silinmez. | Model ve Chromium; fiziksel saat dilimi kabulü |
| 16 | Arapça, egzersiz, kitap, uzun isimli 6+ alışkanlıkla ekranı döndürür, widget'ı genişletir/daraltır; büyük sistem yazısı kullanır. | Ekran kaydırılabilir; widget taşmayı bildirir; yanlış kayda işaret konulmaz. | Fiziksel cihaz, farklı başlatıcı/Android sürümü (henüz doğrulanmadı) |

| 17 | Widget'ta bugünün/geçmiş günün kutusuna dokunur, ikinci kez geri alır; gelecekteki kutuya dokunur. | İlgili işaret ve tüm widget sayaçları değişir; uygulama açılmaz; gelecekte işlem yok. Uygulama açılınca veya yeniden başlatılınca kayıt korunur. | 0.7.4 gerçek AppWidgetHost `smoke_widget.py`/`usage_smoke.py`; fiziksel telefonda doğrudan işaretleme olumlu. |

## 0.7 adayı için fiziksel telefon kısa kontrolü

1. Mevcut veriyi tutmak istiyorsan eski imzalı pilotu kaldırmadan önce JSON yedek al. Yeni pilotu kur, gerekirse yedeği geri yükle.
2. Kitap, Arapça, İngilizce, egzersiz, yürüyüş gibi en az beş alışkanlık ekle.
3. İlk haftanın bir önceki gününe işaret koy, geri al, tekrar koy. Daha eski takipli haftada önceki bir günü düzelt. Gelecek tarihler pasif kalmalı.
4. Widget ayarından tüm aktif alışkanlıkları otomatik seç; genişlet (satırlar artmalı), daralt (+N), yeniden genişlet. Sonra beşini elle seç ve tekrar et. İkinci widget farklı seçilebilmeli.
5. Tema ve uzun isimleri dene; uygulamayı kapatıp açınca işaret ve widget seçimi korunmalı. Ay/yıl görünümünde tamamlanan gün/haftayı doğrula.

Sade tasarım kararı: doğrudan widget işaretleme 0.7.4'te eklendi; bildirim, hesap, internet, yeni menüler veya veri silme eylemi eklenmedi. Önce ilk hedef haftasının başlangıcından itibaren güvenli düzeltme; önceki takip edilmemiş günleri keyfî biçimde geriye uzatma yok.

**0.7 ek kullanıcı kabulü:** widget ayar ekranı sistem çubukları/çentikten güvenli boşluk alır; uygulamanın açık/koyu paleti ve yerel onay kutuları korunur. Güncel olmayan widget yapılandırması eski seçime yazamaz. Yedek yükleme mevcut/gelen alışkanlık sayısı ve son işaret tarihini karşılaştırır; oluşturulma tarihi varsayılmaz. SAF dönüşünde yazma işlemi kesilmişse yeni yedek gerektiği bildirilir; başarılı yedek tarihi değiştirilmez. Yıllık görünümde dokunmatik açılan, salt-okunur hafta ayrıntıları bulunur.

**0.7.1 pilot:** Alışkanlığı düzenlerken **Bu haftadan itibaren** (varsayılan) veya **Gelecek haftadan itibaren** seçilebilir. İlk seçenekte mevcut haftanın hedefi hemen güncellenir (widget dahil); geçmiş haftaların tarihleri, hedefleri, işaretleri ve açıkça planlanmış sonraki hedefler değişmez. İkinci seçenek bugünkü hedefi korur. JSON şeması değişmedi. Android versionCode 8; önceki geçici CI anahtarı kayıtlı olmadığından yeni pilot farklı imza taşır, mevcut veri için doğrulanmış JSON yedeği gerekir. Fiziksel telefon kabulü beklenir.


**0.7.4 doğrulaması:** [API35 gerçek AppWidgetHost](https://github.com/cisey/4-7/actions/runs/52603190098) ve [model/Chromium](https://github.com/cisey/4-7/actions/runs/52603190239) başarılı. Fiziksel telefon kabulü yalnız doğrudan widget işaretleme davranışına aittir. [Sabit test edilmiş APK ve SHA-256](https://github.com/cisey/4-7/releases/tag/v0.7.4-pilot).
