#!/usr/bin/env python3
"""Plowshare test videosu icin kesitleri keser (internetten sadece o bolumleri ceker).
Calistir:  python3 ~/ArsivAvcisi/projeler/plowshare-test/kes.py
Cikti:     ~/ArsivAvcisi/projeler/plowshare-test/klipler/<ad>.mp4  + kaynaklar.txt"""
import os, subprocess, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'klipler'); os.makedirs(OUT, exist_ok=True)
UA = 'ArsivAvcisi/1.0 (kisisel arsiv arastirmasi)'
A=('Plowshar1961','Plowshar1961_512kb.mp4'); B=('Plowshar1961_2','Plowshar1961_2_512kb.mp4')
S=('ProjectSedanNuclearTest','Project Sedan Nuclear Test.mp4'); C=('SchoonerEventPlowshareProgram1968','Schooner Event - Plowshare Program, 1968.mp4')
CUTS = [  # ad, kaynak, baslangic_sn, sure_sn
 ('c_harbor',A,19,5),('c_canal',B,62,5),('c_road',B,46,5),('c_bomb',C,89,5),
 ('c_map',A,37,8),('c_news',B,494,9),
 ('c_diag1',A,226,5.5),('c_diag2',A,302,5.5),
 ('c_crowd',A,587,7),('c_tunnel',A,606,7),('c_press',A,625,6.5),
 ('c_sedanboom',S,236,8),('c_sedancrater',S,331,7),('c_fallout',S,366,9.5),
 ('c_ship',B,574,5.5),('c_gas1',A,834,7.5),('c_gas2',A,853,7.5),
 ('c_craterair',S,428,10.5),
]
for ad, (ident, fn), ss, d in CUTS:
    out = os.path.join(OUT, ad + '.mp4')
    if os.path.exists(out) and os.path.getsize(out) > 50000: print('var:', ad); continue
    url = 'https://archive.org/download/%s/%s' % (ident, urllib.parse.quote(fn))
    part = out + '.part.mp4'
    print(ad, '...', flush=True)
    r = subprocess.run(['ffmpeg','-y','-v','error','-user_agent',UA,'-ss',str(ss),'-i',url,'-t',str(d),'-an',
        '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',part], capture_output=True, text=True)
    if r.returncode: print('  hata:', r.stderr.strip()[-200:]); continue
    os.replace(part, out)
with open(os.path.join(HERE, 'kaynaklar.txt'), 'w') as f:
    f.write('Kullanilan arsiv filmleri (archive.org):\n')
    for ident in sorted({c[1][0] for c in CUTS}): f.write('https://archive.org/details/%s\n' % ident)
print('BITTI')
