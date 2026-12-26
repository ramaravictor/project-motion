# Bangun index.html dari projects/_template/index.html (kerangka v2) + dunia "Tangga Kasta" (Mewah gelap + kliping arsip, gaya seri Kisah Klub).
#   python3 projects/sejarah-club/barito/make-index.py
import pathlib, re
HERE = pathlib.Path(__file__).parent
src = (HERE.parent.parent / '_template' / 'index.html').read_text()

def cut(s, a, b, new):
    i = s.index(a); j = s.index(b, i)
    return s[:i] + new + s[j:]

src = src.replace('<title>Template v2 · ChillDev</title>', '<title>Barito Putera · Kisah Klub #21</title>')
src = src.replace('family=JetBrains+Mono:wght@500;700;800&family=Plus+Jakarta+Sans:wght@500;600;800',
                  'family=JetBrains+Mono:wght@500;700;800&family=Plus+Jakarta+Sans:wght@500;600;800'
                  '&family=Bodoni+Moda:ital,opsz,wght@0,6..96,500;1,6..96,500&family=Instrument+Sans:wght@500;600'
                  '&family=Newsreader:ital,opsz,wght@1,6..72,600&family=IBM+Plex+Mono:wght@500')
src = src.replace('#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;transform-origin:0 0;background:#0B0E14}',
                  '#stage{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;transform-origin:0 0;background:#0A1630}')

PAPER = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'>"
         "<feTurbulence type='fractalNoise' baseFrequency='.04' numOctaves='4' seed='9'/><feColorMatrix values='0 0 0 0 .86 0 0 0 0 .8 0 0 0 0 .68 0 0 0 .55 0'/>"
         "</filter><rect width='300' height='300' filter='url(%23n)'/></svg>\")")
CSS = r"""/* ===== EDIT DI SINI: dunia "Tangga Kasta" (Mewah gelap + kliping arsip) ===== */
#world{position:absolute;inset:0;overflow:hidden}
#plates{position:absolute;inset:0;z-index:0}
#tint,#iris,#grain{position:absolute;z-index:1}
.plate{position:absolute;left:-108px;top:-192px;width:1296px;height:2304px;transform-origin:50% 50%;display:none}
.plate img{width:100%;height:100%;display:block}
#tint{inset:0;background:radial-gradient(70% 40% at 50% 108%,rgba(245,197,24,.3),rgba(142,27,18,.14) 48%,transparent 70%),linear-gradient(180deg,rgba(10,22,48,.93) 0,rgba(10,22,48,.62) 30%,rgba(10,22,48,.06) 52%,rgba(10,22,48,.5) 100%);background-size:140% 100%,100% 100%}
#iris{left:0;top:0;width:1080px;height:1920px;pointer-events:none}
#iris path{fill:none;stroke:#F5C518;stroke-width:8;filter:drop-shadow(0 0 12px rgba(245,197,24,.6))}
#grain{inset:-40px;opacity:.12;mix-blend-mode:overlay}
#copy .ln{position:absolute;left:0;width:870px;font:500 88px/1.04 'Bodoni Moda',serif;color:#F3EEE3;letter-spacing:-.01em;text-shadow:0 4px 30px rgba(2,8,20,.85)}
#copy .ln span{display:inline-block}
#copy .ln .ac{font-style:italic;color:#F5C518}
#copy .kick{position:absolute;left:0;font:600 24px 'Instrument Sans',sans-serif;letter-spacing:.22em;color:#F5C518;white-space:nowrap;text-shadow:0 2px 12px rgba(2,8,20,.9)}
#copy .kick span,#copy .sub span{display:inline-block}
#copy .sub{position:absolute;left:0;max-width:870px;font:500 32px/1.35 'Instrument Sans',sans-serif;color:#F3EEE3;padding:14px 20px;background:rgba(10,22,48,.78);border-left:4px solid #F5C518}
#copy .cl{position:absolute;transform-origin:50% 0}
.clip{position:relative;padding:22px 24px 20px;background:#EFE6D2 PAPER;box-shadow:0 20px 34px rgba(2,8,20,.5)}
.clip h3{font:600 italic 46px/1.08 'Newsreader',serif;color:#8E1B12;letter-spacing:-.01em}
.clip p{font:500 19px/1.4 'IBM Plex Mono',monospace;color:#2A2118;margin-top:10px}
.clip.photo{padding:16px 16px 18px}.clip.photo img{width:100%;display:block;filter:sepia(.25) contrast(1.05)}
.clip .tape{position:absolute;top:-16px;left:40%;width:130px;height:34px;background:rgba(230,214,170,.85);transform:rotate(3deg)}
.stamp{padding:12px 24px;border:7px solid #F5C518;border-radius:10px;font:500 52px 'IBM Plex Mono',monospace;color:#F5C518;letter-spacing:.04em;background:rgba(10,22,48,.35);white-space:nowrap}
.stamp small{display:block;font-size:22px;letter-spacing:.2em}
.ladtag{font:600 26px/1 'Instrument Sans',sans-serif;color:#0A1630;background:#F5C518;padding:10px 16px;box-shadow:0 10px 20px rgba(2,8,20,.5)}
""".replace('PAPER', PAPER)
src = cut(src, '/* ===== EDIT DI SINI: dunia / panggung visual (placeholder) ===== */', '/* ===== akhir bagian EDIT ===== */', CSS)

WORLD = '<div id="world"><div id="plates"></div><div id="tint"></div><svg id="iris" viewBox="0 0 1080 1920"><path d=""/></svg><div id="grain"></div></div>'
src = re.sub(r'<div id="world" data-placeholder>.*?</div></div>', WORLD, src, count=1, flags=re.S)
src = re.sub(r'<div id="copy" data-placeholder>.*?</div></div>', '<div id="copy"></div>', src, count=1, flags=re.S)

JS = (HERE / 'world.js').read_text()
src = cut(src, '  /* ===================== EDIT DI SINI ===================== */', '  // ---------- Rama stiker ----------', JS)
src = src.replace("    tl.seek(curT, false);\n    updateRama(curT);", "    tl.seek(curT, false);\n    renderWorld(curT);\n    updateRama(curT);")
src = src.replace("window.OPENER = { ready: true,", "window.OPENER = { ready: false,")
src = src.replace("  seekTo(Number(Q.get('t')) || 0);\n})();", "  seekTo(Number(Q.get('t')) || 0);\n  imgsReady.then(() => { window.OPENER.ready = true; seekTo(curT); });\n})();")
src = src.replace('../_shared/', '../../_shared/')
assert 'renderWorld(curT)' in src and 'imgsReady.then' in src and '<div id="world" data-placeholder' not in src and '<div id="copy" data-placeholder' not in src
(HERE / 'index.html').write_text(src)
print('index.html', len(src))
