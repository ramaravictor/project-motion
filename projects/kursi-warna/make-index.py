# Bangun index.html dari projects/_template/index.html (kerangka v2) + dunia "siaran TV malam" (opsi C).
#   python3 projects/kursi-warna/make-index.py
import pathlib, re
HERE = pathlib.Path(__file__).parent
src = (HERE.parent / '_template' / 'index.html').read_text()

def cut(s, a, b, new):
    i = s.index(a); j = s.index(b, i)
    return s[:i] + new + s[j:]

src = src.replace('<title>Template v2 · ChillDev</title>', '<title>Kursi warna-warni · Edukasi Stadion #4</title>')
src = src.replace('family=JetBrains+Mono:wght@500;700;800&family=Plus+Jakarta+Sans:wght@500;600;800',
                  'family=JetBrains+Mono:wght@500;700;800&family=Plus+Jakarta+Sans:wght@500;600;800&family=Sora:wght@500;600&family=IBM+Plex+Mono:wght@500;600')
src = src.replace('#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;transform-origin:0 0;background:#0B0E14}',
                  '#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;transform-origin:0 0;background:#0A0F1C}')

CSS = r"""/* ===== EDIT DI SINI: dunia "siaran TV malam" (style brief opsi C) ===== */
#world{position:absolute;inset:0;overflow:hidden}
#plates{position:absolute;inset:0;z-index:0}
#flare,#vign,#veil,#flag,.bc,#flash,#grain{z-index:1}
.plate{position:absolute;left:-108px;top:-192px;width:1296px;height:2304px;transform-origin:50% 50%;display:none}
.plate img{width:100%;height:100%;display:block}
.strip{position:absolute;top:0;height:100%;background-size:1296px 2304px}
#flare{position:absolute;left:0;top:0;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(255,227,160,.30),rgba(255,227,160,0) 65%);mix-blend-mode:screen}
#vign{position:absolute;inset:0;background:radial-gradient(85% 65% at 50% 58%,transparent 55%,rgba(0,0,0,.62))}
#veil{position:absolute;left:0;right:0;top:0;height:1060px;background:linear-gradient(180deg,rgba(10,15,28,.95) 0,rgba(10,15,28,.82) 55%,rgba(10,15,28,0) 100%)}
#flash{position:absolute;inset:0;background:#fff;opacity:0}
#grain{position:absolute;inset:-40px;opacity:.10;mix-blend-mode:overlay}
#flag{position:absolute;left:140px;top:560px;width:800px;height:540px}
.bc{position:absolute;border:3px solid rgba(255,255,255,.78)}
.bc .x1,.bc .x2{position:absolute;left:50%;top:50%;background:rgba(255,255,255,.8)}
.bc .x1{width:44px;height:3px;margin:-1.5px 0 0 -22px}.bc .x2{width:3px;height:44px;margin:-22px 0 0 -1.5px}
.bc .rec{position:absolute;left:18px;top:16px;font:600 26px 'IBM Plex Mono',monospace;color:#fff;display:flex;align-items:center;gap:12px;white-space:nowrap}
.bc .rec i{width:20px;height:20px;border-radius:50%;background:#FF3B30;display:block}
.bc .zoom{position:absolute;right:18px;top:16px;font:600 26px 'IBM Plex Mono',monospace;color:#FFE3A0}
.bc .lower{position:absolute;right:18px;bottom:18px;font:500 22px 'IBM Plex Mono',monospace;color:#fff;background:rgba(10,15,28,.72);padding:6px 12px;white-space:nowrap}
#copy .ln{position:absolute;left:0;width:870px;font:600 80px/1.06 'Sora',sans-serif;color:#fff;letter-spacing:-.03em;text-shadow:0 4px 28px rgba(0,0,0,.85)}
#copy .ln span{display:inline-block;margin-right:.22em}
#copy .ln .ac{color:#FFE3A0}
#copy .kick{position:absolute;left:0;font:600 24px 'IBM Plex Mono',monospace;color:#FFE3A0;letter-spacing:.06em;white-space:nowrap}
#copy .mono{position:absolute;left:0;font:500 30px/1.35 'IBM Plex Mono',monospace;color:#E8ECF5;text-shadow:0 2px 14px rgba(0,0,0,.9)}
#copy .el{position:absolute;left:0}
.tag{font:600 26px 'IBM Plex Mono',monospace;color:#0A0F1C;background:#FFE3A0;padding:8px 14px;border-radius:4px;white-space:nowrap}
.sw{display:flex;gap:14px}.sw i{width:118px;height:118px;border-radius:10px;display:block;border:2px solid rgba(255,255,255,.3)}
.quote{width:840px;padding:26px 30px;background:rgba(10,15,28,.84);border-left:6px solid #FFE3A0;font:500 36px/1.35 'Sora',sans-serif;color:#fff}
.quote small{display:block;margin-top:14px;font:500 22px 'IBM Plex Mono',monospace;color:#B9C0D0}
.photo{position:relative;overflow:hidden;border-radius:14px;border:3px solid rgba(255,255,255,.85);box-shadow:0 18px 40px rgba(0,0,0,.6);background:#0A0F1C}
.photo img{width:100%;height:100%;object-fit:cover;display:block}
.photo .cr{position:absolute;left:0;right:0;bottom:0;padding:8px 12px;font:500 18px 'IBM Plex Mono',monospace;color:#fff;background:rgba(10,15,28,.78);white-space:nowrap}
.src{font:500 20px 'IBM Plex Mono',monospace;color:#9AA3B5;white-space:nowrap}
.choice{width:870px;display:flex;justify-content:center;gap:24px}
.choice div{font:600 40px 'Sora',sans-serif;padding:20px 28px;border-radius:16px;border:3px solid #FFE3A0;color:#fff;background:rgba(10,15,28,.72);white-space:nowrap}
.choice div b{color:#FFE3A0;font-family:'IBM Plex Mono',monospace;margin-right:10px}
"""
src = cut(src, '/* ===== EDIT DI SINI: dunia / panggung visual (placeholder) ===== */', '/* ===== akhir bagian EDIT ===== */', CSS)

