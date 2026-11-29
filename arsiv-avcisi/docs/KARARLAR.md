# Kararlar ve gerekçeler

Son güncelleme: 2026-11-29. Karar sahibi: kullanıcı. Bu dosya sohbetlerde alınan kararları ve nedenlerini kayda geçirir.

## 1. Neden gerçek arşiv görüntüsü?
Mevcut yapay zekâ/çizim ağırlıklı sistem (Fasulye) yeterince izlenmiyor. Bentropi tarzı kısa hikâye videolarında gerçek arşiv görüntüsü kullanmak, yapay zekâ görselinden daha güvenilir ve ayırt edici bulundu. Ses yine yapay zekâ ile (ElevenLabs vb.) üretilir; önemli olan konulardan **kısa kesitler** göstermek, uzun video gerekmez.

## 2. Hedef ve diller
Küresel, özellikle Avrupa (Almanya, Norveç, Fransa). Ana ses İngilizce; sonra YouTube çoklu ses izleriyle Almanca/Fransızca/Türkçe vb. Arşivler hangi dilde olursa olsun taranır (Rusça dahil), çünkü ses sonradan yeniden yapılır ve özgün görüntü bu sayede çıkar.

Not (29.11.2026): Almanca, Norveççe ve İsveççe **kanal ses dilleridir**; arşiv taraması dilden bağımsız, her dilde yapılır.

## 3. Gri alan
Kullanıcı gri alana girilebileceğini söyledi. Sistem bunu **gizlemez**: her klibin riski (yesil/sari/kirmizi) ve kaynağı kayıtlıdır; her parça için `kaynaklar.csv` ve `kredi.txt` üretilir. Amaç, bir hak sahibi itiraz ettiğinde elde kanıt olması.

## 4. Mimari kararlar
- **Ücretli API yok.** Claude çağrıları uygulamanın `sample` yeteneğiyle, kullanıcının kendi Claude limitinden yapılır. Listeleme/filtreleme/indirme kodla ve ücretsiz yapılır; Claude yalnızca kısa listede seçim yapar.
- **Önce tüm liste (katalog), sonra seçim, en son indirme.** Videolar topluca indirilmez.
- **Yerelde çalışır.** Veri `~/ArsivAvcisi/` altında, repoda değil.
- **Görsel arşivi** (fotoğraf) için canlı arama + seçili toplu katman önerildi; henüz yapılmadı (`YOL_HARITASI.md`).
- **Kendi video editörümüzü yazmıyoruz.** Sahne panosu + otomatik ilk kurgu bizim; son cila Kdenlive/DaVinci'de. Nedeni: editör (zaman çizelgesi, oynatma, kodek, geri alma) çok pahalı, farkımız orada değil.
- **MCP:** ChatGPT/Codex ve Claude Desktop için yerel (stdio) sunucu; web için HTTP+tünel isteğe bağlı ve riskli.

## 5. Fasulye ile ilişki ve çakışma (kullanıcı onayı bekleyen noktalar)
- `AGENTS.md` değişmez kararları: ana dil Türkçe, görsel kimlik "Mürekkep & Kiremit", ana sahneler ChatGPT ImageGen, yeni büyük yazılım sistemi kurulmaz. Arşiv Avcısı bunların hiçbirini değiştirmedi; **ayrı yan proje** olarak eklendi.
- Kullanıcı sonradan "tek yeni kanal değil, **birçok kanal**" olacağını söyledi. Fasulye olduğu gibi kalır.
- **Açık soru:** Kanallar konuya göre mi (Soğuk Savaş, uzay, felaketler, geçmişin hayal ettiği gelecek…), dile göre mi ayrılacak? Öneri: **konuya göre ayır, her kanalda çoklu ses dili kullan**. Kullanıcı henüz yanıtlamadı.
- **Kanal başına ayrı kimlik şart:** YouTube'un "tekrar eden/yeniden kullanılmış içerik" ve "şablonla toplu üretilmiş içerik" kuralları video değil **kanal** düzeyinde değerlendirilir (2026 başı bilgi; karar öncesi güncel politika sayfasından doğrulanmalı). Aynı format, ses ve kurguyu çok kanalda çoğaltmak para kazanmayı kaybettirebilir. Her kanal kendi konusu, anlatıcı sesi, görsel kimliği ve yayın ritmiyle ayrışmalı.
- Aynı klip iki kanalda kullanılmaz: uygulama "kullanıldı" rozetiyle uyarır.

## 6. Telif ve YouTube notları (kısa, kesin hüküm değildir)
- Content ID klibin uzunluğuna bakmaz; kamu malı görüntü de yanlışlıkla işaretlenebilir. Bu yüzden her parçanın kaynağı ve lisansı saklanır.
- ABD'de formalite kaçırılarak kamu malı olmuş yapımlar (ör. Prelinger'deki bazı filmler) AB'de aynı sonucu vermez (AB'de formalite koşulu yok; ömür + 70 yıl). Bu yüzden Prelinger varsayılan **sarı**dır. ABD federal kurum yapımları (NASA, FedFlix, DOE/AEC filmleri) genelde ABD'de kamu malıdır.
- Sovyet dönemi yapımlar Rusya'da 1993 yasasına göre korunuyor olabilir; "PD-Soviet" varsayımına güvenme.
- Ticari arşivler (ör. Net-Film, Krasnogorsk) kırmızı: izlemek serbest olsa da yeniden kullanım serbest değil.
- Kişilik hakları (Almanya'da kendi görüntüsü hakkı, Fransa'da droit à l'image) telif süresinden bağımsızdır; özellikle fotoğraf ve sıradan insanların tanınabilir görüntüleri için ayrıca dikkat edilmeli.
- YouTube'da yapay zekâ ile ses/anlatım kullanmak tek başına yasak değildir; sorun özgünlük ve toplu üretim.
- RPM verileri kaynaktan kaynağa çok değişir (Norveç, Danimarka, İsviçre ve Avustralya genelde en yüksekler arasında); bunları kesin rakam olarak kullanma.

## 7. Çalışma biçimi
- Claude: araştırma, senaryo, aday seçimi (başlık/açıklamaya göre), kod, kayıt.
- Codex: günlük arşiv keşfi (`CODEX_GUNLUK_PROMPT.md`).
- Kullanıcı: konu ve metin onayı, seçilen görüntüleri izleyip saniyeleri doğrulama, ses seçimi, yükleme.
- Claude görüntünün içini kendiliğinden bilmez; ham dosyalar indikten sonra kare çıkarıp inceleyerek (yerel oturumda) sahne seçimi yapılabilir.
