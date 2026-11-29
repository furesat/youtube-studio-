# Mimari

## Genel akış
```
Arşivler (IA, Commons, NASA, Codex'in keşfettikleri)
   │  toplama (curl, sayfa sayfa, kaldığı yerden)
   ▼
~/ArsivAvcisi/katalog.sqlite  ◄── MCP (ChatGPT/Codex, Claude Desktop)
   │  arama (FTS5) + "Claude'a sor" (sample)
   ▼
Aday listesi (proje başına)
   │  parça kes/indir (curl + ffmpeg)
   ▼
projeler/<proje>/ham, parcalar, kaynaklar.csv, kredi.txt
   │  sahne panosu (sahne_panosu.json) → sahneler.json
   ▼
montaj.py → cikti/ilk_kurgu.mp4, altyazi.srt, kredi.txt, rapor.md
   │
   ▼
Kdenlive / DaVinci Resolve (insan cilası) → YouTube
```

## Çalışma ortamı
Uygulama, Claude Artifacts'ın `desktop` yeteneğiyle Mac'te çalışır: dosya sistemi, kabuk komutları (`sqlite3`, `curl`, `ffmpeg`, `python3`), dock simgesi, pencere ayarı. Yapay zekâ çağrıları `sample` yeteneğiyle yapılır; kullanıcının kendi Claude limitinden yer.

## Veri modeli (SQLite)
| Tablo | Amaç |
|---|---|
| `klipler` | Her video bir satır: uid, kaynak, kaynak_id, koleksiyon, başlık, açıklama, yıl, dil, ülke, süre, lisans, **risk**, sayfa/medya/küçük resim adresi |
| `klipler_fts` | FTS5 tam metin dizini (başlık, açıklama, konular, koleksiyon, yazar) |
| `kaynak_durum` | Toplama imleci (cursor), alınan sayı, durum; kaldığı yerden devam için |
| `adaylar` | (proje, uid, not): proje başına seçilen klipler |
| `parcalar` | Kesilen parçalar: proje, uid, etiket, başlangıç/bitiş sn, dosya, ham dosya |
| `yeni_arsivler` | Codex'in/MCP'nin bulduğu yeni arşivler (durum: yeni, eklenecek…) |
| `ithalat_log`, `meta` | Gelen kutusu kaydı ve ayarlar |

