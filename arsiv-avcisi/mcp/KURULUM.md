# Arşiv Avcısı MCP: kurulum

Bu sunucu kataloğu (`~/ArsivAvcisi/katalog.sqlite`) yapay zekâ istemcilerine açar. Mac açıkken çalışır.
Ek kurulum yok: yalnızca Python 3 gerekir (Terminal'de `python3 --version`).

Önce `arsiv_mcp.py` dosyasını `~/ArsivAvcisi/mcp/arsiv_mcp.py` konumuna kopyala (uygulama ilk açıldığında klasör oluşur).

Araçlar: `catalog_status`, `search_clips`, `clip_detail`, `list_known_archives`, `add_archives`,
`add_candidate`, `remove_candidate`, `list_candidates`, `list_cut_parts`.

## 1) Codex / ChatGPT masaüstü uygulaması (önerilen, tünel gerekmez)

    codex mcp add arsiv -- python3 /Users/<kullanici>/ArsivAvcisi/mcp/arsiv_mcp.py

ya da `~/.codex/config.toml`:

    [mcp_servers.arsiv]
    command = "python3"
    args = ["/Users/<kullanici>/ArsivAvcisi/mcp/arsiv_mcp.py"]

ChatGPT masaüstünde: Ayarlar > MCP sunucuları > Sunucu ekle > STDIO. Aynı ayar CLI, IDE eklentisi ve masaüstü uygulaması arasında ortaktır.

Günlük keşif için Codex'e: "Önce `list_known_archives`'i çağır, yeni bulduklarını `add_archives` ile ekle." Arşivler uygulamada Gelen kutusu > Yeni arşivler listesine düşer.

## 2) Claude Desktop
`~/Library/Application Support/Claude/claude_desktop_config.json`:

    {"mcpServers": {"arsiv": {"command": "/usr/bin/python3", "args": ["/Users/<kullanici>/ArsivAvcisi/mcp/arsiv_mcp.py"]}}}

Claude Desktop'u tamamen kapatıp aç.

## 3) ChatGPT web (isteğe bağlı, daha riskli, denenmedi)
Web sürümü yerel program çalıştıramaz; internetten erişilen HTTPS adresi ister.

    ARSIV_YAZMA=0 python3 ~/ArsivAvcisi/mcp/arsiv_mcp.py --http 8765
    cloudflared tunnel --url http://127.0.0.1:8765

Ekranda yazan gizli adresi (`…/mcp/<uzun-anahtar>`) özel bağlayıcı olarak ekle, kimlik doğrulama: yok.
Bu adres bir şifre gibidir; bilen herkes kataloğu okuyabilir. Adres tünel her açıldığında değişir. Önce 1. seçeneği dene.

## Kapatmak
Sunucu yalnızca istemci açıkken çalışır. Kaldırmak için config satırını sil.

## Tartışma odası araçları (v1.1)
`list_discussions`, `read_discussion`, `add_discussion_message`: uygulamadaki Tartışma sekmesindeki odaları okur ve mesaj ekler (`~/ArsivAvcisi/tartisma/`). Böylece ChatGPT ve Claude Desktop kendi sohbetlerinde de "tartışmada ne konuştuk" sorusuna cevap verebilir. MCP sunucusu güncellendikten sonra istemciyi (ChatGPT/Claude Desktop) kapatıp açmak ya da MCP'yi kapatıp açmak gerekir.
