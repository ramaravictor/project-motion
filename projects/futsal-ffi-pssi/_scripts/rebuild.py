"""Susun ulang adegan 3 video (naskah analogi programmer, suara Bagas) + subtitle."""
import re, json, difflib, subprocess
BASE = "/Users/ramaravictor/rvctr_remotion_demo/projects/futsal-ffi-pssi"
MP = "../part-3/assets/face-michael.jpg"; EP = "../part-3/assets/face-erick.jpg"
CRM = "Foto: Ramadhikaas · CC BY-SA 4.0"; CRE = "Foto: Pemerintah RI · domain publik"
MONO_CSS = ".mono{font-family:'JetBrains Mono',monospace;white-space:nowrap}\n"

def photo(src, style, cr, crstyle, k, at):
    return (f'<div class="x ph" data-k="{k}" data-at="{at}" style="{style}"><img src="{src}" alt=""></div>'
            f'<div class="x cr" data-k="fade" data-at="{round(at + .2, 2)}" style="{crstyle}">{cr}</div>')
def fish(w, col, flip=False):
    g = ' transform="scale(-1 1) translate(-100 0)"' if flip else ''
    return f'<svg width="{w}" height="{int(w*.6)}" viewBox="0 0 100 60"><g{g}><path d="M8 30 Q35 2 70 30 Q35 58 8 30Z" fill="{col}"/><path d="M66 30 L96 10 L96 50Z" fill="{col}"/><circle cx="22" cy="26" r="4" fill="#fff"/><circle cx="22" cy="26" r="2" fill="#0F172A"/></g></svg>'

