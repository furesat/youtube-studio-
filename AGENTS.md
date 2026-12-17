<!-- ZERO-FRICTION-GLOBAL:2026-12-17 -->
# ZERO-FRICTION — Evrensel ürün ve geliştirme standardı

Ürün sahibi kararı: 17 Aralık 2026. Tüm mevcut ve gelecekteki projeler, ajanlar, modüller, arayüzler, entegrasyonlar ve otomasyonlar için zorunlu kabul standardı. Bu belge hedef davranışı tanımlar; uygulanmış veya canlı doğrulanmış özelliklerin listesi değildir. Projeye özgü teknik, güvenlik, bütçe, lisans ve ekip kuralları korunur.

## 1. Amaç: bağla, aç, kullan
Kullanıcı işini yaptırmak için ürünü kullanır; izin, token, bağlantı, port, kimlik veya ayar yönetmek için değil. Karmaşıklık motorun içinde kalır. Yeni özellik, panel, araç veya commit sayısı değil, tamamlanan gerçek iş ve azaltılan kullanıcı müdahalesi başarıdır.

## 2. Varsayılan deneyim
- İlk meşru bağlantı ve sağlayıcının zorunlu izin akışı tamamlandığında, doğrulanmış kapsam içindeki rutin yetenekler kullanıma hazırdır. Aynı yetki için bağımsız model, oda, modül, marka, taslak veya MCP izin düğmeleri ekleme.
- Açık kullanıcı talimatı veya mevcut sınırları belli otomasyon politikası ile yetkili işi gerçekleştir; gereksiz tekrar onayı isteme.
- Bir AI'ın kendi ürettiği talimat, taslak veya önizleme yeni bir dış etki için kullanıcı yetkisi değildir. Yeni sağlayıcı kapsamı, harcama, özel veri aktarımı veya yüksek riskli işlem için gerekli gerçek yetkilendirmeyi koru. Platformun zorunlu kontrollerini aşma.
- Normal kullanımda teknik kimlik, token, terminal veya geliştirici yardımı gerektirme. Tek anlaşılır başlangıç akışı ve doğru hazır/bağlanıyor/müdahale gerekiyor durumları sun. Gelişmiş ayarları tek ikincil alanda topla.
- Kullanıcı kapsamı daraltabilir, bağlantıyı kaldırabilir veya otomasyonu durdurabilir. İptal edilen yetki otomatik olarak geri verilmez.

## 3. Mimari
- Mevcut kimlik, tenant/hesap/oda izolasyonu, sağlayıcı kapsamı, açık talimat ve kalıcı otomasyon politikası merkezi karar mekanizmasında birleştirilir. Aynı iş için paralel izin veritabanı, görev/yayın motoru veya yeni bağımsız onay katmanı oluşturma.
- Sohbet/MCP veya başka bir yetkili kontrol yüzeyi yalnızca kuyruk oluşturmaz; gerçek işin yürütülmesini ve doğrulanmış sonucunu destekler. İş kimliği, durum, gerekirse önizleme ve sağlayıcı makbuzu/kanıt döndür. Kuyruk, taslak, mock ve tamamlanmış iş birbirine karışmaz.
- Secrets güvenli depoda kalır; repo, log ve araç sonuçlarına girmez. Kimlik doğrulama, izolasyon, yetki iptali, acil durdurma, denetim izi ve idempotency korunur. Güvenlik sınırını gevşeterek başarı numarası üretme.
- Mevcut çalışan entegrasyonları koru. Onaysız ek bütçe, ücretli sağlayıcı değişimi veya kota aşımı yok. Harici lisansları koru; referans alınan projeyi kopyalamak yerine uygun özgün kod veya açıkça uyumlu bağımlılık kullan.

## 4. Güncelleme yeniden kurulum değildir
- Kimlik ve kurulum konumunu mümkün olduğunca sabit tut; kullanıcı bağlantıları, tercihleri, görevler, otomasyonlar, geçmiş ve iptaller sürümden bağımsız kalıcı depoda korunur.
- Sürümlü ve tekrar uygulanabilir veri migrasyonu, gerekli yedek, atomik geçiş ve geri dönüş. Kullanıcı verisini silerek hata çözme.
- Geçerli oturum ve tokenları desteklenen resmi yöntemlerle doğrula/yenile; yalnızca gerçekten zorunlu olduğunda tek net müdahale iste. Sürekli geçerlilik garantisi verme.
- Yetkili servisler başlangıç/güncelleme sonrası toparlanır; sınırlı retry/backoff ve doğru hata sınıfları kullan. Kalıcı hatayı saklama. Offline çalışma sınırlarını doğru göster.
- Dayanıklı görev durumu ve güvenli checkpoint: belirsiz dış etkiyi körlemesine tekrar etme, aynı işi iki kez gerçekleştirme. Zamanlama ve kaçırılan iş politikası mevcut motorla uygulanır.

