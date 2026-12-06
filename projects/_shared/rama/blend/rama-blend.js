// Rama 3D (model Blender -> glTF) untuk Three.js r128 + GSAP. API sama dengan RamaVoxel:
//   const rb = RamaBlend.create(580); el.appendChild(rb.canvas); await rb.ready;
//   rb.render({ t, vol, viseme, blink, pose, fromPose, k, look });
// Butuh: three r128, examples/js/loaders/GLTFLoader.js (r128), gsap, rama-blend-model.js (GLB base64).
// pose: 'present' | 'point' | 'thumbs' | 'shocked'. Semua deterministik dari argumen (tanpa jam/acak).
window.RamaBlend = (() => {
  // Lengan: sz = buka ke samping, sx = maju; ez, ex = siku. Vektor tangan [keluar, atas, depan].
  const ARM = {
    rest:    { sz: 0.08, sx: -0.08, ez: 0.0, ex: -0.3, fing: [0.05, -1, 0.2], palm: [-0.6, 0, 0.8], hand: 'open' },
    present: { sz: 0.32, sx: -0.55, ez: 0.55, ex: -1.0, fing: [0.7, 0.25, 0.65], palm: [0, 1, 0.1], hand: 'open', talk: 1 },
    point:   { sz: 0.9, sx: -0.15, ez: 2.24, ex: 0.0, fing: [0, 1, 0.12], palm: [0, 0, 1], hand: 'point', index: [0, 1, 0.08] },
    thumbs:  { sz: 0.7, sx: -0.5, ez: 2.1, ex: 0.0, fing: [0.15, 0, 1], palm: [-1, 0, 0], hand: 'fist', thumb: [0, 1, 0] },
    shock:   { sz: 2.55, sx: -0.25, ez: 0.65, ex: 0.0, fing: [-0.15, 1, 0.15], palm: [0, 0, 1], hand: 'open', thumb: [-1, 0.35, 0.3] },
  };
  const SET = { present: { R: 'present', L: 'rest' }, point: { R: 'point', L: 'rest' }, thumbs: { R: 'thumbs', L: 'rest' }, shocked: { R: 'shock', L: 'shock' } };
  const TEETH = { v1: 1, v3: 1, v4: 1 };

  let modelP = null;
  function loadModel() {
    if (modelP) return modelP;
    modelP = new Promise((res, rej) => {
      const bin = atob(window.RAMA_BLEND_GLB), u = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      new THREE.GLTFLoader().parse(u.buffer, '', g => res(g.scene), rej);
    });
    return modelP;
  }

  function create(size) {
    const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    r.setPixelRatio(1); r.setSize(size, size);
    r.outputEncoding = THREE.sRGBEncoding; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.1;
    const sc = new THREE.Scene();
    const cam = new THREE.PerspectiveCamera(26, 1, 0.1, 100); cam.position.set(0, 1.42, 7.3); cam.lookAt(0, 1.38, 0);
    sc.add(new THREE.HemisphereLight(0xffffff, 0x3a4466, 0.8));
    const key = new THREE.DirectionalLight(0xfff1e0, 1.35); key.position.set(2.5, 4, 5); sc.add(key);
    const rim = new THREE.DirectionalLight(0xff7a3a, 1.0); rim.position.set(-4, 3, -3); sc.add(rim);
    const fill = new THREE.DirectionalLight(0x9fb8ff, 0.4); fill.position.set(-3, 1, 4); sc.add(fill);

    let N = null;
    const ready = loadModel().then(base => {
      const m = base.clone(true); sc.add(m);
      const g = n => m.getObjectByName(n);
      N = { body: g('Badan'), head: g('Kepala'), eyes: [g('Mata_R'), g('Mata_L')], brows: [g('Alis_R'), g('Alis_L')],
            mouths: [g('Mulut'), g('Gigi')].filter(Boolean) };
      N.browY = N.brows.map(b => b.position.y);
      N.arms = {};
      for (const [side, s] of [['R', -1], ['L', 1]])
        N.arms[side] = { s, sh: g('Bahu_' + side), el: g('Siku_' + side), hand: g('Tangan_' + side), open: g('Jari_' + side),
          fist: g('Kepal_' + side), three: g('Tiga_' + side), index: g('Telunjuk_' + side), thumb: g('Jempol_' + side) };
      m.traverse(o => { if (o.isMesh && o.material && o.material.transparent) o.material.depthWrite = false; });
    });

    const V = (a, s) => new THREE.Vector3(s * a[0], a[1], a[2]).normalize();
    const fq = new THREE.Quaternion(), pq = new THREE.Quaternion();
    function setWorld(obj, wq) { obj.parent.updateMatrixWorld(true); obj.parent.getWorldQuaternion(pq); obj.quaternion.copy(pq.invert().multiply(wq)); }
    function orient(obj, fing, palm) {
      const y = fing.clone().negate(), z = palm.clone(); z.sub(y.clone().multiplyScalar(z.dot(y))).normalize();
      const x = new THREE.Vector3().crossVectors(y, z);
      setWorld(obj, fq.clone().multiply(new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z))));
    }
    function aim(obj, dir) { setWorld(obj, fq.clone().multiply(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir))); }
    const lerp = gsap.utils.interpolate;
    const lerpV = (a, b, k, s) => V(a, s).lerp(V(b, s), k).normalize();
    const easePose = gsap.parseEase('back.out(1.5)');

    function applyArm(A, a, b, k, t, vol) {
      const s = A.s, m = key => lerp(a[key], b[key], k);
      const talk = (b.talk ? vol * 0.2 * Math.sin(t * 5) : 0) * Math.min(1, k);
      A.sh.rotation.set(m('sx'), 0, s * m('sz'));
      A.el.rotation.set(m('ex') + talk, 0, s * m('ez'));
      sc.updateMatrixWorld(true); N.body.getWorldQuaternion(fq);
      orient(A.hand, lerpV(a.fing, b.fing, k, s), lerpV(a.palm, b.palm, k, s));
      const P = k < 0.5 ? a : b;
      A.open.visible = P.hand === 'open'; A.fist.visible = P.hand === 'fist';
      A.three.visible = A.index.visible = P.hand === 'point';
      if (P.hand === 'point') aim(A.index, V(P.index, s));
      if (P.thumb) aim(A.thumb, V(P.thumb, s)); else A.thumb.rotation.set(0, 0, s * 0.4);
    }

    function render(st) {
      if (!N) return;
      const t = st.t || 0, vol = st.vol || 0, pose = SET[st.pose] ? st.pose : 'present';
      const from = SET[st.fromPose] ? st.fromPose : pose, k0 = st.k == null ? 1 : Math.max(0, Math.min(1, st.k));
      const k = easePose(k0), look = st.look || 0;
      // mulut: shape key viseme dari Blender; senyum tipis saat diam di pose thumbs
      const vis = st.viseme || 'v0', smile = vol < 0.14 ? (pose === 'thumbs' ? 0.8 : 0.35) : 0;
      N.mouths.forEach((mesh, j) => {
        const d = mesh.morphTargetDictionary, inf = mesh.morphTargetInfluences; if (!d) return;
        inf.fill(0); if (d[vis] != null) inf[d[vis]] = 1; if (d.senyum != null) inf[d.senyum] = smile;
        if (j === 1) mesh.visible = !!TEETH[vis];
      });
      N.eyes.forEach(e => { e.scale.y = st.blink ? 0.15 : 1; });
      const shockK = (from === 'shocked' ? 1 - k0 : 0) + (pose === 'shocked' ? k0 : 0);
      N.brows.forEach((b, i) => { b.position.y = N.browY[i] + shockK * 0.06 + (vol > 0.5 ? 0.012 : 0); });
      N.head.rotation.set(vol > 0.15 ? Math.abs(Math.sin(t * 18)) * 0.05 * vol : 0,
        look * 0.35 + Math.sin(t * 1.4) * 0.12, Math.sin(t * 2.2) * 0.04 * (1 + vol));
      N.body.rotation.y = look * 0.12;
      N.body.position.y = Math.sin(t * 2.8) * 0.012;
      for (const side of ['R', 'L']) applyArm(N.arms[side], ARM[SET[from][side]], ARM[SET[pose][side]], k, t, vol);
      r.render(sc, cam);
    }
    return { canvas: r.domElement, render, ready };
  }

  // lip-sync & kedip (rumus AGENTS.md bagian 4, sama dengan RamaVoxel)
  const PAT = ['v3', 'v4', 'v1', 'v3', 'v2', 'v4', 'v0', 'v3', 'v1', 'v4', 'v2', 'v3'];
  function viseme(frameIdx, vol, pose) {
    if (vol < 0.14) return 'v0';
    const step = Math.floor(frameIdx / 2);
    if (vol < 0.32) return step % 2 === 0 ? 'v2' : 'v1';
    const p = PAT[step % PAT.length];
    return pose === 'shocked' && p === 'v4' && vol > 0.72 ? 'v5' : p;
  }
  const blink = t => ((t + 1.2) % 3.4) < 0.13;
  return { create, viseme, blink, POSES: Object.keys(SET) };
})();
