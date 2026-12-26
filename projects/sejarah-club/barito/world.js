  /* ===================== EDIT DI SINI ===================== */
  // Dunia "Tangga Kasta": Mewah gelap + kliping arsip (gaya seri Kisah Klub). Pelat = render Blender blender/stadion17mei.py.
  // Tahap 2: t0/t1 diestimasi dari jumlah kata VO (2,5 kata/dtk + jeda 0,4). Tahap 3: isi BND dengan batas VO asli.
  const PARA = [
    'Tahun dua ribu delapan, klub ini main di Divisi Dua. Empat tahun kemudian, mereka juara dan naik ke kasta tertinggi. Kisah Klub nomor dua puluh satu, Barito Putera.',
    'Barito Putera lahir di Banjarmasin, dua puluh satu April seribu sembilan ratus delapan puluh delapan. Pendirinya pengusaha Kalimantan Selatan, Haji Abdussamad Sulaiman, akrab disapa Haji Leman.',
    'Banjarmasin ada di Kalimantan Selatan, di pertemuan dua sungai besar, Barito dan Martapura. Dari sungai terbesarnya, Barito, klub ini dapat nama.',
    'Julukannya kota seribu sungai, berdiri sejak seribu lima ratus dua puluh enam. Hidup warganya dekat dengan air, dari pasar terapung sampai klotok yang bersandar di depan Menara Pandang.',
    'Klubnya dijuluki Laskar Antasari. Di jersey lamanya ada badge bulat bertulis pe es Barito Putera. Logo sekarang memuat angka delapan delapan, tahun kelahirannya, dan sebuah bola.',
    'Musim pertama di Galatama, mereka di urutan delapan belas. Empat tahun kemudian, peringkat tiga.',
    'Di Liga Indonesia pertama, Barito tembus semifinal. Lawannya Persib, di Senayan. Kalah nol satu.',
    'Lalu mereka jatuh. Dua ribu tiga turun ke Divisi Satu. Setahun kemudian turun lagi, ke Divisi Dua.',
    'Yang membangkitkan mereka orang dalam sendiri. Salahudin, dulu pemain Barito, lalu jadi pelatihnya.',
    'Dua ribu sembilan juara Divisi Dua. Lalu delapan Juli dua ribu dua belas, di Manahan Solo, Barito menang dua satu atas Persita. Juara Divisi Utama.',
    'Mulai dua ribu tiga belas mereka di kasta tertinggi. Rumahnya Stadion tujuh belas Mei, dibangun seribu sembilan ratus tujuh puluh empat, dua belas ribu kursi.',
    'Dua ribu lima belas, Haji Leman, sang pendiri, wafat.',
    'Musim dua ribu dua puluh empat dua puluh lima, Barito finis ketujuh belas dan turun kasta. Musim lalu cuma kalah empat kali dari dua puluh tujuh laga, tetap gagal naik. Kurang tiga poin.',
    'Di skuad sekarang ada Bagus Kahfi. Top skor Piala A Ef Ef U enam belas dua ribu delapan belas, lalu dikontrak klub Belanda, Ef Ce Utrecht. Sejak dua ribu dua puluh tiga, dia main untuk Barito.',
    'Per dua puluh Desember, Barito peringkat dua Grup Timur, empat poin di bawah Kendal Tornado. Menurut kamu, skuad ini mampu bawa Laskar Antasari balik ke kasta tertinggi? Tulis di komentar, dan follow buat kisah klub berikutnya.',
  ];
  const DEF = [
    { id: 's01', plate: '08-udara-ref-siang', cam: 'push', rama: { pos: 'kanan', size: 380, pose: 'shocked', look: -1 } },
    { id: 's02', plate: '01-drone-malam', cam: 'down', rama: { pos: 'kiri', size: 380, pose: 'present', look: 1 } },
    { id: 's03', map: true, cam: 'none', rama: { pos: 'kanan', size: 320, pose: 'point', look: -1 } },
    { id: 's04', plate: '01-drone-siang', cam: 'panL', dim: .45, rama: { pos: 'kiri', size: 340, pose: 'present-2', look: 1 } },
    { id: 's05', plate: '03-tribun-utama-malam', cam: 'push', dim: .55, rama: { pos: 'kanan', size: 340, pose: 'point', look: -1 } },
    { id: 's06', plate: '02-sudut-atas-siang', cam: 'panR', rama: { pos: 'kiri', size: 360, pose: 'point', look: 1 } },
    { id: 's07', plate: '02-sudut-atas-malam', cam: 'pull', rama: { pos: 'kanan', size: 380, pose: 'sad', look: -1 } },
    { id: 's08', plate: '06-top-down-malam', cam: 'tiltU', dim: .3, rama: { pos: 'kiri', size: 380, pose: 'facepalm', look: 1 } },
    { id: 's09', plate: '09-bangku-malam', cam: 'push', rama: { pos: 'kanan', size: 360, pose: 'arms-crossed', look: -1 } },
    { id: 's10', plate: '04-aksi-malam', cam: 'push', rama: { pos: 'tengah', size: 420, pose: 'cheer' } },
    { id: 's11', plate: '01-drone-siang', cam: 'down', rama: { pos: 'kiri', size: 380, pose: 'present', look: 1 } },
    { id: 's12', plate: '07-balik-gawang-malam', cam: 'push', dim: .45, rama: { pos: 'sembunyi' } },
    { id: 's13', plate: '05-tele-pemain-siang', cam: 'panL', rama: { pos: 'kanan', size: 380, pose: 'facepalm', look: -1 } },
    { id: 's14', plate: '04-aksi-siang', cam: 'push', rama: { pos: 'kiri', size: 360, pose: 'point', look: 1 } },
    { id: 's15', plate: '08-udara-ref-malam', cam: 'pull', rama: { pos: 'tengah', size: 500, pose: 'point-down' } },
  ];
  const EST = (() => { const b = [0]; PARA.forEach(p => b.push(+(b[b.length - 1] + p.split(/\s+/).length / 2.5 + .4).toFixed(2))); return b; })();
  const BND0 = /*BND*/[0, 11.5, 25.61, 36.42, 49.21, 62.06, 69.27, 76.66, 83.83, 91.17, 101.94, 112.34, 116.53, 129.75, 143.12, 158.6]/*BND*/;
  const BND = BND0.length ? BND0 : EST;
  const SCENES = DEF.map((d, i) => ({ ...d, t0: BND[i], t1: BND[i + 1] }));
  const DURATION = SCENES[SCENES.length - 1].t1;

  // teks per scene (koordinat di dalam #safe). [kata] = kuning miring. at/until = pecahan durasi scene.
  const LINES = [
    { s: 0, cls: 'kick', top: 150, text: 'KISAH KLUB #21 · BARITO PUTERA' },
    { s: 0, cls: 'ln', top: 196, size: 84, width: 820, text: 'Dari [Divisi Dua] ke kasta tertinggi' },
    { s: 0, cls: 'sub', top: 420, text: 'cuma 4 tahun', at: .45 },
    { s: 1, cls: 'kick', top: 150, text: 'BANJARMASIN · KALIMANTAN SELATAN' },
    { s: 1, cls: 'ln', top: 196, size: 110, text: 'Lahir [1988]' },
    { s: 2, cls: 'kick', top: 150, text: 'LETAK BANJARMASIN' },
    { s: 2, cls: 'ln', top: 196, size: 80, width: 820, text: 'Pertemuan [dua sungai]' },
    { s: 3, cls: 'kick', top: 150, text: 'KOTA SERIBU SUNGAI' },
    { s: 3, cls: 'ln', top: 196, size: 96, text: 'Berdiri [1526]' },
    { s: 4, cls: 'kick', top: 150, text: 'LOGO BARITO PUTERA' },
    { s: 4, cls: 'ln', top: 196, size: 92, width: 820, text: 'Laskar [Antasari]' },
    { s: 5, cls: 'kick', top: 150, text: 'GALATAMA' },
    { s: 5, cls: 'ln', top: 196, size: 150, text: '[18] → [3]', at: .1 },
    { s: 5, cls: 'sub', top: 420, text: '1988: urutan 18 · 1992: peringkat 3', at: .4 },
    { s: 6, cls: 'kick', top: 150, text: 'LIGA INDONESIA I · 1994-95' },
    { s: 6, cls: 'ln', top: 196, size: 88, width: 820, text: 'Semifinal di [Senayan]' },
    { s: 7, cls: 'kick', top: 150, text: 'TERJUN BEBAS' },
    { s: 7, cls: 'ln', top: 196, size: 96, text: 'Turun [dua kali]' },
    { s: 8, cls: 'kick', top: 150, text: 'DARI DALAM SENDIRI' },
    { s: 8, cls: 'ln', top: 196, size: 110, text: '[Salahudin]', at: .25 },
    { s: 8, cls: 'sub', top: 360, text: 'pemain Barito 1990–1999 · pelatih 2007–2015', at: .5 },
    { s: 9, cls: 'kick', top: 150, text: 'MALAM DI MANAHAN, SOLO' },
    { s: 9, cls: 'ln', top: 196, size: 86, width: 820, text: 'Juara [Divisi Utama]', at: .3 },
    { s: 10, cls: 'kick', top: 150, text: 'STADION 17 MEI · BANJARMASIN' },
    { s: 10, cls: 'ln', top: 196, size: 96, text: 'Dibangun [1974]', at: .35 },
    { s: 10, cls: 'sub', top: 330, text: '12.000 kursi · kasta tertinggi sejak 2013', at: .5 },
    { s: 11, cls: 'ln', top: 196, size: 120, text: '[2015]' },
    { s: 11, cls: 'sub', top: 360, text: 'Haji Leman, sang pendiri, wafat', at: .3 },
    { s: 12, cls: 'kick', top: 150, text: 'LIGA 1 2024-25 · PERINGKAT 17' },
    { s: 12, cls: 'ln', top: 196, size: 96, text: 'Turun [kasta]' },
    { s: 13, cls: 'kick', top: 150, text: 'WONDERKID · BAGUS KAHFI' },
    { s: 13, cls: 'ln', top: 196, size: 84, width: 820, text: 'Utrecht → [Barito]', at: .62 },
    { s: 13, cls: 'sub', top: 780, width: 380, text: 'di Barito sejak 2023', at: .78 },
    { s: 14, cls: 'kick', top: 150, text: 'CHAMPIONSHIP 2026-27 · GRUP TIMUR' },
    { s: 14, cls: 'ln', top: 196, size: 80, width: 840, text: 'Skuad ini mampu [promosi?]', at: .3 },
    { s: 14, cls: 'sub', top: 1050, width: 840, text: 'tulis di komentar · follow buat kisah klub berikutnya', at: .72 },
  ];
  // kliping arsip & stempel (html di dalam #safe). fly = arah terbang (-1 kiri, 1 kanan), rot = sudut mendarat.
  const CLIP = [
    { s: 1, top: 380, left: 380, stamp: true, rot: -8, at: .12, html: '<div class="stamp"><small>BERDIRI</small>21·04·1988</div>' },
    { s: 1, top: 640, left: 20, rot: -3, fly: -1, at: .55, html: '<div class="clip" style="width:600px"><i class="tape"></i><h3>Haji Leman</h3><p>H. Abdussamad Sulaiman HB · pendiri</p></div>' },
    { s: 3, top: 360, left: 0, rot: -3, fly: -1, at: .3, html: '<div class="clip photo" style="width:480px"><i class="tape"></i><img src="assets/foto/pasar-terapung.png" alt=""><p>Pasar terapung, Kalimantan Selatan</p></div>' },
    { s: 3, top: 500, left: 470, rot: 3, fly: 1, at: .62, html: '<div class="clip photo" style="width:340px"><i class="tape"></i><img src="assets/foto/menara-pandang.png" alt=""><p>Menara Pandang · Sungai Martapura</p></div>' },
    { s: 6, top: 560, left: 60, rot: -2, fly: -1, at: .55, html: '<div class="clip" style="width:580px"><i class="tape"></i><h3>Barito 0–1 Persib</h3><p>semifinal Liga Indonesia I · Senayan, Jakarta</p></div>' },
    { s: 9, top: 380, left: 0, stamp: true, rot: -6, at: .5, html: '<div class="stamp"><small>FINAL · 2–1 PERSITA</small>08·07·2012</div>' },
    { s: 9, top: 560, left: 230, rot: 3, fly: 1, at: .62, html: '<div class="clip photo" style="width:600px"><i class="tape"></i><img src="assets/foto/juara-divisi-utama-2012.png" alt=""><p>Barito Putera juara Divisi Utama 2011-12, Stadion Manahan<br>Foto: ANTARA FOTO</p></div>' },
    { s: 12, top: 380, left: 0, rot: -2, fly: -1, at: .5, html: '<div class="clip" style="width:420px"><i class="tape"></i><h3>Championship 2025-26</h3><p>kalah 4 dari 27 laga<br>peringkat 3 · kurang 3 poin</p></div>' },
    { s: 13, top: 360, left: 420, rot: 3, fly: 1, at: .08, html: '<div class="clip photo" style="width:400px"><i class="tape"></i><img src="assets/foto/bagus-kahfi-utrecht.png" alt=""><p>Bagus Kahfi berseragam FC Utrecht</p></div>' },
    { s: 13, top: 420, left: 0, stamp: true, rot: -7, at: .3, html: '<div class="stamp"><small>PIALA AFF U-16 2018</small>TOP SKOR</div>' },
    { s: 14, top: 400, left: 0, rot: -2, fly: -1, at: .05, html: '<div class="clip photo" style="width:560px"><i class="tape"></i><img src="assets/foto/skuad-2026.png" alt=""><p>Skuad Barito Putera · Pegadaian Championship<br>Foto: PS Barito Putera</p></div>' },
    { s: 14, top: 840, left: 330, rot: 3, fly: 1, at: .1, html: '<div class="clip" style="width:500px"><i class="tape"></i><h3>Kendal 31 · Barito 27</h3><p>Grup Timur per 20 Des 2026 · 14 laga</p></div>' },
  ];
  const SFX = [
    ...SCENES.slice(1).filter(s => s.id !== 's12').map(s => ({ t: s.t0, file: 'sfx_whoosh.wav', vol: 0.14 })),
    ...CLIP.filter(c => c.stamp).map(c => ({ t: SCENES[c.s].t0 + (SCENES[c.s].t1 - SCENES[c.s].t0) * c.at + .2, file: 'sfx_pop.wav', vol: 0.15 })),
    { t: SCENES[9].t0 + (SCENES[9].t1 - SCENES[9].t0) * .38, file: 'sfx_success.wav', vol: 0.14 },
    { t: SCENES[7].t0 + (SCENES[7].t1 - SCENES[7].t0) * .32, file: 'sfx_glitch.wav', vol: 0.12 },
    { t: SCENES[12].t0 + (SCENES[12].t1 - SCENES[12].t0) * .32, file: 'sfx_glitch.wav', vol: 0.12 },
  ];
  /* =================== akhir bagian EDIT =================== */

  const AUDIO_ENV = /*ENV*/[]/*ENV*/;
  const FPS = 30;
  const tl = gsap.timeline({ paused: true });
  tl.fromTo('.hdr', { y: -40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: 'power3.out' }, 0.05);
  tl.to({}, { duration: 0.01 }, DURATION);

  const cl = x => Math.max(0, Math.min(1, x)), eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const hsh = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
  const sceneAt = t => { let i = 0; SCENES.forEach((s, j) => { if (t >= s.t0) i = j; }); return i; };

  // ---------- peta 2D (s03): citra NASA GIBS, kotak lon 108.5–119, lat 2.2 – -4.8 ----------
  const MAPI = 2, MAPW = 4096, MAPH = 2731, geo = (lon, lat) => [(lon - 108.5) / 10.5 * MAPW, (2.2 - lat) / 7 * MAPH];
  const MP = { bjm: geo(114.59, -3.32), mtp: geo(114.85, -3.41), laut: geo(113.2, -4.3), kal: geo(115.4, -2.4), brt: geo(114.82, -1.9) };
  // jalur sungai: perkiraan dari kota-kota yang dilewati (Muara Teweh, Buntok, Marabahan, muara; Martapura → Banjarmasin)
  const RB = [[114.89, -0.96], [114.84, -1.71], [114.78, -2.4], [114.77, -2.99], [114.62, -3.25], [114.55, -3.38]].map(p => geo(...p));
  const RM = [[114.85, -3.41], [114.74, -3.38], [114.59, -3.32]].map(p => geo(...p));
  const MAPHTML = `<div class="mapw" style="position:absolute;inset:0;background:#0A1630;overflow:hidden"><img src="assets/nasa/relief.jpg" alt="" style="position:absolute;left:0;top:0;width:${MAPW}px;height:${MAPH}px;transform-origin:0 0;filter:saturate(.8) brightness(.85)">
    <svg viewBox="0 0 1296 2304" style="position:absolute;inset:0;width:1296px;height:2304px"><polyline class="rb" fill="none" stroke="#7FC4FF" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1"/>
    <polyline class="rm" fill="none" stroke="#7FC4FF" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1"/>
    <circle class="mlr" r="30" fill="none" stroke="#F5C518" stroke-width="5"/><circle class="ml" r="17" fill="#F5C518"/></svg></div>`;
  // ---------- pelat Blender + kamera virtual ----------
  const platesEl = document.getElementById('plates');
  // pemain bergerak: sekuens Blender 12 fps, loop 6 dtk (blender/anim-pemain.py → plates/anim/<pelat>/000–071.jpg)
  const ANIM = { '02-sudut-atas-siang': 1, '02-sudut-atas-malam': 1, '04-aksi-malam': 1, '07-balik-gawang-malam': 1, '05-tele-pemain-siang': 1, '04-aksi-siang': 1 };
  const SEQN = 72, SEQF = 12, SEQ = {};
  const PL = SCENES.map(s => { const d = document.createElement('div'); d.className = 'plate';
    const an = !s.map && ANIM[s.plate];
    d.innerHTML = s.map ? MAPHTML : an ? '<canvas width="1296" height="2304" style="width:100%;height:100%;display:block"></canvas>' : `<img src="plates/${s.plate}.jpg" alt="">`;
    if (an && !SEQ[s.plate]) SEQ[s.plate] = Array.from({ length: SEQN }, (_, k) => { const im = new Image(); im.src = `plates/anim/${s.plate}/${String(k).padStart(3, '0')}.jpg`; return im; });
    platesEl.appendChild(d); return { el: d, cv: an ? d.querySelector('canvas').getContext('2d') : null, seq: an ? SEQ[s.plate] : null, k: -1 }; });
  function camAt(kind, u, t) {
    const b = Math.sin(t * .6) * 5, br = 1 + .006 * Math.sin(t * .9);   // kamera bernapas
    switch (kind) {
      case 'push': return { s: (1.02 + .1 * eio(u)) * br, x: 0, y: b };
      case 'pull': return { s: (1.16 - .14 * eo(u)) * br, x: 0, y: b };
      case 'down': return { s: (1.12 - .08 * u) * br, x: 0, y: -70 + 110 * eio(u) };
      case 'panL': return { s: 1.08 * br, x: 46 - 92 * u, y: b };
      case 'panR': return { s: 1.08 * br, x: -46 + 92 * u, y: b };
      case 'tiltU': return { s: 1.08 * br, x: 0, y: 60 - 120 * u };
    }
    return { s: 1, x: 0, y: 0 };
  }
  // transisi: sapuan bertepi tangga (tanda tangan "tangga kasta"), dari kanan bawah ke kiri atas
  const TW = 180, TH = 320, TN = Math.hypot(TW, TH), NX = TH / TN, NY = TW / TN, IRIS = .75;
  const stairPts = (d, cx, cy) => { const px = cx + NX * d, py = cy + NY * d, P = [];
    for (let i = -9; i <= 9; i++) { P.push([px + i * TW, py - i * TH]); P.push([px + (i + 1) * TW, py - i * TH]); } return P; };
  const irisPath = document.querySelector('#iris path');

  // ---------- teks: kata naik dari buram, spasi huruf mengendap ----------
  const copyEl = document.getElementById('copy');
  const LN = LINES.map(L => { const el = document.createElement('div'); el.className = L.cls; el.style.top = L.top + 'px';
    if (L.size) el.style.fontSize = L.size + 'px'; if (L.width) el.style.width = L.width + 'px';
    const txt = L.text.replace(/\[([^\]]+)\]/g, (_, w) => '[' + w.replace(/ /g, '\u00a0') + ']');
    el.innerHTML = txt.split(' ').map(w => /^\[.*\]$/.test(w) ? `<span class="ac">${w.slice(1, -1)}</span>` : `<span>${w}</span>`).join(' ');
    copyEl.appendChild(el); return { L, el, words: [...el.querySelectorAll('span')] }; });
  const CL = CLIP.map(C => { const el = document.createElement('div'); el.className = 'cl'; el.style.top = C.top + 'px'; el.style.left = C.left + 'px';
    el.innerHTML = C.html; copyEl.appendChild(el); return { C, el }; });
  const mk = (css, html) => { const e = document.createElement('div'); e.style.cssText = 'position:absolute;display:none;white-space:nowrap;' + css; e.innerHTML = html || ''; copyEl.appendChild(e); return e; };
  const LAB = 'font:600 30px/1 \'Instrument Sans\',sans-serif;color:#F3EEE3;text-shadow:0 2px 10px rgba(0,0,0,.9);';
  const ML = { bjm: mk(LAB + 'color:#F5C518;font-size:36px', 'Banjarmasin'), brt: mk(LAB + 'color:#BFE2FF;font-style:italic', 'Sungai Barito'),
    mtp: mk(LAB + 'color:#BFE2FF;font-style:italic;font-size:26px', 'Sungai Martapura'),
    kal: mk('font:600 26px/1 \'Instrument Sans\',sans-serif;letter-spacing:.2em;color:#F3EEE3;text-shadow:0 2px 10px rgba(0,0,0,.9)', 'KALIMANTAN SELATAN'),
    laut: mk('font:italic 500 40px/1 \'Newsreader\',serif;letter-spacing:.22em;color:rgba(214,228,255,.92);text-shadow:0 2px 10px rgba(0,0,0,.8)', 'LAUT JAWA') };
  const mapEl = PL[MAPI].el, mapImg = mapEl.querySelector('img'), mDot = { l: mapEl.querySelector('.ml'), lr: mapEl.querySelector('.mlr') };
  const mRB = mapEl.querySelector('.rb'), mRM = mapEl.querySelector('.rm');
  // logo (s05): badge lama + logo sekarang, lalu logo sekarang membesar dengan penunjuk elemen
  const LOGI = 4;
  const LCARD = [['e1-patch-barito-pacific', 'badge lama di jersey'], ['logo-sekarang-a', 'logo sekarang']].map(([f, c], i) => mk(`left:${i * 440 + 15}px;top:430px;width:400px;text-align:center;white-space:normal`,
    `<img src="assets/logo/${f}.png" alt="" style="width:300px;height:300px;object-fit:contain;display:block;margin:0 auto;filter:drop-shadow(0 10px 18px rgba(0,0,0,.5))"><div style="margin-top:14px;font:500 22px/1.3 'IBM Plex Mono',monospace;color:#F3EEE3">${c}</div>`));
  const LBX = 235, LBY = 500, LBW = 400, LBH = 403;
  const LBIG = mk(`left:${LBX}px;top:${LBY}px;width:${LBW}px;height:${LBH}px;transform-origin:50% 50%`, `<img src="assets/logo/logo-sekarang-a.png" alt="" style="width:${LBW}px;height:${LBH}px;display:block;filter:drop-shadow(0 18px 30px rgba(0,0,0,.6))">`);
  const TAG = 'font:600 26px/1 \'Instrument Sans\',sans-serif;color:#F3EEE3;background:rgba(10,22,48,.86);padding:10px 14px;border-left:4px solid #F5C518;';
  const LPIN = [{ n: '88 · tahun berdiri', f: [.3, .3], at: .64, tl: 470, tt: 410 }, { n: 'bola', f: [.72, .72], at: .74, tl: 0, tt: 960 }];
  const LSVG = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); LSVG.setAttribute('viewBox', '0 0 870 1290');
  LSVG.style.cssText = 'position:absolute;left:0;top:0;width:870px;height:1290px;display:none;overflow:visible'; copyEl.appendChild(LSVG);
  LPIN.forEach(P => { P.tag = mk(TAG + `left:${P.tl}px;top:${P.tt}px`, P.n); const px = LBX + P.f[0] * LBW, py = LBY + P.f[1] * LBH;
    const ax = P.tl ? P.tl : 150, ay = P.tt + 22; LSVG.insertAdjacentHTML('beforeend', `<line x1="${px}" y1="${py}" x2="${ax}" y2="${ay}" stroke="#F5C518" stroke-width="3" pathLength="1" stroke-dasharray="1"/><circle cx="${px}" cy="${py}" r="9" fill="#F5C518"/>`);
    P.ln = LSVG.lastChild.previousSibling; P.dot = LSVG.lastChild; });
  const span = (s, at, until) => { const S = SCENES[s], d = S.t1 - S.t0, last = s === SCENES.length - 1;
    return { a: S.t0 + (at || 0) * d + .2, b: until ? S.t0 + until * d : (last ? DURATION + 9 : S.t1 - .3) }; };

  // ---------- tangga kasta (benang merah): 4 anak tangga, token BP naik/turun ----------
  const LADY = [400, 290, 180, 70];
  const LADDER = {
    0: { left: 470, keys: [[.12, 0, 'Divisi Dua · 2008'], [.48, 3, 'Kasta tertinggi · 2013']] },
    7: { left: 470, keys: [[.05, 3, 'Kasta tertinggi'], [.3, 1, '2003 · Divisi Satu'], [.62, 0, '2004 · Divisi Dua']] },
    9: { left: 470, until: .56, keys: [[.02, 0, 'Divisi Dua'], [.14, 1, '2009 · juara Divisi Dua'], [.34, 3, '2012 · juara Divisi Utama']] },
    12: { left: 470, keys: [[.05, 3, 'Liga 1 · peringkat 17'], [.3, 2, '2025-26 · Championship'], [.62, 2, 'kurang 3 poin']] },
  };
  const LAD = Object.entries(LADDER).map(([s, D]) => {
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); g.setAttribute('viewBox', '0 0 400 500');
    g.style.cssText = `position:absolute;left:${D.left}px;top:560px;width:400px;height:500px;overflow:visible;display:none`;
    g.innerHTML = LADY.map((y, i) => `<rect class="tr" x="${i * 100}" y="${y}" width="100" height="16" fill="rgba(243,238,227,.2)"/>`).join('') +
      `<path class="st" d="M0 470 L0 ${LADY[0]} L100 ${LADY[0]} L100 ${LADY[1]} L200 ${LADY[1]} L200 ${LADY[2]} L300 ${LADY[2]} L300 ${LADY[3]} L400 ${LADY[3]}" fill="none" stroke="#F5C518" stroke-width="8" pathLength="1" stroke-dasharray="1" style="filter:drop-shadow(0 0 10px rgba(245,197,24,.5))"/>` +
      `<g class="tk"><ellipse cx="0" cy="34" rx="30" ry="6" fill="rgba(0,0,0,.45)"/><image href="assets/logo/logo-sekarang-a.png" x="-38" y="-40" width="76" height="77" style="filter:drop-shadow(0 4px 8px rgba(0,0,0,.6))"/></g>`;
    copyEl.appendChild(g);
    const tag = mk('', ''); tag.className = 'ladtag'; tag.style.cssText = 'position:absolute;display:none;white-space:nowrap';
    return { s: +s, D, g, st: g.querySelector('.st'), tk: g.querySelector('.tk'), tr: [...g.querySelectorAll('.tr')], tag }; });
  function ladderAt(D, u) {
    const K = D.keys; let p = K[0][1], hop = 0, lab = K[0][2];
    for (let j = 1; j < K.length; j++) { const q = eio(cl((u - K[j][0]) / .1)); p += (K[j][1] - K[j - 1][1]) * q; hop += -46 * Math.sin(Math.PI * q); if (u >= K[j][0] + .05) lab = K[j][2]; }
    const i0 = Math.max(0, Math.min(2, Math.floor(p))), f = p - i0, y = LADY[i0] + (LADY[i0 + 1] - LADY[i0]) * f;
    return { p, x: 50 + 100 * p, y: y - 36 + hop, lab };
  }

  const tint = document.getElementById('tint'), grain = document.getElementById('grain');
  { const c = document.createElement('canvas'); c.width = c.height = 220; const g = c.getContext('2d'), im = g.createImageData(220, 220);
    for (let i = 0; i < 220 * 220; i++) { const v = hsh(i) * 255; im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; }
    g.putImageData(im, 0, 0); grain.style.backgroundImage = `url(${c.toDataURL()})`; }

  function renderWorld(t) {
    const si = sceneAt(t);
    PL.forEach((P, i) => {
      const S = SCENES[i], d = S.t1 - S.t0, u = cl((t - S.t0) / d);
      const inT = i === si && i > 0 && t - S.t0 < IRIS, prev = i === si - 1 && t - SCENES[si].t0 < IRIS;
      P.el.style.display = i === si || prev ? 'block' : 'none';
      P.el.style.zIndex = i === si ? 2 : 1;
      const c = camAt(S.cam, u, t);
      P.el.style.transform = `translate(${c.x.toFixed(2)}px,${c.y.toFixed(2)}px) scale(${c.s.toFixed(4)})`;
      let br = i === 0 ? eo(cl(t / .6)) : 1;
      if (S.dim) br *= 1 - S.dim;
      P.el.style.filter = `brightness(${br.toFixed(3)})`;
      if (P.seq && P.el.style.display === 'block') { const k = ((Math.floor((t - S.t0) * SEQF + 1e-6) % SEQN) + SEQN) % SEQN, im = P.seq[k];
        if (P.k !== k && im.complete && im.naturalWidth) { P.cv.drawImage(im, 0, 0, 1296, 2304); P.k = k; } }
      if (inT) { const q = eio(cl((t - S.t0) / IRIS)), dd = 1400 - 2800 * q;
        P.el.style.clipPath = 'polygon(' + [...stairPts(dd, 648, 1152), [6000, 6000]].map(p => `${p[0].toFixed(1)}px ${p[1].toFixed(1)}px`).join(',') + ')';
      } else P.el.style.clipPath = 'none';
    });
    // tepi kuning bergigi mengikuti sapuan
    { const S = SCENES[si], q = si ? cl((t - S.t0) / IRIS) : 1;
      irisPath.style.display = q < 1 ? 'block' : 'none';
      if (q < 1) { const dd = 1400 - 2800 * eio(q); irisPath.setAttribute('d', 'M' + stairPts(dd, 648, 1152).map(p => (p[0] - 108).toFixed(1) + ' ' + (p[1] - 192).toFixed(1)).join(' L'));
        irisPath.style.opacity = (1 - q * q).toFixed(3); } else irisPath.style.opacity = '0'; }
    // peta s03: zoom dari Kalimantan ke Banjarmasin, Sungai Barito lalu Martapura digambar
    { const S = SCENES[MAPI], d = S.t1 - S.t0, u = cl((t - S.t0) / d), on = si === MAPI || (si === MAPI + 1 && t - S.t1 < IRIS);
      const p = eio(cl(u / .42)), s0 = .33, s1 = 1.5, sc = s0 * Math.pow(s1 / s0, p), w = (sc - s0) / (s1 - s0);
      const cx = 2048 + (2376 - 2048) * w, cy = 1365 + (1850 - 1365) * w, scx = 540, scy = 960 + 190 * w;
      const pr = q => [scx + (q[0] - cx) * sc, scy + (q[1] - cy) * sc];
      mapImg.style.transform = `translate(${(108 + scx - cx * sc).toFixed(2)}px,${(192 + scy - cy * sc).toFixed(2)}px) scale(${sc.toFixed(5)})`;
      const B = pr(MP.bjm), M = pr(MP.mtp), J = pr(MP.laut), K = pr(MP.kal), R = pr(MP.brt);
      const oK = eo(cl((u - .06) / .1)) * (1 - eo(cl((u - .36) / .08))), oL = eo(cl((u - .3) / .1)), oB = eo(cl((u - .42) / .2)), oM = eo(cl((u - .64) / .12)), oJ = eo(cl((u - .8) / .08));
      const pts = A => A.map(q => { const r = pr(q); return (r[0] + 108).toFixed(1) + ',' + (r[1] + 192).toFixed(1); }).join(' ');
      mRB.setAttribute('points', pts(RB)); mRB.style.strokeDashoffset = (1 - oB).toFixed(4);
      mRM.setAttribute('points', pts(RM)); mRM.style.strokeDashoffset = (1 - oM).toFixed(4);
      const at = (e, q, o) => { e.setAttribute('cx', (q[0] + 108).toFixed(1)); e.setAttribute('cy', (q[1] + 192).toFixed(1)); e.style.opacity = o.toFixed(3); };
      at(mDot.l, B, oL); at(mDot.lr, B, oL * (.5 + .5 * Math.sin(t * 4)));
      const lab = (e, x, y, o) => { e.style.display = on && o > 0 ? 'block' : 'none'; x = Math.max(84, Math.min(x, 944 - (e.offsetWidth || 0))); y = Math.max(560, Math.min(y, 1400));
        e.style.transform = `translate(${(x - 80).toFixed(1)}px,${(y - 180).toFixed(1)}px)`; e.style.opacity = o.toFixed(3); };
      lab(ML.kal, K[0] - 160, K[1], oK); lab(ML.bjm, B[0] - 120, B[1] - 78, oL); lab(ML.brt, R[0] + 34, R[1], oB);
      lab(ML.mtp, M[0] - 40, M[1] + 36, oM); lab(ML.laut, J[0] - 200, J[1] + 80, oJ); }
    // logo s05
    { const S = SCENES[LOGI], u = cl((t - S.t0) / (S.t1 - S.t0)), on = si === LOGI, out = eo(cl((u - .5) / .05));
      LCARD.forEach((e, i) => { const q = eo(cl((u - .24 - i * .08) / .05)), o = q * (1 - out);
        e.style.display = on && o > 0 ? 'block' : 'none'; e.style.opacity = o.toFixed(3); e.style.transform = `translateY(${(30 * (1 - q) - 20 * out).toFixed(1)}px)`; });
      const qb = eo(cl((u - .53) / .07)); LBIG.style.display = on && qb > 0 ? 'block' : 'none'; LBIG.style.opacity = qb.toFixed(3); LBIG.style.transform = `scale(${(.7 + .3 * qb).toFixed(4)})`;
      LSVG.style.display = on && u > .62 ? 'block' : 'none';
      LPIN.forEach(P => { const q = eo(cl((u - P.at) / .04)); P.ln.style.strokeDashoffset = (1 - q).toFixed(3); P.dot.style.opacity = q.toFixed(3);
        P.tag.style.display = on && q > 0 ? 'block' : 'none'; P.tag.style.opacity = q.toFixed(3); P.tag.style.transform = `translateX(${((P.tl ? 1 : -1) * 20 * (1 - q)).toFixed(1)}px)`; }); }
    // tangga kasta
    LAD.forEach(Lq => { const { a, b } = span(Lq.s, 0, Lq.D.until), S = SCENES[Lq.s], u = cl((t - S.t0) / (S.t1 - S.t0));
      const vis = t >= a - .01 && t <= b + .35, x = cl((t - b) / .35), q0 = eo(cl((t - a) / .9));
      Lq.g.style.display = vis ? 'block' : 'none'; Lq.tag.style.display = vis ? 'block' : 'none';
      if (!vis) { Lq.g.style.opacity = ''; Lq.tag.style.opacity = ''; Lq.tag.style.transform = ''; Lq.tk.removeAttribute('transform'); return; }
      const o = (Math.min(1, q0 * 1.5) * (1 - x)).toFixed(3);
      Lq.g.style.opacity = o; Lq.st.style.strokeDashoffset = (1 - q0).toFixed(4);
      const P = ladderAt(Lq.D, u);
      Lq.tk.setAttribute('transform', `translate(${P.x.toFixed(1)} ${P.y.toFixed(1)}) scale(${eo(cl((t - a - .3) / .4)).toFixed(3)})`);
      Lq.tr.forEach((r, i) => r.setAttribute('fill', i <= P.p + .02 ? '#F5C518' : 'rgba(243,238,227,.2)'));
      if (Lq.tag.textContent !== P.lab) Lq.tag.textContent = P.lab;
      const w = Lq.tag.offsetWidth || 300, lx = Math.max(0, Math.min(870 - w, Lq.D.left + P.x - w / 2));
      Lq.tag.style.transform = `translate(${lx.toFixed(1)}px,${(560 + P.y - 110).toFixed(1)}px)`; Lq.tag.style.opacity = o; });
    // tint bergeser pelan + grain
    tint.style.opacity = (.62 + .1 * Math.sin(t * .35)).toFixed(3);
    tint.style.backgroundPosition = `${(50 + 18 * Math.sin(t * .21)).toFixed(1)}% 108%`;
    const k = Math.floor(t * 12); grain.style.transform = `translate(${k * 37 % 40 - 20}px,${k * 61 % 40 - 20}px)`;
    // teks
    LN.forEach(({ L, el, words }) => { const { a, b } = span(L.s, L.at, L.until);
      el.style.display = t >= a - .01 && t <= b + .35 ? 'block' : 'none';
      words.forEach((w, n) => { const q = eo(cl((t - a - n * .08) / .6)), x = cl((t - b) / .35);
        w.style.transform = `translateY(${(26 * (1 - q) - x * 18).toFixed(2)}px)`;
        w.style.letterSpacing = `${(.12 * (1 - q)).toFixed(3)}em`;
        w.style.opacity = (q * (1 - x)).toFixed(3);
        w.style.filter = `blur(${((1 - q) * 10).toFixed(2)}px)`; }); });
    // kliping terbang lalu mendarat; stempel menghantam
    CL.forEach(({ C, el }) => { const { a, b } = span(C.s, C.at, C.until), x = cl((t - b) / .35);
      el.style.display = t >= a - .01 && t <= b + .37 ? 'block' : 'none';
      if (C.stamp) { const q = cl((t - a) / .22), e = eo(q);
        el.style.transform = `rotate(${C.rot}deg) scale(${(1.9 - .9 * e).toFixed(4)})`; el.style.opacity = (Math.min(1, q * 2) * .95 * (1 - x)).toFixed(3);
      } else { const q = eo(cl((t - a) / .7));
        el.style.transform = `translate(${(C.fly * 60 * (1 - q)).toFixed(1)}px,${(-90 * (1 - q) + 20 * x).toFixed(1)}px) rotate(${(C.rot + C.fly * 14 * (1 - q)).toFixed(2)}deg) scale(${(1.12 - .12 * q).toFixed(4)})`;
        el.style.opacity = (Math.min(1, q * 1.6) * (1 - x)).toFixed(3); } });
  }
  const imgsReady = Promise.all([...document.querySelectorAll('#plates img, #copy img'), ...Object.values(SEQ).flat()].map(i => i.decode().catch(() => {})));
