#!/usr/bin/env python3
"""Arşiv Avcısı MCP sunucusu (yalnızca Python standart kütüphanesi, kurulum gerektirmez).

Arşiv Avcısı uygulamasının kataloğunu (~/ArsivAvcisi/katalog.sqlite) yapay zekâ
istemcilerine açar: Codex / ChatGPT masaüstü uygulaması, Claude Desktop ve benzerleri.

Çalıştırma (istemci bunu kendisi başlatır):
    python3 ~/ArsivAvcisi/mcp/arsiv_mcp.py              # stdio (önerilen, yalnızca bu bilgisayar)
    python3 ~/ArsivAvcisi/mcp/arsiv_mcp.py --http 8765  # isteğe bağlı: HTTP (tünel gerekir)

Ortam değişkenleri:
    ARSIV_DB     katalog dosyası (varsayılan ~/ArsivAvcisi/katalog.sqlite)
    ARSIV_TOKEN  --http modunda gizli yol anahtarı (yoksa rastgele üretilir ve yazdırılır)
    ARSIV_YAZMA  "0" yaparsan yazan araçlar kapanır (salt okunur)
"""
import datetime
import json
import os
import re
import sqlite3
import sys
import json
import unicodedata

VERSION = "1.1"
DB = os.environ.get("ARSIV_DB") or os.path.expanduser("~/ArsivAvcisi/katalog.sqlite")
WRITE = os.environ.get("ARSIV_YAZMA", "1") != "0"
SUPPORTED = ["2025-06-18", "2025-03-26", "2024-11-05"]

NOISE = ["gamevideos", "Fightcade", "yoga", "spirituality", "podcast", "mirrortube",
         "social-media-video", "vlogs", "bliptv", "prelinger_mashups", "childrenstelevision"]
NOISE_SQL = "(k.koleksiyon IS NULL OR NOT (" + " OR ".join("k.koleksiyon LIKE '%%%s%%'" % t for t in NOISE) + "))"

PLAY_SQL = ("(k.uid LIKE 'ia:%' OR k.uid LIKE 'commons:%' OR k.uid LIKE 'nasa:%' OR (k.medya_url LIKE 'http%' AND ("
            + " OR ".join("lower(k.medya_url) LIKE '%%.%s'" % e for e in ["mp4", "m4v", "mov", "webm", "ogv", "mpg", "mpeg", "avi"]) + ")))")

LIST_COLS = ("k.uid,k.baslik,k.yil,k.kaynak,k.koleksiyon,k.risk,k.sure,k.lisans,k.sayfa_url,"
             "substr(coalesce(k.aciklama,''),1,220) AS aciklama")


def con():
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA busy_timeout=8000")
    return c


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def rows(sql, args=()):
    with con() as c:
        return [dict(r) for r in c.execute(sql, args).fetchall()]


def norm_risk(v):
    v = str(v or "").lower()
    if re.search(r"ye[sş]il|green|g[uü]venli", v):
        return "yesil"
    if re.search(r"sar[iı]|yellow|gri|gray|grey|amber", v):
        return "sari"
    if re.search(r"k[iı]rm[iı]z[iı]|\bred\b", v):
        return "kirmizi"
    return None


def fts_query(s):
    toks = [t for t in re.sub(r'["*^():{}\[\]+\-]', " ", str(s or "")).split() if t]
    return " ".join('"%s"*' % t for t in toks)


def has_table(name):
    return bool(rows("SELECT 1 FROM sqlite_master WHERE name=?", (name,)))


# ---------------------------------------------------------------- araçlar
def t_catalog_status(a):
    out = {
        "db": DB,
        "total_clips": rows("SELECT COUNT(*) n FROM klipler")[0]["n"],
        "by_risk": {(r["risk"] or "yok"): r["n"] for r in rows("SELECT risk, COUNT(*) n FROM klipler GROUP BY risk")},
        "sources": rows("SELECT anahtar, alinan, durum, son_calisma FROM kaynak_durum ORDER BY anahtar"),
        "new_archives_pending": rows("SELECT COUNT(*) n FROM yeni_arsivler WHERE durum='yeni'")[0]["n"],
        "projects": rows("SELECT proje, COUNT(*) adaylar FROM adaylar GROUP BY proje ORDER BY adaylar DESC"),
        "note": "Aramada oyun/yoga/podcast gibi gürültü koleksiyonları varsayılan olarak gizlidir.",
    }
    if has_table("parcalar"):
        out["cut_parts"] = rows("SELECT proje, COUNT(*) parca FROM parcalar GROUP BY proje")
    return out