# ---------------- 1 · editorial ----------------
TERM1 = "background:#141414;color:#FAF8F4;"
K1 = f"""
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="0.05" style="left:80px;top:200px">FUTSAL INDONESIA · ANALOGI PROGRAMMER</div>
 <div class="x rule" data-k="grow" data-at="0.15" style="left:80px;top:256px;width:870px"></div>
 <div class="x hd" data-k="words" data-at="0.4" data-st=".3" style="left:80px;top:300px;font-size:100px">Futsal Indonesia<br>itu satu *repo*</div>
 <div class="x" data-k="rise" data-at="1.72" style="left:80px;top:560px;width:870px;height:380px;border:3px solid #141414;background:#fff"></div>
 <div class="x mono" data-k="wipe" data-at="1.9" style="left:120px;top:600px;font-size:46px;font-weight:700">▸ futsal-indonesia/</div>
 <div class="x mono" data-k="wipe" data-at="2.5" style="left:120px;top:700px;font-size:46px">├── PSSI/ <span style="color:#C8102E">← maintainer</span></div>
 <div class="x mono" data-k="wipe" data-at="4.14" style="left:120px;top:800px;font-size:46px">└── FFI/&nbsp; <span style="color:#C8102E">← modul</span></div>
 <div class="x cr" data-k="fade" data-at="4.6" style="left:80px;top:960px">ANALOGI, BUKAN STRUKTUR RESMI</div>
</div>
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="5.65" style="left:80px;top:200px">12 NOVEMBER 2026</div>
 <div class="x" data-k="rise" data-at="6.46" style="left:80px;top:260px;width:870px;height:200px;{TERM1}"></div>
 <div class="x mono" data-k="wipe" data-at="7.08" style="left:120px;top:300px;font-size:46px;color:#FAF8F4">$ git push <b>--force</b></div>
 <div class="x mono" data-k="wipe" data-at="7.6" style="left:120px;top:380px;font-size:34px;color:#ff6b6b">! forced update: ketum-ffi</div>
 {photo(MP, "left:80px;top:540px;width:320px;height:400px", CRM, "left:80px;top:952px", "rise", 8.22)}
 <div class="x hd" data-k="words" data-at="9.08" data-st=".3" style="left:440px;top:560px;font-size:84px">Dicopot<br>lewat *SK*</div>
 <div class="x hd" data-k="rise" data-at="10.6" style="left:440px;top:800px;font-size:72px;color:#9a9a9a">Kongres</div>
 <div class="x" data-k="grow" data-at="10.96" style="left:430px;top:845px;width:320px;height:8px;background:#C8102E"></div>
 <div class="x sm" data-k="rise" data-at="11.1" style="left:440px;top:900px;width:500px">tanpa review kongres</div>
</div>
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="11.9" style="left:80px;top:200px">PLT KETUM FFI</div>
 <div class="x hd" data-k="words" data-at="12.38" data-st=".3" style="left:80px;top:260px;font-size:104px">Vivin Cahyani</div>
 <div class="x sm" data-k="rise" data-at="12.7" style="left:80px;top:400px">anggota Exco PSSI</div>
 <div class="x rule" data-k="grow" data-at="13.2" style="left:80px;top:480px;width:870px;height:2px"></div>
 <div class="x tag" data-k="pop" data-at="13.42" style="left:80px;top:520px">RILIS BARU</div>
 <div class="x hd" data-k="wipe" data-at="14.26" style="left:80px;top:600px;font-size:110px">KLB FFI</div>
 <div class="x hd" data-k="pop" data-at="15.1" style="left:70px;top:730px;font-size:230px;line-height:1;color:#C8102E;letter-spacing:-.04em">11 Des</div>
 <div class="x sm" data-k="rise" data-at="15.6" style="left:80px;top:980px">2026 · pilih ketum &amp; pengurus baru</div>
</div>
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="16.6" style="left:80px;top:200px">VERSI PSSI</div>
 <div class="x hd" data-k="words" data-at="16.9" data-st=".35" style="left:80px;top:260px;font-size:96px">Voters udah<br>buka *tiket*</div>
 <div class="x mono" data-k="slideL" data-at="18.3" style="left:80px;top:530px;width:870px;padding:24px 30px;border:3px solid #141414;background:#fff;font-size:38px"><span style="color:#C8102E">● Open</span>&nbsp; Minta KLB · voter klub</div>
 <div class="x mono" data-k="slideL" data-at="18.64" style="left:80px;top:650px;width:870px;padding:24px 30px;border:3px solid #141414;background:#fff;font-size:38px"><span style="color:#C8102E">● Open</span>&nbsp; Minta KLB · voter asprov</div>
 <div class="x mono" data-k="slideL" data-at="18.94" style="left:80px;top:770px;width:870px;padding:24px 30px;border:3px solid #141414;background:#fff;font-size:38px"><span style="color:#C8102E">● Open</span>&nbsp; Minta KLB · + puluhan lagi</div>
 <div class="x sm" data-k="rise" data-at="19.54" style="left:80px;top:910px;width:870px">Surat voters diterima PSSI, 13 November 2026.</div>
 <div class="x cr" data-k="fade" data-at="19.9" style="left:80px;top:975px">ILUSTRASI TIKET · JUMLAH VOTERS DI BERITA: 40–48</div>
</div>
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="20.86" style="left:80px;top:200px">PLOT TWIST</div>
 <div class="x hd" data-k="words" data-at="21.7" data-st=".3" style="left:80px;top:260px;font-size:96px">Michael boleh<br>*maju* *lagi*</div>
 <div class="x mono" data-k="slideL" data-at="23.4" style="left:80px;top:540px;width:870px;padding:26px 30px;{TERM1}font-size:40px">akun &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<span style="color:#ff6b6b">✕ di-kick</span></div>
 <div class="x mono" data-k="slideL" data-at="25.22" style="left:80px;top:670px;width:870px;padding:26px 30px;{TERM1}font-size:40px">pull request <span style="color:#7be495">✓ masih dibuka</span></div>
 <div class="x sm" data-k="rise" data-at="25.6" style="left:80px;top:830px;width:870px">Kata Plt Vivin: silakan maju lagi, asal penuhi syarat.</div>
</div>
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="26.4" style="left:80px;top:200px">MENUJU KLB · 11 DESEMBER</div>
 <div class="x box" data-k="rise" data-at="26.34" style="left:80px;top:290px"><div class="hd" style="font-size:66px">Merge<br>Michael</div></div>
 <div class="x box" data-k="rise" data-at="27.64" style="left:530px;top:290px;border-color:#C8102E"><div class="hd" style="font-size:66px;color:#C8102E">Ketua<br>baru</div></div>
 <div class="x hd" data-k="pop" data-at="27.38" style="left:438px;top:370px;font-size:40px;color:#9a9a9a">atau</div>
 <div class="x" data-k="wipe" data-at="28.54" style="left:80px;top:600px;font:800 52px Inter;color:#C8102E;white-space:nowrap">Tulis di komentar ↓</div>
</div>"""

