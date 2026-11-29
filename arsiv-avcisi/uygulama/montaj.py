#!/usr/bin/env python3
"""Arşiv Avcısı: sahne listesinden ilk kurgu üretir (Python 3 + ffmpeg, başka kurulum yok).

Kullanım:
    python3 montaj.py <proje_klasoru> [--hizli] [--altyazi yak|srt|yok]

<proje_klasoru>/sahneler.json okunur. Çıktılar <proje_klasoru>/cikti/ içine yazılır:
    ilk_kurgu.mp4, altyazi.srt, kredi.txt, rapor.md

sahneler.json örneği:
{
  "proje": "plowshare", "baslik": "Plowshare", "fps": 30, "cozunurluk": [1920, 1080],
  "dolgu": "bulanik",                       # 4:3 filmlerde yanlar: bulanik | siyah
  "muzik": "muzik/fon.mp3",                 # isteğe bağlı, kısık çalınır
  "sahneler": [
    {"id": "s1", "metin": "Cümle. Cümle.", "ses": "ses/s1.mp3",   # ses isteğe bağlı
     "sure_sn": 8,                                                  # ses yoksa süre (yoksa metinden tahmin)
     "klipler": [
        {"dosya": "parcalar/001_x.mp4", "kredi": "Plowshare (1961), Internet Archive"},
        {"ham": "ham/film.mp4", "bas": 12.0, "bit": 20.5, "kredi": "..."},
        {"resim": "gorseller/a.jpg", "sure": 5}                     # fotoğraf: yavaş zoom
     ]}
  ]
}
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

W, H, FPS = 1920, 1080, 30
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")


def run(cmd, check=True):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and p.returncode != 0:
        raise RuntimeError("ffmpeg hatası: %s\n%s" % (" ".join(cmd[:6]) + " …", p.stderr[-1200:]))
    return p


def probe_dur(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path], check=False)
    try:
        return float(p.stdout.strip())
    except Exception:
        return 0.0


def has_filter(name):
    p = run(["ffmpeg", "-hide_banner", "-filters"], check=False)
    return re.search(r"\b%s\b" % re.escape(name), p.stdout) is not None


def est_dur(metin):
    words = len(re.findall(r"\w+", metin or ""))
    return max(3.0, words / 2.6)


def vf_fit(dolgu):
    """Her klibi W×H, FPS, yuv420p yapar. 4:3 filmde yanlar bulanık dolgu ya da siyah."""
    if dolgu == "siyah":
        return ("[0:v]scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,"
                "setsar=1,fps=%d,format=yuv420p[v]" % (W, H, W, H, FPS))
    return ("[0:v]split=2[a][b];[a]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,boxblur=30:5,eq=brightness=-0.12[bg];"
            "[b]scale=%d:%d:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,fps=%d,format=yuv420p[v]"
            % (W, H, W, H, W, H, FPS))


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-an"]


def norm_clip(c, base, out, dolgu, warns):
    """Bir klibi standart biçime çevirip out'a yazar; süresini döndürür."""
    if c.get("resim"):
        src = os.path.join(base, c["resim"])
        d = float(c.get("sure") or 5)
        z = ("[0:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,"
             "zoompan=z='min(zoom+0.0008,1.15)':d=%d:s=%dx%d:fps=%d,setsar=1,format=yuv420p[v]"
             % (W * 2, H * 2, W * 2, H * 2, int(d * FPS), W, H, FPS))
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-i", src, "-filter_complex", z,
             "-map", "[v]", "-t", str(d)] + ENC + [out])
        return d
    start, end = c.get("bas"), c.get("bit")
    if c.get("ham"):
        src = os.path.join(base, c["ham"])
    else:
        src = os.path.join(base, c["dosya"])
    if not os.path.exists(src):
        raise FileNotFoundError("klip dosyası yok: %s" % src)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if start is not None:
        cmd += ["-ss", "%.3f" % float(start)]
    cmd += ["-i", src]
    if start is not None and end is not None:
        cmd += ["-t", "%.3f" % (float(end) - float(start))]
    elif end is not None:
        cmd += ["-t", "%.3f" % float(end)]
    cmd += ["-filter_complex", vf_fit(dolgu), "-map", "[v]"] + ENC + [out]
    run(cmd)
    d = probe_dur(out)
    if d < 0.2:
        warns.append("Çok kısa/boş klip: %s (bas=%s bit=%s)" % (os.path.basename(src), start, end))
    return d


