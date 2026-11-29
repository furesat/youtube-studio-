#!/usr/bin/env python3
"""Plowshare v2: karisik anlatim (grafik, zaman cizelgesi, diyagram, tablo, sayac, klip) + ses -> test_video_v2.mp4"""
import subprocess, sys, os, re, math, tempfile
from PIL import Image, ImageDraw, ImageFont
AD=os.environ.get('ARSIV_DIR') or os.path.expanduser('~/ArsivAvcisi')
HERE=os.path.dirname(os.path.abspath(__file__))
SES=os.path.join(HERE,'anlatim.mp3'); TXT=None
W,H,FPS=1280,720,25
BG=(14,15,18); FG=(242,239,230); AMB=(232,162,58); RED=(209,71,47); MUT=(139,143,152); GRN=(96,168,120)
FB='/usr/share/fonts/truetype/lato/Lato-Bold.ttf'; FM='/usr/share/fonts/truetype/lato/Lato-Medium.ttf'; FH='/usr/share/fonts/truetype/lato/Lato-Heavy.ttf'
def F(p,s): return ImageFont.truetype(p if os.path.exists(p) else FB,s)
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode())
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def seg(t,a,b): return ease((t-a)/(b-a)) if b>a else 1
def blend(c,a): return tuple(int(BG[i]+(c[i]-BG[i])*a) for i in range(3))
def new(): 
    im=Image.new('RGB',(W,H),BG); return im,ImageDraw.Draw(im)