# ---------------- 2 · dokumenter ----------------
T2 = "background:#161616;border:2px solid #333;border-radius:18px;"
K2 = f"""
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="0.05" style="left:80px;top:220px">KISRUH FFI · PSSI</div>
 <div class="x mono" data-k="wipe" data-at="0.3" style="left:80px;top:290px;font-size:30px;color:#888"># grup-kantor</div>
 <div class="x" data-k="slideL" data-at="1.18" style="left:80px;top:350px;width:640px;padding:26px 30px;background:#262626;border-radius:28px 28px 28px 6px;font:600 40px 'Inter Tight'">dev-1: kok lo nggak ngabarin?</div>
 <div class="x" data-k="slideR" data-at="2.24" style="left:310px;top:500px;width:640px;padding:26px 30px;background:#FFD23F;color:#111;border-radius:28px 28px 6px 28px;font:700 40px 'Inter Tight'">dev-2: lah, lo juga nggak!</div>
 <div class="x cr" data-k="fade" data-at="2.5" style="left:80px;top:640px">ILUSTRASI ANALOGI</div>
 <div class="x hd" data-k="words" data-at="3.12" data-st=".3" style="left:80px;top:780px;font-size:130px">Kok nggak<br>*ngabarin?*</div>
</div>
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="4.3" style="left:80px;top:220px">YUNUS NUSI · SEKJEN PSSI</div>
 <div class="x" data-k="pop" data-at="6.56" style="left:70px;top:250px;font:900 480px/1 'Inter Tight';color:transparent;-webkit-text-stroke:5px #FFD23F">0</div>
 <div class="x sm" data-k="rise" data-at="6.9" style="left:420px;top:430px">panggilan dari Michael</div>
 <div class="x hd" data-k="words" data-at="6.86" data-st=".25" style="left:80px;top:790px;font-size:110px">Nggak pernah<br>telepon.</div>
 <div class="x hd" data-k="words" data-at="8.38" data-st=".2" style="left:80px;top:1030px;font-size:70px;color:#FFD23F">Chat pun nggak.</div>
 <div class="x cr" data-k="fade" data-at="8.7" style="left:80px;top:1140px">VERSI SEKJEN PSSI · IDN TIMES, 19 NOV 2026</div>
</div>
<div class="sc">
 <img class="x" src="{MP}" alt="" style="left:0;top:0;width:1080px;height:1920px;object-fit:cover;filter:blur(40px) brightness(.3) saturate(.5);transform:scale(1.2)">
 {photo(MP, "left:80px;top:230px;width:360px;height:430px;box-shadow:0 30px 60px rgba(0,0,0,.6)", CRM, "left:80px;top:672px", "rise", 9.35)}
 <div class="x kick" data-k="wipe" data-at="9.62" style="left:480px;top:240px">VERSI MICHAEL</div>
 <div class="x hd" data-k="words" data-at="10.44" data-st=".3" style="left:480px;top:300px;font-size:64px">Nggak pernah<br>dipanggil<br>*klarifikasi*</div>
 <div class="x" data-k="rise" data-at="12.6" style="left:80px;top:760px;width:870px;height:220px;{T2}"></div>
 <div class="x mono" data-k="wipe" data-at="12.7" style="left:120px;top:800px;font-size:42px">$ deploy sk-pencopotan</div>
 <div class="x mono" data-k="wipe" data-at="13.52" style="left:120px;top:880px;font-size:36px;color:#FFD23F">✓ live · tanpa klarifikasi</div>
</div>
<div class="sc">
 {photo(MP, "left:80px;top:220px;width:400px;height:480px", CRM, "left:80px;top:760px", "slideL", 14.54)}
 <div class="x" data-k="rise" data-at="14.7" style="left:80px;top:712px;font:700 30px 'Inter Tight'">Michael · Ketum FFI</div>
 <svg class="x" style="left:478px;top:420px;overflow:visible" width="80" height="60"><path class="dr" data-k="draw" data-at="15.0" pathLength="1" d="M4 30 L70 30 M48 8 L72 30 L48 52" stroke="#FFD23F" stroke-width="8"/></svg>
 {photo(EP, "left:550px;top:220px;width:400px;height:480px", CRE, "left:550px;top:760px", "slideR", 15.28)}
 <div class="x" data-k="rise" data-at="15.45" style="left:550px;top:712px;font:700 30px 'Inter Tight'">Erick Thohir · Ketum PSSI</div>
 <div class="x kick" data-k="wipe" data-at="16.7" style="left:80px;top:830px">DILAPORKAN KE</div>
 <div class="x hd" data-k="words" data-at="16.96" data-st=".3" style="left:80px;top:880px;font-size:96px">Komite Etik *PSSI*</div>
 <div class="x sm" data-k="rise" data-at="16.34" style="left:80px;top:1000px;color:#FFD23F">Terlapor: Erick Thohir &amp; Yunus Nusi</div>
 <div class="x sm" data-k="rise" data-at="17.96" style="left:80px;top:1065px">Tembusan ke FIFA &amp; AFC</div>
</div>
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="19.2" style="left:80px;top:220px">ANALOGINYA</div>
 <div class="x" data-k="rise" data-at="19.3" style="left:80px;top:290px;width:870px;height:470px;{T2}"></div>
 <div class="x mono" data-k="wipe" data-at="19.46" style="left:120px;top:330px;font-size:30px;color:#7be495">● Open · issue</div>
 <div class="x hd" data-k="rise" data-at="19.8" style="left:120px;top:385px;font-size:62px">Bug: komunikasi putus</div>
 <div class="x mono" data-k="rise" data-at="20.28" style="left:120px;top:500px;font-size:30px;color:#999">Assignees</div>
 <div class="x mono" data-k="pop" data-at="20.6" style="left:120px;top:555px;font-size:38px;background:#2a2a2a;padding:10px 22px;border-radius:99px">@pssi</div>
 <div class="x mono" data-k="pop" data-at="20.94" style="left:330px;top:555px;font-size:38px;background:#2a2a2a;padding:10px 22px;border-radius:99px">@michael</div>
 <div class="x mono" data-k="rise" data-at="22.6" style="left:120px;top:670px;font-size:30px;color:#ff6b6b">0 comments · belum dibuka</div>
 <div class="x hd" data-k="words" data-at="21.78" data-st=".25" style="left:80px;top:830px;font-size:120px">Nggak ada<br>yang *buka.*</div>
</div>
<div class="sc">
 <div class="x kick" data-k="wipe" data-at="23.35" style="left:80px;top:220px">MENURUT KAMU?</div>
 <div class="x sm" data-k="rise" data-at="23.5" style="left:80px;top:290px">Yang nggak mau komunikasi:</div>
 <div class="x hd" data-k="pop" data-at="23.84" style="left:80px;top:360px;font-size:200px">PSSI</div>
 <div class="x sm" data-k="rise" data-at="24.2" style="left:86px;top:580px">atau</div>
 <div class="x hd" data-k="pop" data-at="24.42" style="left:80px;top:640px;font-size:200px;color:#FFD23F">Michael</div>
 <div class="x" data-k="rise" data-at="25.26" style="left:80px;top:930px;font:800 60px 'Inter Tight';white-space:nowrap">Tulis di komentar ↓</div>
 <div class="x" data-k="grow" data-at="25.4" style="left:80px;top:1015px;width:540px;height:8px;background:#FFD23F"></div>
</div>"""