def build_scene(sc, base, tmp, dolgu, warns, idx):
    """Bir sahneyi görüntü+ses olarak sc_N.mp4 yapar; (dosya, süre) döndürür."""
    ses = os.path.join(base, sc["ses"]) if sc.get("ses") else None
    if ses and not os.path.exists(ses):
        warns.append("%s: ses dosyası yok (%s); metin süresinden tahmin edildi." % (sc.get("id"), sc["ses"]))
        ses = None
    if ses:
        d = probe_dur(ses) + 0.35
    elif sc.get("sure_sn"):
        d = float(sc["sure_sn"])
    elif sc.get("metin"):
        d = est_dur(sc["metin"])
    else:
        d = 4.0
    clips = sc.get("klipler") or []
    norm, total = [], 0.0
    for i, c in enumerate(clips):
        out = os.path.join(tmp, "n_%d_%d.mp4" % (idx, i))
        try:
            cd = norm_clip(c, base, out, dolgu, warns)
        except Exception as e:
            warns.append("%s: klip atlandı (%s)" % (sc.get("id"), str(e).splitlines()[0]))
            continue
        norm.append((out, cd, c))
        total += cd
    if not norm:
        warns.append("%s: hiç klip yok; siyah ekran kondu." % sc.get("id"))
        blk = os.path.join(tmp, "blk_%d.mp4" % idx)
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=%dx%d:r=%d" % (W, H, FPS),
             "-t", "%.3f" % d] + ENC + [blk])
        norm, total = [(blk, d, {})], d
    # süreyi sese uydur: klipler fazlaysa kırp, azsa hafif yavaşlat, yine azsa başa dön (uyarıyla)
    seq = list(norm)
    if total < d:
        factor = min(d / total, 1.25)
        if factor > 1.01:
            slowed = []
            for j, (p, cd, c) in enumerate(seq):
                o = os.path.join(tmp, "s_%d_%d.mp4" % (idx, j))
                run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", p, "-filter:v", "setpts=%.4f*PTS" % factor] + ENC + [o])
                slowed.append((o, cd * factor, c))
            seq, total = slowed, total * factor
    lst = os.path.join(tmp, "l_%d.txt" % idx)
    acc, parts = 0.0, []
    loops = 0
    while acc < d - 0.01:
        for (p, cd, c) in seq:
            parts.append(p)
            acc += cd
            if acc >= d - 0.01:
                break
        loops += 1
        if loops > 6:
            break
    if total < d - 0.5:
        warns.append("%s: klipler %.1f sn eksik kaldı; görüntü tekrar edildi. Daha çok klip ekle." % (sc.get("id"), d - total))
    with open(lst, "w") as f:
        for p in parts:
            f.write("file '%s'\n" % p.replace("'", "'\\''"))
    vid = os.path.join(tmp, "v_%d.mp4" % idx)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-t", "%.3f" % d, "-c", "copy", vid])
    out = os.path.join(tmp, "sc_%d.mp4" % idx)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", vid]
    if ses:
        cmd += ["-i", ses, "-filter_complex", "[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
    cmd += ["-t", "%.3f" % d, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out]
    run(cmd)
    return out, d


def ts(t, ass=False):
    t = max(0.0, t)
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    if ass:
        return "%d:%02d:%05.2f" % (h, m, s)
    return ("%02d:%02d:%06.3f" % (h, m, s)).replace(".", ",")


def split_sentences(txt):
    parts = re.split(r"(?<=[.!?…])\s+", (txt or "").strip())
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        while len(p) > 90:  # çok uzun cümleyi virgülden böl
            cut = p.rfind(",", 30, 90)
            if cut < 0:
                cut = p.rfind(" ", 30, 90)
            if cut < 0:
                break
            out.append(p[:cut + 1].strip())
            p = p[cut + 1:].strip()
        out.append(p)
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(2)
    base = os.path.abspath(args[0])
    global W, H, FPS
    cfg = json.load(open(os.path.join(base, "sahneler.json"), encoding="utf-8"))
    W, H = (cfg.get("cozunurluk") or [1920, 1080])
    FPS = int(cfg.get("fps") or 30)
    if "--hizli" in flags:
        W, H = 1280, 720
    altyazi = "yak"
    if "--altyazi" in flags:
        altyazi = flags[flags.index("--altyazi") + 1]
    if altyazi == "yak" and not has_filter("subtitles"):
        altyazi = "srt"
    dolgu = cfg.get("dolgu") or "bulanik"
    outdir = os.path.join(base, "cikti")
    os.makedirs(outdir, exist_ok=True)
    warns, scenes = [], []
    tmp = tempfile.mkdtemp(prefix="montaj_")
    try:
        t0 = 0.0
        srt, ass_events, credits = [], [], []
        for i, sc in enumerate(cfg["sahneler"]):
            print("Sahne %s (%d/%d)…" % (sc.get("id", i + 1), i + 1, len(cfg["sahneler"])), flush=True)
            f, d = build_scene(sc, base, tmp, dolgu, warns, i)
            scenes.append(f)
            sents = split_sentences(sc.get("metin"))
            if sents:
                tot = sum(len(s) for s in sents) or 1
                avail = max(d - 0.35, 1.0)
                cur = t0 + 0.1
                for s in sents:
                    span = avail * len(s) / tot
                    srt.append((cur, cur + span - 0.05, s))
                    cur += span
            kr = [c.get("kredi") for c in (sc.get("klipler") or []) if c.get("kredi")]
            if kr:
                ass_events.append((t0 + 0.3, min(t0 + 3.8, t0 + d), kr[0]))
                for k in kr:
                    if k not in credits:
                        credits.append(k)
            t0 += d
        # birleştir
        lst = os.path.join(tmp, "all.txt")
        with open(lst, "w") as fh:
            for p in scenes:
                fh.write("file '%s'\n" % p.replace("'", "'\\''"))
        joined = os.path.join(tmp, "joined.mp4")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
        # altyazı dosyaları
        with open(os.path.join(outdir, "altyazi.srt"), "w", encoding="utf-8") as f:
            for n, (a, b, s) in enumerate(srt, 1):
                f.write("%d\n%s --> %s\n%s\n\n" % (n, ts(a), ts(b), s))
        final = os.path.join(outdir, "ilk_kurgu.mp4")
        music = os.path.join(base, cfg["muzik"]) if cfg.get("muzik") else None
        if music and not os.path.exists(music):
            warns.append("Müzik dosyası yok: %s" % cfg["muzik"])
            music = None
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", joined]
        vf = []
        if altyazi == "yak":
            ass = os.path.join(tmp, "k.ass")
            with open(ass, "w", encoding="utf-8") as f:
                f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\n\n[V4+ Styles]\n"
                        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
                        "Style: Alt,Arial,%d,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,3,1,2,120,120,60,1\n"
                        "Style: Kredi,Arial,%d,&H00E0E0E0,&H000000FF,&H00000000,&H64000000,0,1,0,0,100,100,0,0,1,2,0,1,50,50,40,1\n\n"
                        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
                        % (W, H, int(H * 0.05), int(H * 0.028)))
                for a, b, s in srt:
                    f.write("Dialogue: 0,%s,%s,Alt,,0,0,0,,%s\n" % (ts(a, True), ts(b, True), s.replace("\n", " ")))
                for a, b, s in ass_events:
                    f.write("Dialogue: 1,%s,%s,Kredi,,0,0,0,,Kaynak: %s\n" % (ts(a, True), ts(b, True), s.replace("\n", " ")))
            vf = ["-vf", "ass='%s'" % ass.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")]
        if music:
            cmd += ["-stream_loop", "-1", "-i", music, "-filter_complex",
                    "[1:a]volume=0.10[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]", "-map", "0:v", "-map", "[a]"]
        else:
            cmd += ["-map", "0:v", "-map", "0:a"]
        cmd += vf + ["-c:v", "libx264", "-preset", "veryfast" if "--hizli" in flags else "medium", "-crf", "20" if "--hizli" not in flags else "26",
                     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", final]
        run(cmd)
        with open(os.path.join(outdir, "kredi.txt"), "w", encoding="utf-8") as f:
            f.write("Archival footage sources:\n" + "\n".join("• " + c for c in credits) + "\n")
        with open(os.path.join(outdir, "rapor.md"), "w", encoding="utf-8") as f:
            f.write("# İlk kurgu raporu\n\n- Süre: %.1f sn\n- Sahne: %d\n- Çözünürlük: %dx%d\n- Altyazı: %s\n\n## Uyarılar\n%s\n"
                    % (t0, len(scenes), W, H, altyazi, "\n".join("- " + w for w in warns) or "- Yok"))
        print("TAMAM: %s (%.1f sn, %d uyarı)" % (final, t0, len(warns)))
        for w in warns:
            print("UYARI:", w)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("HATA:", e, file=sys.stderr)
        sys.exit(1)