def t_search_clips(a):
    limit = max(1, min(60, int(a.get("limit") or 20)))
    offset = max(0, int(a.get("offset") or 0))
    where, args, frm = [], [], "klipler k"
    q = str(a.get("query") or "").strip()
    order = "k.indirme_sayisi DESC"
    used_fts = False
    if q:
        m = fts_query(q)
        if m:
            frm += " JOIN klipler_fts ON klipler_fts.rowid=k.rowid"
            where.append("klipler_fts MATCH ?")
            args.append(m)
            order = "bm25(klipler_fts)"
            used_fts = True
    if a.get("risk"):
        where.append("k.risk=?")
        args.append(norm_risk(a["risk"]) or a["risk"])
    if a.get("source"):
        where.append("k.kaynak=?")
        args.append(a["source"])
    if a.get("collection"):
        where.append("k.koleksiyon LIKE ?")
        args.append("%" + a["collection"] + "%")
    if a.get("year_from"):
        where.append("k.yil>=?")
        args.append(int(a["year_from"]))
    if a.get("year_to"):
        where.append("k.yil<=?")
        args.append(int(a["year_to"]))
    if not a.get("include_noise"):
        where.append(NOISE_SQL)
    if not a.get("include_unplayable"):
        where.append(PLAY_SQL)
    w = (" WHERE " + " AND ".join(where)) if where else ""
    total = rows("SELECT COUNT(*) n FROM %s%s" % (frm, w), args)[0]["n"]
    items = rows("SELECT %s FROM %s%s ORDER BY %s LIMIT ? OFFSET ?" % (LIST_COLS, frm, w, order), args + [limit, offset])
    return {"total": total, "returned": len(items), "offset": offset, "full_text": used_fts, "clips": items}


def t_clip_detail(a):
    r = rows("SELECT * FROM klipler WHERE uid=?", (a.get("uid"),))
    if not r:
        return {"error": "uid bulunamadı"}
    d = r[0]
    d["candidate_in"] = [x["proje"] for x in rows("SELECT proje FROM adaylar WHERE uid=?", (a["uid"],))]
    if has_table("parcalar"):
        d["cut_in"] = rows("SELECT proje, etiket, bas_sn, bit_sn FROM parcalar WHERE uid=?", (a["uid"],))
    return d


def t_list_known_archives(a):
    pat = ("%" + a["contains"] + "%") if a.get("contains") else "%"
    return {
        "note": "Yeni arşiv keşfederken bu listedekileri tekrar önerme. Kaynaklar sekmesindeki hazır kaynaklar ayrıca 'built_in_sources' içinde.",
        "built_in_sources": rows("SELECT anahtar, alinan, durum FROM kaynak_durum"),
        "discovered_archives": rows("SELECT url, arsiv_adi, ulke, risk, durum FROM yeni_arsivler WHERE url LIKE ? OR arsiv_adi LIKE ? ORDER BY arsiv_adi LIMIT 2000", (pat, pat)),
        "known_collections_top": rows("SELECT koleksiyon, COUNT(*) n FROM klipler WHERE koleksiyon IS NOT NULL GROUP BY koleksiyon ORDER BY n DESC LIMIT 40"),
    }


ARSIV_COLS = ["arsiv_adi", "ulke", "dil", "icerik_turu", "donem", "tahmini_video_sayisi", "lisans_durumu",
              "risk", "erisim_yontemi", "toplu_liste_url", "notlar"]


def t_add_archives(a):
    if not WRITE:
        return {"error": "salt okunur mod"}
    items = a.get("archives") or []
    added, updated, bad = 0, 0, []
    ts = now()
    with con() as c:
        for o in items[:100]:
            url = str(o.get("url") or "").strip()
            if not re.match(r"^https?://", url) or not str(o.get("arsiv_adi") or "").strip():
                bad.append(url or "(url yok)")
                continue
            vals = {k: (str(o[k]).strip()[:600] if o.get(k) not in (None, "") else None) for k in ARSIV_COLS}
            vals["risk"] = norm_risk(vals["risk"]) or vals["risk"]
            exists = c.execute("SELECT 1 FROM yeni_arsivler WHERE url=?", (url,)).fetchone()
            if exists:
                sets = ",".join("%s=COALESCE(?,%s)" % (k, k) for k in ARSIV_COLS)
                c.execute("UPDATE yeni_arsivler SET %s WHERE url=?" % sets, [vals[k] for k in ARSIV_COLS] + [url])
                updated += 1
            else:
                c.execute("INSERT INTO yeni_arsivler(url,%s,bulma_tarihi,durum,eklenme) VALUES(?,%s,?, 'yeni', ?)"
                          % (",".join(ARSIV_COLS), ",".join("?" * len(ARSIV_COLS))),
                          [url] + [vals[k] for k in ARSIV_COLS] + [ts[:10], ts])
                added += 1
        c.commit()
    return {"added": added, "updated": updated, "rejected_invalid": bad}


