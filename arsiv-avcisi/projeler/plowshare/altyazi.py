#!/usr/bin/env python3
"""Inceleme altyazisi: EN + TR, cumle zamanlari sesten. Kullanim: python3 altyazi.py video.mp4 cikti.mp4"""
import re, subprocess, sys, os, tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); SES=os.path.join(HERE,'anlatim.mp3')
TR=["1961'de Amerika Birleşik Devletleri'nin gezegeni yeniden şekillendirme planı vardı.","Alaska'da bir liman kazmak.","Orta Amerika'yı baştan sona kesen yeni bir kanal açmak.","Dağların arasından yollar açmak.","Seçtikleri alet: nükleer bombalar.",
"Adı Plowshare Projesi'ydi.","Atom Enerjisi Komisyonu ilk planları 1957'de onayladı; öncülüğü fizikçi Edward Teller ve Livermore laboratuvarı yaptı.","Fikir neredeyse makul görünüyordu: bir bomba bir şehri yok edebiliyorsa, aynı güçle bir şehir inşa etmek neden olmasın?","Deniz seviyesinde bir kanal hakkında bir bilim insanının gelişigüzel sözü ciddi bir öneriye dönüştü.","Başka bir plan da Alaska'daki Cape Thompson'da bir liman patlatıp açmayı öngörüyordu.",
"Hükümet halkı ikna etmek için filmler bile yaptı.","Sakin anlatıcılar.","Temiz diyagramlar.","Nükleer patlayıcılar, sanki iş makinesiymiş gibi sunuldu.",
"10 Aralık 1961'de ilk Plowshare testi New Mexico'daki Carlsbad yakınlarında yapıldı.","Üç kilotonluk bir bomba, kaya tuzu tabakasında, yerin bin fitten fazla altında patlatıldı.","Aralarında gazetecilerin de olduğu dört yüzden fazla gözlemci izlemeye geldi.","Her şeyin kapalı kalması gerekiyordu.","Kalmadı.","Radyoaktif buhar, tam da basın tribününün üzerinde dışarı kaçtı.",
"Altı ay sonra asıl büyük test geldi.","6 Temmuz 1962'de Nevada Test Sahası'nda, patlamaların toprağı oynatabileceğini kanıtlamak için yaklaşık yüz kilotonluk bir bomba yer altında patlatıldı.","On iki milyon ton toprağı yerinden oynattı.","Krater yaklaşık üç yüz fit derinliğinde ve neredeyse bin üç yüz fit genişliğindeydi; dünyadaki en büyük insan yapımı kraterlerden biriydi.","Ayrıca birkaç eyaletin üzerine radyoaktif bir bulut gönderdi.",
"Test ettikçe sorunlar büyüdü.","Serpinti.","Radyoaktif zemin.","Yan komşusunda krater istemeyen insanlar.","Alaska'daki Chariot Projesi iptal edildi.","Kanal hayali hiçbir zaman çizim masasından çıkmadı.","Son girişimler daha küçük bir hedefe döndü: kayanın içindeki doğalgazı serbest bırakmak; 1967'de Gasbuggy, 1969'da Rulison ve 1973'te Rio Blanco gibi testlerle.",
"1977'ye gelindiğinde program bitmişti.","Yirmi yedi test, yaklaşık 770 milyon dolar ve tek bir kanal bile yok.","Bugün Sedan krateri tarihi bir alan.","Turistler kraterin kenarına yürüyüp geleceğin bir zamanlar nasıl göründüğüne bakıyor."]
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode())
txt=open(os.path.join(HERE,'anlatim_metin.txt')).read().strip()
sents=[s for p in txt.split('\n\n') for s in re.split(r'(?<=[.!?])\s+',p.strip())]
assert len(sents)==len(TR),(len(sents),len(TR))
D=dur(SES)
r=subprocess.run(['ffmpeg','-v','info','-i',SES,'-af','silencedetect=noise=-33dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',r)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]
sil=[(a,b) for a,b in zip(st,en)]
# ilk konusma baslangici
lead=sil[0][1] if sil and sil[0][0]<0.05 else 0.0
w=[len(s)+ (6 if s[-1] in '.!?' else 0) for s in sents]; tot=sum(w); acc=0; bounds=[lead]
span=D-lead-0.3
for k in range(len(sents)):
    acc+=w[k]; est=lead+span*acc/tot
    if k==len(sents)-1: bounds.append(D-0.2); break
    c=[(abs((a+b)/2-est),(a+b)/2) for a,b in sil if abs((a+b)/2-est)<1.6]
    bounds.append(min(c)[1] if c else est)
def ts(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return '%02d:%02d:%06.3f'%(h,m,s)
def wrap(t,n=52):
    ws=t.split(); L=[];c=''
    for x in ws:
        if len(c)+len(x)+1>n and c: L.append(c);c=x
        else: c=(c+' '+x).strip()
    L.append(c); return '\\N'.join(L)
tmp=tempfile.mkdtemp(); srt=os.path.join(tmp,'a.ass')
ass="[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: D,Lato,30,&H00FFFFFF,&H00000000,&H80000000,1,1,2,0,2,60,60,28\n[Events]\nFormat: Layer,Start,End,Style,Text\n"
for i,(e,t) in enumerate(zip(sents,TR)):
    a,b=bounds[i],bounds[i+1]
    ass+="Dialogue: 0,%s,%s,D,{\\fs26}%s\\N{\\c&H3AA2E8&\\fs30}%s\n"%(ts(a)[1:-1],ts(b)[1:-1],wrap(e,70),wrap(t,62))
open(srt,'w').write(ass)
for i in (0,5,10,20,35): print(i,'%.1f-%.1f'%(bounds[i],bounds[i+1]),sents[i][:40])
subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[1],'-vf',"ass=%s"%srt,'-c:v','libx264','-preset','veryfast','-crf','21','-c:a','copy',sys.argv[2]],check=True)
print('Hazir',sys.argv[2])
