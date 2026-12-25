  /* ===================== EDIT DI SINI ===================== */
  // Tahap 2: t0/t1 diestimasi dari jumlah kata (2,5 kata/dtk + jeda 0,4). Tahap 3 diganti dengan batas VO asli.
  const PARA = [
    'Stadion ini kosong, nol penonton. Tapi di kamera kelihatan ramai, kan? Edukasi Stadion nomor empat.',
    'Banyak yang ngira kursi warna-warni itu cuma biar meriah. Padahal ada triknya.',
    'Lihat. Tribun ini cuma terisi sekitar sepertiga. Kursi satu warna, kursi kosongnya langsung kelihatan bolong. Ganti jadi warna acak, bolongnya hilang.',
    'Warna acak mirip baju penonton yang beda-beda. Dari jauh, mata dan kamera susah membedakan kursi kosong sama orang.',
    'Contoh paling terkenal, Stadion Nasional Jepang karya arsitek Kengo Kuma. Enam puluh delapan ribu kursi, lima warna, makin ke atas makin terang.',
    'Olimpiade Tokyo dua ribu dua puluh digelar tanpa penonton. Tapi di TV, tribunnya kelihatan ramai. Kata Kuma sendiri, itu kebetulan.',
    'Di ge be ka lain lagi. Kursi merah, putih, dan abu-abu disusun jadi bendera Merah Putih yang berkibar.',
    'Katanya juga, kursi yang pudar kena matahari atau yang baru diganti jadi nggak kelihatan beda.',
    'Kamu tim kursi satu warna atau warna-warni? Jawab di komentar, dan follow buat rahasia stadion berikutnya.',
  ];
  const DEF = [
    { id: 's01', plate: 'mosaik/02-sudut-atas-malam', cam: 'zoom', rama: { pos: 'kanan', size: 400, pose: 'shh' } },
    { id: 's02', plate: 'satu/10-bibir-atas-malam', cam: 'panR', rama: { pos: 'kiri', size: 400, pose: 'think' } },
    { id: 's03', plate: 'isi-satu/02-sudut-atas-malam', wipe: 'isi-mosaik/02-sudut-atas-malam', cam: 'push', rama: { pos: 'sembunyi' } },
    { id: 's04', plate: 'mosaik/05-sepanjang-baris-malam', cam: 'panL', rama: { pos: 'kanan', size: 400, pose: 'present' } },
    { id: 's05', plate: 'mosaik/01-drone-malam', cam: 'push', rama: { pos: 'kiri', size: 380, pose: 'present-2' } },
    { id: 's06', plate: 'mosaik/06-lapangan-ke-ujung-malam', cam: 'tiltU', rama: { pos: 'kanan', size: 400, pose: 'shocked' } },
    { id: 's07', plate: 'mosaik/10-bibir-atas-malam', cam: 'pull', dim: .55, rama: { pos: 'tengah', size: 380, pose: 'cheer' } },
    { id: 's08', plate: 'mosaik/04-balik-kursi-malam', cam: 'panR', rama: { pos: 'kiri', size: 380, pose: 'arms-crossed' } },
    { id: 's09', plate: 'mosaik/02-sudut-atas-malam', cam: 'pull', rama: { pos: 'tengah', size: 500, pose: 'point-down' } },
  ];
  // Tahap 3: batas scene = titik tengah antara kata terakhir paragraf dan kata pertama paragraf berikutnya (whisper, wt.json)
  const BND = [0.0, 7.05, 13.02, 24.17, 32.41, 43.02, 52.66, 60.49, 67.43, 75.4];
  const SCENES = DEF.map((d, i) => ({ ...d, t0: BND[i], t1: BND[i + 1] }));
  const DURATION = SCENES[SCENES.length - 1].t1;

  // teks per scene (koordinat di dalam #safe). [kata] = aksen kuning. at/until = pecahan durasi scene.
  const LINES = [
    { s: 0, cls: 'kick', top: 150, text: 'EDUKASI STADION #4' },
    { s: 0, cls: 'ln', top: 200, size: 84, text: 'Nol penonton. Kok di TV kelihatan [ramai?]', fx: 'push' },
    { s: 1, cls: 'ln', top: 470, size: 78, align: 'right', text: 'Banyak yang ngira cuma biar [meriah]', fx: 'side' },
    { s: 1, cls: 'mono', top: 720, align: 'right', text: 'padahal ada triknya', at: .45 },
    { s: 2, cls: 'kick', top: 150, text: 'TRIBUN TERISI ±35%' },
    { s: 2, cls: 'ln', top: 200, size: 72, text: 'Satu warna: kursi kosong langsung [bolong]', fx: 'push', until: .68 },
    { s: 2, cls: 'ln', top: 200, size: 72, text: 'Warna acak: bolongnya [hilang]', fx: 'push', at: .72 },
    { s: 3, cls: 'ln', top: 300, size: 80, text: 'Warna acak mirip [baju] penonton', fx: 'side' },
    { s: 3, cls: 'mono', top: 560, width: 760, text: 'dari jauh, mata & kamera susah membedakan kursi kosong dan orang', at: .42 },
    { s: 4, cls: 'kick', top: 150, text: 'STADION NASIONAL JEPANG · KENGO KUMA' },
    { s: 4, cls: 'ln', top: 200, size: 76, text: '[68.000] kursi, lima warna', fx: 'push' },
    { s: 4, cls: 'mono', top: 630, text: 'bawah gelap → atas terang', at: .75 },
    { s: 5, cls: 'ln', top: 170, size: 74, text: 'Di TV kelihatan ramai. Kata Kuma: [kebetulan]', fx: 'side' },
    { s: 6, cls: 'kick', top: 150, text: 'GELORA BUNG KARNO · JAKARTA' },
    { s: 6, cls: 'ln', top: 200, size: 72, text: 'Kursinya jadi bendera [Merah Putih]', fx: 'push' },
    { s: 7, cls: 'ln', top: 520, size: 74, align: 'right', text: 'Kursi pudar atau baru ikut [tersamar]', fx: 'side' },
    { s: 7, cls: 'mono', top: 760, align: 'right', text: 'penjelasan umum, bukan aturan resmi', at: .4 },
    { s: 8, cls: 'ln', top: 180, size: 82, align: 'center', text: 'Tim kursi [satu warna] atau [warna-warni?]', fx: 'push' },
    { s: 8, cls: 'mono', top: 700, align: 'center', text: 'jawab di komentar · follow buat rahasia stadion berikutnya', at: .5 },
  ];
  // elemen pendukung (html di dalam #safe) yang muncul dengan pop
  const ELS = [
    { s: 2, top: 1090, left: 40, html: '<div class="tag">SATU WARNA · kosong = bolong</div>', at: .1, until: .68 },
    { s: 2, top: 1090, left: 40, html: '<div class="tag">WARNA ACAK · bolong hilang</div>', at: .78 },
    { s: 4, top: 470, left: 0, html: '<div class="sw"><i style="background:#6F5541"></i><i style="background:#5A7B51"></i><i style="background:#94B16F"></i><i style="background:#A8A8A4"></i><i style="background:#EDEDE9"></i></div>', at: .68 },
    { s: 4, top: 700, left: 0, html: '<div class="src">China Daily, 17 Des 2019 · warna ilustrasi</div>', at: .72 },
    { s: 4, top: 760, left: 0, html: '<div class="photo" style="width:870px;height:480px"><img src="assets/foto/tokyo-gate5.jpg" alt="" style="object-position:50% 30%"><span class="cr">Foto: RuinDig/Yuki Uchida · CC BY 4.0 · Wikimedia Commons</span></div>', at: .3 },
    { s: 5, top: 520, left: 0, html: '<div class="quote">“By accident, the idea is perfectly fitting the situation with COVID.”<small>Kengo Kuma · 11Alive, 7 Agu 2021</small></div>', at: .7 },
    { s: 6, top: 950, left: 0, html: '<div class="src">Kompas: kursi merah, putih, abu-abu · bendera = ilustrasi</div>', at: .2 },
    { s: 6, top: 380, left: 0, html: '<div class="photo" style="width:870px;height:530px"><img src="assets/foto/gbk-kursi.jpg" alt="" style="object-position:50% 40%"><span class="cr">Foto: Ditjen Cipta Karya PUPR · domain publik · 2018</span></div>', at: .66 },
    { s: 8, top: 520, left: 0, html: '<div class="choice"><div><b>A</b>satu warna</div><div><b>B</b>warna-warni</div></div>', at: .3 },
  ];
  const SFX = [
    ...SCENES.slice(1).map(s => ({ t: s.t0, file: s.id === 's06' ? 'sfx_glitch.wav' : 'sfx_whoosh.wav', vol: 0.15 })),
    { t: SCENES[2].t0 + (SCENES[2].t1 - SCENES[2].t0) * .72, file: 'sfx_pop.wav', vol: 0.15 },
    { t: SCENES[8].t0 + (SCENES[8].t1 - SCENES[8].t0) * .3, file: 'sfx_pop.wav', vol: 0.14 },
  ];
  /* =================== akhir bagian EDIT =================== */

  const AUDIO_ENV = /*ENV*/[]/*ENV*/;
  const FPS = 30;
  const tl = gsap.timeline({ paused: true });
  tl.fromTo('.hdr', { y: -40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: 'power3.out' }, 0.05);
  tl.to({}, { duration: 0.01 }, DURATION);

  // ---------- dunia: pelat Blender + kamera virtual ----------
  const cl = x => Math.max(0, Math.min(1, x)), eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const hsh = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
  const PW = 1296, PH = 2304, NSTRIP = 16;
  const platesEl = document.getElementById('plates');
  const PL = SCENES.map(s => { const d = document.createElement('div'); d.className = 'plate';
    d.innerHTML = `<img src="plates/${s.plate}.jpg" alt="">` + (s.wipe ? Array.from({ length: NSTRIP }, (_, k) =>
      `<div class="strip" style="left:${k * PW / NSTRIP}px;width:${PW / NSTRIP + .5}px;background-image:url(plates/${s.wipe}.jpg);background-position:-${k * PW / NSTRIP}px 0"></div>`).join('') : '');
    platesEl.appendChild(d); return { el: d, strips: [...d.querySelectorAll('.strip')] }; });
  function camAt(kind, u, t) {
    const b = Math.sin(t * .7) * 6;
    switch (kind) {
      case 'zoom': return { s: 1 + .26 * eio(u), x: -40 * eio(u), y: -60 * eio(u) + b };
      case 'push': return { s: 1.02 + .1 * u, x: 0, y: b };
      case 'pull': return { s: 1.16 - .14 * eo(u), x: 0, y: b };
      case 'panL': return { s: 1.08, x: 50 - 100 * u, y: b };
      case 'panR': return { s: 1.08, x: -50 + 100 * u, y: b };
      case 'tiltU': return { s: 1.08, x: 0, y: 60 - 120 * u };
    }
    return { s: 1, x: 0, y: 0 };
  }

  // teks: kata per kata
  const copyEl = document.getElementById('copy');
  const LN = LINES.map((L, n) => { const el = document.createElement('div'); el.className = L.cls; el.style.top = L.top + 'px';
    if (L.size) el.style.fontSize = L.size + 'px';
    if (L.align) { el.style.textAlign = L.align; el.style.width = (L.width || 870) + 'px'; } else if (L.width) el.style.width = L.width + 'px';
    if (L.cls === 'ln') {
      const txt = L.text.replace(/\[([^\]]+)\]/g, (_, w) => '[' + w.replace(/ /g, '\u00a0') + ']');
      el.innerHTML = txt.split(' ').map(w => /^\[.*\]$/.test(w) ? `<span class="ac">${w.slice(1, -1)}</span>` : `<span>${w}</span>`).join('');
    } else el.textContent = L.text;
    copyEl.appendChild(el); return { L, el, words: L.cls === 'ln' ? [...el.querySelectorAll('span')] : [el], dir: n % 2 ? -1 : 1 }; });
  const EL = ELS.map(E => { const el = document.createElement('div'); el.className = 'el'; el.style.top = E.top + 'px'; el.style.left = E.left + 'px';
    el.innerHTML = E.html; copyEl.appendChild(el); return { E, el }; });
  const span = (s, at, until) => { const S = SCENES[s], d = S.t1 - S.t0, last = s === SCENES.length - 1;
    return { a: S.t0 + (at || 0) * d + .2, b: until ? S.t0 + until * d : (last ? DURATION + 9 : S.t1 - .3) }; };

  // grain deterministik
  const grain = document.getElementById('grain');
  { const c = document.createElement('canvas'); c.width = c.height = 220; const g = c.getContext('2d'), im = g.createImageData(220, 220);
    for (let i = 0; i < 220 * 220; i++) { const v = hsh(i) * 255; im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; }
    g.putImageData(im, 0, 0); grain.style.backgroundImage = `url(${c.toDataURL()})`; }

  // bendera GBK dari sel kursi
  const flag = document.getElementById('flag'), fg = flag.getContext('2d');
  function drawFlag(t, t0) {
    fg.clearRect(0, 0 , 800, 540);
    const NX = 28, NY = 18, cw = 800 / NX, ch = 30;
    for (let y = 0; y < NY; y++) for (let x = 0; x < NX; x++) {
      const appear = cl((t - t0 - .5 - (x + y) * .022) / .25); if (!appear) continue;
      const wave = Math.sin(x * .34 - t * 2.6 + y * .08);
      const oy = Math.sin(x * .3 - t * 2.6) * 10;
      let col = y < NY / 2 ? '#C8102E' : '#EDEDEA';
      if (wave < -.55) col = '#8A8C90';
      else if (wave < -.2) col = y < NY / 2 ? '#9E0C24' : '#C9C9C5';
      const sz = .86 * eo(appear);
      fg.fillStyle = col; fg.beginPath();
      fg.roundRect(x * cw + cw * (1 - sz) / 2, 0 + y * ch + oy + ch * (1 - sz) / 2, cw * sz - 2, ch * sz - 3, 4); fg.fill();
    }
  }

  const bc = { 0: document.getElementById('bc1'), 2: document.getElementById('bc3'), 5: document.getElementById('bc6') };
  const zoom1 = document.getElementById('zoom1'), flash = document.getElementById('flash'), flare = document.getElementById('flare');
  function renderWorld(t) {
    const si = (() => { let i = 0; SCENES.forEach((s, j) => { if (t >= s.t0) i = j; }); return i; })();
    // pelat
    PL.forEach((P, i) => {
      const S = SCENES[i], d = S.t1 - S.t0, u = cl((t - S.t0) / d), p = cl((t - S.t0) / .45);
      const on = i === si || (i === si - 1 && t - SCENES[si].t0 < .45);
      const c = camAt(S.cam, u, t), kick = i === si && i ? 1 + .18 * (1 - eo(p)) : 1;
      P.el.style.display = on ? 'block' : 'none';
      P.el.style.zIndex = i === si ? 2 : 1;
      P.el.style.transform = `translate(${c.x.toFixed(2)}px,${c.y.toFixed(2)}px) scale(${(c.s * kick).toFixed(4)})`;
      const bl = i === si && i ? (1 - p) * 16 : 0, dim = S.dim || 1;
      P.el.style.filter = `blur(${bl.toFixed(2)}px) brightness(${(dim * (i === 0 ? eo(cl(t / .5)) : 1)).toFixed(3)})`;
      P.strips.forEach((st, k) => { const w0 = S.t0 + d * .72 + k * .04, q = eo(cl((t - w0) / .3));
        st.style.clipPath = `inset(${((1 - q) * 100).toFixed(2)}% 0 0 0)`; });
    });
    const p = si ? cl((t - SCENES[si].t0) / .45) : 1;
    flash.style.opacity = (si ? .32 * Math.pow(1 - p, 2) : 0).toFixed(3);
    flare.style.transform = `translate(${(300 + 380 * Math.sin(t * .17)).toFixed(1)}px,${(560 + 160 * Math.sin(t * .11 + 1)).toFixed(1)}px)`;
    const k = Math.floor(t * 12); grain.style.transform = `translate(${k * 37 % 40 - 20}px,${k * 61 % 40 - 20}px)`;
    // bingkai siaran
    Object.entries(bc).forEach(([i, el]) => { const S = SCENES[+i], a = cl((t - S.t0 - .3) / .35), z = cl((S.t1 - .3 - t) / .3);
      const on = +i === si; el.style.display = on ? 'block' : 'none'; el.style.opacity = (on ? Math.min(eo(a), z) : 0).toFixed(3);
      el.style.transform = `scale(${(1.06 - .06 * eo(a)).toFixed(4)})`; });
    { const S = SCENES[0]; zoom1.textContent = '×' + Math.round(1 + 7 * eio(cl((t - S.t0 - .5) / (S.t1 - S.t0 - 1.2)))); }
    // bendera
    { const S = SCENES[6], on = si === 6; flag.style.display = on ? 'block' : 'none';
      const fEnd = S.t0 + (S.t1 - S.t0) * .66 + .5;   // bendera ilustrasi memberi tempat ke foto asli
      flag.style.opacity = (on ? Math.min(cl((S.t1 - .2 - t) / .3), cl((fEnd - t) / .3)) : 0).toFixed(3); if (on) drawFlag(t, S.t0); }
    // teks
    LN.forEach(({ L, el, words, dir }) => { const { a, b } = span(L.s, L.at, L.until);
      el.style.display = t >= a - .01 && t <= b + .32 ? 'block' : 'none';
      words.forEach((w, n) => { const q = eo(cl((t - a - n * .07) / .45)), x = cl((t - b) / .3);
        let tr;
        if (L.fx === 'push') tr = `translateY(${(-x * 24).toFixed(2)}px) scale(${(1 + .35 * (1 - q)).toFixed(4)})`;
        else if (L.fx === 'side') tr = `translate(${(70 * dir * (1 - q)).toFixed(2)}px,${(-x * 24).toFixed(2)}px)`;
        else tr = `translateY(${(18 * (1 - q) - x * 20).toFixed(2)}px)`;
        w.style.transform = tr; w.style.transformOrigin = L.align === 'right' ? '100% 100%' : L.align === 'center' ? '50% 100%' : '0 100%';
        w.style.opacity = (q * (1 - x)).toFixed(3);
        w.style.filter = `blur(${((1 - q) * 12).toFixed(2)}px)`; }); });
    EL.forEach(({ E, el }) => { const { a, b } = span(E.s, E.at, E.until), q = eo(cl((t - a) / .4)), x = cl((t - b) / .3);
      el.style.display = t >= a - .01 && t <= b + .32 ? 'block' : 'none';
      el.style.opacity = (q * (1 - x)).toFixed(3);
      el.style.transform = `translateY(${(30 * (1 - q) - 20 * x).toFixed(2)}px) scale(${(.92 + .08 * q).toFixed(4)})`; });
  }
  const imgsReady = Promise.all([...document.querySelectorAll('#plates img, #copy img')].map(i => i.decode().catch(() => {})));