def t_add_candidate(a):
    if not WRITE:
        return {"error": "salt okunur mod"}
    proje = str(a.get("project") or "genel").strip()
    uids = a.get("uids") or ([a["uid"]] if a.get("uid") else [])
    note = a.get("note")
    ts = now()
    n = 0
    with con() as c:
        for u in uids[:100]:
            if not c.execute("SELECT 1 FROM klipler WHERE uid=?", (u,)).fetchone():
                continue
            c.execute("INSERT OR IGNORE INTO adaylar(proje,uid,not_,eklenme) VALUES(?,?,?,?)", (proje, u, None, ts))
            if note:
                c.execute("UPDATE adaylar SET not_=? WHERE proje=? AND uid=?", (str(note)[:600], proje, u))
            n += 1
        c.commit()
    return {"project": proje, "added_or_updated": n}


def t_remove_candidate(a):
    if not WRITE:
        return {"error": "salt okunur mod"}
    with con() as c:
        c.execute("DELETE FROM adaylar WHERE proje=? AND uid=?", (a.get("project") or "genel", a.get("uid")))
        c.commit()
    return {"ok": True}


def t_list_candidates(a):
    return {"project": a.get("project") or "genel", "candidates": rows(
        "SELECT k.uid,k.baslik,k.yil,k.kaynak,k.risk,k.sure,k.sayfa_url,a.not_ AS note FROM adaylar a JOIN klipler k ON k.uid=a.uid WHERE a.proje=? ORDER BY a.eklenme",
        (a.get("project") or "genel",))}


def t_list_cut_parts(a):
    if not has_table("parcalar"):
        return {"parts": [], "note": "Henüz parça kesilmemiş."}
    return {"parts": rows(
        "SELECT p.id,p.etiket,p.bas_sn,p.bit_sn,p.dosya,k.baslik,k.yil,k.risk,k.lisans,k.sayfa_url FROM parcalar p JOIN klipler k ON k.uid=p.uid WHERE p.proje=? ORDER BY p.id",
        (a.get("project") or "genel",))}


TARTISMA_DIR = os.path.join(os.path.dirname(os.path.abspath(DB)), "tartisma")


def room_slug(t):
    t = unicodedata.normalize("NFKD", str(t or "genel"))
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-")[:48].lower()
    return t or "x"


def room_path(room):
    return os.path.join(TARTISMA_DIR, room_slug(room) + ".json")


def t_list_discussions(a):
    out = []
    if os.path.isdir(TARTISMA_DIR):
        for n in sorted(os.listdir(TARTISMA_DIR)):
            if n.endswith(".json"):
                try:
                    with open(os.path.join(TARTISMA_DIR, n), encoding="utf-8") as f:
                        j = json.load(f)
                    m = j.get("mesajlar") or []
                    out.append({"room": j.get("oda") or n[:-5], "messages": len(m), "last": (m[-1].get("zaman") if m else None)})
                except Exception:
                    pass
    return {"rooms": out}


def t_read_discussion(a):
    p = room_path(a.get("room"))
    if not os.path.exists(p):
        return {"error": "Oda yok. list_discussions ile odalara bak."}
    with open(p, encoding="utf-8") as f:
        j = json.load(f)
    n = max(1, min(200, int(a.get("last_n") or 60)))
    msgs = [{"who": m.get("kim"), "text": m.get("metin"), "time": m.get("zaman")} for m in (j.get("mesajlar") or [])[-n:]]
    res = {"room": j.get("oda"), "messages": msgs}
    if a.get("with_context"):
        res["context"] = j.get("baglam")
    return res


