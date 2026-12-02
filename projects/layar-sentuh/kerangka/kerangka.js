// Kerangka v2 bersama untuk projects/layar-sentuh/versi-a|b|c (AGENTS.md v2).
// Isi: header ramping, Rama voxel + lip-sync, kontrak seekTo / window.OPENER, panel Cek Aturan Video v2, preview.
// Dunia visual dan teks tiap versi ditulis di index.html masing-masing (tidak dibagi antar versi).
// Pakai: Kerangka.start({ DURATION, SCENES, SFX, AUDIO_ENV, build({ tl, caption, say }), world(t) })
(() => {
  const S = '../../_shared/';
  const YT = '<svg viewBox="0 0 64 64" fill="none" style="width:28px;height:28px;display:block;flex:none"><rect x="5" y="13" width="54" height="38" rx="11" stroke="currentColor" stroke-width="5"/><path d="M27 23.5v17l14-8.5z" fill="currentColor"/></svg>';
  const IG = '<svg viewBox="0 0 64 64" fill="none" style="width:26px;height:26px;display:block;flex:none"><rect x="6" y="6" width="52" height="52" rx="15" stroke="currentColor" stroke-width="5"/><circle cx="32" cy="32" r="12" stroke="currentColor" stroke-width="5"/><circle cx="46.5" cy="17.5" r="3.5" fill="currentColor"/></svg>';
  const CSS = `
#safe{position:absolute;top:180px;left:80px;width:870px;height:1290px;z-index:3}
.hdr{position:absolute;top:-60px;left:0;right:-50px;display:flex;align-items:center;justify-content:space-between;z-index:5}
#rsr-logo{height:85px;width:auto;display:block;flex:none}
.handle{display:flex;flex-direction:column;align-items:flex-start;gap:6px;font:700 22px 'JetBrains Mono',monospace;white-space:nowrap;padding:10px 18px 10px 12px;border-radius:18px;color:var(--pill-fg,#fff);background:var(--pill-bg,rgba(255,255,255,.08));border:1.5px solid var(--pill-bd,rgba(255,255,255,.18))}
.handle .row{display:flex;align-items:center;gap:10px}
.handle b{font:800 22px 'Plus Jakarta Sans',sans-serif}
#rama{position:absolute;left:0;top:0;width:580px;height:580px;transform-origin:0 0;z-index:4;pointer-events:none}
#rama-body{position:absolute;inset:0;transform-origin:50% 100%;filter:drop-shadow(0 26px 28px rgba(0,0,0,.45));-webkit-mask-image:linear-gradient(to bottom,#000 84%,transparent 100%);mask-image:linear-gradient(to bottom,#000 84%,transparent 100%)}
#rama canvas{display:block;width:580px;height:580px}
#guides{position:absolute;inset:0;pointer-events:none;display:none;z-index:20}
#stage.show-guides #guides{display:block}
#guides .safe{position:absolute;left:80px;top:180px;width:870px;height:1290px;outline:3px dashed #33CCFF}
#guides .bottom{position:absolute;left:0;right:0;top:1470px;bottom:0;background:rgba(255,60,60,.12)}
#guides .right{position:absolute;left:950px;right:0;top:0;bottom:0;background:rgba(255,60,60,.12)}
#ctrl{position:absolute;left:0;bottom:0;height:48px;display:flex;gap:12px;align-items:center;padding:0 14px;background:#0F1218;color:#DDE3EE;font:600 13px 'JetBrains Mono',monospace;z-index:30}
#ctrl button{font:inherit;background:#FF5500;color:#fff;border:0;border-radius:8px;padding:6px 12px;cursor:pointer}
#ctrl input{width:360px}
#panel{position:absolute;right:0;top:0;bottom:0;width:440px;background:#0F1218;color:#DDE3EE;font:500 13px/1.4 'JetBrains Mono',monospace;overflow:auto;padding:16px;border-left:1px solid #222;z-index:30}
#panel h3{font-size:15px;margin-bottom:4px}
#summary{font-weight:700;margin-bottom:10px}
.chk{display:grid;grid-template-columns:20px 1fr;gap:2px 8px;padding:8px 0;border-bottom:1px solid #1D2230}
.chk .dt{grid-column:2;color:#8A93A6;font-size:11px}
.chk.pass .ic{color:#34D399}.chk.fail .ic{color:#F87171}.chk.warn .ic{color:#FBBF24}
body.render #ctrl,body.render #panel{display:none}`;
  const $ = q => document.querySelector(q);
  const lerp = (a, b, k) => a + (b - a) * k;
  const clamp01 = x => Math.max(0, Math.min(1, x));
  const ease3 = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const easeOut = x => 1 - Math.pow(1 - x, 3);

  // Kalimat per kata. "/" = pindah baris, "*kata" = kata penekanan (kelas .k).
  function caption(text, style, cls = '') {
    const el = document.createElement('div');
    el.className = ('cap ' + cls).trim();
    Object.assign(el.style, style);
    el.innerHTML = text.split(' ').map(w => w === '/' ? '<br>' : w.startsWith('*')
      ? `<span class="w k">${w.replace(/^\*|\*$/g, '')}</span>` : `<span class="w">${w}</span>`).join(' ');
    $('#copy').appendChild(el);
    return el;
  }
  // Masuk pelan-tegas dengan blur berarah, keluar cepat (anti-PPT prinsip 9).
  function say(tl, el, t0, t1, o = {}) {
    const ws = [...el.querySelectorAll('.w')], dx = o.dx || 0, dy = o.dy ?? 60;
    const from = { x: dx, y: dy, opacity: 0, filter: 'blur(12px)' };
    const to = { x: 0, y: 0, opacity: 1, filter: 'blur(0px)', duration: 0.65, ease: 'power4.out' };
    if (o.times) ws.forEach((w, i) => tl.fromTo(w, from, { ...to }, t0 + (o.times[i] ?? o.times[o.times.length - 1])));
    else tl.fromTo(ws, from, { ...to, stagger: o.stagger || 0.08 }, t0);
    if (t1 != null) tl.to(ws, { x: -dx * 0.6, y: -dy * 0.5, opacity: 0, filter: 'blur(8px)', duration: 0.35, stagger: 0.03, ease: 'power2.in' }, t1 - 0.42);
    return ws;
  }

  function start(cfg) {
    const Q = new URLSearchParams(location.search), RENDER = Q.has('render');
    if (RENDER) document.body.classList.add('render');
    const { DURATION, SCENES, SFX = [], AUDIO_ENV = [], FPS = 30 } = cfg;
    const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    const stage = $('#stage');
    $('#safe').insertAdjacentHTML('afterbegin', `<div class="hdr"><img id="rsr-logo" src="${S}brand/monogram/rsr-header.png" alt="RSR"><div class="brand-r"><div class="handle"><span class="row">${YT}<b>ChillDev</b></span><span class="row">${IG}@ramarvctr_</span></div></div></div>`);
    stage.insertAdjacentHTML('beforeend', '<div id="rama"><div id="rama-body"></div></div><div id="guides"><div class="bottom"></div><div class="right"></div><div class="safe"></div></div>');
    document.body.insertAdjacentHTML('beforeend', '<div id="ctrl"><button id="play">▶ Putar</button><input id="scrub" type="range" min="0" max="1000" value="0"><span id="clock">0.00 s</span><span>G = garis bantu</span></div><div id="panel"><h3>Cek Aturan Video v2</h3><div id="summary">menjalankan…</div><div id="checks"></div></div>');

    const tl = gsap.timeline({ paused: true });
    tl.fromTo('.hdr', { y: -40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: 'power3.out' }, 0.05);
    cfg.build && cfg.build({ tl, caption, say });
    tl.to({}, { duration: 0.01 }, DURATION);

    // ---------- Rama voxel (AGENTS.md §4) ----------
    const RAMA_X = { kiri: 250, tengah: 540, kanan: 830 };
    const LOOK_DEF = { kiri: 1, tengah: 0, kanan: -1 };
    const FOOT = 1815, MOVE = 0.55, POSE_T = 0.3, ENTER = 0.6;
    const RAMA = (() => { let cx = 540, size = 400, pose = 'present';
      return SCENES.map(s => { const r = s.rama || {}, pos = r.pos || 'tengah', hidden = pos === 'sembunyi';
        if (!hidden) { cx = RAMA_X[pos] ?? 540; size = r.size || 400; }
        pose = r.pose || pose;
        return { cx, size, hidden, pose, look: r.look ?? (LOOK_DEF[pos] ?? 0) }; }); })();
    const rv = RamaVoxel.create(580);
    $('#rama-body').appendChild(rv.canvas);
    const sceneIdx = t => { let i = 0; SCENES.forEach((s, j) => { if (t >= s.t0) i = j; }); return i; };
    const hideOff = r => r.hidden ? r.size + 160 : 0;
    function ramaAt(t) {
      const i = sceneIdx(t), cur = RAMA[i], prev = RAMA[Math.max(0, i - 1)];
      const e = i ? ease3(clamp01((t - SCENES[i].t0) / MOVE)) : 1;
      const enter = i ? 0 : (1 - easeOut(clamp01(t / ENTER))) * (cur.size + 160);
      const moved = Math.abs(cur.cx - prev.cx) > 1 && !cur.hidden && !prev.hidden;
      const size = lerp(prev.size, cur.size, e);
      return { i, cx: lerp(prev.cx, cur.cx, e), size, y: FOOT - size + lerp(hideOff(prev), hideOff(cur), e) + enter + (moved ? -80 * Math.sin(Math.PI * e) : 0),
        look: lerp(prev.look, cur.look, e), pose: cur.pose, fromPose: prev.pose, k: i ? easeOut(clamp01((t - SCENES[i].t0) / POSE_T)) : 1 };
    }
    const ramaEl = $('#rama'), ramaBody = $('#rama-body');
    function updateRama(t) {
      const R = ramaAt(t);
      ramaEl.style.transform = `translate(${(R.cx - R.size / 2).toFixed(2)}px,${R.y.toFixed(2)}px) scale(${(R.size / 580).toFixed(4)})`;
      const fi = Math.min(AUDIO_ENV.length - 1, Math.max(0, Math.floor(t * FPS)));
      const vol = AUDIO_ENV[fi] || 0;
      const bob = vol > 0.15 ? -Math.abs(Math.sin(t * 18)) * (2 + vol * 3.5) : 0;
      ramaBody.style.transform = `translate(${(Math.sin(t * 1.6) * 2.5).toFixed(2)}px,${(Math.sin(t * 2.8) * 2.5 + bob).toFixed(2)}px) scale(${(1 + vol * 0.008).toFixed(4)})`;
      rv.render({ t, vol, viseme: RamaVoxel.viseme(fi, vol, R.pose), blink: RamaVoxel.blink(t), pose: R.pose, fromPose: R.fromPose, k: R.k, look: R.look });
      return R;
    }

    // ---------- kontrak seek ----------
    let curT = 0;
    function seekTo(sec) {
      curT = Math.max(0, Math.min(DURATION, +sec || 0));
      tl.seek(curT, false);
      cfg.world && cfg.world(curT);
      updateRama(curT);
      window.__onSeek && window.__onSeek(curT);
    }
    window.seekTo = seekTo;
    window.OPENER = { ready: true, DURATION, FPS, WIDTH: 1080, HEIGHT: 1920, SCENES, SFX, seek: seekTo };

    // ---------- Cek Aturan Video v2 (sama dengan template) ----------
    function rectIn(el) {
      const v = stage.getBoundingClientRect(), r = el.getBoundingClientRect(), s = v.width / 1080;
      return { x: (r.left - v.left) / s, y: (r.top - v.top) / s, w: r.width / s, h: r.height / s };
    }
    const SAFE = { x0: 80, y0: 180, x1: 950, y1: 1470 };
    const insideHdr = r => r.x >= 79.5 && r.y >= 119.5 && r.x + r.w <= 1000.5 && r.y + r.h <= 1470.5;
    const inside = r => r.x >= SAFE.x0 - 0.5 && r.y >= SAFE.y0 - 0.5 && r.x + r.w <= SAFE.x1 + 0.5 && r.y + r.h <= SAFE.y1 + 0.5;
    const hit = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
    const r0 = n => Math.round(n);
    function visibleOpacity(el) { let o = 1; for (let e = el; e && e !== stage; e = e.parentElement || e.parentNode) { if (!(e instanceof Element)) break; o *= +getComputedStyle(e).opacity; } return o; }
    function textEls() {
      return [...stage.querySelectorAll('*')].filter(el => !el.closest('#guides') && [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()))
        .filter(el => { const r = rectIn(el); return r.w > 0 && r.h > 0 && visibleOpacity(el) > 0.05; });
    }
    function ramaBox() { const r = rectIn(ramaEl); return { x: r.x + r.w * 0.16, y: r.y + r.h * 0.1, w: r.w * 0.68, h: r.h * 0.9 }; }
    const hashStr = s => { let h = 0; for (let i = 0; i < s.length; i += 61) h = (h * 31 + s.charCodeAt(i)) | 0; return h; };

    window.runChecks = function runChecks() {
      const out = [], add = (status, title, detail) => out.push({ status, title, detail });
      const keepT = curT;
      add(stage.offsetWidth === 1080 && stage.offsetHeight === 1920 ? 'pass' : 'fail', 'Kanvas 1080 × 1920', `terukur ${stage.offsetWidth} × ${stage.offsetHeight}`);
      const sr = rectIn($('#safe'));
      add(r0(sr.x) === 80 && r0(sr.y) === 180 && r0(sr.w) === 870 && r0(sr.h) === 1290 ? 'pass' : 'fail', 'Safe zone 80 / 180 / 130 / 450', `#safe = x${r0(sr.x)} y${r0(sr.y)} ${r0(sr.w)}×${r0(sr.h)}`);
      seekTo(Math.min(2, DURATION));
      const logo = $('#rsr-logo'), handle = $('.handle'), hr = rectIn($('.hdr'));
      const hBad = [];
      if (!logo || !logo.complete || !logo.naturalWidth) hBad.push('logo RSR tidak tampil');
      if (document.querySelector('#topic-pill, .topic-pill')) hBad.push('masih ada pill topik/judul');
      if (!/ChillDev/.test(handle.textContent) || !/@ramarvctr_/.test(handle.textContent)) hBad.push('handle harus berisi ChillDev + @ramarvctr_');
      if (document.querySelector('.story-progress-bar, .progress-seg')) hBad.push('ada progress bar slide');
      if (r0(hr.y) !== 120) hBad.push(`header di y${r0(hr.y)}, harus 120`);
      add(hBad.length ? 'fail' : 'pass', 'Header: logo RSR + ChillDev @ramarvctr_ (tanpa topik)', hBad.join('<br>') || 'lengkap');
      const clip = [handle].filter(el => getComputedStyle(el).whiteSpace !== 'nowrap' || el.scrollWidth > el.clientWidth + 1);
      add(clip.length ? 'fail' : 'pass', 'Handle tidak terpotong (nowrap)', clip.map(e => `"${e.textContent.trim()}"`).join(', ') || 'aman');
      const outside = [], cover = [], sizeBad = [];
      SCENES.forEach((s, i) => {
        for (const t of [s.t0 + Math.min(1.6, (s.t1 - s.t0) * 0.4), s.t1 - 0.5]) {
          seekTo(t);
          const tels = textEls(), rb = ramaBox(), R = RAMA[i];
          tels.forEach(el => { const r = rectIn(el);
            if (!(el.closest('.hdr') ? insideHdr(r) : inside(r))) outside.push(`${s.id} "${el.textContent.trim().slice(0, 22)}" (x${r0(r.x)}–${r0(r.x + r.w)}, y${r0(r.y)}–${r0(r.y + r.h)})`);
            if (!R.hidden && hit(r, rb)) cover.push(`${s.id} "${el.textContent.trim().slice(0, 22)}"`); });
        }
        const R = RAMA[i]; if (!R.hidden && (R.size < 300 || R.size > 580)) sizeBad.push(`${s.id}: ${R.size}px`);
      });
      const uniq = a => [...new Set(a)];
      add(outside.length ? 'fail' : 'pass', 'Semua teks di dalam safe zone', uniq(outside).slice(0, 6).join('<br>') || 'tidak ada teks di luar x 80–950 / y 180–1470');
      add(sizeBad.length ? 'fail' : 'pass', 'Ukuran Rama 300–580 px', sizeBad.join(', ') || RAMA.map((r, i) => `${SCENES[i].id}:${r.hidden ? 'sembunyi' : r.size}`).join(' · '));
      add(cover.length ? 'warn' : 'pass', 'Rama tidak menutupi teks', uniq(cover).slice(0, 6).join('<br>') || 'tidak ada tumpukan');
      const jumps = [];
      SCENES.forEach((s, i) => { if (!i) return; const a = RAMA[i - 1], b = RAMA[i];
        if (Math.abs(a.cx - b.cx) < 1 && a.hidden === b.hidden && a.size === b.size) return;
        seekTo(s.t0 + MOVE / 2); const m = ramaAt(curT);
        const mid = Math.abs(m.cx - (a.cx + b.cx) / 2) < Math.abs(a.cx - b.cx) / 2 + 1 && (a.hidden === b.hidden || (m.y > FOOT - m.size + 1));
        if (!mid) jumps.push(s.id); });
      add(jumps.length ? 'fail' : 'pass', 'Perpindahan Rama bergerak (bukan teleport)', jumps.join(', ') || `transisi ${MOVE}s di tiap pergantian posisi`);
      const ph = document.querySelectorAll('[data-placeholder]').length;
      add(ph ? 'fail' : 'pass', 'Dunia & teks sudah didesain (placeholder dihapus)', ph ? `${ph} elemen data-placeholder` : 'tidak ada placeholder');
      const sections = stage.querySelectorAll('section, .scene, .slide').length;
      add(sections >= 3 ? 'warn' : 'pass', 'Bukan slide deck (larangan anti-PPT #1)', sections >= 3 ? `${sections} section/.scene` : 'tidak ada section yang di-toggle');
      const anim = [...stage.querySelectorAll('*')].filter(el => { const cs = getComputedStyle(el);
        return cs.transitionDuration.split(',').some(d => parseFloat(d) > 0) || (cs.animationName && cs.animationName !== 'none'); });
      add(anim.length ? 'fail' : 'pass', 'Tidak ada CSS transition / @keyframes', anim.length ? `${anim.length} elemen` : '0 elemen');
      const BAD = ['Math.ran' + 'dom', 'Date.n' + 'ow', 'performance.n' + 'ow'];
      const src = [...document.scripts].filter(s => !s.src && s.id !== 'preview-only').map(s => s.textContent).join('\n');
      const found = BAD.filter(b => src.includes(b));
      add(found.length ? 'fail' : 'pass', 'Tanpa jam sistem / acak di logika visual', found.join(', ') || 'bersih (loop preview dipisah)');
      const snap = () => [ramaEl.style.transform, ramaBody.style.transform, hashStr(rv.canvas.toDataURL()),
        ...[...stage.querySelectorAll('#world canvas')].map(cv => { const m = document.createElement('canvas'); m.width = 108; m.height = 192;
          m.getContext('2d').drawImage(cv, 0, 0, 108, 192); return hashStr(m.toDataURL()); }),
        ...[...stage.querySelectorAll('#world svg')].map(sv => hashStr(sv.innerHTML)),
        ...[...stage.querySelectorAll('#world *, #copy *, #safe *, .hdr')].filter(e => e.style).map(e => e.style.transform + e.style.opacity)].join('|');
      const probes = [0.5, ...SCENES.flatMap(s => [s.t0 + 0.12, s.t0 + 0.3, (s.t0 + s.t1) / 2])].filter(p => p <= DURATION);
      let mismatch = 0;
      probes.forEach(p => { seekTo(p); const a = snap(); seekTo(DURATION * 0.37); seekTo(0); seekTo(p); if (snap() !== a) mismatch++; });
      add(mismatch ? 'fail' : 'pass', 'seekTo() deterministik (dunia + Rama)', `${probes.length - mismatch}/${probes.length} titik identik setelah seek acak`);
      const poses = [...new Set(RAMA.filter(r => !r.hidden).map(r => r.pose))];
      add(poses.length >= 2 ? 'pass' : 'warn', 'Pose Rama bervariasi', poses.join(', '));
      const vset = new Set();
      for (let f = 0; f < AUDIO_ENV.length; f++) vset.add(RamaVoxel.viseme(f, AUDIO_ENV[f] || 0, RAMA[sceneIdx(f / FPS)].pose));
      add(vset.size >= 5 ? 'pass' : 'warn', 'Lip-sync memakai ≥ 5 viseme', [...vset].sort().join(', ') || 'envelope kosong');
      add(AUDIO_ENV.length > 0 ? 'pass' : 'fail', 'Envelope audio ter-inline', `${AUDIO_ENV.length} frame (${(AUDIO_ENV.length / FPS).toFixed(1)} s)`);
      const envGap = AUDIO_ENV.length / FPS - DURATION;
      add(!AUDIO_ENV.length || Math.abs(envGap) < 3 ? 'pass' : 'warn', 'DURATION sesuai panjang VO', AUDIO_ENV.length ? `VO ${(AUDIO_ENV.length / FPS).toFixed(2)} s · DURATION ${DURATION} s` : 'belum ada VO');
      seekTo(keepT);
      const nP = out.filter(o => o.status === 'pass').length, nF = out.filter(o => o.status === 'fail').length, nW = out.filter(o => o.status === 'warn').length;
      const sum = $('#summary'); sum.textContent = `${nP} lolos · ${nF} gagal · ${nW} peringatan`; sum.style.color = nF ? '#F87171' : nW ? '#FBBF24' : '#34D399';
      $('#checks').innerHTML = out.map(o => `<div class="chk ${o.status}"><span class="ic">${o.status === 'pass' ? '✓' : o.status === 'fail' ? '✕' : '!'}</span><span>${o.title}</span><span class="dt">${o.detail}</span></div>`).join('');
      window.RULE_CHECKS = out;
      return out;
    };

    seekTo(Number(Q.get('t')) || 0);
    document.fonts.ready.then(() => seekTo(curT));
    if (!RENDER) preview(DURATION);
  }

  // Hanya preview browser (tidak dipakai saat ?render=1): skala kanvas, putar VO, scrub, garis bantu, panel cek.
  function preview(D) {
    const stage = $('#stage');
    const fit = () => { const k = Math.min((innerWidth - 440) / 1080, (innerHeight - 48) / 1920);
      stage.style.transform = `translate(${Math.max(0, (innerWidth - 440 - 1080 * k) / 2)}px,0) scale(${k})`; };
    fit(); addEventListener('resize', fit);
    const audio = new Audio('vo.mp3'), play = $('#play'), scrub = $('#scrub'), clock = $('#clock');
    audio.onerror = () => {};
    let playing = false, t0 = 0, base = 0;
    const now = () => performance.now();
    window.__onSeek = t => { scrub.value = Math.round(t / D * 1000); clock.textContent = t.toFixed(2) + ' s'; };
    play.onclick = () => { playing = !playing; play.textContent = playing ? '❚❚ Jeda' : '▶ Putar';
      if (playing) { base = +scrub.value / 1000 * D; t0 = now(); audio.currentTime = base; audio.play().catch(() => {}); } else audio.pause(); };
    scrub.oninput = () => { const t = +scrub.value / 1000 * D; window.seekTo(t); base = t; t0 = now(); if (playing) audio.currentTime = t; };
    addEventListener('keydown', e => { if (e.key === 'g' || e.key === 'G') stage.classList.toggle('show-guides'); if (e.key === ' ') { e.preventDefault(); play.click(); } });
    (function loop() { if (playing) { const t = audio.duration && !audio.paused ? audio.currentTime : base + (now() - t0) / 1000;
        if (t >= D) { play.click(); window.seekTo(D); } else window.seekTo(t); } requestAnimationFrame(loop); })();
    document.fonts.ready.then(() => window.runChecks());
  }

  window.Kerangka = { start };
})();
