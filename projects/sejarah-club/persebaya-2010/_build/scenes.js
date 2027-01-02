  /* ===================== SCENES (Tahap 2: t0/t1 ESTIMASI 2,5 kata/detik + jeda 0,6; W:p:kata = waktu kata di paragraf p) ===================== */
  const DURATION = @DUR@;
  // cam: a → b = [pos xyz, target xyz, fov]; fb = fokus DOF di bola
  const SCENES = [
    { id: 's01', t0: @T0:1@, t1: @T1:1@, top: 150, al: 'left', big: 'Laga yang <em>tak pernah</em> dimainkan', lab: 'Persebaya turun kasta · 2010', pnl: '',
      cam: { a: [0, 8, 46, 0, 1.5, -8, 40], b: [0, 2.4, 15, 0, 1.4, -30, 40] }, ap: .22, fb: 1, rama: { pos: 'kanan', size: 400, pose: 'think' } },
    { id: 's02', t0: @T0:2@, t1: @T1:2@, top: 150, al: 'right', big: 'Baru <em>promosi</em>', lab: 'Liga Super Indonesia 2009/10',
      pnl: `<div class="chip" data-in="@W:2:promosi@">Tim promosi musim itu</div>
            <div class="chip" data-in="@W:2:Salah@">Salah satu laga <em>tersubur</em> · 9 gol</div>
            <div class="score" data-in="@W:2:lima@"><b>5</b><span>PERSEBAYA<br>PERSiWA · 15 NOV 2009</span><b>4</b></div>`,
      cam: { a: [-34, 27, 86, -6, 0, 2, 36], b: [12, 25, 82, 6, 0, 2, 36] }, ap: .1, rama: { pos: 'kiri', size: 380, pose: 'present' } },
    { id: 's03', t0: @T0:3@, t1: @T1:3@, top: 150, al: 'left', big: 'Dijadwal <em>ulang</em> berkali-kali', lab: 'Tandang ke Persik Kediri',
      pnl: `<div class="tk" data-in="@W:3:Kediri,@"><i class="bar"></i><div class="mn"><small>PERSIK vs PERSEBAYA · ISL 2009/10</small><b>KEDiRi</b></div><span class="stp" data-st="@W:3:Kediri,+0.6@">DiTUNDA</span></div>
            <div class="tk" data-in="@W:3:Yogyakarta,@"><i class="bar"></i><div class="mn"><small>PERSIK vs PERSEBAYA · ISL 2009/10</small><b>YOGYAKARTA</b></div><span class="stp" data-st="@W:3:Yogyakarta,+0.7@">DiTUNDA</span></div>
            <div class="chip" data-in="@W:3:digelar.@">Laga tak juga <em>digelar</em></div>`,
      cam: { a: [-70, 120, 165, 0, 0, -12, 34], b: [-48, 100, 140, 0, 0, -10, 34] }, ap: .06, rama: { pos: 'kanan', size: 380, pose: 'shrug' } },
    { id: 's04', t0: @T0:4@, t1: @T1:4@, top: 150, al: 'right', big: 'izin <em>dicabut</em>', lab: 'Kamis · 5 Agustus 2010',
      pnl: `<div class="chip" data-in="@W:4:Brawijaya@">Stadion Brawijaya, Kediri: <em>batal</em></div>
            <div class="chip" data-in="@W:4:Polisi@">Polisi: alasan <em>keamanan</em></div>`,
      cam: { a: [44, 2.2, 23, -8, 9, -55, 40], b: [37, 2.0, 17, -8, 9, -55, 40] }, ap: .2, sat: .6, rama: { pos: 'kiri', size: 380, pose: 'shocked' } },
    { id: 's05', t0: @T0:5@, t1: @T1:5@, top: 150, al: 'left', big: 'Palembang, <em>hari terakhir</em>', lab: 'Minggu · 8 Agustus 2010',
      pnl: `<div class="chip" data-in="@W:5:Palembang,@">Stadion Gelora Sriwijaya Jakabaring</div>
            <div class="chip" data-in="@W:5:menolak@">Persebaya <em>menolak datang</em></div>
            <div class="chip" data-in="@W:5:Menurut@">Menurut mereka: Persik yang seharusnya kalah WO</div>`,
      cam: { a: [-54, 17, -60, 14, 0, 6, 40], b: [-46, 15.5, -55, 14, 0, 6, 40] }, ap: .14, rama: { pos: 'kanan', size: 380, pose: 'think' } },
    { id: 's06', t0: @T0:6@, t1: @T1:6@, top: 150, al: 'left', big: 'Persik menang <em>WO 3–0</em>', lab: 'Keputusan Badan Liga Indonesia',
      pnl: `<div class="tbl c3" data-in="@W:6:klasemen@"><div class="r h"><span>#</span><span>KLASEMEN AKHIR</span><span>POIN</span></div>
              <div class="r"><span>15</span><span>PELITA JAYA</span><span>39</span></div><div class="r"><span>16</span><span>PERSIK</span><span>39</span></div>
              <div class="r me"><span>17</span><span>PERSEBAYA ▼</span><span>36</span></div></div>
            <div class="chip red" data-in="@W:6:Turun@">Turun kasta</div>`,
      cam: { a: [16, 6, 15, 108, 22, 0, 38], b: [30, 8, 8, 108, 22, 0, 34] }, ap: .14, rama: { pos: 'kanan', size: 360, pose: 'facepalm' } },
    { id: 's07', t0: @T0:7@, t1: @T1:7@, top: 150, al: 'left', big: 'Kalau WO milik <em>Persebaya</em>', lab: 'Hitungan kami · poin, lalu selisih gol',
      pnl: `<div class="tbl c4"><div class="r h"><span>#</span><span>KALAU WO DIBALIK</span><span>SG</span><span>POIN</span></div>
              <div class="r up" data-in="@W:7:sembilan@"><span>15</span><span>PERSEBAYA</span><span>−10</span><span>39</span></div>
              <div class="r me" data-in="@W:7:Pelita@"><span>16</span><span>PELITA JAYA</span><span>−11</span><span>39</span></div>
              <div class="r" data-in="@W:7:Pelita+0.5@"><span>17</span><span>PERSIK</span><span>−20</span><span>36</span></div></div>
            <div class="chip" data-in="@W:7:pley@">Persebaya ke <em>play-off</em> · Pelita Jaya turun</div>`,
      cam: { a: [58, 17, 10, 108, 23, 0, 30], b: [66, 19, 5, 108, 23, 0, 26] }, ap: .08, sat: .75, rama: { pos: 'kanan', size: 360, pose: 'present-2' } },
    { id: 's08', t0: @T0:8@, t1: @T1:8@, top: 150, al: 'right', big: '<em>Tujuh tahun</em>, dua Persebaya', lab: 'Dualisme 2010–2017',
      pnl: `<div class="chip" data-in="@W:8:Bonek@">Bonek tetap di belakang <em>Persebaya 1927</em></div>
            <div class="seasons"><span data-in="@W:8:Delapan@">8 JAN 2017 · DiAKUi PSSi</span></div>
            <div class="seasons"><span data-in="@W:8:juara@">JUARA LIGA 2 · 2017</span></div>`,
      cam: { a: [-26, 16, 63, 0, 9, -45, 44], b: [-14, 17, 61, 0, 10, -45, 44] }, ap: .3, rama: { pos: 'kiri', size: 400, pose: 'cheer' } },
    { id: 's09', t0: @T0:9@, t1: @T1:9@, top: 150, al: 'center', big: 'Benar menolak, atau <em>salah langkah</em>?', lab: '',
      pnl: `<div class="chip" data-in="@W:9:Tulis@">Tulis di komentar · share ke Bonek · <em>follow</em></div>
            <div class="chip" data-in="@W:9:Besok:@">Besok: <em>Persija</em></div>`,
      cam: { a: [0, 34, 76, 0, 0, 0, 40], b: [0, 92, 130, 0, 0, 0, 40] }, ap: .06, rama: { pos: 'tengah', size: 520, pose: 'point-down' } },
  ];
  const SF = n => `../../_shared/sfx/sfx_${n}.wav`;
  const WH = SF('whoosh'), POP = SF('pop'), CLK = SF('click'), TAP = SF('tap'), DUK = SF('duk'), TW = SF('twinkle'), CRW = SF('crowd');
  const at = (id, lt) => +(SCENES.find(s => s.id === id).t0 + lt).toFixed(2);
  const SFX = [
    ...SCENES.slice(1).map(s => ({ t: +(s.t0 + 0.02).toFixed(2), file: WH, vol: 0.14 })),
    { t: at('s01', .2), file: CRW, vol: 0.14 }, { t: at('s02', @W:2:lima@), file: CRW, vol: 0.16 }, { t: at('s02', @W:2:lima@), file: POP, vol: 0.14 },
    { t: at('s03', @W:3:Kediri,@), file: TAP, vol: 0.15 }, { t: at('s03', @W:3:Kediri,+0.6@), file: DUK, vol: 0.14 },
    { t: at('s03', @W:3:Yogyakarta,@), file: TAP, vol: 0.15 }, { t: at('s03', @W:3:Yogyakarta,+0.7@), file: DUK, vol: 0.14 },
    ...[0, 1, 2, 3, 4, 5].map(k => ({ t: at('s04', .8 + k * .35), file: CLK, vol: 0.14 })),
    ...[0, 1, 2, 3, 4, 5].map(k => ({ t: at('s05', .3 + k * .25), file: CLK, vol: 0.13 })), { t: at('s05', @W:5:menolak@), file: POP, vol: 0.14 },
    { t: at('s06', .5), file: DUK, vol: 0.15 }, ...[0, 1, 2, 3, 4, 5].map(k => ({ t: at('s06', 5.2 + k * .45), file: CLK, vol: 0.13 })),
    { t: at('s07', @W:7:sembilan@), file: TAP, vol: 0.15 }, { t: at('s07', @W:7:Pelita@), file: TAP, vol: 0.15 }, { t: at('s07', @W:7:pley@), file: POP, vol: 0.14 },
    ...[0, 1, 2, 3, 4, 5].map(k => ({ t: at('s08', .2 + k * .2), file: CLK, vol: 0.13 })), { t: at('s08', 2.4), file: CRW, vol: 0.16 }, { t: at('s08', @W:8:juara@), file: TW, vol: 0.14 },
    { t: at('s09', @W:9:Tulis@), file: TAP, vol: 0.15 }, { t: at('s09', @W:9:Besok:@), file: POP, vol: 0.14 },
  ].sort((a, b) => a.t - b.t);
  const AUDIO_ENV = /*ENV*/[]/*ENV*/;
