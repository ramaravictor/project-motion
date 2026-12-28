  /* ===================== EDIT DI SINI ===================== */
  // Opsi B "Gambar kerja": plate Blender tampil apa adanya; grid + aksen biru hanya di scene pengukuran (ukur: true).
  // Koordinat diagram = proyeksi kamera Blender di frame 1080×1920 (plate 1296×2304 dirender dengan lensa ×0,833).
  const PARA = [
    'Pernah perhatiin tiang lampu stadion? Menjulang puluhan meter, jauh di atas atap tribun. Kenapa nggak dipasang rendah aja, biar dekat ke lapangan? Edukasi Stadion nomor lima.',
    'Jawaban pertama orang biasanya: biar terang. Padahal terang aja nggak cukup. Lampu yang dipasang rendah justru bikin masalah.',
    'Masalah pertama, silau. Lampu yang rendah posisinya hampir sejajar mata. Pemain yang mau sundul bola lambung malah menatap lampu.',
    'Makanya pedoman lampu stadion dari Uefa minta lampu dipasang di sudut minimal dua puluh lima derajat, diukur dari titik tengah lapangan.',
    'Coba kita hitung kasar di model ini. Tiangnya sekitar seratus tujuh meter dari titik tengah. Biar sudutnya dua puluh lima derajat, kepala lampunya butuh hampir lima puluh meter.',
    'Tapi jangan juga kelewat tinggi. Batas atasnya empat puluh lima derajat. Jadi lampu dipasang di antara dua puluh lima sampai empat puluh lima derajat.',
    'Ada juga zona yang dihindari. Lima belas derajat di kiri dan kanan garis gawang sebaiknya bebas lampu, biar area depan gawang nggak silau.',
    'Lampu dari empat pojok bikin cahaya menyilang. Bayangan pemain jadi tipis, dan kamera TV dapat terang yang rata. Buat level elite, Uefa minta rata-rata lebih dari dua ribu lux.',
    'Terus, kenapa ada lampu di atap juga? Stadion yang atapnya menutup penuh biasanya pasang lampu di cincin sepanjang atap. Yang terbuka pakai tiang. Maguwoharjo pakai dua-duanya.',
    'Bedanya, tiang cuma empat titik di pojok, menjulang jauh di atas atap, dan cahayanya menyilang ke seluruh lapangan. Lampu atap berderet di sepanjang tribun yang beratap, lebih rendah dan lebih dekat ke pinggir lapangan.',
    'Stadion di kotamu pakai tiang, lampu atap, atau dua-duanya? Tulis di komentar, share ke teman nobarmu, dan follow buat rahasia stadion berikutnya.',
  ];
  const DEF = [
    { id: 's01', plate: '12-mendongak-malam', cam: 'push', ukur: true, veil: 'top', rama: { pos: 'kanan', size: 380, pose: 'think' } },
    { id: 's02', plate: '01-drone-malam', anim: '01-drone-malam', cam: 'pull', veil: 'bot', rama: { pos: 'kanan', size: 360, pose: 'shrug' } },
    { id: 's03', plate: '11-mata-kiper-malam', anim: '11-mata-kiper-malam', cam: 'push', veil: 'top', rama: { pos: 'sembunyi' } },
    { id: 's04', plate: '10-samping-tiang-malam', cam: 'push', ukur: true, veil: 'top', rama: { pos: 'kanan', size: 380, pose: 'point' } },
    { id: 's05', plate: '10-samping-tiang-malam', cam: 'panL', ukur: true, veil: 'bot', rama: { pos: 'kanan', size: 340, pose: 'present' } },
    { id: 's06', plate: '13-tengah-malam', anim: '13-tengah-malam', cam: 'push', ukur: true, veil: 'top', rama: { pos: 'kiri', size: 360, pose: 'arms-crossed' } },
    { id: 's07', plate: '06-top-down-malam', cam: 'push', ukur: true, veil: 'top', rama: { pos: 'kiri', size: 340, pose: 'shocked' } },
    { id: 's08', plate: '02-sudut-atas-malam', anim: '02-sudut-atas-malam', cam: 'panR', veil: 'bot', rama: { pos: 'kanan', size: 360, pose: 'point' } },
    { id: 's09', plate: '14-atap-dan-tiang-malam', cam: 'push', veil: 'top', rama: { pos: 'kanan', size: 340, pose: 'present-2' } },
    // isolasi (ilustrasi model): tiang saja → atap saja (kata "Lampu atap") → keduanya
    { id: 's10', plate: '14-atap-dan-tiang-malam-tiang', iso: [['14-atap-dan-tiang-malam-atap', .59], ['14-atap-dan-tiang-malam-semua-iso', .92]],
      cam: 'push', veil: 'bot', rama: { pos: 'kanan', size: 320, pose: 'present' } },
    { id: 's11', plate: '01-drone-malam', anim: '01-drone-malam', cam: 'pull', veil: 'bot', rama: { pos: 'tengah', size: 520, pose: 'point-down' } },
  ];
  // Tahap 2: batas scene = estimasi (2,5 kata/dtk + jeda 0,4). Tahap 3: isi BND dari VO asli.
  const BND_VO = /*BND*/[0.0, 12.39, 21.13, 30.94, 40.58, 53.15, 64.41, 74.29, 86.82, 99.66, 114.88, 125.33]/*BND*/;
  const EST = PARA.reduce((b, p) => (b.push(+(b[b.length - 1] + p.split(/\s+/).filter(Boolean).length / 2.5 + .4).toFixed(2)), b), [0]);
  const BND = BND_VO.length ? BND_VO : EST;
  const SCENES = DEF.map((d, i) => ({ ...d, t0: BND[i], t1: BND[i + 1] }));
  const DURATION = SCENES[SCENES.length - 1].t1;

  // teks utama (koordinat #safe). [kata] = aksen merah.
  const LINES = [
    { s: 0, cls: 'kick', top: 150, text: 'EDUKASI STADION #5 · MAGUWOHARJO (ILUSTRASI 3D)' },
    { s: 0, cls: 'ln', top: 192, size: 82, text: 'Kenapa lampunya dipasang [setinggi itu?]', fx: 'push' },
    { s: 1, cls: 'kick', top: 930, text: '02 · JEBAKAN' },
    { s: 1, cls: 'ln', top: 970, size: 80, text: '“Biar terang.” [Belum tentu.]', fx: 'side' },
    { s: 2, cls: 'kick', top: 150, text: '03 · MASALAH 1' },
    { s: 2, cls: 'ln', top: 192, size: 92, text: 'Lampu rendah = [silau.]', fx: 'push' },
    { s: 3, cls: 'kick', top: 150, text: '04 · ATURAN UEFA' },
    { s: 3, cls: 'ln', top: 192, size: 78, text: 'Minimal [25°] dari titik tengah.', fx: 'type' },
    { s: 4, cls: 'kick', top: 1020, text: '05 · HITUNG KASAR' },
    { s: 4, cls: 'ln', top: 1060, size: 64, text: 'tan 25° × 107 m ≈ [50 m]', fx: 'type' },
    { s: 5, cls: 'kick', top: 150, text: '06 · BATAS ATAS' },
    { s: 5, cls: 'ln', top: 192, size: 80, text: 'Tapi jangan lebih dari [45°.]', fx: 'side' },
    { s: 6, cls: 'kick', top: 150, text: '07 · ZONA HINDARI' },
    { s: 6, cls: 'ln', top: 192, size: 76, text: '15° dari garis gawang: [tanpa lampu.]', fx: 'push' },
    { s: 7, cls: 'kick', top: 960, text: '08 · BAYANGAN & TV' },
    { s: 7, cls: 'ln', top: 1000, size: 80, text: 'Cahaya [menyilang] dari 4 pojok.', fx: 'side' },
    { s: 8, cls: 'kick', top: 150, text: '09 · ATAP + TIANG' },
    { s: 8, cls: 'ln', top: 192, size: 82, text: 'Maguwoharjo pakai [dua-duanya.]', fx: 'push' },
    { s: 9, cls: 'kick', top: 1000, text: '10 · BEDANYA' },
    { s: 9, cls: 'ln', top: 1040, size: 72, text: 'Tiang: [tinggi, 4 titik.] Atap: [berderet, rendah.]', fx: 'side' },
    { s: 10, cls: 'kick', top: 720, text: '11 · GILIRANMU' },
    { s: 10, cls: 'ln', top: 760, size: 76, text: 'Stadion kotamu: tiang, atap, [atau dua-duanya?]', fx: 'side' },
  ];

  // ---------- geometri diagram (koordinat kanvas 1080×1920, dari proyeksi kamera Blender) ----------
  const C10 = [247, 1116], H10 = [741, 828], F10 = [739, 1070];
  const DT = [[1045, 699], [302, 622], [886, 949]];
  const P02 = [697, 1050], SRC8 = [[294, 565], [1080, 837], [0, 766], [1040, 1480]];
  const G6 = [540, 1330], GC = [540, 1310];
  const BL = '#8FB8FF', RD = '#FF3B30', WH = '#FFFFFF';
  const rad = a => a * Math.PI / 180, ang = (a, b) => Math.atan2(a[1] - b[1], b[0] - a[0]) * 180 / Math.PI;
  const f0 = v => v.toFixed(1);
  const L_ = (a, b, col, w, at, cls = 'dw') => `<line class="${cls}" data-at="${at}" x1="${f0(a[0])}" y1="${f0(a[1])}" x2="${f0(b[0])}" y2="${f0(b[1])}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
  const DASH = (a, b, col, w, at) => `<line class="fd" data-at="${at}" x1="${f0(a[0])}" y1="${f0(a[1])}" x2="${f0(b[0])}" y2="${f0(b[1])}" stroke="${col}" stroke-width="${w}" stroke-dasharray="16 10"/>`;
  const AR = (a, b, col, w, at) => { const g = Math.atan2(b[1] - a[1], b[0] - a[0]);
    const h = [.45, -.45].map(s => [b[0] - 20 * Math.cos(g + s), b[1] - 20 * Math.sin(g + s)]);
    return L_(a, b, col, w, at) + `<path class="dw" data-at="${at + .08}" d="M${f0(h[0][0])} ${f0(h[0][1])} L${f0(b[0])} ${f0(b[1])} L${f0(h[1][0])} ${f0(h[1][1])}" stroke="${col}" stroke-width="${w}" fill="none"/>`; };
  const DIM = (x, y1, y2, at) => { const m = (y1 + y2) / 2;
    return AR([x, m], [x, y1], BL, 3, at) + AR([x, m], [x, y2], BL, 3, at) + L_([x - 20, y1], [x + 20, y1], BL, 3, at + .1) + L_([x - 20, y2], [x + 20, y2], BL, 3, at + .1); };
  const ARC = (c, r, a0, a1, col, w, at) => { const p = a => [c[0] + r * Math.cos(rad(a)), c[1] - r * Math.sin(rad(a))]; const [x0, y0] = p(a0), [x1, y1] = p(a1);
    return `<path class="dw" data-at="${at}" d="M${f0(x0)} ${f0(y0)} A${r} ${r} 0 0 0 ${f0(x1)} ${f0(y1)}" stroke="${col}" stroke-width="${w}" fill="none"/>`; };
  const DOT = (p, col, at) => `<rect class="fd" data-at="${at}" x="${p[0] - 9}" y="${p[1] - 9}" width="18" height="18" fill="${col}"/>`;
  const RING = (p, r, col, w, at) => `<circle class="dw" data-at="${at}" cx="${p[0]}" cy="${p[1]}" r="${r}" stroke="${col}" stroke-width="${w}" fill="none"/>`;

  // DIA[i] = { track: ikut kamera?, svg }
  const DIA = [];
  DIA[0] = { track: true, svg: RING([540, 960], 62, RD, 5, .05) + DIM(800, 960, 1720, .2) };
  DIA[1] = { track: true, svg: DT.map((p, k) => DOT(p, RD, .2 + k * .08) + RING(p, 36, WH, 3, .2 + k * .08)).join('') };
  DIA[2] = { track: true, svg: '<defs><radialGradient id="gl"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".35" stop-color="#FFF6E0" stop-opacity=".7"/><stop offset="1" stop-color="#FFF6E0" stop-opacity="0"/></radialGradient></defs>' +
    '<circle class="fd glare" data-at="0" cx="600" cy="980" r="420" fill="url(#gl)"/>' + DASH([0, 980], [1080, 980], RD, 5, .25) + AR([230, 1180], [560, 985], RD, 5, .4) };
  DIA[3] = { track: true, svg: DASH(C10, F10, BL, 3, .1) + L_(C10, H10, RD, 6, .2) + ARC(C10, 200, ang(C10, F10), ang(C10, H10), RD, 6, .4) + DOT(C10, RD, .1) + DOT(H10, RD, .3) };
  DIA[4] = { track: true, svg: `<path class="fd" data-at=".1" d="M${C10} L${F10} L${H10} Z" fill="rgba(255,59,48,.18)"/>` +
    `<path class="dw" data-at=".1" d="M${C10[0]} ${C10[1]} L${F10[0]} ${F10[1]} L${H10[0]} ${H10[1]} Z" stroke="${RD}" stroke-width="6" fill="none"/>` + DIM(860, H10[1], F10[1], .3) + DOT(C10, RD, .1) + DOT(H10, RD, .1) };
  { let g = ARC(G6, 300, 0, 90, BL, 3, .05) + ARC(G6, 300, 90, 180, BL, 3, .05);
    for (let a = 0; a <= 180; a += 5) { const r0 = a % 15 ? 280 : 260; g += L_([G6[0] + 300 * Math.cos(rad(a)), G6[1] - 300 * Math.sin(rad(a))], [G6[0] + r0 * Math.cos(rad(a)), G6[1] - r0 * Math.sin(rad(a))], BL, 3, .1, 'fd'); }
    g += ARC(G6, 322, 25, 45, RD, 22, .72);
    g += L_(G6, [G6[0] + 330 * Math.cos(rad(25)), G6[1] - 330 * Math.sin(rad(25))], RD, 5, .7) + L_(G6, [G6[0] + 330 * Math.cos(rad(45)), G6[1] - 330 * Math.sin(rad(45))], WH, 5, .4);
    DIA[5] = { track: false, svg: g + DOT(G6, RD, .05) }; }
  { const L = 420, t = Math.tan(rad(15)) * L;
    DIA[6] = { track: true, svg: [1, -1].map(s => `<path class="fd" data-at=".3" d="M${GC[0]} ${GC[1]} L${GC[0] + s * L} ${GC[1] - t} L${GC[0] + s * L} ${GC[1] + t} Z" fill="rgba(255,59,48,.3)"/>` +
      `<path class="dw" data-at=".3" d="M${GC[0]} ${GC[1]} L${GC[0] + s * L} ${f0(GC[1] - t)} M${GC[0]} ${GC[1]} L${GC[0] + s * L} ${f0(GC[1] + t)}" stroke="${RD}" stroke-width="5" fill="none"/>`).join('') +
      DASH([GC[0] - L, GC[1]], [GC[0] + L, GC[1]], BL, 4, .15) + DOT(GC, BL, .15) }; }
  DIA[7] = { track: true, svg: SRC8.map((a, k) => AR(a, [P02[0] + (a[0] - P02[0]) * .14, P02[1] + (a[1] - P02[1]) * .14], RD, 5, .15 + k * .1)).join('') + RING(P02, 46, WH, 3, .1) };
  // kamera 14-atap-dan-tiang: kepala tiang pojok + 10 lampu atap tengah lengkung (proyeksi Blender)
  const TH14 = [996, 512], ROW14 = [[78, 1023], [184, 1012], [288, 1001], [393, 990], [496, 980], [599, 969], [700, 959], [800, 948], [899, 938], [1001, 929]];
  const MID14 = [563, 1443];
  const ROWLINE = (col, at) => `<path class="dw" data-at="${at}" d="M${ROW14.map(p => p.join(' ')).join(' L')}" stroke="${col}" stroke-width="4" fill="none"/>`;
  DIA[8] = { track: true, svg: ROWLINE(BL, .2) + ROW14.map((p, k) => DOT(p, WH, .22 + k * .012)).join('') + RING(TH14, 58, RD, 5, .76) + DOT(TH14, RD, .76) };
  DIA[9] = { track: true, svg: RING(TH14, 58, RD, 5, .08) +
      [[-150, 0], [0, 0], [150, 0]].map(([dx], k) => AR(TH14, [MID14[0] + dx, MID14[1] - 140], RD, 5, .41 + k * .04)).join('') +
      ROWLINE(WH, .59) + ROW14.map((p, k) => DOT(p, RD, .61 + k * .01)).join('') };
  DIA[10] = { track: true, svg: DT.map((p, k) => DOT(p, RD, .1 + k * .06)).join('') };

  // label diagram (kanvas): ketik per huruf. c: '' putih, 'r' merah, 'o' outline. track: ikut kamera.
  const LBL = [
    { s: 0, x: 420, y: 1050, t: 'kepala lampu', at: .15, track: true },
    { s: 0, x: 812, y: 1300, t: '? m', c: 'r', at: .24, track: true },
    { s: 1, x: 830, y: 609, t: 'T1', at: .2, track: true }, { s: 1, x: 242, y: 532, t: 'T2', at: .28, track: true }, { s: 1, x: 826, y: 859, t: 'T3', at: .36, track: true },
    { s: 1, x: 80, y: 1350, t: '4 tiang · 4 pojok', c: 'o', at: .45 },
    { s: 2, x: 110, y: 1200, t: 'sejajar mata', c: 'r', at: .43, track: true },
    { s: 2, x: 110, y: 1270, t: 'sundul bola → tatap lampu', c: 'o', at: .66, track: true },
    { s: 3, x: 110, y: 1170, t: 'titik tengah', at: .77, track: true },
    { s: 3, x: 560, y: 740, t: 'UEFA 2023', c: 'o', at: .24, track: true },
    { s: 3, x: 470, y: 1100, t: 'θ ≥ 25°', c: 'r', at: .57, track: true },
    { s: 4, x: 300, y: 1128, t: '± 107 m', at: .31, track: true },
    { s: 4, x: 740, y: 920, t: '± 50 m', c: 'r', at: .88, track: true },
    { s: 4, x: 80, y: 1400, t: 'hitungan kasar dari model, bukan data resmi', c: 'o', at: .03 },
    { s: 5, x: 700, y: 975, t: '45°', at: .42 }, { s: 5, x: 830, y: 1135, t: '25°', c: 'r', at: .74 },
    { s: 5, x: 300, y: 1380, t: 'zona pasang 25°–45°', c: 'o', at: .76 },
    { s: 6, x: 560, y: 1375, t: 'garis gawang', at: .45, track: true },
    { s: 6, x: 120, y: 1215, t: '± 15°', c: 'r', at: .25, track: true },
    { s: 7, x: 80, y: 1370, t: '≥ 2.000 lux', c: 'r', at: .86 }, { s: 7, x: 330, y: 1370, t: 'UEFA Elite A · siaran TV', c: 'o', at: .72 },
    { s: 8, x: 300, y: 900, t: 'lampu atap', at: .19, track: true },
    { s: 8, x: 80, y: 1330, t: 'beratap penuh → cincin atap', c: 'o', at: .38 },
    { s: 8, x: 80, y: 1400, t: 'terbuka → tiang', c: 'o', at: .71 },
    { s: 8, x: 690, y: 620, t: 'tiang', c: 'r', at: .76, track: true },
    { s: 9, x: 420, y: 610, t: 'tiang: 4 titik, tinggi', c: 'r', at: .08, track: true },
    { s: 9, x: 160, y: 900, t: 'atap: berderet, lebih rendah', c: 'r', at: .59, track: true },
    { s: 9, x: 80, y: 1390, t: 'ilustrasi: satu jenis lampu dimatikan', c: 'o', at: .02, until: .91 },
    { s: 9, x: 80, y: 1390, t: 'Maguwoharjo: keduanya menyala', c: 'o', at: .93 },
    { s: 10, x: 288, y: 560, t: '?', c: 'r', at: .2, track: true }, { s: 10, x: 872, y: 887, t: '?', c: 'r', at: .28, track: true },
    { s: 10, x: 80, y: 1140, t: 'tulis di komentar', c: 'r', at: .45 }, { s: 10, x: 420, y: 1140, t: 'share ke teman nobar', c: 'o', at: .59 },
  ];
  const SFX = [
    ...SCENES.slice(1).map(s => ({ t: s.t0 - .3, file: 'sfx_whoosh.wav', vol: 0.15 })),
    ...LBL.filter(l => l.c === 'r').map(l => { const S = SCENES[l.s]; return { t: +(S.t0 + (S.t1 - S.t0) * l.at + .2).toFixed(2), file: 'sfx_click.wav', vol: 0.14 }; }),
  ];
  /* =================== akhir bagian EDIT =================== */

  const AUDIO_ENV = /*ENV*/[]/*ENV*/;
  const FPS = 30;
  const tl = gsap.timeline({ paused: true });
  tl.fromTo('.hdr', { y: -40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: 'power3.out' }, 0.05);
  tl.to({}, { duration: 0.01 }, DURATION);

  const cl = x => Math.max(0, Math.min(1, x)), eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const stageW = document.getElementById('stage');
  // ---------- plate + sekuens ----------
  const NSEQ = 72, SEQ_FPS = 12, SEQ = {};
  DEF.forEach(d => { if (d.anim && !SEQ[d.anim]) SEQ[d.anim] = [...Array(NSEQ)].map((_, k) => { const im = new Image(); im.src = `plates/anim/${d.anim}/${String(k).padStart(3, '0')}.jpg`; return im; }); });
  const platesEl = document.getElementById('plates');
  const PL = SCENES.map(s => { const d = document.createElement('div'); d.className = 'plate';
    d.innerHTML = `<img src="plates/${s.plate}.jpg" alt="">` + (s.iso || []).map(([p]) => `<img class="iso" src="plates/${p}.jpg" alt="">`).join('') +
      (s.anim ? '<canvas width="1296" height="2304"></canvas>' : '');
    platesEl.appendChild(d); const cv = d.querySelector('canvas');
    return { el: d, cv, g: cv && cv.getContext('2d'), k: -1, iso: [...d.querySelectorAll('img.iso')].map((e, n) => ({ e, at: s.iso[n][1] })) }; });
  function camAt(kind, u, t) {
    const b = Math.sin(t * .7) * 5;
    switch (kind) {
      case 'push': return { s: 1.0 + .06 * eio(u), x: 0, y: b };
      case 'pull': return { s: 1.08 - .08 * eo(u), x: 0, y: b };
      case 'panL': return { s: 1.03, x: 36 - 72 * u, y: b };
      case 'panR': return { s: 1.03, x: -36 + 72 * u, y: b };
    }
    return { s: 1, x: 0, y: 0 };
  }
  const mapPt = (c, p) => [540 + c.x + (p[0] - 540) * c.s, 960 + c.y + (p[1] - 960) * c.s];

  // ---------- diagram ----------
  const dia = document.getElementById('dia'), dfix = document.getElementById('dfix');
  const DG = DIA.map((D, i) => { const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); g.innerHTML = D.svg; (D.track ? dia : dfix).appendChild(g);
    const items = [...g.querySelectorAll('.dw,.fd')].map(e => ({ e, at: +e.dataset.at, draw: e.classList.contains('dw'), len: e.classList.contains('dw') ? e.getTotalLength() : 0 }));
    items.forEach(it => { if (it.draw) it.e.style.strokeDasharray = it.len.toFixed(1); });
    return { g, items }; });

  // ---------- teks ----------
  const copyEl = document.getElementById('copy');
  const LN = LINES.map((L, n) => { const el = document.createElement('div'); el.className = L.cls; el.style.top = L.top + 'px';
    if (L.size) el.style.fontSize = L.size + 'px';
    if (L.cls === 'ln') {
      const txt = L.text.replace(/\[([^\]]+)\]/g, (_, w) => '[' + w.replace(/ /g, '\u00a0') + ']');
      el.innerHTML = txt.split(' ').map(w => /^\[.*\]$/.test(w) ? `<span class="ac">${w.slice(1, -1)}</span>` : `<span>${w}</span>`).join('');
    } else el.textContent = L.text;
    copyEl.appendChild(el); return { L, el, words: L.cls === 'ln' ? [...el.querySelectorAll('span')] : [el], dir: n % 4 < 2 ? 1 : -1 }; });
  const LB = LBL.map(B => { const el = document.createElement('div'); el.className = 'lbl ' + (B.c || ''); copyEl.appendChild(el); return { B, el }; });
  const span = (s, at, until) => { const S = SCENES[s], d = S.t1 - S.t0, last = s === SCENES.length - 1;
    return { a: S.t0 + (at || 0) * d + .2, b: until ? S.t0 + until * d : (last ? DURATION + 9 : S.t1 - .35) }; };

  // ---------- transisi sel grid ----------
  const cellsEl = document.getElementById('cells'), CW = 60, NX = 18, NY = 32;
  const CELLS = []; for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) { const c = document.createElement('i'); c.style.left = x * CW + 'px'; c.style.top = y * CW + 'px'; cellsEl.appendChild(c); CELLS.push({ c, d: (x + y * .45) / (NX + NY * .45) * .22 }); }

  const veilT = document.getElementById('veilT'), veilB = document.getElementById('veilB'), grid = document.getElementById('grid');
  function sceneAt(t) { let i = 0; SCENES.forEach((s, j) => { if (t >= s.t0) i = j; }); return i; }
  function renderWorld(t) {
    const si = sceneAt(t), S = SCENES[si], d = S.t1 - S.t0, u = cl((t - S.t0) / d);
    stageW.classList.toggle('ukur', !!S.ukur);
    const c = camAt(S.cam, u, t);
    PL.forEach((P, i) => {
      const on = i === si; P.el.style.display = on ? 'block' : 'none';
      P.el.style.transform = `translate(${c.x.toFixed(2)}px,${c.y.toFixed(2)}px) scale(${c.s.toFixed(4)})`;
      P.el.style.filter = i === 0 ? `brightness(${eo(cl(t / .5)).toFixed(3)})` : 'none';
      P.iso.forEach(({ e, at }) => { const S2 = SCENES[i], a = S2.t0 + at * (S2.t1 - S2.t0);   // crossfade 0,5 dtk tepat di kata VO
        e.style.opacity = (on ? eio(cl((t - a) / .5)) : 0).toFixed(3); });
      if (on && P.cv) { const k = Math.floor(Math.max(0, t - S.t0) * SEQ_FPS) % NSEQ, im = SEQ[S.anim][k];
        if (k !== P.k && im.complete && im.naturalWidth) { P.g.drawImage(im, 0, 0, 1296, 2304); P.k = k; } }
    });
    const tr = `translate(${c.x.toFixed(2)}px,${c.y.toFixed(2)}px) scale(${c.s.toFixed(4)})`;
    dia.style.transform = tr;
    // veil + grid
    const fin = eo(cl((t - S.t0) / .4));
    veilT.style.opacity = (S.veil === 'top' ? fin : 0).toFixed(3); veilB.style.opacity = (S.veil === 'bot' ? fin : 0).toFixed(3);
    grid.style.opacity = (S.ukur ? .9 * fin : 0).toFixed(3);
    grid.style.backgroundPosition = `${(si * 60 + c.x).toFixed(1)}px ${(si * 30 + c.y).toFixed(1)}px`;
    // diagram
    DG.forEach(({ g, items }, i) => { const on = i === si; g.style.display = on ? 'inline' : 'none';
      items.forEach(it => { const a = S.t0 + it.at * d + .2, q = on ? eio(cl((t - a) / .6)) : 0, x = on ? cl((t - (S.t1 - .35)) / .3) : 0;
        if (it.draw) { it.e.style.strokeDashoffset = (it.len * (1 - q)).toFixed(1); it.e.style.opacity = (1 - x).toFixed(3); }
        else it.e.style.opacity = (q * (1 - x) * (it.e.classList.contains('glare') ? .85 + .15 * Math.sin(t * 3.1) : 1)).toFixed(3); }); });
    // label
    LB.forEach(({ B, el }) => { const { a, b } = span(B.s, B.at, B.until), on = B.s === si && t >= a - .01 && t <= b + .32;
      el.style.display = on ? 'block' : 'none'; if (!on) { el.textContent = ''; return; }
      const p = B.track ? mapPt(c, [B.x, B.y]) : [B.x, B.y], n = Math.min(B.t.length, Math.floor((t - a) * 32) + 1), x = cl((t - b) / .3);
      el.textContent = [...B.t].slice(0, n).join('');
      el.style.left = (p[0] - 80).toFixed(1) + 'px'; el.style.top = (p[1] - 180).toFixed(1) + 'px';
      el.style.opacity = (1 - x).toFixed(3); el.style.transform = `scaleX(${eo(cl((t - a) / .2)).toFixed(4)})`; });
    // teks
    LN.forEach(({ L, el, words, dir }) => { const { a, b } = span(L.s, L.at, L.until), on = t >= a - .01 && t <= b + .32;
      el.style.display = on ? 'block' : 'none';
      words.forEach((w, n) => { const q = eo(cl((t - a - n * .07) / .45)), x = cl((t - b) / .3);
        let tr2, op = q * (1 - x), bl = (1 - q) * 10;
        if (L.fx === 'push') tr2 = `translateY(${(-x * 24).toFixed(2)}px) scale(${(1 + .3 * (1 - q)).toFixed(4)})`;
        else if (L.fx === 'side') tr2 = `translate(${(80 * dir * (1 - q)).toFixed(2)}px,${(-x * 24).toFixed(2)}px)`;
        else if (L.fx === 'type') { const on2 = t >= a + n * .12; tr2 = `translateY(${(-x * 20).toFixed(2)}px)`; op = (on2 ? 1 : 0) * (1 - x); bl = 0; }
        else tr2 = `translateY(${(14 * (1 - q) - x * 20).toFixed(2)}px)`;
        w.style.transform = tr2; w.style.transformOrigin = '0 100%'; w.style.opacity = op.toFixed(3); w.style.filter = `blur(${bl.toFixed(2)}px)`; }); });
    // transisi sel
    let near = -1; SCENES.forEach((s2, j) => { if (j && Math.abs(t - s2.t0) < .5) near = j; });
    cellsEl.style.display = near > 0 ? 'block' : 'none';
    if (near > 0) { const T = SCENES[near].t0;
      CELLS.forEach(({ c: e, d: dd }) => { const v = t < T ? cl((t - (T - .34) - dd) / .12) : 1 - cl((t - T - dd) / .12);
        e.style.transform = `scale(${v.toFixed(3)})`; e.style.opacity = v > 0 ? '1' : '0'; }); }
  }
  const imgsReady = Promise.all([...document.querySelectorAll('#plates img, #copy img')].concat(...Object.values(SEQ)).map(i => i.decode().catch(() => {})));

