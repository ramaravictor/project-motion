  // ---------- adegan: Stadion Gelora Sriwijaya Jakabaring, ILUSTRASI dari foto udara (bukan model ukur) ----------
  const scene = new THREE.Scene();
  const AT = { uT: { value: 0 }, uL: { value: 1 } };
  scene.fog = new THREE.FogExp2(0x0c1826, 0.0011);
  const cam = new THREE.PerspectiveCamera(38, W3 / H3, 0.3, 3000);

  // langit senja-malam: biru tua, sisa jingga di kaki langit, bintang tipis
  const skyT = ctex(4096, 1024, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#01040a'); gr.addColorStop(.3, '#04101f'); gr.addColorStop(.45, '#0f2742'); gr.addColorStop(.5, '#24405c'); gr.addColorStop(.515, '#0a0f14'); gr.addColorStop(1, '#040608');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const r = rng(23); for (let i = 0; i < 1500; i++) { const y = Math.pow(r(), 1.6) * h * .42; g.fillStyle = `rgba(220,232,255,${(.15 + r() * .6 * (1 - y / (h * .45))).toFixed(3)})`; g.fillRect(r() * w, y, 1, 1); }
    const gl = g.createLinearGradient(0, h * .43, 0, h * .5); gl.addColorStop(0, 'rgba(255,140,70,0)'); gl.addColorStop(1, 'rgba(255,140,70,.18)'); g.fillStyle = gl; g.fillRect(0, h * .43, w, h * .07);
  });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(2600, 48, 24), new THREE.MeshBasicMaterial({ map: skyT, side: THREE.BackSide, fog: false, depthWrite: false })));

  // tanah, pohon, lampu kota
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshStandardMaterial({ color: lin('#0e130f'), roughness: 1 }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -.1; ground.receiveShadow = true; scene.add(ground);
  { const r = rng(8), N = 1400, cone = new THREE.IcosahedronGeometry(.6, 1); cone.translate(0, .8, 0);
    const im = new THREE.InstancedMesh(cone, new THREE.MeshStandardMaterial({ roughness: .95 }), N), m = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color();
    for (let i = 0; i < N; i++) { const a = r() * 6.2832, R = 150 + Math.pow(r(), .8) * 480, s = 3 + r() * 4;
      m.compose(new THREE.Vector3(Math.cos(a) * R * 1.3, 0, Math.sin(a) * R), q, new THREE.Vector3(s * 1.4, s * (.9 + r() * .5), s * 1.4)); im.setMatrixAt(i, m);
      c.set(['#12241a', '#18301d', '#0d1c13'][Math.floor(r() * 3)]).convertSRGBToLinear(); im.setColorAt(i, c); }
    im.frustumCulled = false; scene.add(im);
    const pts = []; for (let i = 0; i < 1600; i++) { const a = r() * 6.2832, R = 260 + r() * 1400; pts.push(Math.cos(a) * R * 1.3, 1.5 + r() * 8, Math.sin(a) * R); }
    const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    const city = new THREE.Points(pg, new THREE.PointsMaterial({ color: new THREE.Color(2.2, 1.45, .75), size: 2.2, sizeAttenuation: false })); scene.add(city); NODEPTH.push(city); }

  { const lake = new THREE.Mesh(new THREE.PlaneGeometry(900, 260), new THREE.MeshStandardMaterial({ color: lin('#0c2230'), roughness: .15, metalness: .6 }));
    lake.rotation.x = -Math.PI / 2; lake.position.set(0, -.05, -420); scene.add(lake); }
  // ---------- material ----------
  const concD = tex(PBR + 'concrete_floor_painted_diff_1k.jpg', true, 1, 1), concN = tex(PBR + 'concrete_floor_painted_nor_gl_1k.jpg', false, 1, 1), concR = tex(PBR + 'concrete_floor_painted_rough_1k.jpg', false, 1, 1);
  const grsD = tex(PBR + 'leafy_grass_diff_1k.jpg', true, 24, 16), grsN = tex(PBR + 'leafy_grass_nor_gl_1k.jpg', false, 24, 16);
  const matConc = new THREE.MeshStandardMaterial({ map: concD, normalMap: concN, roughnessMap: concR, color: lin('#9ea3a8'), roughness: .95, normalScale: new THREE.Vector2(.5, .5), side: THREE.DoubleSide });
  const matSteel = new THREE.MeshStandardMaterial({ color: lin('#9aa2ab'), roughness: .4, metalness: .75 });
  const matRoof = new THREE.MeshStandardMaterial({ color: lin('#3fb4dc'), roughness: .45, metalness: .35, side: THREE.DoubleSide });
  const matRed = new THREE.MeshStandardMaterial({ color: lin('#b8262a'), roughness: .55, metalness: .2 });
  const matBlueS = new THREE.MeshStandardMaterial({ color: lin('#2f8fd0'), roughness: .45, metalness: .6 });
  const matDark = new THREE.MeshStandardMaterial({ color: lin('#15181c'), roughness: .7, metalness: .3 });

  // ---------- denah oval: dua lurusan (sumbu x) + dua busur; jumlah sampel per potongan tetap supaya cincin bisa disambung ----------
  const SA = 42.2, SEG = [44, 72, 44, 72];
  function ovP(r, s, f) { // [x, z, nx, nz] di lintasan oval yang di-offset r
    if (s === 0) return [-SA + 2 * SA * f, -r, 0, -1];
    if (s === 2) return [SA - 2 * SA * f, r, 0, 1];
    const a = (s === 1 ? -Math.PI / 2 : Math.PI / 2) + Math.PI * f, cx = s === 1 ? SA : -SA, ca = Math.cos(a), sa = Math.sin(a);
    return [cx + r * ca, r * sa, ca, sa]; }
  function ovRing(r) { const out = []; SEG.forEach((n, s) => { for (let i = 0; i < n; i++) out.push(ovP(r, s, i / n)); }); return out; }
  const segLen = (r, s) => s % 2 ? Math.PI * r : 2 * SA;
  function quadsGeo(fill) { const P = [], U = [];
    fill((a, b, c, d, ua, ub, uc, ud) => { P.push(...a, ...b, ...c, ...a, ...c, ...d); U.push(...ua, ...ub, ...uc, ...ua, ...uc, ...ud); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.computeVertexNormals(); return g; }
  function flatRing(r0, r1, y, us = 4) { const A = ovRing(r0), B = ovRing(r1), n = A.length, p = o => [o[0], y, o[1]], u = o => [o[0] / us, o[1] / us];
    return quadsGeo(q => { for (let i = 0; i < n; i++) { const j = (i + 1) % n; q(p(A[i]), p(B[i]), p(B[j]), p(A[j]), u(A[i]), u(B[i]), u(B[j]), u(A[j])); } }); }
  function wallRing(r, y0, y1, us = 4) { const A = ovRing(r), n = A.length, L = [0]; let s = 0;
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; s += Math.hypot(A[j][0] - A[i][0], A[j][1] - A[i][1]); L.push(s); }
    return { len: s, geo: quadsGeo(q => { for (let i = 0; i < n; i++) { const j = (i + 1) % n;
      q([A[i][0], y0, A[i][1]], [A[j][0], y0, A[j][1]], [A[j][0], y1, A[j][1]], [A[i][0], y1, A[i][1]], [L[i] / us, y0 / us], [L[i + 1] / us, y0 / us], [L[i + 1] / us, y1 / us], [L[i] / us, y1 / us]); } }) }; }

  // ---------- mangkuk tribun satu tingkat ----------
  const R0 = 47.5, ROWS = 28, RD = .85, RH = .45, Y0 = 1.6, RT = R0 + ROWS * RD, YT = Y0 + ROWS * RH;
  { const add = g => { const m = new THREE.Mesh(g, matConc); m.receiveShadow = m.castShadow = true; scene.add(m); };
    add(wallRing(R0, 0, Y0).geo);
    for (let k = 0; k < ROWS; k++) { const r = R0 + k * RD, y = Y0 + (k + 1) * RH; add(flatRing(r, r + RD, y)); add(wallRing(r, y - RH, y).geo); }
    add(flatRing(RT, RT + 1.2, YT));
    // fasad luar: panel merah-jingga seperti foto udara
    const facT = ctex(2048, 256, (g, w, h) => { g.fillStyle = '#2a1410'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 64; i++) { g.fillStyle = ['#c2452c', '#e0683a', '#a53424'][i % 3]; g.fillRect(i * 32 + 3, 18, 26, h - 30); }
      g.fillStyle = '#e8e2d6'; g.fillRect(0, 0, w, 12); });
    facT.wrapS = facT.wrapT = THREE.RepeatWrapping; facT.repeat.set(1 / 64, 1 / (YT + 1.8));
    const f = new THREE.Mesh(wallRing(RT + 1.2, 0, YT + 1.8, 1).geo, new THREE.MeshStandardMaterial({ map: facT, roughness: .7, side: THREE.DoubleSide })); f.receiveShadow = true; scene.add(f); }

  // ---------- lintasan atletik, lapangan, gawang, papan iklan ----------
  { const tr = new THREE.Mesh(flatRing(36.6, 46.4, .02), new THREE.MeshStandardMaterial({ color: lin('#c85a3c'), emissive: lin('#c85a3c'), emissiveIntensity: .12, roughness: .9 })); tr.receiveShadow = true; scene.add(tr);
    const ap = new THREE.Mesh(flatRing(46.4, R0, .02), new THREE.MeshStandardMaterial({ map: concD, color: lin('#5b6166'), roughness: .95 })); ap.receiveShadow = true; scene.add(ap);
    const inf = new THREE.Mesh(flatRing(0, 36.6, .005), new THREE.MeshStandardMaterial({ color: lin('#2f5a2a'), roughness: .95 })); inf.receiveShadow = true; scene.add(inf);
    for (let k = 0; k <= 8; k++) { const L = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(ovRing(36.6 + k * 1.22).map(o => new THREE.Vector3(o[0], .04, o[1]))),
      new THREE.LineBasicMaterial({ color: new THREE.Color(.7, .7, .68) })); scene.add(L); NODEPTH.push(L); } }
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(110, 72), new THREE.MeshStandardMaterial({ map: grsD, normalMap: grsN, color: lin('#568c42'), roughness: .92, normalScale: new THREE.Vector2(.5, .5) }));
  grass.rotation.x = -Math.PI / 2; grass.position.y = .012; grass.receiveShadow = true; scene.add(grass);
  { const lt = ctex(2200, 1440, (g, w, h) => { const s = w / 110, ox = (w - 105 * s) / 2, oy = (h - 68 * s) / 2;
      for (let i = 0; i < 20; i++) { g.fillStyle = i % 2 ? 'rgba(0,25,0,.22)' : 'rgba(255,255,220,.05)'; g.fillRect(i * w / 20, 0, w / 20 + 1, h); }
      g.strokeStyle = 'rgba(240,242,236,.82)'; g.lineWidth = .12 * s; g.fillStyle = '#f2f2ee';
      g.strokeRect(ox, oy, 105 * s, 68 * s); g.beginPath(); g.moveTo(w / 2, oy); g.lineTo(w / 2, oy + 68 * s); g.stroke();
      g.beginPath(); g.arc(w / 2, h / 2, 9.15 * s, 0, 7); g.stroke(); g.beginPath(); g.arc(w / 2, h / 2, .3 * s, 0, 7); g.fill();
      [1, -1].forEach(d => { const X = d > 0 ? ox : ox + 105 * s;
        g.strokeRect(d > 0 ? X : X - 16.5 * s, h / 2 - 20.16 * s, 16.5 * s, 40.32 * s); g.strokeRect(d > 0 ? X : X - 5.5 * s, h / 2 - 9.16 * s, 5.5 * s, 18.32 * s);
        g.beginPath(); g.arc(X + d * 11 * s, h / 2, 9.15 * s, d > 0 ? -.93 : Math.PI - .93, d > 0 ? .93 : Math.PI + .93); g.stroke();
        g.beginPath(); g.arc(X + d * 11 * s, h / 2, .25 * s, 0, 7); g.fill(); }); });
    const lines = new THREE.Mesh(new THREE.PlaneGeometry(110, 72), new THREE.MeshStandardMaterial({ map: lt, transparent: true, roughness: .9, depthWrite: false }));
    lines.rotation.x = -Math.PI / 2; lines.position.y = .03; lines.receiveShadow = true; scene.add(lines); NODEPTH.push(lines);
    const netT = ctex(256, 256, (g, w, h) => { g.strokeStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 2; for (let i = 0; i <= w; i += 16) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } });
    netT.wrapS = netT.wrapT = THREE.RepeatWrapping; netT.repeat.set(5, 2);
    const netM = new THREE.MeshBasicMaterial({ map: netT, transparent: true, side: THREE.DoubleSide, depthWrite: false }), wM = new THREE.MeshStandardMaterial({ color: lin('#f4f4f0'), roughness: .5 });
    [-1, 1].forEach(d => { const gg = new THREE.Group();
      [[0, 1.22, -3.66, .12, 2.44, .12], [0, 1.22, 3.66, .12, 2.44, .12], [0, 2.44, 0, .12, .12, 7.44]].forEach(([x, y, z, a, b, c]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(a, b, c), wM); m.position.set(x, y, z); m.castShadow = true; gg.add(m); });
      const back = new THREE.Mesh(new THREE.PlaneGeometry(7.32, 2.44), netM); back.rotation.y = Math.PI / 2; back.position.set(d * 2, 1.22, 0); gg.add(back);
      const top = new THREE.Mesh(new THREE.PlaneGeometry(2, 7.32), netM); top.rotation.x = -Math.PI / 2; top.position.set(d, 2.44, 0); gg.add(top);
      gg.position.set(d * 52.5, 0, 0); scene.add(gg); });
    // papan iklan polos di pinggir lapangan (tanpa merek)
    const adT = ctex(1024, 64, (g, w, h) => { for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#0e7a3c' : '#eef2ee'; g.fillRect(i * 64, 0, 64, h); } });
    adT.wrapS = THREE.RepeatWrapping; adT.repeat.set(6, 1);
    const adM = new THREE.MeshStandardMaterial({ map: adT, emissiveMap: adT, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: .35, roughness: .6 });
    [[0, -36, 104, 0], [0, 36, 104, 0], [-55.5, 0, 66, 1], [55.5, 0, 66, 1]].forEach(([x, z, L, r]) => { const b = new THREE.Mesh(new THREE.BoxGeometry(L, .9, .12), adM); b.position.set(x, .45, z); b.rotation.y = r * Math.PI / 2; b.castShadow = true; scene.add(b); }); }

  // ---------- atap lengkung di tribun utama (sisi utara), tebal di tengah, menipis ke ujung ----------
  const RX = 64, rfk = x => 1 - (x / RX) ** 2, yF = x => 19 + 9 * rfk(x), dep = x => 26 * (1 - .55 * (x / RX) ** 2), yB = x => yF(x) + 1.5 + 4 * rfk(x), ZF = -49.5;
  const roofLampMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.8, 2.5) });
  { const NX = 64, NV = 10, P = [], I = [];
    for (let i = 0; i <= NX; i++) { const x = -RX + 2 * RX * i / NX; for (let j = 0; j <= NV; j++) { const v = j / NV; P.push(x, lerp(yF(x), yB(x), v) + Math.sin(v * Math.PI) * 1.2 * rfk(x), ZF - v * dep(x)); } }
    for (let i = 0; i < NX; i++) for (let j = 0; j < NV; j++) { const a = i * (NV + 1) + j, b = a + NV + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
    const m = new THREE.Mesh(g, matRoof); m.castShadow = m.receiveShadow = true; scene.add(m);
    for (let x = -RX + 6; x <= RX - 6; x += 9.5) { const zb = ZF - dep(x) - .6;
      bar(scene, new THREE.Vector3(x, 0, zb), new THREE.Vector3(x, yB(x) + 2.6, zb), 1.2, matRed);
      bar(scene, new THREE.Vector3(x, yB(x) + 2.6, zb), new THREE.Vector3(x, yF(x) + .3, ZF + 1), .35, matRed); }
    const N = 56, im = new THREE.InstancedMesh(new THREE.BoxGeometry(1.3, .5, .3), roofLampMat, N), mm = new THREE.Matrix4();
    for (let i = 0; i < N; i++) { const x = -RX * .9 + 2 * RX * .9 * i / (N - 1); mm.makeTranslation(x, yF(x) - .35, ZF + .15); im.setMatrixAt(i, mm); }
    im.frustumCulled = false; scene.add(im); NODEPTH.push(im); }

  { // kanopi rangka baja biru melengkung di atas tribun seberang (sisi selatan)
    const CX = 40, zc0 = RT - 10, zc1 = RT + 1, top = x => YT + 5 + 5 * (1 - (x / CX) ** 2);
    const P = [], I = [], NX = 40, NV = 6;
    for (let i = 0; i <= NX; i++) { const x = -CX + 2 * CX * i / NX; for (let j = 0; j <= NV; j++) { const v = j / NV; P.push(x, top(x) - v * 1.5 + Math.sin(v * Math.PI) * .8, lerp(zc0, zc1, v)); } }
    for (let i = 0; i < NX; i++) for (let j = 0; j < NV; j++) { const a = i * (NV + 1) + j, b = a + NV + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: lin('#4fb2e0'), roughness: .5, metalness: .3, side: THREE.DoubleSide, transparent: true, opacity: .8 })); m.castShadow = true; scene.add(m);
    for (let x = -CX; x <= CX + .1; x += 5) { bar(scene, new THREE.Vector3(x, top(x) + .6, zc0), new THREE.Vector3(x, top(x) - .9, zc1), .3, matBlueS);
      if (Math.abs(x) % 10 < .1) bar(scene, new THREE.Vector3(x, YT, zc1 + .6), new THREE.Vector3(x, top(x) - .9, zc1), .5, matBlueS); }
    for (let i = 0; i < NX; i++) { const x0 = -CX + 2 * CX * i / NX, x1 = x0 + 2 * CX / NX; bar(scene, new THREE.Vector3(x0, top(x0) + .6, zc0), new THREE.Vector3(x1, top(x1) + .6, zc0), .22, matBlueS);
      bar(scene, new THREE.Vector3(x0, top(x0) - .9, zc1), new THREE.Vector3(x1, top(x1) - .9, zc1), .22, matBlueS); } }
  { // gerbang merah bersudut di kedua busur
    [-1, 1].forEach(d => [-.55, 0, .55].forEach(a => { const an = (d > 0 ? 0 : Math.PI) + a, x = d * SA + Math.cos(an) * (RT + 2.4), z = Math.sin(an) * (RT + 2.4), G = new THREE.Group();
      const l = new THREE.Mesh(new THREE.BoxGeometry(1.4, YT + 7, 1.4), matRed); l.position.set(-3, (YT + 7) / 2, 0); l.rotation.z = .12; l.castShadow = true;
      const r = l.clone(); r.position.x = 3; r.rotation.z = -.12; const tp = new THREE.Mesh(new THREE.BoxGeometry(9, 1.4, 1.6), matRed); tp.position.y = YT + 6.5; G.add(l, r, tp);
      G.position.set(x, 0, z); G.rotation.y = -an + Math.PI / 2; scene.add(G); })); }
  { // plaza, jalan lingkar aspal, dua gedung kubah di belakang
    const pz = new THREE.Mesh(flatRing(RT + 1.2, RT + 14, -.02, 6), new THREE.MeshStandardMaterial({ map: concD, color: lin('#4a4f52'), roughness: .95 })); pz.receiveShadow = true; scene.add(pz);
    const rd = new THREE.Mesh(flatRing(RT + 14, RT + 24, -.015, 6), new THREE.MeshStandardMaterial({ color: lin('#1c1f22'), roughness: .9 })); rd.receiveShadow = true; scene.add(rd);
    [[-70, -190, 34, '#c9d0d6'], [60, -215, 28, '#b33a34']].forEach(([x, z, r, c]) => { const d = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 16, 0, 6.2832, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: lin(c), roughness: .5, metalness: .4 }));
      d.scale.y = .45; d.position.set(x, 4, z); d.castShadow = true; scene.add(d);
      const w = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 4, 40), new THREE.MeshStandardMaterial({ color: lin('#6d7378'), roughness: .8 })); w.position.set(x, 2, z); scene.add(w); }); }
  // ---------- menara lampu + lampu sorot atap ----------
  const TOW = [[-96, -66], [96, -66], [96, 66], [-96, 66]], TH = 50, heads = [], spots = [];
  { const lampT = ctex(480, 288, (g, w, h) => { g.fillStyle = '#0a0a0a'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 10; i++) for (let j = 0; j < 6; j++) { const x = 24 + i * 48, y = 24 + j * 48, gr = g.createRadialGradient(x, y, 2, x, y, 20);
        gr.addColorStop(0, '#fff'); gr.addColorStop(.6, '#ffeccc'); gr.addColorStop(1, '#2e261e'); g.fillStyle = gr; g.fillRect(x - 20, y - 20, 40, 40); } });
    const mkSpot = (x, y, z, tx, tz, sh) => { const sp = new THREE.SpotLight(0xfff1dc, 1.25, 0, .6, .5, 1); sp.position.set(x, y, z); sp.target.position.set(tx, 0, tz);
      if (sh) { sp.castShadow = true; sp.shadow.mapSize.set(2048, 2048); sp.shadow.camera.near = 20; sp.shadow.camera.far = 320; sp.shadow.bias = -.0004; }
      scene.add(sp, sp.target); spots.push(sp); };
    TOW.forEach(([tx, tz], k) => {
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(.6, 1.2, TH, 14), matSteel); pole.position.set(tx, TH / 2, tz); pole.castShadow = true; scene.add(pole);
      const hd = new THREE.Group(), fr = new THREE.Mesh(new THREE.BoxGeometry(11, 6.5, .8), matDark);
      const lamp = new THREE.Mesh(new THREE.PlaneGeometry(10.6, 6.1), new THREE.MeshBasicMaterial({ map: lampT, color: new THREE.Color(4, 3.6, 3.1), polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
      lamp.position.z = .6; hd.add(fr, lamp); hd.position.set(tx, TH + 3.2, tz); hd.lookAt(0, -14, 0); scene.add(hd); heads.push(lamp);
      mkSpot(tx * .97, TH + 2.5, tz * .97, -tx * .1, -tz * .12, k < 2); });
    [-1, 1].forEach(d => mkSpot(d * 30, yF(30) - 1, ZF + 1, d * 18, 14, false)); }
  const hemi = new THREE.HemisphereLight(0x46668c, 0x0c0e10, .34); scene.add(hemi);
  const moon = new THREE.DirectionalLight(0x8ea4d8, .2); moon.position.set(-300, 420, 260); scene.add(moon);
  const fill = new THREE.PointLight(0xffe6c8, .35, 0); fill.position.set(0, 60, 0); scene.add(fill);

  // ---------- kursi mosaik (merah, kuning, blok hijau & biru) + penonton ----------
  const SEATS = [];
  for (let k = 0; k < ROWS; k++) { const r = R0 + (k + .5) * RD, y = Y0 + (k + 1) * RH;
    for (let s = 0; s < 4; s++) { const n = Math.floor(segLen(r, s) / .56);
      for (let j = 0; j < n; j++) { if (j % 22 === 11) continue; // tangga
        if ((k === 12 || k === 13) && j % 66 > 28 && j % 66 < 36) continue; // vomitory
        const o = ovP(r, s, (j + .5) / n); SEATS.push([o[0], y, o[1], Math.atan2(-o[2], -o[3]), k]); } } }
  const secCol = (x, z, k) => {
    if (Math.abs(x) <= SA) { const ax = Math.abs(x); return ax < 17 ? '#c8242b' : ax < 36 ? '#e9b82a' : (k > 18 ? '#2a78c8' : '#e9b82a'); }
    const cx = x > 0 ? SA : -SA, a = Math.atan2(z, x - cx), w = Math.sin(a * 5.0 + k * .32);
    return w > .72 ? '#c8242b' : w < -.78 ? '#e9b82a' : '#2a78c8'; };
  const NS = SEATS.length, seatMat = new THREE.MeshStandardMaterial({ roughness: .4, metalness: .05 });
  const seatG = new THREE.BoxGeometry(.44, .07, .4), backG = new THREE.BoxGeometry(.44, .42, .05); seatG.translate(0, .4, .02); backG.translate(0, .62, -.19);
  const iS = new THREE.InstancedMesh(seatG, seatMat, NS), iK = new THREE.InstancedMesh(backG, seatMat, NS);
  function merge(parts) { const P = [], N = [], H = [];
    parts.forEach(([g, hd]) => { const q = g.toNonIndexed(), p = q.attributes.position.array, n = q.attributes.normal.array; for (let i = 0; i < p.length; i++) { P.push(p[i]); N.push(n[i]); } for (let i = 0; i < p.length / 3; i++) H.push(hd); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aHd', new THREE.Float32BufferAttribute(H, 1)); return g; }
  const pTorso = new THREE.BoxGeometry(.4, .56, .26); pTorso.translate(0, .74, .04);
  const pLegs = new THREE.BoxGeometry(.36, .14, .4); pLegs.translate(0, .5, .22);
  const pArm = new THREE.BoxGeometry(.52, .12, .14); pArm.translate(0, .84, .14);
  const pHead = new THREE.SphereGeometry(.115, 10, 8); pHead.translate(0, 1.15, .05);
  const personG = merge([[pTorso, 0], [pLegs, 0], [pArm, 0], [pHead, 1]]);
  const aH = new THREE.InstancedBufferAttribute(new Float32Array(NS * 2), 2); personG.setAttribute('aH', aH);
  const CU = { uT: AT.uT, uCrowd: { value: 1 }, uJump: { value: 0 }, uGreen: { value: .4 } };
  const crowdMat = new THREE.MeshStandardMaterial({ roughness: .85 });
  crowdMat.onBeforeCompile = sh => { Object.assign(sh.uniforms, CU);
    sh.vertexShader = 'attribute float aHd; attribute vec2 aH; uniform float uT, uCrowd, uJump, uGreen; varying float vHd, vG;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      float on = step(aH.x, uCrowd), ph = aH.y * 6.2832;
      transformed.y += sin(uT * (1.5 + aH.y * 2.0) + ph * 7.0) * .025 + uJump * max(0.0, sin(uT * 6.5 + ph)) * .32;
      transformed.x += sin(uT * .9 + ph * 3.0) * .03;
      transformed *= on; vHd = aHd; vG = step(fract(aH.y * 7.31), uGreen);`);
    sh.fragmentShader = 'varying float vHd, vG;\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      diffuseColor.rgb = mix(mix(diffuseColor.rgb, vec3(.02, .32, .11), vG), vec3(.33, .2, .13), vHd);`); };
  const CROWD = new THREE.InstancedMesh(personG, crowdMat, NS);
  { const m = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), c = new THREE.Color(), SH = ['#f2f2f2', '#1d1d1f', '#2a7a3e', '#c23b2e', '#e8c23a', '#3a5fa8', '#f2f2f2', '#1d1d1f'];
    SEATS.forEach(([x, y, z, ry, kk], n) => { q.setFromAxisAngle(Y, ry); m.compose(new THREE.Vector3(x, y, z), q, one);
      iS.setMatrixAt(n, m); iK.setMatrixAt(n, m); CROWD.setMatrixAt(n, m);
      c.set(secCol(x, z, SEATS[n][4])).convertSRGBToLinear().multiplyScalar(.85 + .3 * hsh(n * 1.37)); iS.setColorAt(n, c); iK.setColorAt(n, c);
      c.set(SH[Math.floor(hsh(n * 2.11) * SH.length)]).convertSRGBToLinear(); CROWD.setColorAt(n, c);
      aH.array[n * 2] = hsh(n * 1.7 + .3); aH.array[n * 2 + 1] = hsh(n * 3.9 + .8); }); }
  [iS, iK, CROWD].forEach(o => { o.frustumCulled = false; o.receiveShadow = true; scene.add(o); });
  iS.castShadow = iK.castShadow = true; NODEPTH.push(CROWD);

  // ---------- bendera hijau-putih Bonek (s08–s09), berkibar dari fungsi waktu ----------
  const flagMat = col => { const t = ctex(256, 160, (g, w, h) => { g.fillStyle = col[0]; g.fillRect(0, 0, w, h); g.fillStyle = col[1]; g.fillRect(0, h * .38, w, h * .24); });
    const m = new THREE.MeshStandardMaterial({ map: t, roughness: .8, side: THREE.DoubleSide });
    m.onBeforeCompile = sh => { sh.uniforms.uT = AT.uT; sh.vertexShader = 'uniform float uT;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      float fp = modelMatrix[3].x * .37 + modelMatrix[3].z * .21; transformed.z += sin(uv.x * 6.0 - uT * 5.0 + fp) * .35 * uv.x;`); }; return m; };
  const FLAGS = new THREE.Group(); scene.add(FLAGS);
  { const fm = [flagMat(['#17803f', '#f2f4f0']), flagMat(['#f2f4f0', '#17803f'])], fg = new THREE.PlaneGeometry(2.4, 1.5, 16, 4); fg.translate(1.2, 0, 0);
    for (let i = 0; i < 64; i++) { const [x, y, z, ry] = SEATS[Math.floor(hsh(i * 3.13 + .5) * NS)].slice(0, 4), f = new THREE.Group();
      bar(f, new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 3.4, 0), .06, matSteel);
      const c = new THREE.Mesh(fg, fm[i % 2]); c.position.y = 2.7; c.castShadow = true; f.add(c);
      f.position.set(x, y + .8, z); f.rotation.y = ry + Math.PI / 2; FLAGS.add(f); } }

  // ---------- garis polisi (s04), tulisan digambar setelah font siap ----------
  const LBL = [];
  const drawBanners = () => {};
  const tapeC = document.createElement('canvas'); tapeC.width = 2048; tapeC.height = 96;
  const tapeT = new THREE.CanvasTexture(tapeC); tapeT.encoding = THREE.sRGBEncoding; tapeT.anisotropy = ANISO;
  LBL.push(() => { const g = tapeC.getContext('2d'); g.fillStyle = '#f2cf1d'; g.fillRect(0, 0, 2048, 96); g.fillStyle = '#121212'; g.fillRect(0, 6, 2048, 6); g.fillRect(0, 84, 2048, 6);
    g.font = '800 46px "Plus Jakarta Sans"'; g.textBaseline = 'middle'; for (let i = 0; i < 3; i++) g.fillText('GARIS POLISI · DILARANG MELINTAS', 20 + i * 690, 50); tapeT.needsUpdate = true; });
  const TAPE = new THREE.Group(); scene.add(TAPE);
  { const m = new THREE.MeshStandardMaterial({ map: tapeT, roughness: .7, side: THREE.DoubleSide });
    m.onBeforeCompile = sh => { sh.uniforms.uT = AT.uT; sh.vertexShader = 'uniform float uT;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      transformed.y -= sin(uv.x * 3.1416) * .35; transformed.z += sin(uv.x * 14.0 - uT * 3.0) * .06;`); };
    const tg = new THREE.PlaneGeometry(34, .24, 60, 1), t = new THREE.Mesh(tg, m); t.position.set(27, 1.15, 9); t.castShadow = true; TAPE.add(t);
    [10, 44].forEach(x => bar(TAPE, new THREE.Vector3(x, 0, 9), new THREE.Vector3(x, 1.25, 9), .08, matDark)); }

  // ---------- pemain: 2 tim x 11, gerak = fungsi murni waktu ----------
  const skinM = new THREE.MeshStandardMaterial({ color: lin('#8a5a3c'), roughness: .7 }), sockM = new THREE.MeshStandardMaterial({ color: lin('#ecece8'), roughness: .7 });
  const kitA = new THREE.MeshStandardMaterial({ color: lin('#17803f'), roughness: .6 }), shortA = new THREE.MeshStandardMaterial({ color: lin('#0d3b22'), roughness: .6 });
  const kitB = new THREE.MeshStandardMaterial({ color: lin('#f1f1ee'), roughness: .6 }), shortB = new THREE.MeshStandardMaterial({ color: lin('#1b1d22'), roughness: .6 });
  const gT = new THREE.BoxGeometry(.46, .6, .26), gS = new THREE.BoxGeometry(.46, .26, .28), gL = new THREE.BoxGeometry(.16, .82, .17), gA = new THREE.BoxGeometry(.12, .62, .12), gHd = new THREE.SphereGeometry(.13, 14, 10);
  gL.translate(0, -.41, 0); gA.translate(0, -.31, 0);
  function player(kit, sh) { const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
    const add = (geo, m, x, y, z, par = body) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; par.add(o); return o; };
    add(gT, kit, 0, 1.22, 0); add(gS, sh, 0, .86, 0); add(gHd, skinM, 0, 1.68, 0);
    const legs = [-1, 1].map(s => { const p = new THREE.Group(); p.position.set(s * .12, .84, 0); body.add(p); add(gL, sockM, 0, 0, 0, p); return p; });
    const arms = [-1, 1].map(s => { const p = new THREE.Group(); p.position.set(s * .3, 1.48, 0); body.add(p); add(gA, kit, 0, 0, 0, p); return p; });
    g.userData = { legs, arms, body }; scene.add(g); return g; }
  const FORM = [[-48, 0], [-33, -20], [-36, -7], [-36, 7], [-33, 20], [-17, -22], [-19, -8], [-19, 8], [-17, 22], [-5, -9], [-5, 9]];
  const TEAM = [FORM.map(() => player(kitA, shortA)), FORM.map(() => player(kitB, shortB))];
  const ballAt = t => new THREE.Vector3(32 * Math.sin(t * .21) + 10 * Math.sin(t * .53 + 1), .11, 19 * Math.sin(t * .29 + 2) + 6 * Math.sin(t * .71));
  function plPos(team, i, t) { const [hx, hz] = FORM[i], sg = team ? -1 : 1, b = ballAt(t);
    if (i === 9 + team) return new THREE.Vector3(b.x - sg * 1.1 + Math.sin(t * 1.3 + team) * .6, 0, b.z + (team ? 1.2 : -1.2)); // pemburu bola
    const k = i === 0 ? .1 : .4;
    return new THREE.Vector3(Math.max(-51, Math.min(51, sg * hx + (b.x - sg * 6) * k + Math.sin(t * .6 + i * 1.7 + team) * 2.2)), 0, hz * .9 + b.z * k * .6 + Math.cos(t * .5 + i * 2.3) * 2); }
  function posePlayer(p, pos, face, speed, t, ph) { p.visible = true; p.position.copy(pos); p.rotation.y = face;
    const sw = Math.min(1, speed / 5), f = t * (6 + sw * 6) + ph, U = p.userData;
    U.legs.forEach((l, s) => { l.rotation.x = Math.sin(f + s * Math.PI) * .9 * sw; });
    U.arms.forEach((a, s) => { a.rotation.x = -Math.sin(f + s * Math.PI) * .7 * sw; a.rotation.z = (s ? -1 : 1) * .08; });
    U.body.position.y = Math.abs(Math.sin(f)) * .06 * sw; U.body.rotation.x = .18 * sw; }
  // bola di titik tengah (pola panel dari ikosahedron) + bayangan kontak
  const BALL = ctex(1024, 512, (g, w, h) => { const im = g.createImageData(w, h), d = im.data, f = (1 + Math.sqrt(5)) / 2, V = [];
    for (const [x, y, z] of [[0, 1, f], [0, -1, f], [0, 1, -f], [0, -1, -f], [1, f, 0], [-1, f, 0], [1, -f, 0], [-1, -f, 0], [f, 0, 1], [-f, 0, 1], [f, 0, -1], [-f, 0, -1]]) { const l = Math.hypot(x, y, z); V.push([x / l, y / l, z / l]); }
    for (let j = 0; j < h; j++) { const th = j / h * Math.PI; for (let i = 0; i < w; i++) { const ph = i / w * 2 * Math.PI, x = -Math.cos(ph) * Math.sin(th), y = Math.cos(th), z = Math.sin(ph) * Math.sin(th);
      let m = -2, m2 = -2; for (const v of V) { const q = v[0] * x + v[1] * y + v[2] * z; if (q > m) { m2 = m; m = q; } else if (q > m2) m2 = q; }
      const k = (j * w + i) * 4; let c = m > .925 ? 22 : 238; if (m - m2 < .012 && m < .925) c = 150; d[k] = d[k + 1] = c; d[k + 2] = c - (c > 200 ? 6 : 0); d[k + 3] = 255; } }
    g.putImageData(im, 0, 0); });
  const ball = new THREE.Mesh(new THREE.SphereGeometry(.11, 48, 32), new THREE.MeshStandardMaterial({ map: BALL, roughness: .5, color: lin('#e0e0dc') })); ball.castShadow = true; scene.add(ball);
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(.5, .5), new THREE.MeshBasicMaterial({ map: ctex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(0,0,0,.85)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); }), transparent: true, depthWrite: false }));
  blob.rotation.x = -Math.PI / 2; scene.add(blob); NODEPTH.push(blob);
  const CENTER = new THREE.Vector3(0, .11, 0);

  function renderPlayers(S, lt, t) {
    const match = S.id === 's01' || S.id === 's02' || S.id === 's09', persik = S.id === 's05' || S.id === 's06';
    kitB.color.copy(lin(persik ? '#6b35a8' : '#f1f1ee')); shortB.color.copy(lin(persik ? '#f1f1ee' : '#1b1d22'));
    const van = S.id === 's01' ? ramp(lt, 3.4, 4.8) : 0;
    let bp = match ? ballAt(t) : CENTER.clone();
    if (S.id === 's01') bp = ballAt(t).lerp(CENTER, ease3(ramp(lt, 3.4, 5.0)));
    ball.position.copy(bp); ball.rotation.set(bp.z * 9.1, 0, -bp.x * 9.1); blob.position.set(bp.x + .03, .035, bp.z + .03);
    TEAM.forEach((T, team) => T.forEach((p, i) => { p.scale.setScalar(1);
      if (match) { const a = plPos(team, i, t), d = plPos(team, i, t + .1).sub(a), sp = d.length() / .1;
        const face = sp > .3 ? Math.atan2(d.x, d.z) : Math.atan2(bp.x - a.x, bp.z - a.z);
        const sc = 1 - ease3(clamp01(van * 1.7 - hsh(i * 3 + team) * .7));
        if (sc < .01) { p.visible = false; return; }
        posePlayer(p, a, face, sp, t, i * 1.3 + team * 2); p.scale.setScalar(sc); return; }
      if (persik && team === 1) { const home = new THREE.Vector3(-FORM[i][0] * .8 + 4, 0, FORM[i][1] * .9);
        if (S.id === 's05') { const j = Math.sin(t * 1.1 + i * 2.1); home.z += j * .8; posePlayer(p, home, -Math.PI / 2, 1.6 + 1.2 * Math.max(0, j), t, i * 1.9); return; }
        const exit = new THREE.Vector3(i % 2 ? 1.5 : -1.5, 0, -46), e = ease3(ramp(lt, .8 + i * .16, 7.4 + i * .16));
        if (e > .985) { p.visible = false; return; }
        const pos = home.clone().lerp(exit, e), dir = exit.clone().sub(home); posePlayer(p, pos, Math.atan2(dir.x, dir.z), e > 0 && e < 1 ? 2.2 : 0, t, i * 1.9); return; }
      p.visible = false; }));
  }

  // ---------- papan skor LED di ujung timur (dot matrix) ----------
  const LW = 256, LH = 128, lc = document.createElement('canvas'); lc.width = LW; lc.height = LH; const lx = lc.getContext('2d', { willReadFrequently: true });
  const bc = document.createElement('canvas'); bc.width = LW * 4; bc.height = LH * 4; const bx = bc.getContext('2d');
  const ledTex = new THREE.CanvasTexture(bc); ledTex.encoding = THREE.sRGBEncoding; ledTex.anisotropy = ANISO;
  let ledKey = '';
  function ledDraw(items) {
    const key = JSON.stringify(items); if (key === ledKey) return; ledKey = key;
    lx.fillStyle = '#000'; lx.fillRect(0, 0, LW, LH); lx.textBaseline = 'alphabetic';
    items.forEach(({ s, x = LW / 2, y, size, c, al = 'center' }) => { lx.font = `${size}px "Share Tech Mono"`; lx.textAlign = al; lx.fillStyle = c; lx.fillText(String(s), Number(x), Number(y), LW - 12); });
    const d = lx.getImageData(0, 0, LW, LH).data; bx.fillStyle = '#030403'; bx.fillRect(0, 0, bc.width, bc.height);
    for (let y = 0; y < LH; y++) for (let x = 0; x < LW; x++) { const o = (y * LW + x) * 4, l = Math.max(d[o], d[o + 1], d[o + 2]);
      bx.fillStyle = l > 40 ? `rgb(${d[o]},${d[o + 1]},${d[o + 2]})` : '#101a12'; bx.fillRect(x * 4 + .5, y * 4 + .5, l > 40 ? 3 : 2.2, l > 40 ? 3 : 2.2); }
    ledTex.needsUpdate = true; }
  const ledMat = new THREE.MeshBasicMaterial({ map: ledTex, color: new THREE.Color(2.3, 2.3, 2.3), polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  { const g = new THREE.Group(), fr = new THREE.Mesh(new THREE.BoxGeometry(27.2, 14.2, 1), matDark); fr.castShadow = true; g.add(fr);
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(26, 13), ledMat); scr.position.z = .62; g.add(scr);
    const cap = new THREE.Mesh(new THREE.BoxGeometry(27.2, .8, 1.2), kitA); cap.position.y = 7.5; g.add(cap);
    [-8, 8].forEach(x => { const p = new THREE.Mesh(new THREE.BoxGeometry(1, 12, 1), matSteel); p.position.set(x, -12.5, -.6); p.castShadow = true; g.add(p); });
    g.position.set(108, 24, 0); g.lookAt(0, 24, 0); scene.add(g); }
  const AMB = '#ffb22e', WHT = '#ffffff', GRN = '#35f06a', RED = '#ff4b3a';
  const two = (a, b, ca = AMB, cb = WHT, sb = 36) => [{ s: a, y: 56, size: 46, c: ca }, { s: b, y: 108, size: sb, c: cb }];
  function ledLines(S, lt) {
    const row = (y, n, name, a, b, c) => [{ s: n + ' ' + name, x: 8, y, size: 24, c, al: 'left' }, { s: a, x: 196, y, size: 24, c, al: 'right' }, { s: b, x: 248, y, size: 24, c, al: 'right' }];
    const score = (a, b, c) => [{ s: 'PERSIK', x: 10, y: 50, size: 32, c: GRN, al: 'left' }, { s: a, x: 246, y: 50, size: 40, c: AMB, al: 'right' },
      { s: 'PERSEBAYA', x: 10, y: 92, size: 32, c: GRN, al: 'left' }, { s: b, x: 246, y: 92, size: 40, c: AMB, al: 'right' }, { s: c, y: 122, size: 24, c: RED }];
    switch (S.id) {
      case 's01': return lt < 4.2 ? two('ISL 2009/10', 'PERSEBAYA', AMB, GRN) : two('00:00', 'TAK DIMAINKAN', RED, WHT, 26);
      case 's02': return lt < @W:2:lima@ ? two('PROMOSI', 'LIGA SUPER', GRN, WHT) : [{ s: 'PERSEBAYA', x: 10, y: 50, size: 32, c: GRN, al: 'left' }, { s: '5', x: 246, y: 50, size: 40, c: AMB, al: 'right' },
        { s: 'PERSIWA', x: 10, y: 92, size: 32, c: WHT, al: 'left' }, { s: '4', x: 246, y: 92, size: 40, c: AMB, al: 'right' }, { s: 'FT', y: 122, size: 24, c: AMB }];
      case 's03': return two('PERSIK-PERSEBAYA', Math.floor(lt / .8) % 2 ? 'DITUNDA' : '', AMB, RED, 34);
      case 's04': return two('5 AGU 2010', 'IZIN DICABUT', AMB, RED, 30);
      case 's05': return score('-', '-', '00:00');
      case 's06': return lt < @W:6:klasemen@ ? score('3', '0', 'WO') : [...row(40, '15', 'PELITA', '', '39', AMB), ...row(76, '16', 'PERSIK', '', '39', AMB), ...row(112, '17', 'PERSEBAYA', '', '36', RED)];
      case 's07': return lt < @W:7:sembilan@ ? two('HITUNG', 'ULANG', AMB, WHT, 40) : [...row(40, '15', 'PERSEBAYA', '-10', '39', GRN), ...row(76, '16', 'PELITA', '-11', '39', RED), ...row(112, '17', 'PERSIK', '-20', '36', AMB)];
      case 's08': return lt < @W:8:Delapan@ ? two('BONEK', '2010-2017', GRN, WHT) : lt < @W:8:juara@ ? two('8.1.2017', 'DIAKUI PSSI', AMB, WHT) : two('JUARA', 'LIGA 2 2017', GRN, AMB, 34);
      default: return two('BESOK', 'PERSIJA', AMB, WHT, 44);
    }
  }

  // ---------- kamera ----------
  const V = (a, i) => new THREE.Vector3(a[i], a[i + 1], a[i + 2]);
  const poseLerp = (A, B, k) => ({ p: V(A, 0).lerp(V(B, 0), k), g: V(A, 3).lerp(V(B, 3), k), f: lerp(A[6], B[6], k) });
  const scenePose = (i, t) => { const S = SCENES[i]; return poseLerp(S.cam.a, S.cam.b, easeS(clamp01((t - S.t0) / (S.t1 - S.t0)))); };
  const BL = .9;
  function camAt(t) { const i = sceneIdx(t), S = SCENES[i], P = scenePose(i, t);
    if (i > 0 && t - S.t0 < BL) { const Q0 = scenePose(i - 1, SCENES[i - 1].t1 - 1e-4), e = ease3((t - S.t0) / BL); return { p: Q0.p.lerp(P.p, e), g: Q0.g.lerp(P.g, e), f: lerp(Q0.f, P.f, e) }; }
    return P; }

  // ---------- keadaan per scene: lampu, penonton ----------
  function lightLevel(S, lt, k) {
    switch (S.id) {
      case 's04': return Math.max(.04, 1 - clamp01((lt - .8 - k * .35) / .3));
      case 's05': return .04 + .96 * clamp01((lt - .3 - k * .25) / .3);
      case 's06': return Math.max(.05, 1 - clamp01((lt - 5.2 - k * .45) / .35));
      case 's07': return .06;
      case 's08': return .06 + .94 * clamp01((lt - .2 - k * .2) / .3);
      default: return 1; } }
  function crowdState(S, lt) { // [kepadatan, porsi baju hijau, lompat]
    switch (S.id) {
      case 's01': return [1 - ramp(lt, 3.4, 5.0), .35, 0];
      case 's02': return [1, .4, ramp(lt, @W:2:lima@, @W:2:lima+0.3@) * (1 - ramp(lt, @W:2:lima+2.2@, @W:2:lima+2.8@))];
      case 's03': return [.28, .3, 0];
      case 's08': return [ramp(lt, .2, 2.4), 1, ramp(lt, 2.4, 3.0)];
      case 's09': return [1, .75, .35];
      default: return [0, .4, 0]; } }

  // ---------- renderWorld ----------
  function renderWorld(t) {
    const i = sceneIdx(t), S = SCENES[i], lt = t - S.t0, C = camAt(t);
    const sw = .03 + C.p.distanceTo(C.g) * .001;
    C.p.add(new THREE.Vector3(Math.sin(t * .53) * sw, Math.sin(t * .71 + 1) * sw * .7, Math.sin(t * .37 + 2) * sw));
    C.g.add(new THREE.Vector3(Math.sin(t * .41 + .5) * sw * 1.4, Math.sin(t * .63 + 3) * sw, 0));
    cam.position.copy(C.p); cam.fov = C.f; cam.updateProjectionMatrix(); cam.lookAt(C.g);
    let sumL = 0;
    spots.forEach((sp, k) => { const lv = lightLevel(S, lt, k); sumL += lv / spots.length; sp.intensity = 1.25 * lv;
      if (heads[k]) heads[k].material.color.setRGB(4 * lv + .04, 3.6 * lv + .03, 3.1 * lv + .03); });
    roofLampMat.color.setRGB(3 * sumL + .04, 2.8 * sumL + .04, 2.5 * sumL + .04);
    fill.intensity = .35 * sumL; hemi.intensity = .1 + .24 * sumL; AT.uT.value = t; AT.uL.value = sumL;
    const [cd, gr, jp] = crowdState(S, lt); CU.uCrowd.value = cd; CU.uGreen.value = gr; CU.uJump.value = jp; CROWD.visible = cd > .001;
    renderPlayers(S, lt, t);
    TAPE.visible = S.id === 's04';
    FLAGS.visible = S.id === 's08' || S.id === 's09'; FLAGS.position.y = S.id === 's08' ? -4 * (1 - easeOut(ramp(lt, 2.4, 3.4))) : 0;
    ledDraw(ledLines(S, lt)); ledMat.color.setScalar(2.3);
    const U = POST.uniforms;
    U.focus.value = Math.max(3, S.fb ? C.p.distanceTo(ball.position) : C.p.distanceTo(C.g)); U.apert.value = S.ap || 0;
    const prevSat = i ? (SCENES[i - 1].sat || 1) : 1; U.sat.value = lerp(prevSat, S.sat || 1, clamp01(lt / 1.2));
    U.expo.value = 1;
    U.wipe.value = i > 0 && lt < BL ? lt / BL : -1;
    U.seed.value = Math.floor(t * FPS) % 97;
    draw(scene, cam);
    renderCopy(t);
  }