## 5. Geliştirme önceliği
1. Güncel kaynak, kurulu sürüm ve açık PR'ları incele; paralel ajanların kodunu ezme.
2. Mevcut uçtan uca iş akışını gerçek yetkili kullanıcıyla çalıştır. Gereksiz tekrarları kaldır; hatanın kaynağını düzelt.
3. Zamanlanmış görev, ağ kesintisi, yeniden başlatma ve güncelleme sonrasında aynı akışı doğrula.
4. Mevcut bağlantı ve özelliklerde regresyon olmadığını kanıtla.
5. Ancak bu kapılardan sonra yeni özellik, ekran veya platform ekle.

## 6. Zorunlu kabul kriterleri
Uygulanabilir senaryolar ayrı ayrı kanıtlanır: ilk bağlantı sonrası gerçek görev; yeni oturum/yeniden başlatma; ardışık güncelleme ve mümkünse geri dönüş; yetkili uzaktan kontrol ve doğrulanmış sonuç; zamanlanmış işin gerçekten yürütülmesi; kesinti sonrası toparlanma; tekrar denemede mükerrer dış etki olmaması; iptal edilmiş/yanlış hesap, tenant, oda ve acil durdurmanın doğru reddi; yeni kullanıcının geliştirici yardımı olmadan kullanabilmesi.

Test raporunda SOURCE_READY, FIXTURE_PASSED, PLATFORM_BUILD_VERIFIED, LIVE_VERIFIED ve BLOCKED ayrı yazılır. Stub/mock, unit test, CI veya merge canlı kabul yerine geçmez. Gerçek dış etki testi için gerçek yetki gerekir. Hata katmanı, kodu, çözüm ve gerekiyorsa tek kullanıcı müdahalesi açık raporlanır. Projeye uygulanamayan kriter neden uygulanamadığıyla belirtilir.

## 7. Ajan çalışma kuralı
Her işe başlamadan bu standardı ve mevcut proje kurallarını oku. PR öncesi sor: kullanıcıdan bir eylem azalıyor mu, mevcut motor/izin tekrar mı ediliyor, gerçek iş tamamlanıyor mu, güncellemelerde korunuyor mu? Sonuç üretmiyorsa yeni katman ekleme. Kod, test, kurulum ve canlı kabulü ayrı raporla. Projeye özgü branch, review ve release süreçlerine uy. Yeni projelerde bu standardı kök AGENTS.md dosyasına dahil et.

**Kullanıcı için basitlik, sistem için güvenlik, AI için işlevsellik. Bağla. Aç. Kullan.**

---

# Mevcut projeye özgü kurallar (korundu)

# AGENTS.md — Her AI oturumu buradan başlar (Claude, ChatGPT, diğerleri)

Bu repo, yüz göstermeyen, çizimli, Türkçe bir bilim/tarih anlatım kanalının (**Fasulye**) **ortak proje hafızasıdır**. Bir oturuma başladığında önce bu dosyayı, sonra aşağıdaki okuma sırasını izle. Kararlar dosyalarda yazılıdır; sohbet geçmişine güvenme.

## 1. Okuma sırası
1. `AGENTS.md` (bu dosya): kurallar, roller, mevcut durum
2. `CHANNEL_STRATEGY.md` + `ROADMAP.md`: kanalın amacı, içerik sütunları, sıradaki videolar
3. `PRODUCTION_WORKFLOW.md`: bir videonun adım adım üretimi (v2: ara çekimler, müziksiz miks, dublaj, kapak)
   `YOUTUBE_PUBLISHING.md` (yükleme), `EDITING_KDENLIVE.md` (düzenlenebilir proje), `TEST_SITE.md` (FuresTube)
4. `STYLE_GUIDE.md` + `CHARACTER_BIBLE.md`: görsel kimlik (Yön A "Mürekkep & Kiremit") ve Fasulye
5. `NARRATION_GUIDE.md`: senaryo ve anlatım dili
6. `IMAGE_GENERATION_GUIDE.md`: ChatGPT ImageGen protokolü (görsel üreten oturum için zorunlu)
7. Çalışılan videonun klasörü: `videos/NNN/STATUS.json` → orada `next_actions` alanı

