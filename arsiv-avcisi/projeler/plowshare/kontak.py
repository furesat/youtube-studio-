#!/usr/bin/env python3
"""Plowshare filmleri icin kontak sayfasi: her filmden duzenli aralikla kare cikarir.
Calistir:  python3 ~/ArsivAvcisi/projeler/plowshare-test/kontak.py
Cikti:     ~/ArsivAvcisi/projeler/plowshare-test/kontak/<id>.jpg  (+ <id>.txt: aralik ve sure)"""
import json, os, subprocess, sys, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'kontak'); os.makedirs(OUT, exist_ok=True)
UA = 'ArsivAvcisi/1.0 (kisisel arsiv arastirmasi)'
IDS = sys.argv[1:] or ['Plowshar1961','Plowshar1961_2','ProjectSedanNuclearTest','SchoonerEventPlowshareProgram1968','ProjectGnome','NuclearExcavationExcavatingWithNuclearExplosivesAndPlowshare','0418_Plowshare_09_00_47_00']
RANK = ['512kb mpeg4','h.264','mpeg4','ogg video','mpeg2']
def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60))
for ident in IDS:
    sheet = os.path.join(OUT, ident + '.jpg')
    if os.path.exists(sheet): print('var:', ident); continue
    try:
        md = get('https://archive.org/metadata/' + ident)
        fs = [f for f in md.get('files', []) if f.get('name','').lower().endswith(('.mp4','.ogv','.mpg','.mpeg','.m4v','.avi','.mov'))]
        fs = [f for f in fs if int(f.get('size') or 0) <= 600e6] or fs
        fs.sort(key=lambda f: (RANK.index(f.get('format','').lower()) if f.get('format','').lower() in RANK else 9, int(f.get('size') or 0)))
        if not fs: print('video yok:', ident); continue
        f = fs[0]; url = 'https://archive.org/download/%s/%s' % (ident, urllib.parse.quote(f['name']))
        dur = float(f.get('length') or 0)
        if not dur:
            r = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',url], capture_output=True, text=True)
            dur = float(r.stdout.strip() or 600)
        step = max(8, round(dur / 48))
        print(ident, f['name'], '%.0f sn, her %d sn bir kare...' % (dur, step), flush=True)
        r = subprocess.run(['ffmpeg','-y','-v','error','-user_agent',UA,'-i',url,'-vf','fps=1/%d,scale=256:-2,tile=6x8:padding=4:color=black' % step,'-frames:v','1','-q:v','4',sheet], capture_output=True, text=True)
        if r.returncode: print('  hata:', r.stderr.strip()[-200:]); continue
        open(os.path.join(OUT, ident + '.txt'), 'w').write('dosya=%s\nsure_sn=%.0f\naralik_sn=%d\nsutun=6\nilk_kare=0 sn, soldan saga satir satir\n' % (f['name'], dur, step))
        print('  tamam', flush=True)
    except Exception as e:
        print('  hata:', ident, e)
print('BITTI')
