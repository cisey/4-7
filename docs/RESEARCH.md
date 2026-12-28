# İlk ürün araştırması (28 Aralık 2026)

Kaynak: Burak Tamaç, [4/7 yöntemi ile atomik alışkanlıklara tutunmak](https://btamac.substack.com/p/47-yontemi-ile-atomik-alskanlklara). Önceki proje notu bir Scriptable koduna atıfta bulunuyor; bu araştırmada Substack sayfası HTTP 403 verdi, doğrudan kod adresi ve yeniden kullanım lisansı doğrulanamadı. Yöntemden ilham alınır, metin/arayüz/Scriptable kodu kopyalanmaz.

| Proje | Doğrulanan yaklaşım | Karar |
|---|---|---|
| [Loop Habit Tracker](https://github.com/iSoron/uhabits) | GPL-3.0; Android, çevrimdışı, esnek haftalık hedefler. | Esnek haftalık hedefin değerini gösteriyor; native altyapı ve diğer özellikler ilk hedef için fazla. |
| [OpenHabits](https://github.com/PGrayCS/openhabits) | MIT; bağımlılıksız istemci tarafı, çevrimdışı PWA, JSON yedek, oyunlaştırma. | Bağımlılıksız PWA'nın uygunluğunu gösteriyor; XP, rozet ve günlük görevler alınmadı. |
| [Ritual](https://github.com/tangent-labs-dev/ritual) | MIT; Next.js/React, yerel IndexedDB, çevrimdışı uygulama kabuğu ve dışa aktarma. | Sunucu gereksiz; framework ve istatistikler bizim küçük MVP kapsamımızı büyütür. |

**Karar:** yeni ve bağımsız HTML/CSS/JS. 4/7'nin farkı, her haftanın yedi gününü doğrudan işaretleyip varsayılan dört ayrı güne ulaşmak. Giriş, reklam, takip, sunucu, üçüncü taraf bağımlılık, zamanlayıcı, seri baskısı, oyunlaştırma, bildirim, grafik ve Android widget yok. Kullanıcı deneyimi için önce PWA; gerçek cihazda widget ihtiyacı çıkarsa native ayrı değerlendirilir.
