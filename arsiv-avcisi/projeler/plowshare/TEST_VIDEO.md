# Plowshare test videosu (ilk uçtan uca deneme)

Durum: v3 hazır, kullanıcı izledi, "sorun yok" dedi (30 Kasım 2026). Süre 3:01, 1280x720, İngilizce anlatım (ElevenLabs, "Jim - Weathered, Calm Narrator", eleven_multilingual_v2, 2.049 karakter).

Hat (hepsi Mac'te `~/ArsivAvcisi/projeler/plowshare-test/` içinde çalışır):
1. `kontak.py`: arşiv filmlerinden aralıklı karelerle kontak sayfası (hangi saniyede ne var).
2. `kes.py`: seçilen saniyeleri internetten sadece o bölümleri çekerek keser (`klipler/`).
3. `montaj_v3.py`: anlatım sesi (`anlatim.mp3`) + `anlatim_metin.txt` paragraf zamanlarına göre grafik kartları (başlık, zaman çizelgesi, kesit çizimi, krater diyagramı, tablo, sayaçlar) ve klipleri dizer.
4. `altyazi.py`: sadece inceleme için EN+TR altyazı yakar.

Kaynak filmler (archive.org): Plowshar1961, Plowshar1961_2, ProjectSedanNuclearTest, SchoonerEventPlowshareProgram1968. Kontak sayfaları ayrıca ProjectGnome, NuclearExcavation…, 0418_Plowshare… için üretildi/üretilecek.

Bilinenler / eksikler:
- Önizleme dosyaları 360p türevden; gerçek yayın için daha yüksek kalite dosya seçilmeli.
- Klip saniyeleri tahminle seçildi (10-19 sn aralıklı kare); ince ayar için sık kareli kontak sayfası gerekir.
- Gnome sahnesi (4. paragraf) Gnome filminden gerçek görüntü almadı.
- Fotoğraf ve yapay görsel boşlukları henüz yok.
- Kaynak/kredi dosyası `kaynaklar.txt` kes.py ile üretiliyor; yayından önce kredi.txt ile birleştirilmeli.
- Rakamlar yayından önce LLNL / DOE kaynaklarından tekrar doğrulanmalı.
