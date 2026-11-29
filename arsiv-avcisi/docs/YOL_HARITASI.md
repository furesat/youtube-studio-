# Yol haritası (29 Kasım 2026 itibarıyla)

## Yapıldı
- [x] Katalog uygulaması: IA (Universal, FedFlix, Prelinger, NASA, Sovyet, kamu malı etiketli), Commons, NASA Library; yaklaşık 520 bin kayıt, FTS5 arama
- [x] Gelen kutusu: Codex CSV'leri (yeni arşivler, klip satırları)
- [x] Gürültü filtresi, "kullanıldı" rozeti
- [x] "Claude'a sor": konudan aday seçimi (sample)
- [x] Parça kes/indir (ffmpeg), kaynak ve lisans kaydı, kredi metni
- [x] Sahneler sekmesi + `montaj.py` ilk kurgu (sentetik klipler ve ses ile test edildi)
- [x] MCP sunucusu (Python, stdio) ve kurulum notu
- [x] İlk konu: Plowshare (metin ve sahne planı hazır)

- [x] Europeana (açık lisanslı videolar, tüm diller; ücretsiz API anahtarı gerekir) ve Library of Congress toplayıcıları eklendi. Yanıt biçimleri belgeden yazıldı, gerçek ağda denenmedi
- [x] Wellcome Collection (anahtarsız) ve NARA (ücretsiz anahtar, `x-api-key`) toplayıcıları eklendi; yanıt biçimleri denenmedi. Wellcome videoları IIIF olduğundan doğrudan indirme adresi yok, kesme elle yapılır
- [ ] TIB AV-Portal (OAI-PMH uç noktası doğrulanmadan eklenmedi), DDB (önce Europeana'ya bak)

- [!] Library of Congress toplayıcısı koddan çıkarıldı kaynak listesinden: loc.gov Cloudflare doğrulaması (HTTP 403 "Just a moment") ile betik erişimini engelliyor, aşılmaz. Kayıtların bir kısmı Internet Archive ve Commons'ta zaten var
- [x] "Motor" seçimi: Claude (sample) ya da ChatGPT (`codex exec`, ChatGPT hesabıyla giriş; ücretli API yok). Codex aracı kurulu olmalı: `npm i -g @openai/codex`, `codex login`. Denenmedi
- [x] Tartışma odası sekmesi: Furkan + Claude + ChatGPT (Codex) aynı odada; tek tek ya da birbirlerine cevap verdirerek; artı/eksi özeti; odalar `~/ArsivAvcisi/tartisma/` altında .json, dışa aktarma .md. Denenmedi

## Henüz gerçek koşulda denenmedi (Mac'te ilk deneme gerekir)
- Sahneler sekmesi uçtan uca, parça indirme/kesme, "Claude'a sor" akışı, MCP'nin ChatGPT/Claude Desktop ile bağlanması
- Mac'te `ffmpeg`/`python3` kurulumu

## Sıradaki
1. Plowshare'i uçtan uca bitir: ham filmleri indir, kareleri incele, saniyeleri belirle, ElevenLabs sesi (ses seçimi ve kredi harcaması kullanıcı onayıyla), ilk kurgu, Kdenlive cilası
2. Kanal kararı: konuya göre mi dile göre mi; kanal katmanı (proje üstünde "kanal" alanı, kanal bazlı aday listesi)
3. Konu havuzu: katalogda kanıtlı görüntüsü olan "garip olay" konuları (radyum çılgınlığı, 1939 Dünya Fuarı, Hindenburg, hipnoz deneyleri, Bikini Atolü, Mars görevi hayalleri…)
4. Ham karelerden sahne seçimi (kare çıkar, incele, saniye öner)
5. Daha fazla kaynak: Open Beelden (OAI-PMH), EFG, OSA Archivum, Codex'in bulduğu arşivler
6. Görsel (fotoğraf) arşivi: Commons, Library of Congress, Smithsonian Open Access, Met, Europeana; canlı arama + seçili toplu katman; "tanınabilir kişi" etiketi
7. FASULYE köprüleri: (a) Fırsat Motoru verisini salt okunur gösterme, (b) seçilen konuları Supabase kanıtı olarak geri yazma, (c) seçilen klipleri `videos/NNN` yapısına aktarma. Hepsi kullanıcı onayı ve repo kurallarıyla (ücretli API yok, anahtar yok)
8. İnfografik/ara grafik üretimi (Remotion benzeri; lisans koşulları kontrol edilecek)

## Bilinen sınırlar
- Aramada anahtar kelime eşleşmesi vardır; klibin içeriğini doğrulamaz.
- IA "total" alanı imleç modunda kalan sayıyı verir (sayaç düzeltildi, eski satırlarda yanlış görünebilir).
- Uygulama kodu iki yerde: `uygulama/index.html` ve `uygulama/montaj.py` (index içinde gömülü kopya). Biri değişince diğeri de güncellenmeli.

- Önizleme/indirme çakışması düzeltildi: aynı dosyaya iki ffmpeg yazınca bozuk (çift moov) dosya oluşuyordu. Artık geçici dosyaya yazılıp taşınıyor, aynı iş ikinci kez başlamıyor.

- Plowshare test videosu (v3) uçtan uca çalıştı: ElevenLabs sesi + arşiv kesitleri + grafik kartları. Ayrıntı: `projeler/plowshare/TEST_VIDEO.md`.
