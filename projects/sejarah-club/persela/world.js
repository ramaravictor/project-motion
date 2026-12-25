  /* ===================== EDIT DI SINI ===================== */
  // Dunia "Nomor Satu": Mewah gelap (opsi A) + kliping arsip (opsi B). Pelat = render Blender blender/surajaya.py.
  // Tahap 2: t0/t1 diestimasi dari jumlah kata (2,5 kata/dtk + jeda 0,4). Tahap 3 diganti dengan batas VO asli (BND).
  const PARA = [
    'Nomor punggung satu di klub ini nggak akan dipakai siapa pun lagi. Selamanya. Kisah Klub nomor dua puluh, Persela Lamongan.',
    'Persela lahir di Lamongan, delapan belas April seribu sembilan ratus enam puluh tujuh. Tapi puluhan tahun, mereka cuma berkutat di kasta bawah, Divisi Dua dan Divisi Satu.',
    'Lamongan sendiri ada di pesisir utara Jawa Timur, sekitar empat puluh sembilan kilometer di barat Surabaya. Utaranya Laut Jawa, timurnya Gresik.',
    'Julukannya Laskar Joko Tingkir, tokoh legenda yang konon menaklukkan buaya. Ada juga Lele Glagah. Konon, lele pernah menyelamatkan Surajaya, adipati pertama Lamongan. Namanya kini dipakai stadion mereka.',
    'Logonya juga punya cerita. Sejak seribu sembilan ratus enam puluh tujuh, logo Persela sudah beberapa kali berganti. Logo sekarang, dipakai sejak sekitar dua ribu sembilan, memuat bintang, keris, ikan lele, dan ikan bandeng. Lele dipilih karena bisa hidup di mana pun, meski airnya kurang bagus.',
    'Kebangkitannya dimulai dua ribu satu: juara Divisi Dua. Lalu di penghujung dua ribu tiga, lewat play-off di Stadion Manahan, Solo, Persela akhirnya naik ke kasta tertinggi. Pertama kali dalam sejarah klub.',
    'Dua ribu delapan, mereka ikut musim perdana Liga Super Indonesia. Puncaknya peringkat empat di musim dua ribu sebelas dua belas. Ditambah lima gelar Piala Gubernur Jawa Timur.',
    'Semua itu dibangun di Surajaya, stadion belasan ribu kursi, dengan suara LA Mania di tribunnya.',
    'Di bawah mistarnya berdiri satu nama: Choirul Huda. Sejak seribu sembilan ratus sembilan puluh sembilan, dia cuma membela satu klub.',
    'Lima belas Oktober dua ribu tujuh belas, lawan Semen Padang. Menjelang turun minum, Huda berbenturan dengan rekan setimnya sendiri. Dia pergi di usia tiga puluh delapan.',
    'Kabarnya sampai ke FIFA dan media dunia. Persela lalu memensiunkan nomor satu.',
    'Musim dua ribu dua puluh satu dua puluh dua, Persela finis ke-tujuh belas dan turun kasta. Sekarang mereka berjuang di Championship, dilatih Bima Sakti.',
    'Menurut kamu, pemain mana lagi yang pantas nomornya dipensiunkan? Tulis di komentar, dan follow buat kisah klub berikutnya.',
  ];
  const DEF = [
    { id: 's01', plate: '07-ruang-ganti-malam', cam: 'push', one: true, rama: { pos: 'kanan', size: 330, pose: 'shh', look: -1 } },
    { id: 's02', plate: '01-drone-senja', cam: 'down', rama: { pos: 'kiri', size: 380, pose: 'present', look: 1 } },
    { id: 's03', plate: '06-top-down-siang', map: true, cam: 'none', rama: { pos: 'kiri', size: 320, pose: 'point', look: 1 } },
    { id: 's04', plate: '06-top-down-siang', cam: 'tiltU', tint: .55, rama: { pos: 'kanan', size: 360, pose: 'point', look: -1 } },
    { id: 's05', plate: '07-ruang-ganti-malam', cam: 'panL', dim: .55, rama: { pos: 'kanan', size: 300, pose: 'present', look: -1 } },
    { id: 's06', plate: '02-udara-ref-siang', cam: 'push', rama: { pos: 'kiri', size: 380, pose: 'present-2', look: 1 } },
    { id: 's07', plate: '10-rak-trofi-malam', cam: 'panL', rama: { pos: 'kanan', size: 380, pose: 'cheer', look: -1 } },
    { id: 's08', plate: '09-tribun-biru-siang', cam: 'panR', rama: { pos: 'kiri', size: 360, pose: 'arms-crossed', look: 1 } },
    { id: 's09', plate: '05-balik-gawang-malam', cam: 'push', rama: { pos: 'sembunyi' } },
    { id: 's10', plate: '03-sudut-atas-malam', cam: 'pull', dark: true, rama: { pos: 'sembunyi' } },
    { id: 's11', plate: '08-bingkai-malam', cam: 'push', rama: { pos: 'sembunyi' } },
    { id: 's12', plate: '03-sudut-atas-siang', cam: 'panL', rama: { pos: 'tengah', size: 400, pose: 'point' } },
    { id: 's13', plate: '01-drone-malam', cam: 'pull', one: true, rama: { pos: 'tengah', size: 500, pose: 'point-down' } },
  ];
  // Tahap 3: batas scene = titik tengah jeda antar-paragraf (silencedetect + whisper), VO 146,52 dtk (dua paragraf baru disisipkan 25 Des)
  const BND = /*BND*/[0.0, 8.31, 20.58, 30.68, 45.52, 65.58, 80.05, 92.56, 99.8, 108.83, 120.88, 127.08, 137.91, 146.81]/*BND*/;
  const SCENES = DEF.map((d, i) => ({ ...d, t0: BND[i], t1: BND[i + 1] }));
  const DURATION = SCENES[SCENES.length - 1].t1;

  // teks per scene (koordinat di dalam #safe). [kata] = emas miring. at/until = pecahan durasi scene.
  const LINES = [
    { s: 0, cls: 'kick', top: 150, text: 'KISAH KLUB #20 · PERSELA LAMONGAN' },
    { s: 0, cls: 'ln', top: 196, size: 86, width: 820, text: 'Nomor punggung [1] tak akan dipakai lagi.' },
    { s: 0, cls: 'sub', top: 560, text: 'selamanya.', at: .38 },
    { s: 1, cls: 'kick', top: 150, text: 'LAMONGAN, JAWA TIMUR' },
    { s: 1, cls: 'ln', top: 196, size: 92, text: 'Lahir di [Lamongan]' },
    { s: 3, cls: 'kick', top: 150, text: 'KONON…' },
    { s: 3, cls: 'ln', top: 196, size: 80, width: 800, text: 'Laskar [Joko Tingkir]' },
    { s: 3, cls: 'sub', top: 330, width: 820, text: '& Lele Glagah · penyelamat Adipati Surajaya', at: .35 },
    { s: 5, cls: 'kick', top: 150, text: 'KEBANGKITAN' },
    { s: 5, cls: 'ln', top: 196, size: 92, width: 820, text: 'Naik ke kasta [tertinggi]', at: .55 },
    { s: 6, cls: 'kick', top: 150, text: 'LIGA SUPER INDONESIA · MUSIM PERDANA 2008-09' },
    { s: 6, cls: 'ln', top: 196, size: 110, text: 'Peringkat [4]', at: .3 },
    { s: 6, cls: 'sub', top: 370, text: 'musim 2011-12 · pencapaian terbaik', at: .38 },
    { s: 7, cls: 'kick', top: 150, text: 'STADION SURAJAYA' },
    { s: 7, cls: 'ln', top: 196, size: 96, width: 820, text: 'Belasan ribu [kursi]' },
    { s: 8, cls: 'kick', top: 150, text: 'PENJAGA GAWANG' },
    { s: 8, cls: 'ln', top: 196, size: 100, text: '[Choirul Huda]', at: .1 },
    { s: 8, cls: 'sub', top: 360, text: 'sejak 1999 · satu klub', at: .5 },
    { s: 9, cls: 'ln', top: 196, size: 96, text: '15 Oktober [2017]' },
    { s: 9, cls: 'sub', top: 340, width: 820, text: 'Persela vs Semen Padang · menjelang turun minum', at: .2 },
    { s: 9, cls: 'ln', top: 470, size: 78, text: 'usia [38]', at: .78 },
    { s: 10, cls: 'ln', top: 196, size: 92, width: 820, text: 'Nomor [1] dipensiunkan', at: .55 },
    { s: 11, cls: 'kick', top: 150, text: 'MUSIM 2021-22 · PERINGKAT 17' },
    { s: 11, cls: 'ln', top: 196, size: 96, text: 'Turun [kasta]' },
    { s: 12, cls: 'ln', top: 180, size: 84, width: 840, text: 'Siapa lagi yang pantas nomornya [dipensiunkan?]' },
    { s: 12, cls: 'sub', top: 560, text: 'tulis di komentar · follow buat kisah klub berikutnya', width: 840, at: .5 },
    { s: 2, cls: 'kick', top: 150, text: 'LETAK LAMONGAN' },
    { s: 2, cls: 'ln', top: 196, size: 80, width: 820, text: 'Pesisir utara [Jawa Timur]' },
    { s: 4, cls: 'kick', top: 150, text: 'LOGO PERSELA · DARI MASA KE MASA' },
    { s: 4, cls: 'ln', top: 196, size: 84, width: 820, text: 'Logonya punya [cerita]' },
    { s: 4, cls: 'sub', top: 1120, width: 820, text: 'lele: bisa hidup di mana pun, meski airnya kurang bagus', at: .73 },
  ];
  // kliping arsip & stempel (html di dalam #safe). fly = arah terbang (-1 kiri, 1 kanan), rot = sudut mendarat.
  const CLIP = [
    { s: 1, top: 360, left: 380, stamp: true, rot: -9, at: .12, html: '<div class="stamp"><small>BERDIRI</small>18·04·1967</div>' },
    { s: 1, top: 600, left: 20, rot: -4, fly: -1, at: .55, html: '<div class="clip" style="width:560px"><i class="tape"></i><h3>Divisi II ⇄ Divisi I</h3><p>puluhan tahun di kasta bawah</p></div>' },
    { s: 5, top: 330, left: 40, stamp: true, rot: -6, at: .06, html: '<div class="stamp"><small>2001</small>JUARA DIVISI II</div>' },
    { s: 5, top: 600, left: 230, rot: 3, fly: 1, at: .3, html: '<div class="clip" style="width:600px"><i class="tape"></i><h3>Play-off · Stadion Manahan, Solo</h3><p>penghujung 2003 · pertama kali ke kasta tertinggi</p></div>' },
    { s: 5, top: 800, left: 340, rot: 2, fly: 1, at: .5, html: '<div class="clip photo" style="width:480px"><i class="tape"></i><img src="assets/foto/manahan-2003.jpg" alt=""><p>Skuad Persela di Stadion Manahan, Solo, 2003<br>Foto: Lamongan Fans Club</p></div>' },
    { s: 6, top: 790, left: 30, rot: -2, fly: -1, at: .76, html: '<div class="clip photo" style="width:460px"><i class="tape"></i><img src="assets/foto/piala-gubernur.jpg" alt=""><p>Persela juara Piala Gubernur Jawa Timur<br>Foto: Piala Gubernur Jatim</p></div>' },
    { s: 6, top: 600, left: 20, rot: -3, fly: -1, at: .7, html: '<div class="clip" style="width:600px"><i class="tape"></i><h3>5× Piala Gubernur Jawa Timur</h3><p>gelar Persela Lamongan</p></div>' },
    { s: 7, top: 380, left: 10, rot: -3, fly: -1, at: .12, html: '<div class="clip photo" style="width:560px"><i class="tape"></i><img src="assets/foto/surajaya-gerbang.jpg" alt=""><p>Gerbang Stadion Surajaya, 2009<br>Foto: nugroho khoironi · CC BY-SA 2.0</p></div>' },
    { s: 7, top: 880, left: 430, stamp: true, rot: 7, at: .58, html: '<div class="stamp blue"><small>SUPORTER</small>LA Mania</div>' },
    { s: 8, top: 470, left: 200, rot: 3, fly: 1, at: .28, html: '<div class="clip photo" style="width:500px"><i class="tape"></i><img src="assets/foto/choirul-huda.jpg" alt=""><p>Choirul Huda · kiper Persela 1999–2017<br>Foto: perselafootball.com</p></div>' },
    { s: 10, top: 560, left: 10, rot: -3, fly: -1, at: .05, until: .55, html: '<div class="clip" style="width:600px"><i class="tape"></i><h3>“Dunia Soroti Kematian Kiper Choirul Huda”</h3><p>VOA Indonesia · 16 Okt 2017</p></div>' },
    { s: 10, top: 820, left: 250, rot: 4, fly: 1, at: .22, until: .55, html: '<div class="clip" style="width:520px"><i class="tape"></i><h3>FIFA sampaikan duka</h3><p>diberitakan juga BBC, The Guardian, Washington Post</p></div>' },
    { s: 11, top: 380, left: 0, rot: -2, fly: 1, at: .5, html: '<div class="clip" style="width:620px"><i class="tape"></i><h3>Pegadaian Championship</h3><p>musim 2026-27 · pelatih Bima Sakti · iLeague</p></div>' },
  ];
  const SFX = [
    ...SCENES.slice(1).filter(s => s.id !== 's10' && s.id !== 's11').map(s => ({ t: s.t0, file: 'sfx_whoosh.wav', vol: 0.14 })),
    { t: SCENES[10].t0 + .3, file: 'sfx_click.wav', vol: 0.12 },
    ...CLIP.filter(c => c.stamp).map(c => ({ t: SCENES[c.s].t0 + (SCENES[c.s].t1 - SCENES[c.s].t0) * c.at + .2, file: 'sfx_pop.wav', vol: 0.15 })),
    { t: SCENES[6].t0 + (SCENES[6].t1 - SCENES[6].t0) * .3, file: 'sfx_success.wav', vol: 0.14 },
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

  // ---------- peta 2D (s03): citra satelit NASA, kotak lon 105.5–114.5, lat -5.5 – -9 ----------
  const MAPI = 2, MAPW = 4096, MAPH = 1593, geo = (lon, lat) => [(lon - 105.5) / 9 * MAPW, (-5.5 - lat) / 3.5 * MAPH];
  const MP = { lam: geo(112.41, -7.12), sby: geo(112.75, -7.25), grs: geo(112.65, -7.16), laut: geo(112.5, -6.78) };
  const MAPHTML = `<div class="mapw" style="position:absolute;inset:0;background:#06142E;overflow:hidden"><img src="assets/nasa/relief.jpg" alt="" style="position:absolute;left:0;top:0;width:${MAPW}px;height:${MAPH}px;transform-origin:0 0;filter:saturate(.8) brightness(.85)">
    <svg viewBox="0 0 1296 2304" style="position:absolute;inset:0;width:1296px;height:2304px"><line class="mkm" stroke="#F3EEE3" stroke-width="5" stroke-dasharray="14 12"/>
    <circle class="mg" r="12" fill="#F3EEE3"/><circle class="ms" r="14" fill="#F3EEE3"/><circle class="mlr" r="30" fill="none" stroke="#D9B45A" stroke-width="5"/><circle class="ml" r="17" fill="#D9B45A"/></svg></div>`;
  // ---------- pelat Blender + kamera virtual ----------
  const platesEl = document.getElementById('plates');
  const PL = SCENES.map((s, i) => { const d = document.createElement('div'); d.className = 'plate';
    d.innerHTML = (s.map ? MAPHTML : `<img src="plates/${s.plate}.jpg" alt="">`) + (s.id === 's04' ? '<svg class="ring" viewBox="0 0 1296 2304"><circle cx="648" cy="1152" r="78" pathLength="1"/></svg>' : '');
    platesEl.appendChild(d); return { el: d, ring: d.querySelector('.ring circle') }; });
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
  // transisi iris: scene baru terbuka lewat bentuk angka "1" yang membesar (tanda tangan gerak)
  const ONE = [[-.05, -1], [.25, -1], [.25, .8], [.6, .8], [.6, 1], [-.45, 1], [-.45, .8], [-.05, .8], [-.05, -.7], [-.38, -.48], [-.38, -.68]];
  const onePts = (k, cx, cy) => ONE.map(([x, y]) => [cx + (x - .07) * 420 * k, cy + y * 420 * k]);
  const IRIS = .75;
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
  const ML = { lam: mk(LAB + 'color:#D9B45A;font-size:34px', 'Lamongan'), sby: mk(LAB, 'Surabaya'), grs: mk(LAB + 'font-size:26px', 'Gresik'),
    km: mk(LAB + 'font:600 28px/1 \'IBM Plex Mono\',monospace', '±49 km'), laut: mk('font:italic 500 40px/1 \'Newsreader\',serif;letter-spacing:.22em;color:rgba(214,228,255,.92);text-shadow:0 2px 10px rgba(0,0,0,.8)', 'LAUT JAWA') };
  const mapEl = PL[MAPI].el, mapImg = mapEl.querySelector('img'), mDot = { lam: mapEl.querySelector('.ml'), lr: mapEl.querySelector('.mlr'), sby: mapEl.querySelector('.ms'), grs: mapEl.querySelector('.mg') }, mKm = mapEl.querySelector('.mkm');
  // logo dari masa ke masa (s05): 4 logo era (infografik penggemar) + logo sekarang, lalu logo sekarang membesar dengan penunjuk elemen
  const LOGI = 4, ERA = ['e1', 'e2', 'e3', 'e4', 'now'], ERAY = ['1967–1970', '1970–1980', '1980–1999', '1999–2009', 'sekitar 2009–10<br>sampai kini'];
  const LCARD = ERA.map((e, i) => mk(`left:${i * 172 + 4}px;top:420px;width:160px;text-align:center;white-space:normal`,
    `<img src="assets/logo/${e === 'now' ? 'logo-sekarang' : 'era/' + e}.png" alt="" style="width:160px;height:180px;object-fit:contain;display:block;filter:drop-shadow(0 10px 18px rgba(0,0,0,.5))"><div style="margin-top:12px;font:500 19px/1.3 'IBM Plex Mono',monospace;color:#F3EEE3">${ERAY[i]}</div>`));
  const LNOTE = mk('left:0;top:690px;font:italic 500 22px/1 \'Newsreader\',serif;color:rgba(243,238,227,.75)', 'tahun menurut infografik penggemar');
  const LBIG = mk('left:208px;top:520px;width:454px;height:560px;transform-origin:50% 50%', '<img src="assets/logo/logo-sekarang.png" alt="" style="width:454px;height:560px;display:block;filter:drop-shadow(0 18px 30px rgba(0,0,0,.6))">');
  const TAG = 'font:600 24px/1 \'Instrument Sans\',sans-serif;color:#F3EEE3;background:rgba(6,20,46,.86);padding:10px 14px;border-left:4px solid #D9B45A;';
  const LPIN = [{ n: 'bintang', f: [.5, .24], at: .57, tl: 676, tt: 560 }, { n: 'keris', f: [.5, .45], at: .605, tl: 676, tt: 740 },
    { n: 'ikan lele', f: [.27, .45], at: .635, tl: 0, tt: 680 }, { n: 'ikan bandeng', f: [.68, .47], at: .68, tl: 676, tt: 900 }];
  const LSVG = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); LSVG.setAttribute('viewBox', '0 0 870 1290');
  LSVG.style.cssText = 'position:absolute;left:0;top:0;width:870px;height:1290px;display:none;overflow:visible'; copyEl.appendChild(LSVG);
  LPIN.forEach(P => { P.tag = mk(TAG + `left:${P.tl}px;top:${P.tt}px`, P.n); const px = 208 + P.f[0] * 454, py = 520 + P.f[1] * 560;
    const ax = P.tl ? P.tl : 150, ay = P.tt + 22; LSVG.insertAdjacentHTML('beforeend', `<line x1="${px}" y1="${py}" x2="${ax}" y2="${ay}" stroke="#D9B45A" stroke-width="3" pathLength="1" stroke-dasharray="1"/><circle cx="${px}" cy="${py}" r="9" fill="#D9B45A"/>`);
    P.ln = LSVG.lastChild.previousSibling; P.dot = LSVG.lastChild; });
  const span = (s, at, until) => { const S = SCENES[s], d = S.t1 - S.t0, last = s === SCENES.length - 1;
    return { a: S.t0 + (at || 0) * d + .2, b: until ? S.t0 + until * d : (last ? DURATION + 9 : S.t1 - .3) }; };

  // ---------- garis emas angka 1, buaya, gelap, grain ----------
  const goldOne = document.querySelector('#gold path'), goldSvg = document.getElementById('gold');
  const croc = document.getElementById('croc'), dark = document.getElementById('dark'), tint = document.getElementById('tint');
  const grain = document.getElementById('grain');
  { const c = document.createElement('canvas'); c.width = c.height = 220; const g = c.getContext('2d'), im = g.createImageData(220, 220);
    for (let i = 0; i < 220 * 220; i++) { const v = hsh(i) * 255; im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; }
    g.putImageData(im, 0, 0); grain.style.backgroundImage = `url(${c.toDataURL()})`; }
  const GOLD_POS = { s01: { x: 540, y: 1090, k: .62 }, s11: { x: 540, y: 900, k: .9 }, s13: { x: 860, y: 1340, k: .22 } };
  // s08: dua siluet polos (kiper kuning, rekan setim biru muda) menuju bola, melambat, berhenti SEBELUM kontak, lalu memudar
  const CLASH = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  CLASH.setAttribute('viewBox', '0 0 1080 1920'); CLASH.setAttribute('id', 'clash');
  CLASH.style.cssText = 'position:absolute;inset:0;width:1080px;height:1920px;display:none;pointer-events:none;z-index:4';
  const fig = (col, parts) => `<g fill="none" stroke="${col}" stroke-width="24" stroke-linecap="round" stroke-linejoin="round">${parts}</g>`;
  CLASH.innerHTML = `<defs><filter id="glow"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
    <ellipse id="clSh1" cx="0" cy="0" rx="70" ry="12" fill="rgba(0,0,0,.45)"/><ellipse id="clSh2" cx="0" cy="0" rx="80" ry="12" fill="rgba(0,0,0,.45)"/>
    <g id="clDef" filter="url(#glow)">${fig('#8FB9F2', '<path d="M-10 -168 L-14 -82"/><path d="M-4 -156 L40 -112"/><path d="M-4 -156 L-44 -122"/><path d="M-14 -82 L44 -12"/><path d="M-14 -82 L-44 0"/>')}<circle cx="-4" cy="-200" r="26" fill="#8FB9F2"/></g>
    <g id="clGk" filter="url(#glow)">${fig('#E2C05A', '<path d="M-30 -150 L16 -72"/><path d="M-24 -144 L-96 -118"/><path d="M-24 -144 L-90 -170"/><path d="M16 -72 L-36 -4"/><path d="M16 -72 L70 -14"/>')}<circle cx="-44" cy="-178" r="26" fill="#E2C05A"/></g>
    <circle id="clBall" cx="0" cy="0" r="17" fill="#F3EEE3"/>`;
  document.getElementById('dark').before(CLASH);
  const clDef = CLASH.querySelector('#clDef'), clGk = CLASH.querySelector('#clGk'), clBall = CLASH.querySelector('#clBall');
  const clSh1 = CLASH.querySelector('#clSh1'), clSh2 = CLASH.querySelector('#clSh2');
  const CLX = 340, CLY = 1200, CL_HIT = .463;   // "berbenturan" 84,25 dtk
  // s08: lampu stadion padam satu per satu, satu sorot tersisa di gawang
  const SPOT = { x: 330, y: 1105 };

  function renderWorld(t) {
    const si = sceneAt(t);
    PL.forEach((P, i) => {
      const S = SCENES[i], d = S.t1 - S.t0, u = cl((t - S.t0) / d);
      const inT = i === si && i > 0 && t - S.t0 < IRIS, prev = i === si - 1 && t - SCENES[si].t0 < IRIS;
      const on = i === si || prev;
      P.el.style.display = on ? 'block' : 'none';
      P.el.style.zIndex = i === si ? 2 : 1;
      const c = camAt(S.cam, u, t);
      P.el.style.transform = `translate(${c.x.toFixed(2)}px,${c.y.toFixed(2)}px) scale(${c.s.toFixed(4)})`;
      let br = i === 0 ? eo(cl(t / .6)) : 1;
      if (S.dim) br *= 1 - S.dim;
      if (S.dark && i === si) br *= 1 - .16 * [.15, .35, .55, .75].filter(x => u > x).length;
      P.el.style.filter = `brightness(${br.toFixed(3)}) saturate(${S.tint ? (1 - S.tint * .6).toFixed(2) : 1})`;
      if (inT) { const q = eio(cl((t - S.t0) / IRIS)), k = .08 + 13 * q * q;
        P.el.style.clipPath = 'polygon(' + onePts(k / c.s, 648, 1152).map(p => `${p[0].toFixed(1)}px ${p[1].toFixed(1)}px`).join(',') + ')';
      } else P.el.style.clipPath = 'none';
      if (P.ring) { const q = eo(cl((t - S.t0 - d * .5) / 1.0)); P.ring.style.strokeDashoffset = (1 - q).toFixed(3); P.ring.style.opacity = q ? 1 : 0; }
    });
    // garis emas mengikuti tepi iris
    { const S = SCENES[si], q = si ? cl((t - S.t0) / IRIS) : 1;
      irisPath.style.display = q < 1 ? 'block' : 'none';
      if (q < 1) { const k = .08 + 13 * eio(q) * eio(q); irisPath.setAttribute('d', 'M' + onePts(k, 540, 960).map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' L') + ' Z');
        irisPath.style.opacity = (1 - q).toFixed(3); } }
    // angka 1 emas menggambar sendiri (benang merah)
    { const S = SCENES[si], g = GOLD_POS[S.id];
      goldSvg.style.display = g ? 'block' : 'none';
      if (g) { const q = eio(cl((t - S.t0 - .6) / 1.8)), x = cl((S.t1 - .25 - t) / .3), last = si === SCENES.length - 1;
        goldOne.setAttribute('transform', `translate(${g.x} ${g.y}) scale(${g.k})`);
        goldOne.style.strokeDashoffset = (1 - q).toFixed(4); goldSvg.style.opacity = (last ? 1 : x).toFixed(3); } }
    // buaya (siluet buatan sendiri) berenang lalu tenggelam ke lingkaran tengah
    { const S = SCENES[3], on = si === 3, u = cl((t - S.t0) / (S.t1 - S.t0));
      croc.style.display = on ? 'block' : 'none';
      if (on) { const p = eio(cl(u / .5)); croc.style.transform = `translate(${(-560 + 820 * p).toFixed(1)}px,${(Math.sin(t * 2.2) * 6).toFixed(1)}px)`;
        croc.style.opacity = (Math.min(eo(cl(u / .1)), 1 - eo(cl((u - .45) / .12))) * .9).toFixed(3); } }
    // gelap s08
    { const S = SCENES[9], on = si === 9 || (si === 10 && t - SCENES[10].t0 < IRIS), u = cl((t - S.t0) / (S.t1 - S.t0));
      dark.style.display = on ? 'block' : 'none';
      if (on) { const n = [.15, .35, .55, .75].filter(x => u > x).length, a = .1 + .17 * n;
        dark.style.background = `radial-gradient(circle at ${SPOT.x}px ${SPOT.y}px, rgba(4,8,18,0) 0, rgba(4,8,18,0) 150px, rgba(4,8,18,${a.toFixed(3)}) 420px)`; } }
    // siluet benturan simbolis s08
    { const S = SCENES[9], on = si === 9, u = cl((t - S.t0) / (S.t1 - S.t0));
      CLASH.style.display = on ? 'block' : 'none';
      if (on) { const p = eo(cl((u - .2) / (CL_HIT - .2))), fade = 1 - eo(cl((u - (CL_HIT + .06)) / .1));
        const op = Math.min(eo(cl((u - .2) / .05)), fade), bob = Math.sin(p * 9) * 5 * (1 - p);
        const dx = CLX - 150 - (1 - p) * 470, gx = CLX + 170 + (1 - p) * 560;
        clDef.setAttribute('transform', `translate(${dx.toFixed(1)} ${(CLY + bob).toFixed(1)}) rotate(${(4 + 6 * p).toFixed(2)})`);
        clGk.setAttribute('transform', `translate(${gx.toFixed(1)} ${(CLY - bob).toFixed(1)}) rotate(${(-6 - 8 * p).toFixed(2)})`);
        clSh1.setAttribute('cx', dx.toFixed(1)); clSh1.setAttribute('cy', CLY + 4);
        clSh2.setAttribute('cx', gx.toFixed(1)); clSh2.setAttribute('cy', CLY + 4);
        clBall.setAttribute('cx', (CLX - 40 * (1 - p)).toFixed(1)); clBall.setAttribute('cy', CLY - 14);
        CLASH.style.opacity = op.toFixed(3); } }
    // peta s03: zoom dari Pulau Jawa ke Lamongan–Surabaya
    { const S = SCENES[MAPI], d = S.t1 - S.t0, u = cl((t - S.t0) / d), on = si === MAPI || (si === MAPI + 1 && t - S.t1 < IRIS);
      const p = eio(cl(u / .42)), s0 = .3, s1 = 2.6, sc = s0 * Math.pow(s1 / s0, p), w = (sc - s0) / (s1 - s0);
      const cx = 2350 + (3222 - 2350) * w, cy = 850 + (767 - 850) * w, scx = 540, scy = 960 + 190 * w;
      const pr = q => [scx + (q[0] - cx) * sc, scy + (q[1] - cy) * sc];
      mapImg.style.transform = `translate(${(108 + scx - cx * sc).toFixed(2)}px,${(192 + scy - cy * sc).toFixed(2)}px) scale(${sc.toFixed(5)})`;
      const L = pr(MP.lam), B = pr(MP.sby), G = pr(MP.grs), J = pr(MP.laut);
      const oL = eo(cl((u - .08) / .1)), oB = eo(cl((u - .4) / .06)), oK = eo(cl((u - .44) / .1)), oJ = eo(cl((u - .74) / .08)), oG = eo(cl((u - .87) / .06));
      const at = (e, q, o) => { e.setAttribute('cx', (q[0] + 108).toFixed(1)); e.setAttribute('cy', (q[1] + 192).toFixed(1)); e.style.opacity = o.toFixed(3); };
      at(mDot.lam, L, oL); at(mDot.lr, L, oL * (.5 + .5 * Math.sin(t * 4))); at(mDot.sby, B, oB); at(mDot.grs, G, oG);
      mKm.setAttribute('x1', (L[0] + 108).toFixed(1)); mKm.setAttribute('y1', (L[1] + 192).toFixed(1));
      mKm.setAttribute('x2', (L[0] + (B[0] - L[0]) * oK + 108).toFixed(1)); mKm.setAttribute('y2', (L[1] + (B[1] - L[1]) * oK + 192).toFixed(1)); mKm.style.opacity = oB.toFixed(3);
      const lab = (e, x, y, o) => { e.style.display = on && o > 0 ? 'block' : 'none'; x = Math.max(84, Math.min(x, 944 - (e.offsetWidth || 0))); e.style.transform = `translate(${(x - 80).toFixed(1)}px,${(y - 180).toFixed(1)}px)`; e.style.opacity = o.toFixed(3); };
      lab(ML.lam, L[0] - 90, L[1] - 70, oL); lab(ML.sby, B[0] - 70, B[1] + 30, oB); lab(ML.km, (L[0] + B[0]) / 2 - 80, (L[1] + B[1]) / 2 + 26, eo(cl((u - .5) / .08)));
      lab(ML.laut, J[0] - 130, J[1] - 20, oJ); lab(ML.grs, G[0] + 6, G[1] - 52, oG); }
    // logo s05: deret logo tiap masa, lalu logo sekarang membesar + penunjuk elemen
    { const S = SCENES[LOGI], u = cl((t - S.t0) / (S.t1 - S.t0)), on = si === LOGI, out = eo(cl((u - .34) / .05));
      LCARD.forEach((e, i) => { const q = eo(cl((u - .12 - i * .045) / .03)), o = q * (1 - out);
        e.style.display = on && o > 0 ? 'block' : 'none'; e.style.opacity = o.toFixed(3); e.style.transform = `translateY(${(30 * (1 - q) - 20 * out).toFixed(1)}px)`; });
      { const o = eo(cl((u - .3) / .03)) * (1 - out); LNOTE.style.display = on && o > 0 ? 'block' : 'none'; LNOTE.style.opacity = o.toFixed(3); }
      const qb = eo(cl((u - .36) / .06)); LBIG.style.display = on && qb > 0 ? 'block' : 'none'; LBIG.style.opacity = qb.toFixed(3); LBIG.style.transform = `scale(${(.7 + .3 * qb).toFixed(4)})`;
      LSVG.style.display = on && u > .55 ? 'block' : 'none';
      LPIN.forEach(P => { const q = eo(cl((u - P.at) / .03)); P.ln.style.strokeDashoffset = (1 - q).toFixed(3); P.dot.style.opacity = q.toFixed(3);
        P.tag.style.display = on && q > 0 ? 'block' : 'none'; P.tag.style.opacity = q.toFixed(3); P.tag.style.transform = `translateX(${((P.tl ? 1 : -1) * 20 * (1 - q)).toFixed(1)}px)`; }); }
    // tint biru bergeser pelan + grain
    tint.style.opacity = (.55 + .12 * Math.sin(t * .35)).toFixed(3);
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
        el.style.transform = `rotate(${C.rot}deg) scale(${(1.9 - .9 * e).toFixed(4)})`; el.style.opacity = (Math.min(1, q * 2) * .9 * (1 - x)).toFixed(3);
        el.firstChild.style.filter = `blur(${(q < 1 ? 0 : .6 * cl((t - a - .22) / .6)).toFixed(2)}px)`;
      } else { const q = eo(cl((t - a) / .7));
        el.style.transform = `translate(${(C.fly * 60 * (1 - q)).toFixed(1)}px,${(-90 * (1 - q) + 20 * x).toFixed(1)}px) rotate(${(C.rot + C.fly * 14 * (1 - q)).toFixed(2)}deg) scale(${(1.12 - .12 * q).toFixed(4)})`;
        el.style.opacity = (Math.min(1, q * 1.6) * (1 - x)).toFixed(3); } });
  }
  const imgsReady = Promise.all([...document.querySelectorAll('#plates img, #copy img')].map(i => i.decode().catch(() => {})));
