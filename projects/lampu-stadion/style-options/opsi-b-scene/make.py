# Style frame Opsi B (Gambar kerja) untuk 10 scene draf narasi. Titik diagram = proyeksi kamera Blender (maguwoharjo.py).
import math, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def proj(cam, tgt, lens, p):
    f=[t-c for t,c in zip(tgt,cam)];n=math.sqrt(sum(x*x for x in f));f=[x/n for x in f]
    r=[f[1],-f[0],0];n=math.hypot(r[0],r[1]);r=[x/n for x in r]
    u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]]
    d=[a-b for a,b in zip(p,cam)];z=sum(a*b for a,b in zip(d,f));x=sum(a*b for a,b in zip(d,r));y=sum(a*b for a,b in zip(d,u))
    return round(540+x/z*lens/10.125*540),round(960-y/z*lens/18*960)
C10=((60,-200,32),(45,30,24),24); DR=((120,-250,130),(0,15,0),30); C02=((36,-62,17.5),(-8,12,3),20)
c10,h10,f10,h45=proj(*C10,(0,0,0)),proj(*C10,(84,66,50)),proj(*C10,(84,66,0)),proj(*C10,(84,66,107))
DT=[proj(*DR,(sx*84,sy*66,50)) for sx,sy in ((1,1),(-1,1),(1,-1),(-1,-1))]
T02=[proj(*C02,(sx*84,sy*66,50)) for sx,sy in ((1,1),(-1,1),(1,-1),(-1,-1))]; P02=proj(*C02,(10,2,0))
S=6.667; TD=lambda x,y:(540+y*S,960+x*S)   # kamera top-down 30 mm dari 240 m
HDR=open('../_hdr-b.html').read() if os.path.exists('../_hdr-b.html') else ''
HDR='''<div class="hdr"><img id="rsr-logo" src="../../../_shared/brand/monogram/rsr-header.png" alt="RSR"><div class="handle"><span class="row"><svg viewBox="0 0 64 64" fill="none" style="width:28px;height:28px"><rect x="5" y="13" width="54" height="38" rx="11" stroke="currentColor" stroke-width="5"/><path d="M27 23.5v17l14-8.5z" fill="currentColor"/></svg><b>ChillDev</b></span><span class="row"><svg viewBox="0 0 64 64" fill="none" style="width:26px;height:26px"><rect x="6" y="6" width="52" height="52" rx="15" stroke="currentColor" stroke-width="5"/><circle cx="32" cy="32" r="12" stroke="currentColor" stroke-width="5"/><circle cx="46.5" cy="17.5" r="3.5" fill="currentColor"/></svg>@ramarvctr_</span></div></div>'''
CSS='''*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden}
#stage{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0D2B5E}
#p{position:absolute;inset:0;background-size:cover;background-position:50% 50%}
.tint{position:absolute;inset:0;background:VEIL}
.ukur .tint{background:VEIL,repeating-linear-gradient(0deg,rgba(120,170,255,.12) 0 2px,transparent 2px 60px),repeating-linear-gradient(90deg,rgba(120,170,255,.12) 0 2px,transparent 2px 60px)}
.fx{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:3}
#safe{position:absolute;top:180px;left:80px;width:870px;height:1290px;z-index:5}
.hdr{position:absolute;top:-60px;left:0;right:-50px;display:flex;align-items:center;justify-content:space-between}
#rsr-logo{height:85px;width:auto;display:block}
.handle{display:flex;flex-direction:column;gap:6px;font:700 22px 'JetBrains Mono',monospace;white-space:nowrap;padding:10px 18px 10px 12px;border-radius:18px;color:#F4F4F2;background:rgba(10,12,16,.45);border:1.5px solid rgba(255,255,255,.3)}
.handle .row{display:flex;align-items:center;gap:10px}.handle b{font:800 22px 'Plus Jakarta Sans',sans-serif}
.kick{position:absolute;left:0;font:500 24px 'JetBrains Mono',monospace;color:#D8D8D2;letter-spacing:.06em;text-shadow:0 2px 8px rgba(0,0,0,.6)}.ukur .kick{color:#8FB8FF}
h1{position:absolute;left:0;font:700 80px/1.0 'Space Grotesk',sans-serif;color:#FFFFFF;letter-spacing:-.03em;text-shadow:0 4px 18px rgba(0,0,0,.45)}
h1 em{font-style:normal;color:#FF3B30}
.lbl{position:absolute;font:500 28px 'JetBrains Mono',monospace;color:#111;background:#F4F4F2;padding:6px 12px;white-space:nowrap}.ukur .lbl{color:#0D2B5E;background:#DCE8FF}
.lbl.r{background:#FF3B30;color:#fff}.lbl.o{background:rgba(10,12,16,.78);color:#fff;border:2px solid rgba(255,255,255,.7)}.ukur .lbl.o{background:rgba(13,43,94,.85);color:#DCE8FF;border-color:#8FB8FF}
#rama{position:absolute;z-index:6;filter:drop-shadow(0 22px 24px rgba(0,0,0,.45))}'''
TOP='linear-gradient(180deg,rgba(8,10,14,.82) 0,rgba(8,10,14,.35) 26%,rgba(8,10,14,0) 44%,rgba(8,10,14,0) 75%,rgba(8,10,14,.55) 100%)'
BOT='linear-gradient(180deg,rgba(8,10,14,.55) 0,rgba(8,10,14,0) 20%,rgba(8,10,14,0) 42%,rgba(8,10,14,.6) 58%,rgba(8,10,14,.85) 100%)'
W='stroke="#8FB8FF" stroke-width="3" fill="none"'; R='stroke="#FF3B30" stroke-width="6" fill="none"'
def arrow(x1,y1,x2,y2,col="#8FB8FF",w=3):
    a=math.atan2(y2-y1,x2-x1); h=[(x2-18*math.cos(a+s),y2-18*math.sin(a+s)) for s in (.45,-.45)]
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"/><path d="M{h[0][0]:.0f} {h[0][1]:.0f} L{x2} {y2} L{h[1][0]:.0f} {h[1][1]:.0f}" stroke="{col}" stroke-width="{w}" fill="none"/>'
def dim(x,y1,y2,lab=None):  # garis ukur vertikal berpanah dua arah
    return arrow(x,(y1+y2)/2,x,y1)+arrow(x,(y1+y2)/2,x,y2)+f'<line x1="{x-20}" y1="{y1}" x2="{x+20}" y2="{y1}" {W}/><line x1="{x-20}" y1="{y2}" x2="{x+20}" y2="{y2}" {W}/>'