def ctext(d,y,s,font,fill,cx=W//2,a=1.0):
    d.text((cx,y),s,font=font,fill=blend(fill,a),anchor='mm')
def ltext(d,x,y,s,font,fill,a=1.0,anchor='lm'):
    d.text((x,y),s,font=font,fill=blend(fill,a),anchor=anchor)
def bar(d,x,y,w,h,fill): d.rectangle([x,y,x+w,y+h],fill=fill)

# ---------- grafik sahneler: fn(t,D)->Image ----------
def sc_title(t,D):
    im,d=new(); a=seg(t,0.2,1.2)
    ctext(d,300,'PROJECT',F(FH,64),MUT,a=a); ctext(d,385,'PLOWSHARE',F(FH,130),FG,a=a)
    w=int(520*seg(t,0.8,2.0)); bar(d,W//2-w//2,455,w,5,AMB)
    ctext(d,505,'How America planned to dig with nuclear bombs',F(FM,32),AMB,a=seg(t,1.6,2.6))
    return im
def sc_words(items):
    def f(t,D):
        im,d=new(); n=len(items); k=min(n-1,int(t/(D/n))); u=(t-k*D/n)/(D/n)
        big,small,col=items[k]; a=seg(u,0,0.18)
        ctext(d,300,small,F(FM,34),MUT,a=a); ctext(d,385,big,F(FH,118),col,a=a)
        for i in range(n): bar(d,W//2-100*n//2*1+i*100+10,610,80,6,AMB if i<=k else (40,42,48))
        return im
    return f
def sc_1957(t,D):
    im,d=new(); ltext(d,90,90,'1957',F(FH,150),AMB,a=seg(t,0,0.5))
    ltext(d,90,200,'The Atomic Energy Commission approves the first Plowshare plans',F(FM,30),FG,a=seg(t,0.3,0.9))
    # zaman cizgisi 1955-1980
    y=400; x0,x1=90,W-90; bar(d,x0,y,x1-x0,4,(60,62,70))
    for yr in range(1955,1981,5):
        x=x0+(yr-1955)/25*(x1-x0); bar(d,int(x)-1,y-10,3,24,(90,92,100)); ctext(d,y+44,str(yr),F(FM,22),MUT,cx=int(x))
    x=x0+(1957-1955)/25*(x1-x0); r=int(16*seg(t,0.5,1.0))
    d.ellipse([x-r,y+2-r,x+r,y+2+r],fill=AMB)
    names=[('Edward Teller','physicist'),('Livermore laboratory','weapons lab'),('Atomic Energy Commission','approves plans')]
    for i,(a_,b_) in enumerate(names):
        aa=seg(t,1.2+i*0.7,1.9+i*0.7); cx=260+i*380
        d.rounded_rectangle([cx-170,520,cx+170,630],radius=14,outline=blend(AMB,aa),width=2)
        ctext(d,562,a_,F(FB,27),FG,cx=cx,a=aa); ctext(d,603,b_,F(FM,22),MUT,cx=cx,a=aa)
    return im
def sc_places(t,D):
    im,d=new(); ctext(d,80,'THE PLANS',F(FB,28),MUT)
    rows=[('Cape Thompson, Alaska','a harbor'),('Central America','a sea-level canal'),('Mountain passes','new roads')]
    for i,(p,w) in enumerate(rows):
        a=seg(t,0.3+i*0.9,1.0+i*0.9); y=190+i*150
        d.rounded_rectangle([140,y-55,W-140,y+55],radius=16,outline=blend(MUT,a),width=2)
        ltext(d,190,y,p,F(FB,44),FG,a=a); ltext(d,W-190,y,w,F(FM,34),AMB,a=a,anchor='rm')
    ctext(d,650,'If a bomb can destroy a city, why not use it to build one?',F(FM,30),AMB,a=seg(t,3.2,4.2))
    return im
def sc_equation(t,D):
    im,d=new(); a1=seg(t,0.2,1); a2=seg(t,1.2,2)
    ctext(d,250,'NUCLEAR EXPLOSIVES',F(FH,76),RED,a=a1); ctext(d,350,'=',F(FH,70),MUT,a=a2)
    ctext(d,450,'HEAVY MACHINERY',F(FH,76),FG,a=a2)
    ctext(d,570,'the public film pitch: calm narrators, clean diagrams',F(FM,28),MUT,a=seg(t,2.2,3))
    return im
def sc_gnome(t,D):
    im,d=new(); ctext(d,60,'DECEMBER 10, 1961  ·  CARLSBAD, NEW MEXICO',F(FB,28),AMB)
    gy=200; d.rectangle([0,gy,W,H],fill=(38,34,30)); d.rectangle([0,gy,W,gy+8],fill=(86,74,56))
    sy=480; d.rectangle([380,sy-70,900,sy+70],fill=(74,70,64))  # tuz tabakasi
    ctext(d,sy+100,'bed of rock salt',F(FM,22),MUT,cx=640)
    # derinlik oku
    ax=250; a=seg(t,0.4,1.4); d.line([ax,gy+10,ax,int(gy+10+(sy-gy-10)*a)],fill=blend(FG,1),width=3)
    ctext(d,(gy+sy)//2-10,'1,000+ ft',F(FB,32),FG,cx=ax-10-60 if False else 150)
    # patlama odasi
    pa=seg(t,1.6,2.2); r=int(34+ 10*math.sin(t*6)*pa)
    d.ellipse([640-r,sy-r,640+r,sy+r],fill=blend(AMB,pa)); ltext(d,730,sy,'3 kiloton',F(FB,34),AMB,a=pa)
    # kontrollu degil buhar
    sa=seg(t,3.0,6.0)
    if sa>0:
        d.line([640,sy,640,int(sy-(sy-gy+110)*sa)],fill=blend(RED,sa),width=10)
        for k in range(8):
            yy=int(sy-(sy-gy)*sa*(0.2+0.1*k)); xx=640+int(14*math.sin(t*5+k))
            d.ellipse([xx-14,yy-14,xx+14,yy+14],fill=blend((200,70,50),sa*0.8))
    if sa>0.6:
        a2=seg(t,4.5,5.5)
        ltext(d,670,gy-110,'radioactive steam escapes',F(FB,34),RED,a=a2)
        for k in range(9):
            x=500+k*35; d.ellipse([x-8,gy-52,x+8,gy-36],fill=blend(FG,a2)); d.rectangle([x-9,gy-36,x+9,gy-14],fill=blend(MUT,a2))
        ctext(d,gy-30+0,'',F(FM,20),MUT)
        ltext(d,900,gy-30,'400+ observers',F(FM,26),FG,a=a2)
    return im
def sc_sedan(t,D):
    im,d=new(); ctext(d,50,'JULY 6, 1962  ·  NEVADA TEST SITE  ·  SEDAN',F(FB,28),AMB)
    gy=250; d.rectangle([0,gy,W,H],fill=(38,34,30)); d.rectangle([0,gy,W,gy+6],fill=(86,74,56))
    wpx=int(520*seg(t,0.4,2.4)); dpx=int(130*seg(t,0.4,2.4))  # 1300ft x 320ft oranla
    cx=640
    pts=[(cx-wpx//2-30,gy)]+[(cx+int((i/40-0.5)*wpx),gy+int(dpx*(1-(2*(i/40-0.5))**2))) for i in range(41)]+[(cx+wpx//2+30,gy)]
    d.polygon(pts,fill=BG)
    if wpx>100:
        d.line([cx-wpx//2,gy-30,cx+wpx//2,gy-30],fill=FG,width=2); ctext(d,gy-58,'~1,300 ft wide',F(FB,28),FG)
        d.line([cx+wpx//2+60,gy,cx+wpx//2+60,gy+dpx],fill=FG,width=2); ltext(d,cx+wpx//2+75,gy+dpx//2,'~320 ft deep',F(FB,28),FG)
    def count(v,a,b): return int(v*seg(t,a,b))
    stats=[('%d kt'%count(100,2.5,4),'yield'),('{:,} tons'.format(count(12000000,3,5.5)),'of earth moved'),('3 states','under a radioactive cloud')]
    for i,(v,l) in enumerate(stats):
        a=seg(t,2.4+i*0.8,3.2+i*0.8); cx2=250+i*390
        ctext(d,520,v,F(FH,48),AMB if i<2 else RED,cx=cx2,a=a); ctext(d,575,l,F(FM,24),MUT,cx=cx2,a=a)
    return im
def sc_problems(t,D):
    im,d=new(); ctext(d,90,'THE MORE THEY TESTED, THE HARDER IT GOT',F(FB,32),MUT)
    items=['Fallout','Radioactive ground','Neighbors who did not want a crater next door']
    for i,s in enumerate(items):
        a=seg(t,0.4+i*0.9,1.1+i*0.9); y=220+i*110
        d.rectangle([140,y-8,150,y+8],fill=blend(RED,a)); ltext(d,175,y,s,F(FB,44),FG,a=a)
    a=seg(t,3.6,4.2)
    if a>0:
        d.rounded_rectangle([310,470,970,600],radius=10,outline=blend(RED,a),width=6)
        ctext(d,520,'PROJECT CHARIOT',F(FH,52),RED,a=a); ctext(d,568,'CANCELLED',F(FH,34),RED,a=a)
    return im
def sc_gastable(t,D):
    im,d=new(); ctext(d,80,'THE LAST ATTEMPT: FREEING NATURAL GAS FROM ROCK',F(FB,30),MUT)
    rows=[('Gasbuggy','1967','New Mexico'),('Rulison','1969','Colorado'),('Rio Blanco','1973','Colorado')]
    x=[170,560,860]; y0=200
    for j,h in enumerate(['TEST','YEAR','STATE']): ltext(d,x[j],y0,h,F(FB,24),MUT,a=seg(t,0.2,0.7))
    bar(d,150,y0+28,W-300,2,(70,72,80))
    for i,r in enumerate(rows):
        a=seg(t,0.8+i*0.8,1.5+i*0.8); y=y0+90+i*100
        for j,c in enumerate(r): ltext(d,x[j],y,c,F(FB if j==0 else FM,46),FG if j==0 else AMB,a=a)
        bar(d,150,y+44,W-300,1,(50,52,60))
    return im
def sc_end(t,D):
    im,d=new(); ctext(d,110,'BY 1977 THE PROGRAM WAS OVER',F(FB,32),MUT)
    stats=[('%d'%int(27*seg(t,0.3,1.8)),'tests',AMB),('$%d million'%int(770*seg(t,0.5,2.2)),'spent',AMB),('0','canals',RED)]
    for i,(v,l,c) in enumerate(stats):
        a=seg(t,0.2+i*0.7,0.9+i*0.7); cx=220+i*420
        ctext(d,330,v,F(FH,84 if i!=1 else 62),c,cx=cx,a=a); ctext(d,410,l,F(FM,34),MUT,cx=cx,a=a)
    ctext(d,560,'Today the Sedan crater is a historic site.',F(FM,36),FG,a=seg(t,3.2,4.2))
    return im

# ---------- zamanlama ----------
def para_times(D):
    txt=open(os.path.join(HERE,'anlatim_metin.txt')).read().strip().split('\n\n')
    ch=[len(p) for p in txt]; tot=sum(ch); out=[0.0]; c=0
    for n in ch: c+=n; out.append(D*c/tot)
    sil=[]
    r=subprocess.run(['ffmpeg','-v','info','-i',SES,'-af','silencedetect=noise=-35dB:d=0.8','-f','null','-'],capture_output=True,text=True).stderr
    for m in re.finditer(r'silence_start: ([\d.]+)',r): sil.append(float(m.group(1)))
    res=[0.0]
    for b in out[1:-1]:
        cand=[s for s in sil if abs(s-b)<4]
        res.append(min(cand,key=lambda s:abs(s-b))+0.5 if cand else b)
    res.append(D); return res

def render_gfx(fn,t0,t1,out):
    D=t1-t0; n=int(round(D*FPS))
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(W,H),'-r',str(FPS),'-i','-',
      '-vf','fade=t=in:d=0.25,fade=t=out:st=%.2f:d=0.25'%max(0,D-0.25),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(fn(i/FPS,D).tobytes())
    p.stdin.close(); p.wait()
def render_clip(name,caption,t0,t1,out,src_note='Internet Archive'):
    D=t1-t0; src=os.path.join(HERE,'klipler',name+'.mp4')
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    if caption:
        d.rectangle([0,H-120,W,H],fill=(0,0,0,150))
        d.text((60,H-62),caption,font=F(FB,38),fill=(242,239,230,255),anchor='lm')
        d.text((W-40,H-22),src_note,font=F(FM,17),fill=(200,200,200,200),anchor='rm')
    ovp=out+'.png'; ov.save(ovp)
    subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-i',ovp,'-t',str(D),'-filter_complex',
      '[0:v]scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=%d,tpad=stop_mode=clone:stop_duration=4,trim=duration=%.3f,setpts=PTS-STARTPTS[v];[v][1:v]overlay=0:0,fade=t=in:d=0.25,fade=t=out:st=%.2f:d=0.25'%(W,H,W,H,FPS,D,max(0,D-0.25)),
      '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out],check=True)

def main():
    D=dur(SES); T=D+1.5; P=para_times(D); P[-1]=T
    def sp(i,a,b): return (P[i]+(P[i+1]-P[i])*a, P[i]+(P[i+1]-P[i])*b)
    plan=[]
    def G(fn,i,a,b): x,y=sp(i,a,b); plan.append(('g',fn,x,y))
    def Cl(name,cap,i,a,b): x,y=sp(i,a,b); plan.append(('c',name,cap,x,y))
    # P1 kanca
    _,b=sp(0,0,0.22); plan.append(('g',sc_title,0,b))
    Cl('c_harbor','A harbor in Alaska',0,0.22,0.41); Cl('c_canal','A canal across Central America',0,0.41,0.60)
    Cl('c_road','Roads through mountains',0,0.60,0.79); Cl('c_bomb','The tool they chose: nuclear bombs',0,0.79,1.0)
    # P2 fikir
    G(sc_1957,1,0,0.35); Cl('c_map','1957: the first plans',1,0.35,0.50); Cl('c_news','A sea-level canal across Central America',1,0.50,0.67); G(sc_places,1,0.67,1.0)
    # P3 film
    Cl('c_diag1','Government films: clean diagrams',2,0,0.33); Cl('c_diag2','Cost comparison: nuclear vs. conventional',2,0.33,0.66); G(sc_equation,2,0.66,1.0)
    # P4 gnome
    Cl('c_crowd','Observers arrive, December 1961',3,0,0.17); Cl('c_tunnel','Underground tunnel',3,0.17,0.34); Cl('c_press','Press inside the test area',3,0.34,0.5); G(sc_gnome,3,0.5,1.0)
    # P5 sedan
    Cl('c_sedanboom','Sedan, July 6, 1962',4,0,0.17); Cl('c_sedancrater','The crater',4,0.17,0.32); G(sc_sedan,4,0.32,0.78); Cl('c_fallout','Radioactive fallout path across Nevada',4,0.78,1.0)
    # P6 cokus
    G(sc_problems,5,0,0.28); Cl('c_ship','The canal dream',5,0.28,0.40); G(sc_gastable,5,0.40,0.62); Cl('c_gas1','Freeing natural gas from rock',5,0.62,0.81); Cl('c_gas2','',5,0.81,1.0)
    # P7 son
    G(sc_end,6,0,0.6); Cl('c_craterair','Sedan crater today',6,0.6,1.0)
    x=plan[-1]; plan[-1]=x[:-1]+(T,)
    tmp=tempfile.mkdtemp(); parts=[]
    for i,s in enumerate(plan):
        out=os.path.join(tmp,'s%02d.mp4'%i)
        print('sahne',i,s[0],'%.1f-%.1f'%(s[-2],s[-1]),flush=True)
        if s[0]=='g': render_gfx(s[1],s[2],s[3],out)
        else: render_clip(s[1],s[2],s[3],s[4],out)
        parts.append(out)
    lst=os.path.join(tmp,'l.txt'); open(lst,'w').write(''.join("file '%s'\n"%p for p in parts))
    outp=os.path.join(HERE,'test_video_v3.mp4')
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',lst,'-i',SES,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',outp],check=True)
    print('Hazir',outp,round(dur(outp),1),'sn',flush=True)
main()