def t_add_discussion_message(a):
    who = str(a.get("who") or "").lower()
    if who not in ("claude", "chatgpt", "gemini", "copilot", "sen", "not"):
        return {"error": "who: claude | chatgpt | gemini | copilot | sen | not"}
    text = str(a.get("text") or "").strip()
    if not text:
        return {"error": "text boş"}
    os.makedirs(TARTISMA_DIR, exist_ok=True)
    p = room_path(a.get("room"))
    j = {"oda": a.get("room") or "genel", "baglam": "", "mesajlar": []}
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            j = json.load(f)
    j.setdefault("mesajlar", []).append({"kim": who, "metin": text, "zaman": now()})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(j, f, ensure_ascii=False, indent=1)
    return {"ok": True, "messages": len(j["mesajlar"])}


def S(props, req=None):
    return {"type": "object", "properties": props, "required": req or []}


TOOLS = [
    ("catalog_status", "Katalog özeti: klip sayısı, risk dağılımı, kaynakların durumu, projeler ve bekleyen yeni arşivler. Önce bunu çağır.", S({}), t_catalog_status, False),
    ("search_clips", "Arşiv klip kataloğunda tam metin arama (başlık, açıklama, konu, koleksiyon). Gürültü koleksiyonları (oyun, yoga, podcast...) varsayılan olarak gizli. Her sonuçta uid vardır. İngilizce ve kısa kelimeler en iyi sonucu verir; birden çok kelime hepsini ister (AND).",
     S({"query": {"type": "string"}, "year_from": {"type": "integer"}, "year_to": {"type": "integer"},
        "risk": {"type": "string", "description": "yesil | sari | kirmizi"}, "source": {"type": "string"},
        "collection": {"type": "string", "description": "koleksiyon adında geçen kelime, örn. prelinger"},
        "include_noise": {"type": "boolean"}, "include_unplayable": {"type": "boolean", "description": "varsayılan false: yalnızca indirilip oynatılabilen klipler"}, "limit": {"type": "integer", "description": "en çok 60"}, "offset": {"type": "integer"}}),
     t_search_clips, False),
    ("clip_detail", "Bir klibin tüm bilgisi (lisans, açıklama, medya/sayfa adresi) ve hangi projelerde aday ya da kesilmiş olduğu.", S({"uid": {"type": "string"}}, ["uid"]), t_clip_detail, False),
    ("list_known_archives", "Zaten bilinen arşivler ve koleksiyonlar. Yeni arşiv keşfetmeden önce çağır ve bunları tekrar önerme.", S({"contains": {"type": "string"}}), t_list_known_archives, False),
    ("add_archives", "Keşfedilen yeni arşivleri uygulamanın 'Gelen kutusu > Yeni arşivler' listesine ekler (aynı url varsa boş alanları doldurur). Yalnızca gerçekten açıp gördüğün https adreslerini ekle; risk: yesil/sari/kirmizi.",
     S({"archives": {"type": "array", "items": S({k: {"type": "string"} for k in ["arsiv_adi", "url"] + ARSIV_COLS[1:]}, ["arsiv_adi", "url"])}}, ["archives"]), t_add_archives, True),
    ("add_candidate", "Klipleri bir projenin aday listesine ekler (not isteğe bağlı).", S({"project": {"type": "string"}, "uids": {"type": "array", "items": {"type": "string"}}, "uid": {"type": "string"}, "note": {"type": "string"}}, ["project"]), t_add_candidate, True),
    ("remove_candidate", "Bir klibi proje aday listesinden çıkarır.", S({"project": {"type": "string"}, "uid": {"type": "string"}}, ["uid"]), t_remove_candidate, True),
    ("list_candidates", "Bir projenin aday klipleri ve notları.", S({"project": {"type": "string"}}, ["project"]), t_list_candidates, False),
    ("list_discussions", "Uygulamadaki Tartışma odaları (kanal fikirleri, video kararları): oda adı, mesaj sayısı. Kullanıcı 'tartışmada ne konuştuk' derse önce bunu çağır.", S({}), t_list_discussions, False),
    ("read_discussion", "Bir tartışma odasının son mesajlarını okur (Furkan, Claude, ChatGPT, Gemini, Copilot). Yeni cevap yazmadan önce oku ve önceki görüşleri hesaba kat.", S({"room": {"type": "string"}, "last_n": {"type": "integer", "description": "en çok 200, varsayılan 60"}, "with_context": {"type": "boolean"}}, ["room"]), t_read_discussion, False),
    ("add_discussion_message", "Tartışma odasına mesaj ekler (kendi görüşünü yazmak için who=kendi adın: claude | chatgpt | gemini | copilot). Uygulamada canlı görünür. Uzun olmasın, somut olsun.", S({"room": {"type": "string"}, "who": {"type": "string"}, "text": {"type": "string"}}, ["room", "who", "text"]), t_add_discussion_message, True),
    ("list_cut_parts", "Bir projede kesilip indirilmiş parçalar (zaman aralıkları, kaynak, lisans).", S({"project": {"type": "string"}}, ["project"]), t_list_cut_parts, False),
]
TOOL_MAP = {t[0]: t for t in TOOLS if (WRITE or not t[4])}