WORLD = r"""<div id="world"><div id="plates"></div><div id="flare"></div><div id="vign"></div><div id="veil"></div>
    <canvas id="flag" width="800" height="540"></canvas>
    <div class="bc" id="bc1" style="left:96px;top:900px;width:820px;height:520px"><div class="x1"></div><div class="x2"></div><div class="rec"><i></i>LIVE · CAM 4</div><div class="zoom" id="zoom1">×1</div><div class="lower">tribun · 0 penonton</div></div>
    <div class="bc" id="bc3" style="left:96px;top:880px;width:820px;height:560px"><div class="x1"></div><div class="x2"></div><div class="rec"><i></i>CAM 2</div><div class="zoom">±35% terisi</div></div>
    <div class="bc" id="bc6" style="left:96px;top:1080px;width:820px;height:360px"><div class="x1"></div><div class="x2"></div><div class="rec"><i></i>LIVE · TOKYO 2020</div><div class="zoom">×4</div><div class="lower">tanpa penonton · ilustrasi</div></div>
    <div id="flash"></div><div id="grain"></div></div>"""
src = re.sub(r'<div id="world" data-placeholder>.*?</div></div>', WORLD, src, count=1, flags=re.S)
src = re.sub(r'<div id="copy" data-placeholder>.*?</div></div>', '<div id="copy"></div>', src, count=1, flags=re.S)

JS = (HERE / 'world.js').read_text()
src = cut(src, '  /* ===================== EDIT DI SINI ===================== */', '  // ---------- Rama stiker ----------', JS)
src = src.replace("    tl.seek(curT, false);\n    updateRama(curT);", "    tl.seek(curT, false);\n    renderWorld(curT);\n    updateRama(curT);")
src = src.replace("window.OPENER = { ready: true,", "window.OPENER = { ready: false,")
src = src.replace("  seekTo(Number(Q.get('t')) || 0);\n})();", "  seekTo(Number(Q.get('t')) || 0);\n  imgsReady.then(() => { window.OPENER.ready = true; seekTo(curT); });\n})();")
assert 'renderWorld(curT)' in src and 'imgsReady.then' in src
(HERE / 'index.html').write_text(src)
print('index.html', len(src))