def arc(c,r,a0,a1,col="#FF3B30",w=6):
    p=lambda a:(c[0]+r*math.cos(math.radians(a)),c[1]-r*math.sin(math.radians(a)))
    (x0,y0),(x1,y1)=p(a0),p(a1); return f'<path d="M{x0:.0f} {y0:.0f} A{r} {r} 0 0 0 {x1:.0f} {y1:.0f}" stroke="{col}" stroke-width="{w}" fill="none"/>'
def sp(x,y): return f'left:{x-80}px;top:{y-180}px'   # koordinat kanvas → #safe
def dot(p,col="#FF3B30"): return f'<rect x="{p[0]-9}" y="{p[1]-9}" width="18" height="18" fill="{col}"/>'
ang=lambda a,b: math.degrees(math.atan2(a[1]-b[1], b[0]-a[0]))
SC=[]
# 01 hook: mendongak ke tiang
SC.append(('12-mendongak-malam',TOP,dim(780,960,1720)+'<circle cx="540" cy="960" r="60" stroke="#FF3B30" stroke-width="5" fill="none"/>',
 f'<div class="kick" style="top:150px">01 · HOOK · MAGUWOHARJO</div><h1 style="top:192px;width:850px">Tiangnya setinggi <em>gedung belasan lantai.</em></h1><div class="lbl r" style="{sp(800,1300)}">? m</div><div class="lbl" style="{sp(420,1060)}">kepala lampu</div>',
 'rama-think','right:20px;top:1190px;height:380px;transform:rotate(-3deg)'))
# 02 jebakan: drone, 4 tiang
s2=''.join(dot(p)+f'<circle cx="{p[0]}" cy="{p[1]}" r="36" stroke="#fff" stroke-width="3" fill="none"/>' for p in DT if 0<p[0]<1080)
l2=''.join(f'<div class="lbl" style="{sp(min(p[0]-60,830),p[1]-90)}">T{k+1}</div>' for k,p in enumerate(DT) if 0<p[0]<1080)
SC.append(('01-drone-malam',BOT,s2,
 l2+'<div class="kick" style="top:930px">02 · JEBAKAN</div><h1 style="top:970px;width:850px">“Biar terang.” <em>Belum tentu.</em></h1><div class="lbl o" style="top:1170px;left:0">4 tiang · 4 pojok · 1 alasan</div>',
 'rama-shrug','left:10px;top:1460px;height:360px;transform:rotate(3deg)'))
# 03 silau: mata kiper, lampu sejajar mata
g3='<defs><radialGradient id="gl"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".35" stop-color="#EAF1FF" stop-opacity=".7"/><stop offset="1" stop-color="#EAF1FF" stop-opacity="0"/></radialGradient></defs><circle cx="600" cy="980" r="420" fill="url(#gl)"/>'
SC.append(('11-mata-kiper-malam',TOP,g3+f'<line x1="0" y1="980" x2="1080" y2="980" stroke="#FF3B30" stroke-width="5" stroke-dasharray="20 12"/>'+arrow(230,1180,560,985,"#FF3B30",5),
 f'<div class="kick" style="top:150px">03 · MASALAH 1</div><h1 style="top:192px;width:850px">Lampu rendah = <em>silau.</em></h1><div class="lbl r" style="{sp(110,1200)}">sejajar mata</div><div class="lbl o" style="{sp(110,1270)}">sundul bola → tatap lampu</div>',
 None,''))
