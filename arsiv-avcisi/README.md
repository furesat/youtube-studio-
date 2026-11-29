# Arşiv Avcısı

Gerçek arşiv görüntüleriyle (telifi bitmiş ya da serbest) kısa hikâye videoları yapmak için bir **Mac masaüstü uygulaması** ve çevresindeki hat: katalog, aday seçimi, parça kesme, sahne panosu, ilk kurgu, MCP köprüsü.

> **Durum notu (2026-11-29):** Bu klasör Fasulye kanalından **ayrı bir yan projedir**. Fasulye kararları (Türkçe, çizimli "Mürekkep & Kiremit", ChatGPT ImageGen) değişmedi. Arşiv Avcısı ise birden çok yeni kanal için gerçek arşiv görüntüsü hattıdır. Bu, `AGENTS.md` içindeki "yeni büyük yazılım sistemi kurulmaz" ilkesiyle çelişir; kullanıcının açık kararıyla yan proje olarak eklendi. Ayrıntı: `docs/KARARLAR.md`.

## Ne işe yarar
1. **Katalog:** Internet Archive (Universal Newsreels, FedFlix, Prelinger, NASA, Sovyet koleksiyonları…), Wikimedia Commons ve NASA Image Library'nin **tüm** video listesini kendi bilgisayarına SQLite olarak toplar (yaklaşık 520 bin kayıt, 29 Kasım 2026). Videolar indirilmez, sadece liste, küçük resim ve lisans bilgisi tutulur.
2. **Seçim:** Konuya göre arar. "Claude'a sor" düğmesi konuyu alır, arama kelimeleri çıkarır, katalogdan aday toplar, en iyi 10-16 klibi gerekçesiyle seçer. Bu iş normal Claude kullanım limitinden yer, **ücretli API kullanmaz**.
3. **İndirme ve kesme:** Seçilen filmin sadece gereken saniyelerini ffmpeg ile keser; her parçanın kaynağını ve lisansını kaydeder (`kaynaklar.csv`, YouTube açıklaması için `kredi.txt`).
4. **Sahne panosu ve ilk kurgu:** Anlatım metni sahnelere bölünür, kliplerle eşleştirilir, ses dosyalarıyla birlikte `montaj.py` altyazılı ve kaynak kredili bir ön izleme videosu üretir. Son cila Kdenlive ya da DaVinci Resolve'da yapılır.
5. **MCP köprüsü:** ChatGPT/Codex ve Claude Desktop, kataloğa yerel MCP sunucusuyla bağlanır; günlük arşiv keşfi CSV taşımadan yapılır.

## Klasör yapısı
```
arsiv-avcisi/
  uygulama/index.html    Uygulamanın kaynağı (Claude Artifact; bkz. "Geri yükleme")
  uygulama/montaj.py     İlk kurgu betiği (index.html içine de gömülüdür; ikisini eş tut)
  mcp/arsiv_mcp.py       MCP sunucusu (yalnızca Python standart kütüphanesi)
  mcp/KURULUM.md         Codex/ChatGPT, Claude Desktop bağlama adımları
  docs/MIMARI.md         Veri modeli, kaynaklar, toplama, seçim, montaj, MCP
  docs/KARARLAR.md       Kararlar, gerekçeler, risk ve telif notları, Fasulye ile ilişki
  docs/CODEX_GUNLUK_PROMPT.md  Günlük arşiv keşfi için hazır prompt
  docs/YOL_HARITASI.md   Yapılanlar ve sıradakiler
  projeler/plowshare/    İlk video: anlatım metni ve sahne planı
```

## Hızlı başlangıç (Mac)
1. Uygulama bir **Claude Artifact**'tır ("Arşiv Avcısı"). Claude masaüstü uygulamasında menüsünden "Install as app" ile kurulur; ilk açılışta tam erişim izni ister.
2. Veriler `~/ArsivAvcisi/` altında durur (katalog, gelen/giden klasörleri, projeler). Bu klasör **repoya konmaz**.
3. **Kaynaklar** sekmesinde "Seçilileri topla" ile kataloğu doldur. Kesilirse kaldığı yerden devam eder.
4. **Ara** sekmesinde ara ya da "Claude'a sor" ile aday seç. **Sahneler** sekmesinde metni sahnelere böl, klipleri yerleştir, "İlk kurguyu üret"e bas.
5. Gerekenler: `sqlite3`, `curl` (Mac'te hazır), `python3` ve `ffmpeg` (`brew install ffmpeg`).

## Geri yükleme
Uygulamanın tek doğruluk kaynağı Claude'daki artifact'tır; `uygulama/index.html` bunun bir anlık görüntüsüdür. Artifact kaybolursa bu dosya yeni bir artifact olarak yayınlanır; `desktop` ve `sample` yetenekleri yeniden bildirilmelidir.

## Gizlilik ve güvenlik
- Repoda API anahtarı, katalog veritabanı, indirilmiş video yoktur.
- MCP sunucusu varsayılan olarak yalnızca yerel (stdio) çalışır. İnternete açmak (HTTP + tünel) bir şifreli adres gerektirir ve riskli olduğu için `mcp/KURULUM.md`'de uyarılarla anlatılmıştır.