`uid` kuralı: `ia:<identifier>`, `commons:File:<ad>`, `nasa:<id>` (Codex CSV'leri aynı kurala normalize edilir, böylece aynı klip iki kez girmez).

## Kaynaklar ve toplama
- **Internet Archive:** Scrape API (`/services/search/v1/scrape`), imleç (cursor) ile sayfa sayfa, sayfada 1000 kayıt. Not: imleç modunda `total` alanı toplam değil **kalan** sayıyı verir; uygulama toplamı yalnızca ilk sayfadan alır.
- **Wikimedia Commons:** `generator=search` + `filetype:video`, lisans `extmetadata`'dan okunur.
- **NASA Image and Video Library:** yıl yıl sayfalama.
- Aralarında 1 sn bekleme, 3 deneme, toplu işlemler tek `BEGIN…COMMIT` içinde.
- Toplama sonunda FTS dizini yeniden kurulur.
- **Gürültü filtresi:** "kamu malı etiketli tüm videolar" kaynağı oyun, yoga, podcast, vlog gibi alakasız koleksiyonları da getirir. Aramada bunlar varsayılan olarak gizlenir ("Gürültü dahil" kutusuyla açılır). Filtre koleksiyon adına bakar; liste `NOISE_TOKENS`.

## Risk etiketleri
| Etiket | Anlamı | Örnek |
|---|---|---|
| yesil | Açıkça kamu malı / CC0 | Universal Newsreels, FedFlix, NASA |
| sari | Koşullu ya da bölgeye göre değişen | Prelinger (ABD'de kamu malı, AB'de belirsiz), CC BY(-SA), kullanıcı yüklemeleri |
| kirmizi | Yeniden kullanım hakkı belirsiz/yasak, Content ID riski yüksek | Krasnogorsk/Net-Film gibi ticari arşivler |

Kullanıcı yüklemelerindeki "kamu malı" işareti güvenilir değildir; klibin gerçek kaynağı (örneğin ABD devlet filmi) ayrıca doğrulanır.

## "Claude'a sor" (sample)
1. Hızlı model: konudan 8-12 arama kelimesi.
2. Uygulama bu kelimelerle FTS araması yapar, en çok 160 aday toplar.
3. Varsayılan model (isteğe bağlı güçlü model): adayları değerlendirir, 10-16 klip seçer; her biri için rol (açılış, bağlam, ana sahne, kapanış, ek), 1-5 puan ve tek cümlelik Türkçe gerekçe verir. Aynı filmin kopyalarını teke indirir, "kullanıldı" işaretli klipleri atlar.
4. Seçilenler projenin aday listesine yazılır.

Claude klibin **içeriğini görmez**, yalnızca başlık/açıklama/yıl/süreye bakar. Hangi saniyenin kullanılacağı insan ya da ham kareleri inceleyen bir oturum tarafından belirlenir.

## Parça kesme
`curl -C -` ile ham dosya (IA'nın h.264/MPEG4 türevi; 1,5 GB üstü atlanır) `projeler/<proje>/ham/` altına iner. `ffmpeg -ss … -t … -c:v libx264 -crf 20 -an` ile kesilir (varsayılan ses kapalı). Her parça `parcalar` tablosuna, proje klasörüne de `kaynaklar.csv` ve `kredi.txt` olarak yazılır. Bir klipten başka projede parça kesilmişse kartında "kullanıldı" rozeti çıkar: aynı sahnenin birden çok kanalda kullanılmaması için.

## Montaj (montaj.py)
Girdi `sahneler.json`: sahneler → metin, ses dosyası (isteğe bağlı), klip listesi (ham dosya + saniyeler, ya da kesilmiş parça, ya da fotoğraf). İşleyiş:
- Her klip 16:9'a normalize edilir (4:3 filmde yanlar bulanık dolgu ya da siyah).
- Sahne süresi sesten (yoksa `sure_sn`, yoksa metinden tahmin) alınır; klipler fazlaysa kırpılır, azsa en çok %25 yavaşlatılır, yine azsa başa dönülür ve raporda uyarı verilir.
- Fotoğraflara yavaş zoom (Ken Burns) uygulanır.
- Altyazı cümle uzunluğuna göre zamanlanır ve videoya yakılır (`--altyazi yak|srt|yok`); her sahnenin başında kaynak kredisi birkaç saniye görünür.
- İsteğe bağlı fon müziği kısık karışır.
- Çıktı: `ilk_kurgu.mp4`, `altyazi.srt`, `kredi.txt`, `rapor.md`. `--hizli` 720p önizleme yapar.
Bu, bitmiş video değil **ilk kurgu**dur; müzik, geçiş ve ince ayar editörde yapılır.

## MCP sunucusu
`mcp/arsiv_mcp.py`, JSON-RPC 2.0 üzerinden stdio konuşur (HTTP modu isteğe bağlıdır). Araçlar: `catalog_status`, `search_clips`, `clip_detail`, `list_known_archives`, `add_archives`, `add_candidate`, `remove_candidate`, `list_candidates`, `list_cut_parts`. `ARSIV_YAZMA=0` yazan araçları kapatır. Kurulum: `mcp/KURULUM.md`.

## Gelen kutusu (Codex dosyaları)
`~/ArsivAvcisi/gelen/` içine bırakılan `arsiv_*.csv` (yeni arşivler) ve `klip_*.csv` (hazır klip satırları) okunur, `islenen/` ya da `hatali/` klasörüne taşınır. Codex'ten gelen klip bilgisi mevcut alanları ezmez, yalnızca boşları doldurur (notlar hariç). MCP kullanılıyorsa CSV taşımaya gerek kalmaz.