# 04 aturan 25°
a4=ang(c10,h10)
SC.append(('10-samping-tiang-malam',TOP,f'<line x1="{c10[0]}" y1="{c10[1]}" x2="{h10[0]}" y2="{h10[1]}" {R}/><line x1="{c10[0]}" y1="{c10[1]}" x2="{f10[0]}" y2="{f10[1]}" {W} stroke-dasharray="10 10"/>'+arc(c10,200,ang(c10,f10),a4)+dot(c10)+dot(h10),
 f'<div class="kick" style="top:150px">04 · ATURAN UEFA</div><h1 style="top:192px;width:850px">Minimal <em>25°</em> dari titik tengah.</h1><div class="lbl r" style="{sp(470,1100)}">θ ≥ 25°</div><div class="lbl" style="{sp(110,1170)}">titik tengah</div><div class="lbl o" style="{sp(560,740)}">UEFA 2023</div>',
 'rama-point','right:20px;top:1200px;height:380px;transform:rotate(-3deg)'))
# 05 hitung kasar: segitiga
SC.append(('10-samping-tiang-malam',BOT,f'<path d="M{c10[0]} {c10[1]} L{f10[0]} {f10[1]} L{h10[0]} {h10[1]} Z" fill="rgba(255,59,48,.18)" {R}/>'+dim(860,h10[1],f10[1])+dot(c10)+dot(h10),
 f'<div class="lbl" style="{sp(300,1130)}">± 107 m</div><div class="lbl r" style="{sp(800,920)}">± 50 m</div><div class="kick" style="top:1000px">05 · HITUNG KASAR</div><h1 style="top:1040px;width:850px;font-size:72px">tan 25° × 107 m ≈ <em>50 m</em></h1><div class="lbl o" style="top:1200px;left:0">hitungan kasar dari model</div>',
 'rama-present','left:600px;top:1440px;height:360px;transform:rotate(-3deg)'))
# 06 batas 45°: busur derajat (inclinometer) di atas pandangan dari titik tengah
G=(540,1330); tk=''.join(f'<line x1="{G[0]+300*math.cos(math.radians(a)):.0f}" y1="{G[1]-300*math.sin(math.radians(a)):.0f}" x2="{G[0]+(270 if a%15 else 250)*math.cos(math.radians(a)):.0f}" y2="{G[1]-(270 if a%15 else 250)*math.sin(math.radians(a)):.0f}" {W}/>' for a in range(0,91,5))
g6=f'<path d="M{G[0]-300} {G[1]} A300 300 0 0 1 {G[0]+300} {G[1]}" {W}/>'.replace('0 0 1','0 0 1')
g6=arc(G,300,0,90,"#EAF1FF",3)+arc(G,300,90,180,"#EAF1FF",3)+tk+arc(G,320,25,45,"#FF3B30",22)
for a,col in ((25,"#FF3B30"),(45,"#EAF1FF")):
    g6+=f'<line x1="{G[0]}" y1="{G[1]}" x2="{G[0]+330*math.cos(math.radians(a)):.0f}" y2="{G[1]-330*math.sin(math.radians(a)):.0f}" stroke="{col}" stroke-width="5"/>'
SC.append(('13-tengah-malam',TOP,g6+dot(G),
 f'<div class="kick" style="top:150px">06 · BATAS ATAS</div><h1 style="top:192px;width:850px">Tapi jangan lebih dari <em>45°.</em></h1><div class="lbl r" style="{sp(870,1120)}">25°</div><div class="lbl" style="{sp(720,970)}">45°</div><div class="lbl o" style="{sp(300,1380)}">zona pasang 25°–45°</div>',
 'rama-arms-crossed','left:10px;top:1460px;height:360px;transform:rotate(3deg)'))
# 07 zona kiper 15° (top-down)
gc=TD(52.5,0); L=420; t=math.tan(math.radians(15))*L
w7=''.join(f'<path d="M{gc[0]} {gc[1]} L{gc[0]+s*L} {gc[1]-t} L{gc[0]+s*L} {gc[1]+t} Z" fill="rgba(255,59,48,.3)" {R}/>' for s in (1,-1))
SC.append(('06-top-down-siang',TOP,w7+f'<line x1="{gc[0]-L}" y1="{gc[1]}" x2="{gc[0]+L}" y2="{gc[1]}" stroke="#EAF1FF" stroke-width="4" stroke-dasharray="16 10"/>'+dot(gc,"#EAF1FF"),
 f'<div class="kick" style="top:150px">07 · ZONA KIPER</div><h1 style="top:192px;width:850px">15° dari garis gawang: <em>tanpa lampu.</em></h1><div class="lbl r" style="{sp(110,1210)}">± 15°</div><div class="lbl" style="{sp(560,1380)}">garis gawang</div>',
 'rama-shocked','left:10px;top:1470px;height:350px;transform:rotate(3deg)'))
