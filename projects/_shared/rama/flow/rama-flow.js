// Rama Flow: karakter dari Google Flow (jersey hijau) + lip-sync Wav2Lip, ditampilkan dengan Three.js r128 + GSAP.
// Frame dibuat dulu oleh rama-flow-build.py per segmen pose, mengikuti vo.mp3 project. Pakai:
//   <script src="rama-flow/manifest.js"></script>
//   <script src="../_shared/rama/flow/rama-flow.js"></script>
//   const rf = RamaFlow.create(760); el.appendChild(rf.canvas); await rf.ready;
//   rf.render({ t, look });          // t = detik timeline (sama dengan vo.mp3); look -1..1 = menoleh ke kiri/kanan layar
// Pose dan bibir sudah terpanggang di frame. Segmen baru = pose baru, pose lama memudar 0,25 dtk.
// Posisi/ukuran di layar digerakkan GSAP pada elemen pembungkus. Semua deterministik dari t (tanpa jam/acak).
window.RamaFlow = (() => {
  function create(width, opt = {}) {
    const M = opt.manifest || window.RAMA_FLOW_FRAMES, base = opt.base || 'rama-flow/', FADE = opt.fade ?? 0.25;
    if (!M) throw new Error('RamaFlow: manifest belum dimuat (rama-flow/manifest.js)');
    const fw = M.w, fh = M.h, height = Math.round(width * fh / fw);
    const r = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
    r.setPixelRatio(1); r.setSize(width, height);
    const sc = new THREE.Scene(), FOV = 20, cam = new THREE.PerspectiveCamera(FOV, fw / fh, 1, 10000);
    cam.position.set(0, 0, (fh / 2) / Math.tan(FOV / 2 * Math.PI / 180) * 1.04);
    const cv = document.createElement('canvas'); cv.width = fw; cv.height = fh; const cx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv); tex.minFilter = THREE.LinearFilter;
    const geo = new THREE.PlaneGeometry(fw, fh); geo.translate(0, fh / 2, 0);          // pivot di bawah (pinggang)
    const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }));
    sc.add(mesh);

    const loads = [];
    const IM = M.segments.map((s, i) => Array.from({ length: s.n }, (_, k) => {
      const im = new Image();
      loads.push(new Promise(res => { im.onload = res; im.onerror = () => { console.warn('RamaFlow: gagal muat', im.src); res(); }; }));
      im.src = `${base}${i}/${String(k).padStart(3, '0')}.png`; return im;
    }));
    const ready = Promise.all(loads);

    const ease = gsap.parseEase('power2.out');
    const segAt = t => { let i = 0; M.segments.forEach((s, j) => { if (t >= s.t0) i = j; }); return i; };
    const frame = (i, t) => {
      const s = M.segments[i], k = Math.floor((t - s.t0) * M.fps + 1e-6);
      return IM[i][Math.max(0, Math.min(s.n - 1, k))];
    };
    function render(st = {}) {
      const t = st.t || 0, look = st.look || 0, i = segAt(t), s = M.segments[i];
      cx.clearRect(0, 0, fw, fh); cx.globalAlpha = 1; cx.drawImage(frame(i, t), 0, 0, fw, fh);
      const k = i > 0 ? (t - s.t0) / FADE : 1;
      if (k < 1) { cx.globalAlpha = 1 - ease(Math.max(0, k)); cx.drawImage(frame(i - 1, t), 0, 0, fw, fh); cx.globalAlpha = 1; }
      tex.needsUpdate = true;
      mesh.rotation.set(0, look * 0.15 + Math.sin(t * 1.4) * 0.03, Math.sin(t * 2.2) * 0.006);
      mesh.position.y = -fh / 2 + Math.sin(t * 2.8) * 2;                               // napas
      r.render(sc, cam);
    }
    return { canvas: r.domElement, render, ready, segments: M.segments, poseAt: t => M.segments[segAt(t)].pose };
  }
  return { create, POSES: ['present', 'point', 'thumbs', 'shocked'] };
})();