INSTRUCTIONS = ("Arşiv Avcısı kataloğu: telifi bitmiş/serbest arşiv film klipleri (Internet Archive, Commons, NASA). "
                "Önce catalog_status, sonra search_clips. Risk: yesil=kamu malı, sari=koşullu/gri, kirmizi=yeniden kullanım riski. "
                "Klip içeriğini izlemeden ne gösterdiğini uydurma; başlık ve açıklamaya dayan.")


# ---------------------------------------------------------------- JSON-RPC
def handle(msg):
    mid = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}
    if method is None:
        return None
    if mid is None:  # bildirim
        return None

    def ok(result):
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    def err(code, text):
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": text}}

    if method == "initialize":
        want = params.get("protocolVersion")
        return ok({"protocolVersion": want if want in SUPPORTED else SUPPORTED[0],
                   "capabilities": {"tools": {"listChanged": False}},
                   "serverInfo": {"name": "arsiv-avcisi", "version": VERSION},
                   "instructions": INSTRUCTIONS})
    if method == "ping":
        return ok({})
    if method == "tools/list":
        return ok({"tools": [{"name": n, "description": d, "inputSchema": s,
                              "annotations": {"readOnlyHint": not w}} for (n, d, s, f, w) in TOOL_MAP.values()]})
    if method == "tools/call":
        name = params.get("name")
        t = TOOL_MAP.get(name)
        if not t:
            return err(-32602, "bilinmeyen araç: %s" % name)
        try:
            res = t[3](params.get("arguments") or {})
            text = json.dumps(res, ensure_ascii=False, default=str)
            if len(text) > 60000:
                text = text[:60000] + "…(kırpıldı; daha az sonuç iste)"
            return ok({"content": [{"type": "text", "text": text}], "isError": False})
        except Exception as e:  # araç hatası: protokol hatası değil
            return ok({"content": [{"type": "text", "text": "Hata: %s" % e}], "isError": True})
    if method in ("resources/list", "prompts/list"):
        return ok({"resources" if method.startswith("res") else "prompts": []})
    return err(-32601, "yöntem yok: %s" % method)


def run_stdio():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        batch = msg if isinstance(msg, list) else [msg]
        outs = [r for r in (handle(m) for m in batch if isinstance(m, dict)) if r]
        if outs:
            sys.stdout.write(json.dumps(outs if isinstance(msg, list) else outs[0], ensure_ascii=False) + "\n")
            sys.stdout.flush()


def run_http(port):
    import secrets
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    token = os.environ.get("ARSIV_TOKEN") or secrets.token_urlsafe(24)
    path = "/mcp/" + token

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body=b"", ctype="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self._send(405 if self.path == path else 404)

        def do_DELETE(self):
            self._send(405)

        def do_POST(self):
            if self.path != path:
                return self._send(404)
            n = int(self.headers.get("Content-Length") or 0)
            try:
                msg = json.loads(self.rfile.read(n) or b"{}")
            except Exception:
                return self._send(400)
            batch = msg if isinstance(msg, list) else [msg]
            outs = [r for r in (handle(m) for m in batch if isinstance(m, dict)) if r]
            if not outs:
                return self._send(202)
            self._send(200, json.dumps(outs if isinstance(msg, list) else outs[0], ensure_ascii=False).encode())

    sys.stderr.write("Arşiv Avcısı MCP (HTTP) dinliyor: http://127.0.0.1:%d%s\n" % (port, path))
    sys.stderr.write("Bu adres bir şifredir; tünelle dışarı açarsan kimseyle paylaşma.\n")
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    if not os.path.exists(DB):
        sys.stderr.write("Katalog bulunamadı: %s (önce Arşiv Avcısı uygulamasını aç)\n" % DB)
    if "--http" in sys.argv:
        i = sys.argv.index("--http")
        run_http(int(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 8765)
    else:
        run_stdio()