# ---------------- 3 · kartu data ----------------
ROW = "left:48px;width:774px;padding:22px 28px;border:3px solid #E2E8F0;border-radius:22px;font-size:34px;"
K3 = f"""
<div class="sc"><div class="card">
 <div class="x pill" data-k="wipe" data-at="0.1" style="left:48px;top:48px;background:#FEF3C7;color:#B45309">ANALOGI</div>
 <div class="x hd" data-k="words" data-at="0.1" data-st=".25" style="left:48px;top:120px;font-size:88px">Ikan kecil<br>vs *ikan* *besar*</div>
 <div class="x" data-k="pop" data-at="0.28" style="left:60px;top:400px">{fish(190, '#F59E0B')}</div>
 <div class="x" data-k="pop" data-at="0.92" style="left:330px;top:350px">{fish(400, '#1E3A8A', True)}</div>
 <div class="x pill" data-k="pop" data-at="1.7" style="left:48px;top:620px;background:#DBEAFE;color:#1D4ED8">DI DUNIA PROGRAMMER</div>
 <div class="x" data-k="rise" data-at="3.14" style="left:48px;top:700px;font:800 52px Manrope;white-space:nowrap"><span style="color:#F59E0B">●</span> Kontributor</div>
 <div class="x" data-k="rise" data-at="4.08" style="left:48px;top:790px;font:800 52px Manrope;white-space:nowrap"><span style="color:#1E3A8A">●</span> Pemilik repo</div>
</div></div>
<div class="sc"><div class="card">
 <div class="x pill" data-k="wipe" data-at="5.35" style="left:48px;top:48px;background:#F1F5F9;color:#334155">SETTINGS › COLLABORATORS</div>
 <div class="x mono" data-k="rise" data-at="5.54" style="{ROW}top:120px">FFI · write access</div>
 <div class="x pill" data-k="pop" data-at="6.14" style="left:590px;top:140px;background:#FEE2E2;color:#B91C1C">🔒 LOCKED</div>
 <div class="x" data-k="grow" data-at="7.2" style="left:48px;top:270px;width:774px;height:3px;background:#EEF2F7"></div>
 <div class="x pill" data-k="wipe" data-at="7.52" style="left:48px;top:310px;background:#DBEAFE;color:#1D4ED8">DUNIA NYATA</div>
 <div class="x hd" data-k="words" data-at="8.46" data-st=".3" style="left:48px;top:380px;font-size:70px">Kemenkum blokir<br>akses SABH *FFI*</div>
 <svg class="x" data-k="pop" data-at="9.16" style="left:48px;top:600px" width="110" height="130" viewBox="0 0 200 240"><path d="M50 110 V70 a50 50 0 0 1 100 0 V110" fill="none" stroke="#94A3B8" stroke-width="22"/><rect x="20" y="100" width="160" height="130" rx="22" fill="#DC2626"/><circle cx="100" cy="155" r="16" fill="#fff"/><rect x="92" y="160" width="16" height="40" fill="#fff"/></svg>
 <div class="x sm" data-k="rise" data-at="10.34" style="left:190px;top:610px">atas surat PSSI</div>
 <div class="x sm" data-k="rise" data-at="10.7" style="left:190px;top:665px;color:#B91C1C">sejak 16 Nov 2026</div>
 <div class="x cr" data-k="fade" data-at="10.9" style="left:48px;top:840px">SABH = sistem administrasi badan hukum Kementerian Hukum</div>
</div></div>
<div class="sc"><div class="card">
 <div class="x av" data-k="pop" data-at="11.9" style="left:48px;top:48px;background:#DBEAFE;color:#1D4ED8;font:800 48px/130px Manrope;text-align:center">YN</div>
 <div class="x" data-k="rise" data-at="13.38" style="left:205px;top:62px;font:800 40px Manrope">Yunus Nusi</div>
 <div class="x sm" data-k="rise" data-at="12.5" style="left:205px;top:116px;font-size:28px">Sekjen PSSI</div>
 <div class="x pill" data-k="pop" data-at="15.62" style="left:600px;top:84px;background:#FEE2E2;color:#B91C1C">BANTAHAN</div>
 <div class="x" data-k="pop" data-at="14.1" style="left:44px;top:200px;font:800 220px/1 Manrope;color:#2563EB">“</div>
 <div class="x hd" data-k="words" data-at="14.3" data-st=".2" style="left:48px;top:360px;font-size:72px">Orang kuat, orang<br>besar di belakang,<br>*enggak* *ada.*</div>
 <div class="x cr" data-k="fade" data-at="15.9" style="left:48px;top:840px">Konferensi pers PSSI · 19 Nov 2026 · dikutip detik.com</div>
</div></div>
<div class="sc"><div class="card">
 <div class="x pill" data-k="wipe" data-at="16.5" style="left:48px;top:48px;background:#DBEAFE;color:#1D4ED8">VERSI PSSI</div>
 <div class="x hd" data-k="words" data-at="17.9" data-st=".3" style="left:48px;top:120px;font-size:76px">Puluhan user<br>buka *tiket* bareng</div>
 <div class="x mono" data-k="slideL" data-at="18.78" style="{ROW}top:340px"><span style="color:#16A34A">● Open</span>&nbsp; Minta KLB</div>
 <div class="x mono" data-k="slideL" data-at="19.0" style="{ROW}top:440px"><span style="color:#16A34A">● Open</span>&nbsp; Minta KLB</div>
 <div class="x mono" data-k="slideL" data-at="19.22" style="{ROW}top:540px"><span style="color:#16A34A">● Open</span>&nbsp; Minta KLB</div>
 <div class="x" data-k="pop" data-at="20.82" style="left:48px;top:670px;display:flex;align-items:center;gap:18px;background:#DCFCE7;color:#15803D;font:800 60px Manrope;padding:16px 38px 16px 26px;border-radius:99px">
   <svg width="54" height="54" viewBox="0 0 56 56"><circle cx="28" cy="28" r="28" fill="#16A34A"/><path d="M15 29 L24 38 L42 19" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>Organik</div>
 <div class="x cr" data-k="fade" data-at="21.0" style="left:48px;top:840px">Versi PSSI · ilustrasi tiket, bukan data</div>
</div></div>
<div class="sc"><div class="card">
 <div class="x ph av" data-k="pop" data-at="21.84" style="left:48px;top:48px"><img src="{MP}" alt=""></div>
 <div class="x" data-k="rise" data-at="22.0" style="left:205px;top:62px;font:800 40px Manrope">Michael Sianipar</div>
 <div class="x sm" data-k="rise" data-at="22.2" style="left:205px;top:116px;font-size:28px">Ketum FFI periode 2024–2028</div>
 <div class="x cr" data-k="fade" data-at="22.2" style="left:48px;top:192px">{CRM}</div>
 <div class="x" data-k="grow" data-at="22.5" style="left:48px;top:240px;width:774px;height:3px;background:#EEF2F7"></div>
 <div class="x hd" data-k="words" data-at="22.76" data-st=".35" style="left:48px;top:290px;font-size:110px">SK itu<br>*ilegal*</div>
 <div class="x sm" data-k="rise" data-at="24.38" style="left:48px;top:580px">Ganti ketua harusnya lewat</div>
 <div class="x" data-k="pop" data-at="25.72" style="left:48px;top:650px;background:#2563EB;color:#fff;font:800 56px Manrope;padding:18px 40px;border-radius:99px;white-space:nowrap">Kongres FFI</div>
 <div class="x cr" data-k="fade" data-at="26.0" style="left:48px;top:840px">Versi Michael · dilaporkan ke Komite Etik PSSI</div>
</div></div>
<div class="sc"><div class="card">
 <div class="x hd" data-k="words" data-at="26.64" data-st=".25" style="left:48px;top:60px;font-size:96px">Menurut kamu?</div>
 <div class="x opt" data-k="rise" data-at="26.9" style="top:230px"><b style="background:#F59E0B">A</b><div class="t" style="font-size:44px">Admin sewenang-wenang</div><div class="s">versi Michael</div></div>
 <div class="x opt" data-k="rise" data-at="28.42" style="top:470px"><b style="background:#2563EB">B</b><div class="t" style="font-size:44px">Ganti maintainer</div><div class="s">komunitas minta · versi PSSI</div></div>
 <div class="x" data-k="pop" data-at="30.54" style="left:48px;top:740px;background:#2563EB;color:#fff;font:800 42px Manrope;padding:24px 40px;border-radius:99px;white-space:nowrap">Tulis di komentar ↓</div>
</div></div>"""