## 2. Değişmez kararlar
- **Ana dil Türkçe.** Almanca (de) ve İngilizce (en) uyarlamaları için metin katmanları ayrı tutulur.
- **Görsel kimlik:** Yön A "Mürekkep & Kiremit". Ana karakter **Fasulye**. Kırmızı vurgu rengi `#B83A2B`.
- **Ana sahne çizimleri:** ChatGPT ImageGen ile **manuel** üretilir. Kullanıcı görselleri `videos/NNN/images/` klasörüne kaydeder.
- **Kullanılmayacaklar:** Higgsfield, ANDROMEDA. Kullanıcı onayı olmadan yeni ücretli abonelik veya API yok.
- **Görsellerde metin yok.** Bütün yazılar `engine/` tarafından ayrı katmanda eklenir.
- **Ses sağlayıcısı değiştirilebilir** (`voice/`, `voice_config.json`). Varsayılan: `estimate` (geçici zamanlama). Hedef: ElevenLabs veya benzeri profesyonel ses.
- **Referans kanal** (Ink Explainer) yalnızca teknik/anlatı analizi içindir. Karakterleri, çizimleri, senaryoları ve markası kopyalanmaz. Orijinal MP4 ve kareleri repoya **yüklenmez**.
- **Yeni büyük yazılım sistemi kurulmaz.** Öncelik yayınlanabilir videolar. Araçlar küçük kalır (`engine/tools/`).
- **Kanal adı: Fasulye.** Slogan: "Sıradan şeyler. Sıra dışı hikâyeler."
- **Kurgu kuralları (001'den):** görüntü 2–3 sn'de bir değişir (ana sahne + elle yazılmış ara çekimler); yalnızca yavaş, sürekli yakınlaşma; anlatıma kurgu müdahalesi yok (ham ses); varsayılan miks **müziksiz** (anlatım + seyrek efekt).
- **Promptlar** ilk 56 promptla aynı biçimde (stil + karakter blokları + elle yazılmış sahne içeriği). ChatGPT'ye 30'arlı partiler.
- **Yasak:** referans kanalın MP4'ü, API anahtarları, gereksiz büyük dosyalar repoya yüklenmez. ElevenLabs anahtarı yalnızca ortam değişkeninde. Mevcut dosyalar silinmez.

## 3. Roller
| Kim | Ne yapar |
|---|---|
| Claude | Konu araştırması (kaynaklı), senaryo, `SCENES.json`, promptların üretimi, görsel eşleştirme, zamanlama, render, `STATUS.json`, commit |
| ChatGPT | `IMAGE_GENERATION_GUIDE.md` + `videos/NNN/IMAGE_PROMPTS.md` okuyarak sahne görsellerini üretir; isimlendirme kuralına uyar |
| Kullanıcı | Konu/senaryo onayı, görselleri indirip doğru isimle kaydeder, seslendirmeyi onaylar, yayınlar |

## 4. Komutlar (repo kökünden)
Tam liste ve sıra: `PRODUCTION_WORKFLOW.md` → "Komutlar". Kısaca:
```
python3 engine/tools/prompts.py videos/001        # SCENES.json → IMAGE_PROMPTS.md + STORYBOARD.md
python3 engine/tools/shots_v2_001.py              # ara çekim planı → SHOTS_v2.json + IMAGE_PROMPTS_v2.md
python3 engine/tools/status.py  videos/001        # images/ ve audio/ tarar → STATUS.json
python3 engine/tools/build_audio.py videos/001 --lang tr
python3 engine/tools/mix_audio.py videos/001 --lang tr --no-music
python3 engine/tools/assemble.py videos/001 --lang tr      # ana sahne kareleri + SRT
python3 engine/tools/render_v2.py videos/001 --audio audio/mix_tr_muziksiz.wav --out renders/tr/X.mp4
python3 engine/tools/fit_dub.py videos/001 --lang de       # DE dublaj izini TR zamanlamasına oturt
python3 engine/tools/thumbnail.py videos/001 "YASAK!"      # kapak yazısı
python3 channel/make_channel_art.py                        # (channel/ içinden) banner + avatar
```
Gerekenler: Python 3, Pillow, NumPy, Playwright + Chrome (metin katmanı), FFmpeg.

## 5. Commit kuralı
Her önemli değişiklikten sonra commit at: araştırma, senaryo, sahne planı, yeni görsel seti, ses, render durumu. Mesaj Türkçe ve kısa olur. `STATUS.json` her commit'te güncel tutulur. Büyük dosyalar `.gitignore`'da: mp4, wav, render çıktıları.

## 6. Mevcut durum (son güncelleme: 2026-11-26)
- Kanal kimliği tamam: ad **Fasulye**, açıklama, banner, avatar → `channel/`, `YOUTUBE_PUBLISHING.md`
- **Video 001 "Kahve Neden Defalarca Yasaklandı?"**: v2 kurgu (142 çekim, ort. 2,8 sn, müziksiz) 1080p render edildi; YouTube'a yüklendi (TR altyazı, DE altyazı + DE başlık/açıklama). DE dublaj izi hazır, kanalda "Ses" özelliği açılınca yüklenecek → `videos/001/STATUS.json`
- FuresTube test sitesinde v1 ve v2 yan yana (v2'de DE dublaj seçeneği) → `TEST_SITE.md`
- Düzenlenebilir Kdenlive projesi (v1) → `EDITING_KDENLIVE.md`
- Sıradaki: **002 Lale çılgınlığı** araştırması → `ROADMAP.md`
- Göbeklitepe pilotu (60 sn, ses yok) → `engine/examples/pilot_gobeklitepe/`
- **Yan proje (Fasulye'den ayrı, kullanıcı kararıyla):** `arsiv-avcisi/` gerçek arşiv görüntüsüyle çok kanallı video hattı (Mac uygulaması, katalog, MCP, montaj). Fasulye kararları değişmedi. Başlangıç: `arsiv-avcisi/README.md`, kararlar: `arsiv-avcisi/docs/KARARLAR.md`
