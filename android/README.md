# 4/7 Android pilot

**[0.6.0-pilot APK ve SHA-256](https://github.com/cisey/4-7/releases/tag/v0.6.0-pilot)** (29 Aralık 2026). Fiziksel telefon geri bildirimi olumlu; yayımlanan dosya test edilen CI APK'sı ile birebir aynı (80.165 bayt). Bu sürüm geçici pilot imzası taşır; yeni bir imzaya geçmeden önce JSON yedeği alın.
Android 7+ (API 24), hedef API 35. Küçük bağımsız Java kabuğu; web/PWA ile aynı HTML, CSS ve model dosyalarını APK içine alır. Sunucu, ücretli servis, reklam, hesap, ağ veya depolama izni yok. WebView güncel olmalıdır (özellikle JavaScript modülleri, dialog ve yerel depolama); Android sürümü tek başına uyumluluk garantisi değildir.

- Tarih/hafta hesabı mevcut web uygulamasıyla ortak; Android ana ekranı kendi kompakt düzenini kullanır. Hedefler ve günler cihazda saklanır. Web sürümüyle otomatik eşitleme yok; taşımak için JSON yedek kullanılır.
- Yedekleme ve yükleme Android sistem dosya seçicisi üzerinden, yalnız kullanıcının seçtiği belgeye yapılır. 2 MB UTF-8 sınırı korunur. İçe aktarma aynı şema doğrulamasına ve değiştirme onayına tabidir. Dosya seçici açılırken mevcut sürüm yakalanır.
- Geri tuşu açık formu veya ayarları kapatır, geçmiş haftadan bu haftaya döner; aksi halde uygulamadan çıkar.
- Yerel HTTPS varlıkları yalnız sabit izin listesiyle WebView'e sağlanır; ağ erişimi, dosya/content URL erişimi ve dış gezinme kapalı. Android WebViewAssetLoader yaklaşımı, bağımlılıksız sabit varlık eşleme ile uygulanmıştır. [Android Developers: yerel içerik](https://developer.android.com/develop/ui/views/layout/webapps/load-local-content), [belge seçici](https://developer.android.com/training/data-storage/shared/documents-files), [edge-to-edge](https://developer.android.com/develop/ui/views/layout/edge-to-edge).
- Google/Android otomatik yedekleme ve cihaz aktarımı kapatılmıştır; kullanıcı JSON yedeğini saklamalıdır.

## Derleme ve cihaz kabulü
GitHub Actions üzerinde resmi SDK platform 35/build-tools 35.0.0, Java 17 ve SDK araçlarıyla `bash android/build.sh`. Gradle veya üçüncü taraf bağımlılık yok. `android/build/4-7-android-pilot.apk` + SHA256 dosyası oluşturulur. APK kurulum için **geçici pilot anahtarıyla** imzalanır. Bu deneme anahtarı CI çalışmaları arasında saklanmaz; sonraki farklı imzalı APK mevcut kurulumu güncelleyemez. Uygulamayı kaldırmadan önce mutlaka JSON yedeğini al. Kalıcı dağıtım için kullanıcıya ait güvenli imza anahtarı ayrıca planlanır.

Cihazda: uçak modunda aç, alışkanlık ekle ve gün işaretle, uygulamayı kapat/aç, başlık/haftayı kontrol et, geri tuşunu dene, yedek kaydet ve geri yükle, iptal et, aydınlık/koyu tema, ekran döndürme. Gerçek cihaz kabulü olmadan ana dala birleştirme veya mağaza yayını yok. 

## Widget pilot (0.2)
Ana ekrana 4/7 widget'ı eklenebilir; seçili alışkanlığın haftalık hedefi ve yedi günü görünür. 0.7.4'te gün kutusuna dokunmak bugünü veya takipli geçmiş günü doğrudan işaretler/geri alır; gelecek/takip öncesi günler işlemsizdir. Ad/satır boşluğuna dokunmak seçili alışkanlığa gider. Birden çok widget ayrı alışkanlık seçebilir; seçilen alışkanlık arşivlenirse otomatik başka birine dönmez. Android 12+ başlatıcılarda yeniden yapılandırma desteklenir; eski/uyumsuz başlatıcılarda widget'ı kaldırıp yeniden eklemek gerekebilir.

Tek gerçek kayıt deposu uygulamanın yerel WebView verisidir. Widget yalnız doğrulanmış, notları ve geçmiş kayıtları içermeyen küçük bir görüntü özeti alır. Uygulama yazmadan önce özeti geçersiz kılar, sonra yeni görüntüyü üretir. Tarih/saat/saat dilimi/yerel ayar değişiminde ve Android'in periyodik güncellemesinde tarih kontrolü yapılır; eski görüntüde ilerleme gösterilmez ve uygulamayı açma çağrısı görünür. Android, arka plan widget güncellemelerini geciktirebilir; bu nedenle görünümde tarih açıkça yazılır. Widget'ın güncel bilgisi için uygulamayı açmak yeterlidir. Ek alarm, ağ veya depolama izni yok.

CI yalnız test için ayrı bir AppWidgetHost uygulaması derler; bu, gerçek Android platform widget'ını görüntüler/bağlar, kullanıcı APK'sına dahil değildir. Başlatıcıya özgü yerleşim ve yeniden yapılandırma fiziksel cihazda ayrıca denenir.

## Takvim geçmişi (0.3)
Android ana ekranda Haftalık/Aylık/Yıllık görünüm. İlk ve bugünkü hafta oklarının pasif olması önceki kayıt veya gelecek gün olmamasındandır; geçmiş dönem varsa önceki/sonraki çalışır, Bugün düğmesi bugünkü döneme döndürür. Ay görünümü günlük işaretleri ve tüm haftayı kapsayan hedef sayısını gösterir. Yıl görünümü haftaları başlangıç ayına/yılına göre yalnız bir kez sayar; tamamlanan kapalı haftalar / izlenen kapalı haftalar, bugünkü hafta ayrı gösterilir. Takip öncesi ve gelecekteki günler başarısız sayılmaz, arşivde tarihi bilinmeyen işaretsiz günler/noksan haftalar hakkında varsayım yapılmaz. Aylık/yıllık görünüm salt okunurdur; haftalık görünümde mevcut açık kurallarla işaret düzeltilebilir. JSON yedek biçimi değişmez.

## Duraklatma ve son yedek (0.4)
Güncel haftayı alışkanlığın düzenleme formundan duraklat/sürdür. İşaretler ve hedef kayıtları korunur; duraklatılan hafta hedef toplamına dahil edilmez. Ay ve yıl görünümünde Ⅱ işareti, widget'ta duraklatıldı bilgisi bulunur. Hafta başlangıcı değiştirilirse duraklatma kaydı, önceki haftanın ortasındaki sabit takvim tarihine göre yeni haftaya atanır; kullanıcı başlamadan önce yeniden gruplamayı onaylar. Son başarılı JSON yedek kaydetme zamanı yalnız yerel cihazda tutulur; iptal, geri yükleme, kurtarma dosyası veya hata zamanı değiştirmez. Yedek biçimi 2, önceki biçim 1 kayıpsız okunur. Eski v1 web sürümü v2 yedeğini desteklemez; yedekleri eski sürüme dönüştürme girişimi duraklatma kaybı yaratacağından otomatik yapılmaz.

## Takvim ve kompakt widget (0.5)
Android hafta, ay ve yıl okları ilk kayıt veya bugün ile sınırlı değildir; 1900–9998 takvim sınırları içinde gezinilebilir. Kayıt öncesi ve gelecek dönemler boş/nötr, yeni alışkanlık ekleme yalnız bugünkü hafta, geçmişte oluşturulmadan önceki günler değiştirilemez. Bugün düğmesi her görünümde güncel döneme döner. Uygulama sürümü Android paket bilgisinden Ayarlar ve yedek bölümünde gösterilir. Widget bir defa gün başlıklarını gösterir, 1–3 alışkanlığı küçük yedi gün hücresi ve hedef ilerlemesiyle sıralar. Her widget bağımsız olarak en fazla 3 aktif alışkanlık seçer; otomatik seçen ilk 3 aktif alışkanlığı izler. Açık seçim arşivlenirse başka alışkanlığa sessizce dönüşmez. Her satıra dokunmak ilgili alışkanlığı açar, veri yazmaz; tarih veya saat dilimi değişince bütün eski satırlar gizlenir. Kullanıcı cihazının başlatıcısında ayrılan alan değişebilir.

## Kompakt haftalık matris (0.6)
Android haftalık ekranında gün/tarih başlıkları bir kez gösterilir. Alışkanlık adı ve gerçekleşen/hedef sayısı üst satırda, yedi en az 44×48 CSS piksel dokunma alanı alt satırda; işaretler doğrudan gün hücresinden değiştirilir. Ad veya ok ile düzenleme açılır; not, seçili/önceki/gelecek hedef, kalan gün, başarılı hafta, duraklatma ve arşiv ayrıntıda korunur. Uzun adlar tam erişilebilir etikete sahiptir. Widget kısa adlar için daha dar isim sütunu, yuvarlak ayrık hücreler, açık gelecek günler ve Android 12+ ana ekran alanına göre satır yüksekliği kullanır. Yetersiz yükseklikte görünmeyen seçimi +N ile bildirir; normal 3 satırlı alan korunur. Widget salt okunurdur, satır ilgili alışkanlığı açar.

## 0.7 Mercan widget teması (aday)

Widget yapılandırmasında isteğe bağlı **Mercan tema** seçeneği: antrasit zemin, yuvarlak gün kutuları, hedefe ulaşınca kırık beyaz; ilerleme için mercan. Tema her widget için ayrı saklanır, mevcut açık/koyu görünüm ve alışkanlık verileri değişmez. Widget yine yalnız görüntüler; gün işaretleme uygulamada yapılır. 0.7 adayının telefon kabulü ve yayını beklenir.

## 0.7 gerçek kullanım düzeltmeleri (aday)

İlk hedef haftasının başlangıcından bugüne kadar unutulan günler sonradan işaretlenebilir veya geri alınabilir. Bu, ilk kayıt tarihi aynı hafta içinde daha geç olsa da geçerlidir; ilk hedef haftası öncesi, gelecek tarihler ve arşivdeki kayıtlar düzenlenmez. Ay/yıl görünümü kaydedilen günleri gösterir. JSON şeması ve mevcut kayıtlar değişmez.

Widget otomatik olarak tüm aktif alışkanlıkları izler; elle seçim üç ile sınırlı değildir. Gerçek ayrılan yüksekliğe göre okunabilir satırlar (en az 30dp, en fazla 44dp; aşırı büyük başlatıcılarda güvenli 24 satır tavanı) oluşturulur. Sığmayan satırlar +N ile bildirilir; durum alanı uygulamayı açar. Küçültme seçimi silmez. Android 12 öncesinde XML 30dp satırları kullanılır; farklı başlatıcılar ve erişilebilir yazı ölçekleri telefon kabulünde denenmelidir.

[Kullanım senaryoları ve telefon kabul listesi](../docs/USAGE_SCENARIOS.md). Aday henüz yayınlanmadı.

**0.7 ek kullanıcı kabulü:** widget ayar ekranı sistem çubukları/çentikten güvenli boşluk alır; uygulamanın açık/koyu paleti ve yerel onay kutuları korunur. Güncel olmayan widget yapılandırması eski seçime yazamaz. Yedek yükleme mevcut/gelen alışkanlık sayısı ve son işaret tarihini karşılaştırır; oluşturulma tarihi varsayılmaz. SAF dönüşünde yazma işlemi kesilmişse yeni yedek gerektiği bildirilir; başarılı yedek tarihi değiştirilmez. Yıllık görünümde dokunmatik açılan, salt-okunur hafta ayrıntıları bulunur.

**0.7.1 pilot:** Alışkanlığı düzenlerken **Bu haftadan itibaren** (varsayılan) veya **Gelecek haftadan itibaren** seçilebilir. İlk seçenekte mevcut haftanın hedefi hemen güncellenir (widget dahil); geçmiş haftaların tarihleri, hedefleri, işaretleri ve açıkça planlanmış sonraki hedefler değişmez. İkinci seçenek bugünkü hedefi korur. JSON şeması değişmedi. Android versionCode 8; önceki geçici CI anahtarı kayıtlı olmadığından yeni pilot farklı imza taşır, mevcut veri için doğrulanmış JSON yedeği gerekir. Fiziksel telefon kabulü beklenir.


**0.7.4 pilot ([APK ve doğrulama](https://github.com/cisey/4-7/releases/tag/v0.7.4-pilot)):** günü widget'ta doğrudan işaretle/geri al; bugünün ve takip kapsamındaki geçmiş günün kutusu uygulamayı açmadan sayaçları ve tüm widget'ları günceller. Gelecek/takip öncesi kutuları işlem yapmaz. İsim/satır boşluğu uygulamayı açar. Bekleyen işaretler atomik yerel günlükte saklanır, uygulama açılışında/yedekten önce asıl kayıtlara idempotent olarak eşitlenir. Geçmiş, yedek biçimi ve 0.7.3 kutu ölçüsü korunur. VersionCode 11; fiziksel telefonda doğrudan widget işaretleme olumlu. Diğer işlevler için API35/Chromium/model test kapsamı geçerlidir. Yayındaki APK sabit test edilmiş 96451039 kaynağından; ana dalın yeni derlemesi bunun yerine geçmez.

**0.7.3 pilot adayı:** gün kutuları launcher genişliği ve mevcut satır yüksekliğine göre 20–28 dp aralığında; eski API'de 24 dp. Satırın dokunma alanı, 7 gün, isim, hedef ve ilerleme korunur. VersionCode 10; fiziksel telefonda 3/4 alışkanlık görünümü olumlu, doğrudan işaretleme 0.7.4'te eklendi.

**0.7.2 pilot:** onaylanan ince hedef çubuğu haftalık kartta sayacın altında ve widget'ta adın altında görünür. Duraklatılmış hafta çubuğu göstermez; hedef aşılırsa doluluk %100, sayı değişmeden devam eder. Yedi günlük hücreler, satır yüksekliği, seçimler ve temalar korunur. Widget salt okunurdur. VersionCode 9; yeni geçici CI imzası nedeniyle önce doğrulanmış JSON yedeği al. Fiziksel telefon geri bildirimi widget görünümüyle sınırlı kaldı.

**0.7.5 pilot adayı (henüz yayımlanmadı):** Widget, son geçerli yerel takvim planından gün/hafta değişimini ve tarihli hedefleri uygulamayı açmadan yeniden hesaplar. Bekleyen işaret günlüğü mutlak tarihleriyle korunur. Yeni izin veya arka plan servisi yok; mevcut Android widget güncelleme olayları kullanılıyor. Güncellemeden sonra bir kez uygulamayı açmak gerekir. Gerçek cihaz kabulü ve Android CI bekleniyor.

**0.7.6 widget ayarları adayı (yayımlanmadı):** Her widget için Tüm aktif / Seçtiklerim, tek Kaydet ve Vazgeç; uygulamaya göre veya açık/koyu/mercan/okyanus/lavanta/kehribar temaları; arka plan opaklığı %30–100. Metinler ve hücre renkleri opak kalır. Eski mercan seçimi yeni mercan teması olarak okunur, diğer eski widget'lar uygulama temasını izler; opaklık varsayılan %100. CI'da önce aynı test anahtarıyla imzalanmış 0.7.5 üzerinde gerçek widget seçimi yapılıp aday APK'ya güncelleme kabul testi yürütülür; yeni tema ve opaklıklar ayrı widget hostlarında ölçülür. Tarih rollover, doğrudan işaretleme, günlük uzlaştırma ve yedek kontrolleri korunur. Gerçek cihaz kabulü beklenir.


**0.7.7 pilot adayı — otomatik gün değişimi:** 0.7.6'da yerel tarih doğru
yeniden hesaplanıyordu, fakat widget yalnız Android'in tarih/saat olaylarına
ve 30 dakikalık olağan güncelleme dönemine güveniyordu. Ekran kapalı veya
üretici güç kısıtlarında bu olaylar gecikebilir. Aday, bağlı tüm widget'lar
için tek bir sessiz, yaklaşık yerel gece yarısı AlarmManager planı kurar.
Bu plan idle modunda çalışabilecek türdedir; Android veya Xiaomi yine
erteleyebilir, dakika hassasiyetinde garanti verilmez. Plan tamamlandığında,
saat/saat dilimi değiştiğinde, uygulama güncellendiğinde ve widget normal
güncelleme aldığında yeniden kurulur; son widget kaldırılınca iptal edilir.
Telefon yeniden başlatılırsa olağan widget güncellemesi yeniden kurar;
zorla durdurma ve üreticinin arka plan kısıtları otomatik teslimi engelleyebilir.
Yeni izin, kesin alarm izni, ses, servis, ağ, veri/tema/işaret/geri alma veya
yedek şeması değişikliği yoktur. İlk açılıştan sonra plan kurulur.
API35 CI'da gerçek widget hostu, ekran kapalı takvim değişimi, zaman dilimi,
hafta değişimi ve alarm kayıtları sınanır. Fiziksel Xiaomi kabulü ayrıca
gerekir. Yeni adayın APK imzası önceki pilotla karşılaştırılmalı; imza farklıysa
veri silmeden önce doğrulanmış yedek zorunludur.

**0.7.12 pilot adayı - widget ekleme ekranı:** Widget seçicide yalnızca
sabit örnek alışkanlıklar (Kitap, Arapça, Yürüyüş), 4/4, 2/4 ve 0/4 hedefleri,
yalnız sayısal hedef, sete ait dolu/boş günler ve Mercan tema gösterilir. Gerçek alışkanlık adları, notları,
işaretleri veya yerel kayıtlardan hiçbir veri seçici önizlemesinde kullanılmaz.
Asıl widget'ın ilk düzeni, tarih yenilemesi ve veri akışı değişmez.

Android 12-14 ve uyumlu başlatıcılarda ayrı ölçeklenebilir `previewLayout`,
Android 11 ve öncesinde statik `previewImage`; Android 15+ ilk açılışta aynı
temsili RemoteViews önizlemesi bir kez yayımlanır. API hız sınırına takılırsa
statik düzen/resim yedeği kalır; yalnız başarısız deneme en erken saatte bir
yeniden denenebilir. Yeni izin veya servis yok.
[Android Developers: widget picker previews](https://developer.android.com/develop/ui/views/appwidgets/previews),
[API35 setWidgetPreview](https://developer.android.com/reference/android/appwidget/AppWidgetManager#setWidgetPreview(android.content.ComponentName,int,android.widget.RemoteViews)).
Statik resim kaynak tasarımdan üretilmiş temsilî görseldir (telefon resmi
değildir); güncellemek için isteğe bağlı geliştirici aracı
`python android/generate_widget_preview_image.py --font <Türkçe karakterleri destekleyen yerel kalın sans-serif font>`
(Pillow yalnız geliştirme aracı, APK bağımlılığı değil). Gerçek OEM başlatıcı
kabulü ayrıca gereklidir.

Gizli alışkanlık varsa sağ altta tema vurgulu `+N ↓` gösterilir; dokununca uygulama açılır. Tarih sağ üstte ayrı kalır.
