// Kit 3D bersama untuk style frame Persib (Three.js r128). Deterministik: tanpa acak, semua dari t.
window.KIT = (() => {
  const W = 1080, H = 1920;
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  function renderer(el) {
    const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    R.setSize(W, H); R.setPixelRatio(1); R.outputEncoding = THREE.sRGBEncoding;
    R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.1;
    R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
    document.getElementById(el).appendChild(R.domElement); return R;
  }
  function tex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8; return t; }
  const glow = (col) => tex(256, 256, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
    r.addColorStop(0, col); r.addColorStop(.25, col.replace(/[\d.]+\)$/, '.45)')); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); });
  // tekstur bola: dasar putih, panel biru Persib (pola sederhana, dibaca sebagai bola dari jauh)
  const ballTex = (a = '#0D2D8B', b = '#FFFFFF') => tex(1024, 512, (g, w, h) => { g.fillStyle = b; g.fillRect(0, 0, w, h);
    g.fillStyle = a; for (let r = 0; r < 5; r++) for (let c = 0; c < 10; c++) { const cx = (c + (r % 2) * .5) * w / 10, cy = (r + .5) * h / 5, s = 34 + 8 * Math.sin((r / 4) * Math.PI);
      g.beginPath(); for (let k = 0; k < 5; k++) { const an = -Math.PI / 2 + k * 2 * Math.PI / 5; g.lineTo(cx + Math.cos(an) * s * 1.6, cy + Math.sin(an) * s); } g.closePath(); g.fill(); }
    g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 3; for (let x = 0; x < w; x += w / 20) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 40, h); g.stroke(); } });
  return { W, H, hash, renderer, tex, glow, ballTex };
})();
