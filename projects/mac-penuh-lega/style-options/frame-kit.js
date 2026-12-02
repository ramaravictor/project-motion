// Kerangka v2 untuk style frame Tahap 1: header ramping, Rama voxel, garis bantu (?guides).
// Dipakai bersama oleh opsi-a/b/c.html. Bukan bagian dari index.html final.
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
#rama-body{position:absolute;inset:0;filter:drop-shadow(0 26px 28px rgba(0,0,0,.45));-webkit-mask-image:linear-gradient(to bottom,#000 84%,transparent 100%);mask-image:linear-gradient(to bottom,#000 84%,transparent 100%)}
#rama canvas{display:block;width:580px;height:580px}
#guides{position:absolute;inset:0;pointer-events:none;z-index:20;display:none}
#stage.guides #guides{display:block}
#guides .safe{position:absolute;left:80px;top:180px;width:870px;height:1290px;outline:3px dashed #33CCFF}
#guides .bottom{position:absolute;left:0;right:0;top:1470px;bottom:0;background:rgba(255,60,60,.14)}
#guides .right{position:absolute;left:950px;right:0;top:0;bottom:0;background:rgba(255,60,60,.14)}`;

  function mount(o) {
    const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    const stage = document.getElementById('stage'), safe = document.getElementById('safe');
    safe.insertAdjacentHTML('afterbegin', `<div class="hdr"><img id="rsr-logo" src="${S}brand/monogram/rsr-header.png" alt="RSR"><div class="handle"><span class="row">${YT}<b>ChillDev</b></span><span class="row">${IG}@ramarvctr_</span></div></div>`);
    stage.insertAdjacentHTML('beforeend', '<div id="rama"><div id="rama-body"></div></div><div id="guides"><div class="bottom"></div><div class="right"></div><div class="safe"></div></div>');
    if (/guides/.test(location.search)) stage.classList.add('guides');
    const X = { kiri: 250, tengah: 540, kanan: 830 };
    let rv = null;
    return t => {
      if (!window.RamaVoxel) return;
      if (!rv) { rv = RamaVoxel.create(580); document.getElementById('rama-body').appendChild(rv.canvas); }
      const size = o.size || 340, cx = X[o.pos] || 540, y = 1815 - size + Math.sin(t * 2.8) * 2.5;
      document.getElementById('rama').style.transform = `translate(${cx - size / 2}px,${y.toFixed(2)}px) scale(${(size / 580).toFixed(4)})`;
      rv.render({ t, vol: 0, viseme: 'v0', blink: false, pose: o.pose || 'present', fromPose: o.pose || 'present', k: 1, look: o.look ?? 0 });
    };
  }
  window.FrameKit = { mount };
})();