# 08 cahaya menyilang + 2.000 lux (sudut atas, pemain)
# 1 tiang terlihat; 2 di luar tepi (panah mulai dari tepi searah tiang); 1 di belakang kamera (masuk dari kanan bawah)
SRC8=[(294,565),(1080,837),(0,766),(1040,1480)]
x8=''.join(arrow(a,b,P02[0]+(a-P02[0])*.14,P02[1]+(b-P02[1])*.14,"#FF3B30",5) for a,b in SRC8)
SC.append(('02-sudut-atas-malam',BOT,x8+f'<circle cx="{P02[0]}" cy="{P02[1]}" r="46" stroke="#fff" stroke-width="3" fill="none"/>',
 f'<div class="kick" style="top:960px">08 · BAYANGAN &amp; TV</div><h1 style="top:1000px;width:850px">Cahaya <em>menyilang</em> dari 4 pojok.</h1><div class="lbl r" style="top:1180px;left:0">≥ 2.000 lux</div><div class="lbl o" style="top:1180px;left:250px">UEFA Elite A · siaran TV</div>',
 'rama-point','right:20px;top:1450px;height:360px;transform:rotate(-3deg)'))
# 09 atap vs tiang (dua skema)
k9=f'''<g transform="translate(110,1000)" {W}><rect x="0" y="0" width="380" height="250" fill="rgba(10,12,16,.72)"/><rect x="60" y="80" width="260" height="140"/><path d="M40 70 H340" stroke="#FF3B30" stroke-width="8"/>{''.join(f'<rect x="{50+i*40}" y="62" width="20" height="14" fill="#EAF1FF"/>' for i in range(8))}</g>
<g transform="translate(570,1000)" {W}><rect x="0" y="0" width="380" height="250" fill="rgba(10,12,16,.72)"/><rect x="90" y="120" width="200" height="100"/>{''.join(f'<line x1="{x}" y1="230" x2="{x}" y2="40" stroke="#FF3B30" stroke-width="6"/><rect x="{x-18}" y="30" width="36" height="16" fill="#EAF1FF"/>' for x in (40,340))}</g>'''
SC.append(('08-udara-merapi-siang',TOP,k9,
 f'<div class="kick" style="top:150px">09 · ATAP VS TIANG</div><h1 style="top:192px;width:850px">Beratap penuh: cincin. <em>Terbuka: tiang.</em></h1><div class="lbl" style="{sp(110,1270)}">cincin atap</div><div class="lbl r" style="{sp(570,1270)}">tiang · Maguwoharjo</div>',
 'rama-present-2','left:330px;top:1440px;height:380px;transform:rotate(2deg)'))
# 10 CTA
SC.append(('01-drone-malam',BOT,''.join(dot(p)+f'<text x="{p[0]-14}" y="{p[1]-24}" fill="#EAF1FF" font-family="JetBrains Mono" font-size="34">?</text>' for p in DT if 0<p[0]<1080),
 '<div class="kick" style="top:820px">10 · GILIRANMU</div><h1 style="top:860px;width:850px">Tiang lampu di stadion kotamu <em>ada berapa?</em></h1><div class="lbl r" style="top:1140px;left:0">tulis di komentar</div><div class="lbl o" style="top:1140px;left:330px">share ke teman nobar</div>',
 'rama-point-down','left:250px;top:1340px;height:560px'))
FONT='https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@800&family=JetBrains+Mono:wght@500;700&family=Space+Grotesk:wght@700&display=swap'
UKUR={1,4,5,6,7}   # scene pengukuran: grid + aksen biru
for i,(pl,veil,svg,body,ram,rs) in enumerate(SC,1):
    rama=f'<img id="rama" src="../../../_shared/rama/stiker/{ram}.png" style="{rs}" alt="">' if ram else ''
    html=f'''<!doctype html><html lang="id"><head><meta charset="utf-8"><link href="{FONT}" rel="stylesheet"><style>{CSS.replace('VEIL',veil)}
#p{{background-image:url(../studi/{pl}.jpg)}}</style></head><body class="{'ukur' if i in UKUR else ''}"><div id="stage"><div id="p"></div><div class="tint"></div>
<svg class="fx" viewBox="0 0 1080 1920">{svg}</svg><div id="safe">{HDR}{body}</div>{rama}</div></body></html>'''
    open(f's{i:02d}.html','w').write(html)
print('ok', len(SC))