def subs_for(folder):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{BASE}/{folder}/vo.mp3"], capture_output=True, text=True).stdout)
    raw = [w for w in json.load(open(f"{BASE}/{folder}/words.json")) if w["t0"] < dur - .05 and w["t1"] - w["t0"] < 3]
    norm = lambda w: re.sub(r"[^0-9a-z]", "", w.lower())
    S = []
    for p in open(f"{BASE}/{folder}/subs.txt").read().strip().split("\n"):
        ws = p.split()
        for j, w in enumerate(ws): S.append({"w": w, "end": j == len(ws) - 1})
    a, b = [norm(x["w"]) for x in S], [norm(x["w"]) for x in raw]
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1): S[i1 + k]["t0"], S[i1 + k]["t1"] = raw[j1 + k]["t0"], raw[j1 + k]["t1"]
        elif tag in ("replace", "insert"):
            if j2 > j1: t0, t1 = raw[j1]["t0"], raw[j2 - 1]["t1"]
            else: t0 = raw[j1 - 1]["t1"] if j1 else 0; t1 = raw[j1]["t0"] if j1 < len(raw) else t0 + .4
            n = i2 - i1
            for k in range(n): S[i1 + k]["t0"], S[i1 + k]["t1"] = round(t0 + (t1 - t0) * k / n, 2), round(t0 + (t1 - t0) * (k + 1) / n, 2)
    for i, w in enumerate(S):
        if i and w["t0"] < S[i - 1]["t0"]: w["t0"] = S[i - 1]["t0"]
        w["t1"] = max(w["t1"], w["t0"] + .12)
    CH, cur = [], []
    for w in S:
        cur.append({"w": w["w"], "t0": w["t0"], "t1": w["t1"]})
        if len(cur) == 4 or w["end"] or re.search(r"[.,?:]$", w["w"]): CH.append(cur); cur = []
    if cur: CH.append(cur)
    return CH

