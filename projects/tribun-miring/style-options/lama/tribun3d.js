// Builder tribun 3D (three.js r128) untuk style frame tribun-miring. Deterministik: render(t) hanya bergantung pada t.
// cfg.mat: 'line' (isi gelap + garis tepi), 'clay' (soft 3D berbayang), 'flat' (Lambert bertingkat)
(function () {
  window.buildTribun = function (canvas, cfg) {
    const W = 1080, H = 1920, C = cfg.c;
    const R = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
    R.setPixelRatio(1); R.setSize(W, H, false); R.setClearColor(0x000000, 0);
    R.outputEncoding = THREE.sRGBEncoding;
    if (cfg.shadow) { R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; }
    const S = new THREE.Scene();
    const ROWS = cfg.rows || 12, TR = 0.8, WID = cfg.width || 9, SEAT = 0.56, Z0 = 6, H0 = 0.8;

    const mats = {};
    const mat = hex => {
      if (mats[hex]) return mats[hex];
      let m;
      if (cfg.mat === 'clay') m = new THREE.MeshStandardMaterial({ color: hex, roughness: .82, metalness: 0 });
      else if (cfg.mat === 'flat') m = new THREE.MeshLambertMaterial({ color: hex });
      else m = new THREE.MeshBasicMaterial({ color: hex });
      return (mats[hex] = m);
    };
    const edgeM = new THREE.LineBasicMaterial({ color: C.line || 0xffffff, transparent: true, opacity: cfg.edgeOp || 1 });
    const add = (geo, hex, x, y, z, edge = true) => {
      const m = new THREE.Mesh(geo, mat(hex)); m.position.set(x, y, z);
      if (cfg.shadow) { m.castShadow = true; m.receiveShadow = true; }
      S.add(m);
      if (cfg.mat === 'line' && edge) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 20), edgeM); e.position.copy(m.position); S.add(e); }
      return m;
    };
    const seg = cfg.mat === 'clay' ? 22 : 10;
    const gSeat = new THREE.BoxGeometry(.46, .4, .44), gBody = new THREE.BoxGeometry(.38, .52, .26);
    const gHead = new THREE.SphereGeometry(.14, seg, Math.round(seg * .7));

    // lapangan, garis tepi (titik fokus di z = 0), dinding depan
    add(new THREE.BoxGeometry(WID + 40, .1, 60), C.pitch, 0, -.05, Z0 - 30, false);
    add(new THREE.BoxGeometry(WID + 40, .02, .12), C.lineW || 0xffffff, 0, .011, 0, false);
    add(new THREE.BoxGeometry(WID, H0, .3), C.step, 0, H0 / 2, Z0 - .15);

    const rows = []; let y = H0;
    for (let k = 0; k < ROWS; k++) {
      if (k > 0) y += (cfg.r0 || .36) + (cfg.rg || .025) * k;   // anak tangga makin tinggi ke atas (tribun sedikit melengkung)
      const z = Z0 + k * TR;
      add(new THREE.BoxGeometry(WID, y, TR), C.step, 0, y / 2, z + TR / 2);
      rows.push({ y, zFront: z, zBack: z + TR, eye: y + 1.02, top: y + 1.16, zEye: z + TR * .55 });
      const n = Math.floor(WID / SEAT);
      for (let i = 0; i < n; i++) {
        const x = -WID / 2 + SEAT / 2 + i * SEAT;
        const hi = k === cfg.hiRow && i === cfg.hiSeat;
        add(gSeat, C.seat, x, y + .2, z + TR * .62);
        if (cfg.empty && (i * 5 + k * 11) % 7 === 0 && !hi) continue;
        const pc = hi ? C.hi : ((i * 7 + k * 3) % 5 === 0 ? C.person2 : C.person);
        add(gBody, pc, x, y + .66, z + TR * .55);
        add(gHead, hi ? C.hi : C.head, x, y + 1.02, z + TR * .55);
      }
    }
    const seatX = i => -WID / 2 + SEAT / 2 + i * SEAT;

    const beam = (a, b, th, hex) => {
      const d = new THREE.Vector3().subVectors(b, a), L = d.length();
      const m = new THREE.Mesh(new THREE.BoxGeometry(th, th, L), new THREE.MeshBasicMaterial({ color: hex }));
      m.position.copy(a).addScaledVector(d, .5); m.lookAt(b); S.add(m); return m;
    };

    // garis pandang dari mata penonton terpilih ke tepi lapangan
    const info = {};
    if (cfg.hiRow != null) {
      const r = rows[cfg.hiRow], f = rows[cfg.hiRow - 1], x = seatX(cfg.hiSeat);
      const eye = new THREE.Vector3(x, r.eye, r.zEye), focus = new THREE.Vector3(x, 0, 0);
      beam(eye, focus, cfg.beamTh || .05, C.beam);
      const yLine = r.eye * (r.zEye - TR) / r.zEye;
      info.C = yLine - f.top;
      info.headTop = new THREE.Vector3(x, f.top, r.zEye - TR);
      info.linePt = new THREE.Vector3(x, yLine, r.zEye - TR);
      info.eye = eye; info.focus = focus;
      (cfg.extraBeams || []).forEach(k => {
        const q = rows[k]; beam(new THREE.Vector3(x, q.eye, q.zEye), focus, (cfg.beamTh || .05) * .5, C.beam2 || C.beam);
      });
    }
    // garis kemiringan (rake) di sisi kiri tribun
    if (cfg.rake) {
      const a = new THREE.Vector3(-WID / 2 - .08, rows[0].y, rows[0].zFront), b = new THREE.Vector3(-WID / 2 - .08, rows[ROWS - 1].y, rows[ROWS - 1].zBack);
      beam(a, b, cfg.rakeTh || .14, C.rake); info.rakeA = a; info.rakeB = b;
    }

    if (cfg.mat === 'clay') {
      S.add(new THREE.HemisphereLight(0xffffff, C.ground || 0x8a6a55, .75));
      const d = new THREE.DirectionalLight(0xffffff, .95); d.position.set(-14, 22, -10); d.castShadow = true;
      d.shadow.mapSize.set(2048, 2048); Object.assign(d.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20, near: 1, far: 80 });
      S.add(d);
    } else if (cfg.mat === 'flat') {
      S.add(new THREE.AmbientLight(0xffffff, .62));
      const d = new THREE.DirectionalLight(0xffffff, .55); d.position.set(-10, 14, -12); S.add(d);
    }

    const tgt = new THREE.Vector3(...(cfg.target || [0, 4, 10]));
    const off = new THREE.Vector3(...(cfg.off || [-24, 7, -14]));
    let cam;
    if (cfg.ortho) { const hh = cfg.orthoH || 11; cam = new THREE.OrthographicCamera(-hh * W / H, hh * W / H, hh, -hh, .1, 300); }
    else cam = new THREE.PerspectiveCamera(cfg.fov || 32, W / H, .1, 300);
    const up = new THREE.Vector3(0, 1, 0);
    function render(t = 0) {
      const o = off.clone().applyAxisAngle(up, Math.sin(t * .6) * .03);   // kamera bernapas, fungsi murni dari t
      cam.position.copy(tgt).add(o); cam.lookAt(tgt); cam.updateMatrixWorld(); R.render(S, cam);
    }
    function project(v) { const p = v.clone().project(cam); return { x: (p.x + 1) / 2 * W, y: (1 - p.y) / 2 * H }; }
    return { render, project, info, rows };
  };
})();
