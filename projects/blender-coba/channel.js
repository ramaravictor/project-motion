// Lapisan channel ChillDev (AGENTS.md v2 §2 header + §4 Rama voxel) untuk bab stadion.
// Dimuat SETELAH skrip bab: membungkus window.seekTo; header, posisi/pose Rama, viseme, kedip dihitung dari t.
// Butuh: three.js r128, rama-voxel.js, window.AUDIO_ENV (envelope.mjs), window.CHANNEL:
//   { rama: [[t0, 'kiri'|'tengah'|'kanan'|'sembunyi', size, 'present'|'point'|'thumbs'|'shocked'], ...],
//     enter: true (Rama masuk dari bawah di awal), headerIntro: true (header masuk di awal) }
(() => {
  const C = window.CHANNEL || { rama: [] }, ENV = window.AUDIO_ENV || [], FPS = 30;
  const stage = document.getElementById('stage');

  const lk = document.createElement('link'); lk.rel = 'stylesheet';
  lk.href = 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700&family=Plus+Jakarta+Sans:wght@800&display=swap';
  document.head.appendChild(lk);
  const css = document.createElement('style');
  css.textContent = `
#ch-safe{position:absolute;top:180px;left:80px;width:870px;height:1290px;z-index:40;pointer-events:none}
#ch-safe .hdr{position:absolute;top:-60px;left:0;right:-50px;display:flex;align-items:center;justify-content:space-between}
#rsr-logo{height:85px;width:auto;display:block;flex:none}
#ch-safe .handle{display:flex;flex-direction:column;align-items:flex-start;gap:6px;font:700 22px 'JetBrains Mono',monospace;color:#fff;white-space:nowrap;padding:10px 18px 10px 12px;border-radius:18px;background:rgba(10,14,22,.42);border:1.5px solid rgba(255,255,255,.3)}
#ch-safe .handle .row{display:flex;align-items:center;gap:10px}
#ch-safe .handle b{font:800 22px 'Plus Jakarta Sans',sans-serif}
#rama{position:absolute;left:0;top:0;width:580px;height:580px;transform-origin:0 0;z-index:39;pointer-events:none}
#rama-body{position:absolute;inset:0;transform-origin:50% 100%;filter:drop-shadow(0 26px 28px rgba(0,0,0,.45));
  -webkit-mask-image:linear-gradient(to bottom,#000 84%,transparent 100%);mask-image:linear-gradient(to bottom,#000 84%,transparent 100%)}
#rama canvas{display:block;width:580px;height:580px}`;
  document.head.appendChild(css);

  const safe = document.createElement('div'); safe.id = 'ch-safe';
  const SHARED = C.shared || '../../_shared';   // path relatif ke projects/_shared dari halaman
  safe.innerHTML = `<div class="hdr"><img id="rsr-logo" src="${SHARED}/brand/monogram/rsr-header.png" alt="RSR">
<div class="handle"><span class="row"><svg viewBox="0 0 64 64" fill="none" style="width:28px;height:28px;display:block;flex:none"><rect x="5" y="13" width="54" height="38" rx="11" stroke="currentColor" stroke-width="5"/><path d="M27 23.5v17l14-8.5z" fill="currentColor"/></svg><b>ChillDev</b></span><span class="row"><svg viewBox="0 0 64 64" fill="none" style="width:26px;height:26px;display:block;flex:none"><rect x="6" y="6" width="52" height="52" rx="15" stroke="currentColor" stroke-width="5"/><circle cx="32" cy="32" r="12" stroke="currentColor" stroke-width="5"/><circle cx="46.5" cy="17.5" r="3.5" fill="currentColor"/></svg>@ramarvctr_</span></div></div>`;
  stage.appendChild(safe);
  const ramaEl = document.createElement('div'); ramaEl.id = 'rama';
  ramaEl.innerHTML = '<div id="rama-body"></div>';
  stage.appendChild(ramaEl);
  const hdr = safe.querySelector('.hdr'), ramaBody = ramaEl.firstChild;

  // ---------- Rama (logika sama dengan projects/_template/index.html) ----------
  const RAMA_X = { kiri: 250, tengah: 540, kanan: 830 }, LOOK_DEF = { kiri: 1, tengah: 0, kanan: -1 };
  const FOOT = 1815, MOVE = 0.55, POSE_T = 0.3, ENTER = 0.6;
  const RAMA = (() => { let cx = 830, size = 380;
    return C.rama.map(([t0, pos, sz, pose]) => { const hidden = pos === 'sembunyi';
      if (!hidden) { cx = RAMA_X[pos] ?? 540; size = sz || 380; }
      return { t0, cx, size, hidden, pose: pose || 'present', look: LOOK_DEF[pos] ?? 0 }; }); })();
  const rv = RamaVoxel.create(580);
  ramaBody.appendChild(rv.canvas);
  const lerp = (a, b, k) => a + (b - a) * k, clamp01 = x => Math.max(0, Math.min(1, x));
  const ease3 = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, easeOut = x => 1 - Math.pow(1 - x, 3);
  const sceneIdx = t => { let i = 0; RAMA.forEach((s, j) => { if (t >= s.t0) i = j; }); return i; };
  const hideOff = r => r.hidden ? r.size + 160 : 0;
  function ramaAt(t) {
    const i = sceneIdx(t), cur = RAMA[i], prev = RAMA[Math.max(0, i - 1)];
    const e = i ? ease3(clamp01((t - cur.t0) / MOVE)) : 1;
    const enter = !i && C.enter ? (1 - easeOut(clamp01(t / ENTER))) * (cur.size + 160) : 0;
    const moved = Math.abs(cur.cx - prev.cx) > 1 && !cur.hidden && !prev.hidden;
    const size = lerp(prev.size, cur.size, e);
    return { cx: lerp(prev.cx, cur.cx, e), size, y: FOOT - size + lerp(hideOff(prev), hideOff(cur), e) + enter + (moved ? -80 * Math.sin(Math.PI * e) : 0),
      look: lerp(prev.look, cur.look, e), pose: cur.pose, fromPose: prev.pose, k: i ? easeOut(clamp01((t - cur.t0) / POSE_T)) : 1 };
  }
  function update(t) {
    if (C.headerIntro) {
      const h = easeOut(clamp01((t - 0.05) / 0.5));
      hdr.style.transform = `translateY(${(-40 * (1 - h)).toFixed(2)}px)`; hdr.style.opacity = h.toFixed(3);
    }
    if (!RAMA.length) return;
    const R = ramaAt(t);
    ramaEl.style.transform = `translate(${(R.cx - R.size / 2).toFixed(2)}px,${R.y.toFixed(2)}px) scale(${(R.size / 580).toFixed(4)})`;
    const fi = Math.min(ENV.length - 1, Math.max(0, Math.floor(t * FPS)));
    const vol = ENV[fi] || 0;
    const bob = vol > 0.15 ? -Math.abs(Math.sin(t * 18)) * (2 + vol * 3.5) : 0;
    ramaBody.style.transform = `translate(${(Math.sin(t * 1.6) * 2.5).toFixed(2)}px,${(Math.sin(t * 2.8) * 2.5 + bob).toFixed(2)}px) scale(${(1 + vol * 0.008).toFixed(4)})`;
    rv.render({ t, vol, viseme: RamaVoxel.viseme(fi, vol, R.pose), blink: RamaVoxel.blink(t), pose: R.pose, fromPose: R.fromPose, k: R.k, look: R.look });
  }

  const orig = window.seekTo;
  window.seekTo = (sec) => { const p = orig(sec); update(Math.max(0, +sec || 0)); return p; };
  update(0);
})();