def apply(folder, scenes, B, names, end_marker):
    p = f"{BASE}/{folder}/index.html"; s = open(p).read()
    a = s.index('<div id="scs">') + len('<div id="scs">'); b = s.index(end_marker, a)
    s = s[:a] + scenes + "</div>" + s[b:]
    s = re.sub(r"const B = \[.*?\], NAMES = \[.*?\]", f"const B = {B}, NAMES = {names}", s)
    s = re.sub(r"/\*CH\*/.*?/\*CH\*/", lambda m: "/*CH*/" + json.dumps(subs_for(folder), ensure_ascii=False) + "/*CH*/", s, flags=re.S)
    if "JetBrains+Mono" not in s:
        s = s.replace("&display=swap", "&family=JetBrains+Mono:wght@500;700&display=swap", 1)
        s = s.replace("#grain{opacity", MONO_CSS + "#grain{opacity", 1)
        s = s.replace("await document.fonts.ready;", "await document.fonts.load(\"700 40px 'JetBrains Mono'\").catch(() => {}); await document.fonts.load(\"500 40px 'JetBrains Mono'\").catch(() => {}); await document.fonts.ready;", 1)
    assert s.count('class="sc"') == len(B) - 1, (folder, s.count('class="sc"'))
    open(p, "w").write(s); print("ok", folder, len(B) - 1, "adegan")

apply("klb-11-des", K1, [0, 5.57, 11.8, 16.52, 20.78, 26.33, 30.2],
      ['repo-modul', 'force-push', 'rilis-klb', 'tiket-voters', 'plot-twist', 'merge-atau-baru'], '</div><div id="subrule">')
apply("nggak-pernah-telepon", K2, [0, 4.22, 9.27, 14.42, 19.12, 23.29, 26.8],
      ['grup-kantor', 'nggak-telepon', 'versi-michael', 'komite-etik', 'tiket-bug', 'siapa'], '</div><div id="vgn">')
apply("ikan-besar", K3, [0, 5.2, 11.8, 16.41, 21.75, 26.65, 32.5],
      ['kontributor-repo', 'kunci-akses', 'enggak-ada', 'organik', 'sk-ilegal', 'admin-atau-komunitas'], '</div><div id="grain">')
