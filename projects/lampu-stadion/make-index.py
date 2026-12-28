# Bangun index.html dari projects/_template/index.html (kerangka v2) + dunia Opsi B "Gambar kerja".
#   python3 projects/lampu-stadion/make-index.py   (lalu jalankan ulang envelope.mjs di Tahap 3)
import pathlib, re
HERE = pathlib.Path(__file__).parent
src = (HERE.parent / '_template' / 'index.html').read_text()

def cut(s, a, b, new):
    i = s.index(a); j = s.index(b, i)
    return s[:i] + new + s[j:]

src = src.replace('<title>Template v2 · ChillDev</title>', '<title>Lampu stadion · Edukasi Stadion #5</title>')
src = src.replace('family=JetBrains+Mono:wght@500;700;800&family=Plus+Jakarta+Sans:wght@500;600;800',
                  'family=JetBrains+Mono:wght@500;700;800&family=Plus+Jakarta+Sans:wght@500;600;800&family=Space+Grotesk:wght@700')
src = src.replace('#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;transform-origin:0 0;background:#0B0E14}',
                  '#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;transform-origin:0 0;background:#0A0C10}')

CSS = r"""/* ===== EDIT DI SINI: dunia Opsi B "Gambar kerja" (plate nyata, biru hanya untuk pengukuran) ===== */
#world{position:absolute;inset:0;overflow:hidden}
#plates{position:absolute;inset:0;z-index:0}
.plate{position:absolute;left:-108px;top:-192px;width:1296px;height:2304px;transform-origin:50% 50%;display:none}
.plate img,.plate canvas{position:absolute;left:0;top:0;width:100%;height:100%;display:block}
#veilT{position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(8,10,14,.84) 0,rgba(8,10,14,.38) 26%,rgba(8,10,14,0) 44%,rgba(8,10,14,0) 74%,rgba(8,10,14,.55) 100%)}
#veilB{position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(8,10,14,.55) 0,rgba(8,10,14,0) 20%,rgba(8,10,14,0) 42%,rgba(8,10,14,.62) 58%,rgba(8,10,14,.88) 100%)}
#grid{position:absolute;inset:0;z-index:1;background:repeating-linear-gradient(0deg,rgba(120,170,255,.13) 0 2px,transparent 2px 60px),repeating-linear-gradient(90deg,rgba(120,170,255,.13) 0 2px,transparent 2px 60px)}
#dia,#dfix{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:2;transform-origin:540px 960px;overflow:visible}
#cells{position:absolute;inset:0;z-index:8;pointer-events:none}
#cells i{position:absolute;width:60px;height:60px;background:#0B0D12;box-shadow:inset 0 0 0 1px rgba(143,184,255,.35);display:block}
#copy .ln{position:absolute;left:0;width:870px;font:700 80px/1.0 'Space Grotesk',sans-serif;color:#fff;letter-spacing:-.03em;text-shadow:0 4px 18px rgba(0,0,0,.5)}
#copy .ln span{display:inline-block;margin-right:.22em}
#copy .ln .ac{color:#FF3B30}
#copy .kick{position:absolute;left:0;font:500 24px 'JetBrains Mono',monospace;color:#D8D8D2;letter-spacing:.06em;white-space:nowrap;text-shadow:0 2px 8px rgba(0,0,0,.6)}
#stage.ukur #copy .kick{color:#8FB8FF}
.lbl{position:absolute;font:500 28px 'JetBrains Mono',monospace;color:#111;background:#F4F4F2;padding:6px 12px;white-space:nowrap;transform-origin:0 50%}
.lbl.r{background:#FF3B30;color:#fff}
.lbl.o{background:rgba(10,12,16,.8);color:#fff;border:2px solid rgba(255,255,255,.7)}
#stage.ukur .lbl{color:#0D2B5E;background:#DCE8FF}
#stage.ukur .lbl.r{background:#FF3B30;color:#fff}
#stage.ukur .lbl.o{background:rgba(13,43,94,.86);color:#DCE8FF;border-color:#8FB8FF}
.handle{color:#F4F4F2;background:rgba(10,12,16,.45);border:1.5px solid rgba(255,255,255,.3)}
"""
src = cut(src, '/* ===== EDIT DI SINI: dunia / panggung visual (placeholder) ===== */', '/* ===== akhir bagian EDIT ===== */', CSS)

WORLD = r"""<div id="world"><div id="plates"></div><div id="veilT"></div><div id="veilB"></div><div id="grid"></div>
    <svg id="dia" viewBox="0 0 1080 1920"></svg><svg id="dfix" viewBox="0 0 1080 1920"></svg><div id="cells"></div></div>"""
src = re.sub(r'<div id="world" data-placeholder>.*?</div></div>', WORLD, src, count=1, flags=re.S)
src = re.sub(r'<div id="copy" data-placeholder>.*?</div></div>', '<div id="copy"></div>', src, count=1, flags=re.S)

JS = (HERE / 'world.js').read_text()
src = cut(src, '  /* ===================== EDIT DI SINI ===================== */', '  // ---------- Rama stiker ----------', JS)
src = src.replace("    tl.seek(curT, false);\n    updateRama(curT);", "    tl.seek(curT, false);\n    renderWorld(curT);\n    updateRama(curT);")
src = src.replace("window.OPENER = { ready: true,", "window.OPENER = { ready: false,")
src = src.replace("  seekTo(Number(Q.get('t')) || 0);\n})();", "  seekTo(Number(Q.get('t')) || 0);\n  imgsReady.then(() => { window.OPENER.ready = true; seekTo(curT); });\n})();")
old_rc = "  document.fonts.ready.then(() => window.runChecks());"
assert old_rc in src
src = src.replace(old_rc, "  // banyak sekuens: cek aturan menunggu semua gambar (plate, sekuens, stiker) selesai dimuat\n"
  "  document.fonts.ready.then(() => new Promise(r => { const w = () => (window.OPENER && window.OPENER.ready && [...document.images].every(i => i.complete)) ? r() : setTimeout(w, 150); w(); })).then(() => window.runChecks());")
assert 'renderWorld(curT)' in src and 'imgsReady.then' in src
(HERE / 'index.html').write_text(src)
print('index.html', len(src))
