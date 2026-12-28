# 4/7 Android pilot
Android 7+ (API 24), hedef API 35. Küçük bağımsız Java kabuğu; web/PWA ile aynı HTML, CSS ve model dosyalarını APK içine alır. Sunucu, ücretli servis, reklam, hesap, ağ veya depolama izni yok. WebView güncel olmalıdır (özellikle JavaScript modülleri, dialog ve yerel depolama); Android sürümü tek başına uyumluluk garantisi değildir.

- Ana ekran ve tarih/hafta hesabı mevcut web uygulamasıyla aynı, Android'de gereksiz başlık/açıklama gizlenir. Hedefler ve günler cihazda saklanır. Web sürümüyle otomatik eşitleme yok; taşımak için JSON yedek kullanılır.
- Yedekleme ve yükleme Android sistem dosya seçicisi üzerinden, yalnız kullanıcının seçtiği belgeye yapılır. 2 MB UTF-8 sınırı korunur. İçe aktarma aynı şema doğrulamasına ve değiştirme onayına tabidir. Dosya seçici açılırken mevcut sürüm yakalanır.
- Geri tuşu açık formu veya ayarları kapatır, geçmiş haftadan bu haftaya döner; aksi halde uygulamadan çıkar.
- Yerel HTTPS varlıkları yalnız sabit izin listesiyle WebView'e sağlanır; ağ erişimi, dosya/content URL erişimi ve dış gezinme kapalı. Android WebViewAssetLoader yaklaşımı, bağımlılıksız sabit varlık eşleme ile uygulanmıştır. [Android Developers: yerel içerik](https://developer.android.com/develop/ui/views/layout/webapps/load-local-content), [belge seçici](https://developer.android.com/training/data-storage/shared/documents-files), [edge-to-edge](https://developer.android.com/develop/ui/views/layout/edge-to-edge).
- Google/Android otomatik yedekleme ve cihaz aktarımı kapatılmıştır; kullanıcı JSON yedeğini saklamalıdır.

## Derleme ve cihaz kabulü
GitHub Actions üzerinde resmi SDK platform 35/build-tools 35.0.0, Java 17 ve SDK araçlarıyla `bash android/build.sh`. Gradle veya üçüncü taraf bağımlılık yok. `android/build/4-7-android-pilot.apk` + SHA256 dosyası oluşturulur. APK kurulum için **geçici pilot anahtarıyla** imzalanır. Bu deneme anahtarı CI çalışmaları arasında saklanmaz; sonraki farklı imzalı APK mevcut kurulumu güncelleyemez. Uygulamayı kaldırmadan önce mutlaka JSON yedeğini al. Kalıcı dağıtım için kullanıcıya ait güvenli imza anahtarı ayrıca planlanır.

Cihazda: uçak modunda aç, alışkanlık ekle ve gün işaretle, uygulamayı kapat/aç, başlık/haftayı kontrol et, geri tuşunu dene, yedek kaydet ve geri yükle, iptal et, aydınlık/koyu tema, ekran döndürme. Gerçek cihaz kabulü olmadan ana dala birleştirme veya mağaza yayını yok. 

## Widget pilot (0.2)
Ana ekrana 4/7 widget'ı eklenebilir; seçili alışkanlığın haftalık hedefi ve yedi günü görünür. Widget'a dokunmak seçili alışkanlığa gider; **doğrudan işaretleme yapmaz**. Birden çok widget ayrı alışkanlık seçebilir; seçilen alışkanlık arşivlenirse otomatik başka birine dönmez. Android 12+ başlatıcılarda yeniden yapılandırma desteklenir; eski/uyumsuz başlatıcılarda widget'ı kaldırıp yeniden eklemek gerekebilir.

Tek gerçek kayıt deposu uygulamanın yerel WebView verisidir. Widget yalnız doğrulanmış, notları ve geçmiş kayıtları içermeyen küçük bir görüntü özeti alır. Uygulama yazmadan önce özeti geçersiz kılar, sonra yeni görüntüyü üretir. Tarih/saat/saat dilimi/yerel ayar değişiminde ve Android'in periyodik güncellemesinde tarih kontrolü yapılır; eski görüntüde ilerleme gösterilmez ve uygulamayı açma çağrısı görünür. Android, arka plan widget güncellemelerini geciktirebilir; bu nedenle görünümde tarih açıkça yazılır. Widget'ın güncel bilgisi için uygulamayı açmak yeterlidir. Ek alarm, ağ veya depolama izni yok.

CI yalnız test için ayrı bir AppWidgetHost uygulaması derler; bu, gerçek Android platform widget'ını görüntüler/bağlar, kullanıcı APK'sına dahil değildir. Başlatıcıya özgü yerleşim ve yeniden yapılandırma fiziksel cihazda ayrıca denenir.

## Takvim geçmişi (0.3)
Android ana ekranda Haftalık/Aylık/Yıllık görünüm. İlk ve bugünkü hafta oklarının pasif olması önceki kayıt veya gelecek gün olmamasındandır; geçmiş dönem varsa önceki/sonraki çalışır, Bugün düğmesi bugünkü döneme döndürür. Ay görünümü günlük işaretleri ve tüm haftayı kapsayan hedef sayısını gösterir. Yıl görünümü haftaları başlangıç ayına/yılına göre yalnız bir kez sayar; tamamlanan kapalı haftalar / izlenen kapalı haftalar, bugünkü hafta ayrı gösterilir. Takip öncesi ve gelecekteki günler başarısız sayılmaz, arşivde tarihi bilinmeyen işaretsiz günler/noksan haftalar hakkında varsayım yapılmaz. Aylık/yıllık görünüm salt okunurdur; haftalık görünümde mevcut açık kurallarla işaret düzeltilebilir. JSON yedek biçimi değişmez.

## Duraklatma ve son yedek (0.4)
Güncel haftayı alışkanlığın düzenleme formundan duraklat/sürdür. İşaretler ve hedef kayıtları korunur; duraklatılan hafta hedef toplamına dahil edilmez. Ay ve yıl görünümünde Ⅱ işareti, widget'ta duraklatıldı bilgisi bulunur. Hafta başlangıcı değiştirilirse duraklatma kaydı, önceki haftanın ortasındaki sabit takvim tarihine göre yeni haftaya atanır; kullanıcı başlamadan önce yeniden gruplamayı onaylar. Son başarılı JSON yedek kaydetme zamanı yalnız yerel cihazda tutulur; iptal, geri yükleme, kurtarma dosyası veya hata zamanı değiştirmez. Yedek biçimi 2, önceki biçim 1 kayıpsız okunur. Eski v1 web sürümü v2 yedeğini desteklemez; yedekleri eski sürüme dönüştürme girişimi duraklatma kaybı yaratacağından otomatik yapılmaz.
