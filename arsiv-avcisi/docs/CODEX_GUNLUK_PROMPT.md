# Günlük arşiv keşfi: Codex promptu

Amaç: her gün farklı ülke/dil odağıyla yeni arşivler bulmak. İki yol var: (A) MCP bağlıysa doğrudan araçlarla ekler, (B) CSV üretir ve `~/ArsivAvcisi/gelen/` klasörüne bırakılır.

Model notu (29 Kasım 2026): bu iş açık uçlu araştırma ve lisans doğrulaması olduğu için güçlü model (Sol), orta akıl yürütme seviyesiyle başlanması önerildi; limit yetmezse Terra. İlk günlerde çıkan adreslerin birkaçı elle açılıp uydurma olup olmadığı kontrol edilir.

## Prompt
```
Görevin: Telifi bitmiş, kamu malı veya serbest lisanslı ARŞİV VİDEO KAYNAKLARINI (film, haber filmi, belgesel, devlet arşivi) bulmak. Tek tek videoları değil, arşivin kendisini (koleksiyon/site/portal) arıyorsun. Bugünkü tarih: [BUGÜNÜN TARİHİ]. Bugünün odağı: [ÜLKE/DİL, örn. Baltık ve İskandinav arşivleri]

Kapsam:
- Dünyanın her ülkesi ve dili (Rusça, Almanca, Fransızca, İspanyolca, Çekçe, Lehçe, Macarca, İskandinav dilleri, Japonca, Çince…). Dil önemli değil, ses sonradan yeniden yapılacak.
- İçerik: haber filmleri, savaş ve Soğuk Savaş, uzay, bilim ve teknoloji, şehir hayatı, felaketler, endüstri, propaganda, eğitim filmleri, devlet ve kurum arşivleri.
- Özellikle: ulusal film arşivleri, devlet ve belediye arşivleri, üniversite ve kütüphane koleksiyonları, Europeana ve Avrupa portalları, Wikimedia Commons kategorileri, Internet Archive koleksiyonları, yayıncı kuruluş arşivleri, askeri ve uzay ajansı arşivleri.

Her arşiv için kontrol et:
1. Gerçekten izlenebilir veya indirilebilir video var mı? Sadece katalog kaydı olanları alma.
2. Lisans durumu nedir? Sayfadaki lisans metnini oku, tahmin yürütme.
3. Toplu liste alınabiliyor mu (API, OAI-PMH, sitemap, RSS, dışa aktarma)? Adresini yaz.

Risk etiketi (tam bu üç değerden biri): yesil (açıkça kamu malı/CC0), sari (koşullu veya bölgeye göre değişiyor), kirmizi (yeniden kullanım belirsiz/yasak, Content ID riski yüksek).

Kurallar:
- ÖNCE bilinen arşivleri al (MCP: list_known_archives, ya da ekli arsiv_bilinenler.csv) ve aynı url'yi TEKRAR ETME.
- Her gün en az 15, en fazla 30 YENİ arşiv. Kalite sayıdan önemli.
- Emin olmadığın bilgiyi uydurma; boş bırak veya notlara "doğrulanamadı" yaz.
- url'ye sadece gerçekten açıp gördüğün adresleri yaz.
- notlar en çok 1-2 cümle; lisansta dikkat edilecek noktayı yaz.
- Sovyet sonrası yapımlar gibi "kamu malı" ilan edilse de aslında telifli olabilecek içeriği notlarda belirt.

Çıktı (B yolu): arsiv_[YYYY-MM-DD].csv, UTF-8, virgül, sütunlar tam bu sırayla:
arsiv_adi,url,ulke,dil,icerik_turu,donem,tahmini_video_sayisi,lisans_durumu,risk,erisim_yontemi,toplu_liste_url,notlar,bulma_tarihi
Çıktı (A yolu): add_archives aracını aynı alanlarla çağır.
```
