# Aturan Standar Video Project (ChillDev × @ramarvctr_) — v2

Aturan ini wajib untuk setiap video vertikal (`9:16`) baru di repo ini. Ini satu-satunya sumber aturan; `AGENTS.md` dan `projects/AGENTS.md` hanya symlink ke file ini, jadi **edit di sini saja**.

- **v2 (16 Nov 2026)**: format kartu + Rama besar diganti dengan **motion graphic penuh bergaya Bang Motion** + **Rama voxel kecil** yang pindah posisi per scene. Contoh frame: `projects/_shared/format-baru/contoh-1..4.png`.
- **Rama stiker (7 Des 2026)**: Rama voxel/Rama Flow untuk video baru diganti **stiker PNG 17 pose** tanpa animasi mulut (bagian 4). Lebih ringan, tidak perlu Wav2Lip.
- Aturan lama (v1, kartu Zona 2 + headline Zona 3 + Rama PNG 740px) disimpan di `.agents/rules/video-project-standard.v1-lama.md`. Project lama tidak wajib diubah.
- **Template v2**: `projects/_template/index.html` sudah v2 (header ramping, Rama stiker per scene, panel **Cek Aturan Video v2**). Template v1 disimpan di `.agents/rules/template-v1-lama.html`. Panel cek: `node projects/_shared/scripts/check.mjs projects/<nama> [--tahap2]`.

---

## Alur Kerja Wajib: Bang Motion → HTML → VO → Render

Setiap video baru memakai **menu style channel** (bagian 3) dan perkakas teknis skill **Bang Motion** (`.agents/skills/skill-motion/SKILL.md`: anti-PPT, determinisme, resep teknik, starter), lalu melewati 3 tahap. **Berhenti di akhir Tahap 1 dan Tahap 2**, lalu tunggu jawaban user. VO dibuat dengan **OmniVoice** (bagian 5.2) setelah user menyetujui script VO; jangan generate VO atau render sebelum itu.

### Tahap 1 — Pilih style (BERHENTI, tunggu konfirmasi)
1. Baca bagian 3 aturan ini, lalu `SKILL.md` (larangan struktural), `references/anti-ppt.md`, dan `references/techniques.md` sebagai perkakas teknis.
2. Pahami topik, tulis **draf narasi singkat per scene**.
3. Tawarkan **3 pilihan style** (boleh 4) dari menu channel di bagian 3.1. Tiap pilihan wajib berisi:
   - nama style channel dan alasan cocok dengan topik;
   - **konsep**: sudut kamera, komposisi, dan cara dunia menjelaskan isi VO (bukan hanya kulit);
   - **style brief** ringkas: palet (hex + sumber dari dunia style itu atau dari klub/topik), font display + pendamping, gerak latar, permukaan latar, gaya render objek, tanda tangan gerak, transisi antar-scene, satu momen istimewa;
   - rencana posisi Rama per scene (bagian 4);
   - **style frame 1080×1920 buatan sendiri** di `projects/<nama>/style-options/opsi-<x>.html`, dipotret dengan
     `node projects/_shared/scripts/still.mjs projects/<nama>/style-options/opsi-a.html 0 projects/<nama>/style-options/opsi-a.png`
   - Ketiga opsi berasal dari **tiga style berbeda** di menu dan berbeda di **konsep, sudut kamera, dan komposisi**. Satu dunia/builder yang hanya diganti palet dan font dihitung satu opsi, bukan tiga.
4. Tampilkan semuanya dan minta user memilih (boleh gabungan). **Jangan lanjut sebelum user konfirmasi.**

### Tahap 2 — Bangun HTML + script VO (BERHENTI, tunggu persetujuan script)
1. Bangun `projects/<nama>/index.html`: dunia/panggung visual sesuai style terpilih, SCENES, Rama stiker, SFX. Mulai dari starter Bang Motion yang sesuai gayanya (`assets/starter-*.html`) untuk arsitektur, lalu terapkan kontrak bagian 6 (kanvas, `seekTo`, `window.OPENER`, Rama, lip-sync).
2. Karena VO belum ada, `t0/t1` memakai **estimasi** (± 2,5 kata per detik + jeda 0,4 detik antar-scene). Hapus VO demo bawaan template (`vo.mp3`, `audio_envelope.json`) dan kosongkan envelope (`/*ENV*/[]/*ENV*/`), supaya preview tidak memakai suara demo.
3. Ambil style frame tiap scene untuk ditunjukkan ke user, dan jalankan cek manual bagian 7 (kecuali envelope).
4. Tulis `projects/<nama>/vo-script.txt` untuk OmniVoice (bagian 5.2):
   - satu paragraf per scene, dipisah satu baris kosong (tiap paragraf digenerate terpisah lalu disambung dengan jeda);
   - bahasa sesuai jenis konten (bagian 5.1); angka, simbol, dan istilah asing ditulis **seperti diucapkan** (`dua ribu dua puluh enam`, `dot env`, `Naik` untuk Nike, `Kamp Nu`). Singkatan yang dieja per huruf ditulis terpisah (`es ka`, `pe el te`) atau ditambahkan ke kamus `PRONOUNCE` di script;
   - baris komentar `#` di atasnya (dilewati OmniVoice): suara (`OmniVoice, clone suara Bagas`), nada, perkiraan durasi, jumlah scene, dan cara baca istilah.
5. **Jangan render dan jangan generate VO dulu.** Serahkan path `index.html`, style frame per scene, dan isi script VO di chat. Tunggu user menyetujui atau merevisi script.

### Tahap 3 — Pasang VO, sinkronkan, render
1. Generate VO dengan OmniVoice dari `vo-script.txt` yang sudah disetujui, lalu ubah jadi `projects/<nama>/vo.mp3` (VO bersih, tanpa SFX). Perintah di bagian 5.2. Dengarkan hasilnya (cek salah ucap); paragraf yang salah dibaca diperbaiki ejaannya di script lalu digenerate ulang. Kalau user mengirim audio sendiri, pakai audio itu.
2. Jalankan `node projects/_shared/scripts/envelope.mjs projects/<nama>`. Pakai titik tengah jeda yang dicetak sebagai `t0/t1` baru.
3. Sesuaikan timing beat visual, posisi Rama, dan SFX dengan kalimat VO sebenarnya.
4. Cek manual bagian 7 harus lolos semua. Cek cepat `--seconds 3`, lalu render penuh dengan `render.mjs`.
5. Hapus folder sisa cek (`frames/`, screenshot sementara) setelah MP4 final jadi.
6. Laporkan path MP4, durasi, dan screenshot akhir tiap scene.

### Pembagian wewenang Bang Motion vs aturan ini
- **Dari Bang Motion (perkakas)**: resep teknik (tipografi hidup, transisi, rig kamera, grain), uji anti-PPT (8 larangan struktural), determinisme, starter sebagai arsitektur.
- **Tetap dari aturan ini (menang kalau bentrok)**: **menu style channel (bagian 3)**, kanvas 9:16 + safe zone, header ramping, Rama stiker, larangan CSS `transition`, kontrak `seekTo`/`window.OPENER`, render lewat `render.mjs`, alur 3 tahap.
- Bagian Bang Motion yang **tidak dipakai**: tabel "Arah gaya", daftar gaya explainer 1–6, galeri `docs/gallery/` dan contoh `format-baru/gaya/` sebagai menu, autoplay + loop tanpa kontrol, `?debug=1`/`?clean=1`, `scripts/export-frames.mjs`, rasio 16:9/1:1, default "tanpa suara".

---

## 0. Struktur Folder

```text
projects/
├── _shared/
│   ├── brand/                # logo-youtube.svg, logo-instagram.svg, profile-pic/, banner/
│   ├── rama/                 # stiker/ (karakter video baru) + voxel/, flow/, PNG v1 (project lama)
│   ├── format-baru/          # contoh frame format v2
│   ├── sfx/                  # sfx_pop, sfx_whoosh, sfx_glitch, sfx_click, sfx_success
│   └── scripts/              # envelope.mjs, render.mjs, still.mjs, check.mjs
├── _template/                # v2: salin dengan cp -R projects/_template projects/<nama>
└── <nama-project>/           # satu folder per video; seri boleh part-1/, part-2/ …
    ├── index.html
    ├── vo.mp3
    ├── audio_envelope.json
    ├── vo-script.txt
    ├── style-options/        # style frame Tahap 1 (disimpan sebagai catatan keputusan)
    ├── <nama-project>.mp4
    └── assets/               # opsional, aset lokal project
```

Aset bersama dirujuk dengan path relatif `../_shared/...` (atau `../../_shared/...` dari folder part). Jangan salin aset ke tiap project.

---

## 1. Kanvas & Safe Zone (`1080 × 1920`, 30 FPS)

1. **Dimensi**: `1080 × 1920` px, **30 FPS**.
2. **Safe zone**: margin **`top 180`, `left 80`, `right 130`, `bottom 450`** → area aman `870 × 1290` (`x 80–950`, `y 180–1470`).
   - Kanan lebih lebar karena kolom tombol platform; bawah 450px untuk caption, username, dan tombol audio platform.
   - Semua **teks dan UI penting** wajib di dalam `#safe`:
     ```css
     #safe { position: absolute; top: 180px; left: 80px; width: 870px; height: 1290px; }
     ```
   - Boleh keluar dari safe zone: latar, dunia/panggung visual (bentuk, cahaya, objek dekoratif tanpa teks), dan **figur Rama**.
   - Dilarang ada teks, angka penting, atau lencana di bawah `y = 1470` atau di kanan `x = 950`.
3. **Tidak ada zona tetap.** Pembagian Zona 2 (kartu) / Zona 3 (headline dock) / Zona 4 (karakter 740px) dari v1 **dihapus**. Tata letak tiap scene lahir dari style dan isi VO. Yang dijaga hanya: header di baris atas `#safe`, teks di dalam safe zone, dan Rama tidak menutupi teks atau objek yang sedang dijelaskan.
4. **Latar tidak dikunci.** Latar krem bergrid v1 bukan default lagi. Latar mengikuti style channel (bagian 3), tidak boleh flat satu warna diam (Bang Motion Hukum #3 poin 5), dan boleh berganti warna dengan pemicu yang terlihat.

---

## 2. Header Ramping (wajib konsisten)

Satu baris flex di dalam `#safe` dengan `top: -60px` (mulai **y 120** di kanvas), `left: 0; right: -50px` → header terbentang **x 80–1000**, jarak kiri dan kanan sama-sama 80px dari tepi layar. Ini pengecualian safe zone khusus header (x sampai 1000, y mulai 120); konten scene tetap di safe zone biasa.

1. **Kiri — logo RSR** (menggantikan judul/topik video): `#rsr-logo`, monogram `_shared/brand/monogram/rsr-header.png` (sumber 320px, tampil setinggi 85px = sama dengan tinggi pill brand, merah `#E2231A`). **Header tidak memuat pill topik/judul video.**
2. **Kanan — pill brand dua baris** (`flex-direction: column`, sudut 18px), tipis semi-transparan dan kontras dengan latar:
   - baris 1: logo YouTube mono (isi `_shared/brand/logo-youtube-mono.svg`, 28px) + **`ChillDev`** (Plus Jakarta Sans 800);
   - baris 2: logo Instagram mono (isi `_shared/brand/logo-instagram-mono.svg`, 26px) + **`@ramarvctr_`** (JetBrains Mono 700).
   - Kedua logo mono ditanam inline sebagai `<svg>` supaya `currentColor` mengikuti warna teks pill. Logo YouTube/Instagram berwarna tidak dipakai di video v2.
3. Logo RSR dan pill **sejajar tengah vertikal** (`align-items: center`). Konten scene pertama dimulai paling cepat `top: 150px` di dalam `#safe`.
4. Dilarang nomor slide (`01 / …`) dan progress bar bersegmen.
5. Header boleh masuk dengan gerak di awal video, lalu diam; tidak ikut transisi scene.
6. Nama channel bisa berubah (calon: DEV UNITED). Kalau berubah, ganti teks `ChillDev` di sini dan di semua template sekaligus.

---

## 3. Style Visual Channel (sejak 29 Des 2026)

Menu gaya Bang Motion (tabel "Arah gaya", gaya explainer 1–6, galeri, `format-baru/gaya/`) **tidak dipakai lagi** untuk memilih style. Style diambil dari menu di bawah, yang diturunkan dari dunia bola Indonesia dan data penonton channel (laki-laki 25–44 tahun, suporter, 17,6 % menonton di TV bersama orang lain, Studio Insight 28 Des 2026). Bang Motion tetap dipakai sebagai perkakas teknis dan uji anti-PPT.

### 3.1 Menu style channel
Tiap style adalah **dunia**, bukan kulit: ia menentukan benda apa yang ada di layar, bagaimana kamera bergerak, dan bagaimana angka atau fakta muncul. Palet dan font di kolom "Bahan" adalah arah; nilai persisnya diturunkan per video dari klub, stadion, atau topik (3.3 poin 4).

| # | Style | Dunia & latar | Render & kamera | Tanda tangan gerak | Bahan (arah palet & font) |
|---|---|---|---|---|---|
| S1 | **Spanduk tribun** | kain spanduk, cat semprot, bendera berkibar, pagar tribun, asap flare | kain 3D/foto kain, kamera di pagar menatap ke tribun | spanduk dibentangkan per kata, tulisan disemprot | warna klub di atas kain kusam; font kuas/stensil + grotesk kondensasi |
| S2 | **Koreo tribun** | ribuan kartu warna di tribun, membentuk gambar atau angka | voxel/kartu 3D, kamera drone dari seberang tribun | kartu dibalik serempak membentuk angka, logo, atau wajah | warna klub jenuh + hitam; font display blok tebal |
| S3 | **Arsip koran olahraga** | kliping tabloid bola lama, halftone, kertas menguning, gunting dan selotip | foto arsip sebagai cutout, kamera menyusuri meja arsip | kolom koran dicetak/dilipat, headline distempel | sepia, hitam tinta, merah judul; serif koran + sans kondensasi |
| S4 | **Tiket & memorabilia** | tiket pertandingan, syal, pin, kartu anggota, buku program, dijajarkan di laci kaca | objek kertas & kain realistis, kamera makro bergeser antar-benda | tiket dirobek/dilubangi per babak, cap tanggal | warna kertas tiket + tinta biru stempel; font tiket mono + display era |
| S5 | **Papan skor stadion** | papan skor LED dot matrix atau papan angka manual, lampu jam stadion | panel 3D bercahaya, kamera dari tribun ke papan | angka berganti flip/dot per digit, jam berjalan | hitam panel + amber/hijau LED; font dot-matrix + grotesk |
| S6 | **Siaran TV lokal 90-an** | grafis siaran liga lama: lower third, skor pojok, bingkai CRT, garis scan | layar TV tabung di ruang nobar, kamera keluar-masuk layar | grafis siaran menyapu masuk, freeze frame + lingkaran replay | biru-merah siaran, krom; font TV 90-an + digital |
| S7 | **Maket arsitek** | stadion dari kardus, kertas putih, kayu balsa, lampu meja, penggaris | 3D clay/kertas, depth of field miniatur, kamera mengitari maket | potongan maket diangkat/dibelah, garis ukur ditarik dengan pensil | putih kertas, kardus, satu aksen warna klub; font teknik + tulisan tangan |
| S8 | **Papan taktik pelatih** | papan tulis/magnet, spidol, kapur garis lapangan, kerucut latihan | top-down + miring, pion magnet 3D, kamera di atas papan | spidol menggambar panah, magnet meluncur dan "klik" | hijau papan, putih kapur, spidol merah-biru; font marker + sans |
| S9 | **Stadion malam 3D** | stadion asli diilustrasikan 3D (Blender/three.js), lampu sorot, kabut, suporter bergerak | 3D realistis/ilustrasi, kamera drone dan sudut penonton | kamera terbang antar-sudut stadion, lampu menyala per babak | malam biru + warna klub di kursi + kuning lampu; font display tebal |
| S10 | **Warung nobar** | meja kayu, kopi, TV di dinding, kipas angin, kalender klub | 3D/foto interior hangat, kamera duduk di bangku | layar TV menampilkan fakta, benda di meja bereaksi (gelas bergetar saat gol) | kuning lampu, kayu, warna klub; font sans hangat + tulisan kapur |
| D1 | **Layar kerja dev** (konten dev) | editor, terminal, notifikasi, jendela browser hidup | UI dirakit ulang dari produk asli, kamera mendekat ke klik | kode diketik, error meledak merah, tombol ditekan | warna UI produk; font UI produk + mono |
| D2 | **Mesin di balik layar** (konten dev/tech awam) | server, kabel, paket data sebagai benda fisik kartun | kartun panggung flat, kamera di dalam panggung | paket data berjalan, lampu server berkedip | dari brand tool yang dibahas; font rounded tebal |

### 3.2 Style per pilar konten
Titik awal, bukan kunci. Opsi dari luar daftar boleh bila alasannya kuat dan ditulis di style brief.

| Pilar | Kandidat utama | Catatan |
|---|---|---|
| Kisah klub | S9 Stadion malam 3D, S3 Arsip koran, S4 Tiket & memorabilia, S6 Siaran TV 90-an | latar stadion 3D wajib untuk kisah klub; logo tiap masa + peta 2D tetap dipakai |
| Momen Klub Besar | S3 Arsip koran, S6 Siaran TV 90-an, S2 Koreo tribun | satu momen bertahun jelas; era lama cocok dengan penonton 25–44 tahun |
| Edukasi stadion | S7 Maket arsitek, S8 Papan taktik, S5 Papan skor, S9 Stadion malam 3D | stadion yang disebut di judul tampil di layar |
| Berita / laga / drama federasi | S1 Spanduk tribun, S5 Papan skor, S6 Siaran TV 90-an | cepat diproduksi, angka skor hidup |
| Kompilasi / voting | S2 Koreo tribun, S10 Warung nobar | CTA voting di dunia (kartu koreo, papan kapur warung) |
| Dev / AI / tech awam | D1 Layar kerja dev, D2 Mesin di balik layar | sedang diistirahatkan di rencana konten |
| CTA / penutup | mengikuti style video; boleh pindah ke medan warna brand oranye `#FF5500` dengan pemicu terlihat | — |

### 3.3 Hukum yang wajib (dari Bang Motion)
1. **Anti-PPT**: lolos 8 larangan struktural `SKILL.md` (tanpa section yang di-fade, ada benang merah visual, maks. 2 tingkat teks per adegan, tanpa Ken Burns sebagai satu-satunya gerak, transisi bukan cuma fade, mulai dari starter gayanya, bukan miniatur, bukan kerangka template).
2. **Deterministik**: semua visual fungsi murni dari waktu timeline. Tanpa `Math.random()`, `Date.now()`, `performance.now()` di logika visual, dan tanpa akumulasi per frame.
3. **Teks hidup, latar tunduk**: sentence case 500–600 sebagai default, kantong teks gelap (≤ 25 % luminance) atau terang (≥ 80 %), dua scene berturut-turut beda ukuran/arah masuk/posisi teks.
4. **Kebaruan**: video baru berbeda dari video sebelumnya di minimal 3 dari 4 (palet, font, bahasa latar, tanda tangan gerak). Dalam satu pilar, style channel yang sama tidak dipakai dua video berturut-turut kecuali seri. **Seri** (part-1, part-2, …, atau seri bernomor seperti Kisah Klub) boleh dan sebaiknya memakai style yang sama antar part.
5. **Entitas yang disebut wajib tampil**: tool, repo, klub, pemain, atau angka yang disebut VO muncul di layar saat disebut.
6. **Fakta**: angka (skor, star GitHub, harga, versi, tanggal, nominal) wajib sesuai sumber asli. Data contoh/isian tidak boleh masuk video final.

### 3.4 Anti-salin
Dilarang menyalin dunia/panggung dari project lain lalu mengganti teksnya. Yang boleh dipakai ulang hanya kerangka di aturan ini (header, Rama stiker, kontrak render) dan isi `_shared/`.

---

## 4. Karakter Rama Stiker (sejak 7 Des 2026)

Rama tampil sebagai **stiker PNG** (karakter berjersey hijau, garis tepi putih, latar transparan), bukan karakter yang beranimasi bicara. Ringan, dan tidak perlu dibuat ulang setiap VO diganti.

- Sumber: `projects/_shared/rama/stiker/rama-<pose>.png` (17 file, ± 21 MB), dibuat dari gambar Google Flow di `stiker/new/` dengan `~/lipsync/.venv/bin/python projects/_shared/rama/stiker/make-stiker.py` (peta file → pose ada di `POSE` dalam skrip). **Pakai ini untuk semua video baru.**
- Template v2 sudah memakai stiker (`const STIKER`, `PIMG`, `updateRama`). Dari folder part, ganti `STIKER` menjadi `'../../_shared/rama/stiker/'`.
- Project lama dengan Rama voxel (`rama-voxel.js`) atau Rama Flow (`rama-flow.js` + Wav2Lip) tidak wajib diubah. Komponen itu tetap ada, tetapi tidak dipakai untuk video baru.

1. **Ciri wajib**: rambut hitam, kacamata bingkai hitam tebal, alis tebal, kumis tipis, kulit sawo terang, jersey retro lengan panjang (adidas + lencana DEV) sesuai gambar di `stiker/new/`, garis tepi putih stiker. Tidak berganti baju di tengah video.
2. **Ukuran** (field `size` = tinggi stiker): default **300–440px**; CTA atau momen penekanan boleh sampai **580px**.
3. **Posisi per scene** (field `pos` di `SCENES`): `kiri`, `kanan`, `tengah`, atau `sembunyi`. `look` (−1 kiri … 1 kanan) memiringkan stiker ± 3° ke arah objek yang dijelaskan.
   - Rama boleh di luar safe zone, tetapi tidak boleh menutupi teks atau objek utama scene.
   - Perpindahan posisi wajib bergerak (meluncur, lompat, keluar-masuk frame), dihitung dari `curT`, bukan teleport atau fade.
   - Video cerita sendu boleh menyembunyikan Rama di sebagian besar scene.
4. **Pose** (field `pose`), crossfade + pop kecil ± 0,3 detik saat berganti:
   - Menjelaskan: `present`, `present-2` (telapak terbuka), `point` (telunjuk ke atas: fakta/angka), `arms-crossed` (opini, kesimpulan), `think` (pertanyaan, "kenapa?").
   - Emosi: `shocked` (kejutan), `sad` (kisah kelam), `angry` (drama, kekerasan, "usut tuntas"), `facepalm` (blunder, kebijakan aneh), `cheer` (gol, juara, rilis), `shrug` (belum jelas, simpang siur).
   - Situasi: `phone` (story IG, cuitan, rilis resmi), `shh` (bocoran, rumor).
   - Pembuka/CTA: `wave` (sapaan), `thumbs` (hasil bagus), `point-down` ("tulis di komentar", follow), `heart` (share, apresiasi).
   - Catatan jersey: `angry` dan `point` berjersey hijau, `sad` gelap, sisanya krem. Dalam satu video utamakan pose berjersey sama; pakai beda warna hanya bila emosinya memang perlu.
5. **Tanpa animasi mulut, kedip, atau lip-sync.** Supaya tetap hidup: napas `translateY = sin(t·2,8)·2,5px`, goyang pelan, dan mantul kecil saat VO bersuara (dari `AUDIO_ENV`; envelope tetap ditanam di Tahap 3).
6. Semua gerak stiker ditulis sebagai style yang dihitung di `seekTo()` (deterministik), tanpa CSS `transition`.

---

## 5. Narasi, Voiceover, SFX

1. **Gaya bahasa**:
   - Dev/AI: Gen-Z Jakarta natural (*"Ngaku!", "vibe coding", "rungkad berjamaah", "halu parah", "boncos token"*). Sebut **Antigravity IDE** dan nama tool/repo bila relevan.
   - Bola berita/drama: gaya komentator santai.
   - Bola kisah: pelan, bercerita, tanpa slang berlebihan.
   - CTA: "Ketik `<KATA>` di kolom komentar" + "Gas!" untuk konten dev; konten cerita boleh tanpa kata kunci.
2. **Generate VO: OmniVoice (default semua video baru)**
   - Model lokal `k2-fsa/OmniVoice`, terpasang di `~/omnivoice/.venv` (gratis, offline, Apple GPU `mps`). Dipakai di futsal-ffi-pssi (part 3 shorts, part 4, part 5, prequel), arafs-sfc-jersey, dan nike-ucl-matchball.
   - **Suara default: "suara Bagas"** (clone, sejak 24 Nov 2026; cowok muda, dalam, kalem), acuan `projects/_shared/voices/ref-suara-bagas.wav` (9,1 detik pertama sampel ElevenLabs "Bagas - Deep & Relaxed", pertama dipakai di capcut-pro-resmi). Seri wajib memakai acuan yang sama di semua part, jadi seri lama yang sudah memakai suara A (`ref-suara-a.wav`, futsal part 4/5/prequel) tetap memakai suara A. Sampel lain (B, C) ada di `futsal-ffi-pssi/part-3/shorts/sampel/`; ganti suara hanya kalau user minta.
   - Perintah (dari root repo):
     ```bash
     ~/omnivoice/.venv/bin/python projects/_shared/scripts/omnivoice-clone.py \
       --ref projects/_shared/voices/ref-suara-bagas.wav \
       --script projects/<nama>/vo-script.txt --out projects/<nama>/vo.wav [--gap 0.6] [--speed 1.0]
     ffmpeg -y -i projects/<nama>/vo.wav -ar 44100 -ac 1 -b:a 192k projects/<nama>/vo.mp3
     ```
     `--gap` = jeda antar-paragraf (0,6 dtk default; cerita sendu 0,8). `--speed` mengatur tempo; jangan memotong jeda atau `atempo` sesudahnya karena merusak batas scene. ± 30 detik per kalimat pendek di Mac ini; muat model ± 20 detik sekali.
   - Kamus `PRONOUNCE` di `omnivoice-clone.py` mengeja singkatan (PSSI, FFI, Plt, APBN, KLB). Tambahkan entri baru di sana, bukan di tiap script.
   - Setelah `vo.mp3` jadi, `vo.wav` dan file mentah lain (`_vo-raw.wav`, `_beat*.wav`) dihapus; repo hanya menyimpan `vo.mp3`.
   - Generate langsung di ElevenLabs (Putra/Dhani/Bagas) hanya untuk project lama atau bila user mengirim audio sendiri. Suara Bagas untuk video baru dibuat lewat clone OmniVoice di atas.
3. **VO & envelope**: satu `vo.mp3` bersih per video/part. Batas scene dari `silencedetect=noise=-32dB:d=0.22` (dicetak `envelope.mjs`), pakai titik tengah jeda. Envelope 30fps dari PCM 44.1kHz s16le mono VO sebelum SFX, **`vol = min(1, 2.265 × RMS^0.78)`**. Jalankan ulang `envelope.mjs` setiap VO diganti.
4. **SFX**: array `SFX` (`{ t, file, vol }`) diekspos lewat `window.OPENER.SFX`, dicampur oleh `render.mjs`. File dari `_shared/sfx/`, volume `0.14–0.16`. Musik latar boleh (`assets/bgm.*`) bila style memintanya, volume jauh di bawah VO.

---

## 6. Kontrak Deterministik & Render

1. `index.html` wajib menyediakan `window.seekTo(sec)` dan `window.OPENER = { ready: true, DURATION, FPS, WIDTH, HEIGHT, SCENES, SFX, seek }`.
2. Dunia visual, teks, header, posisi, pose, dan gerak stiker Rama sepenuhnya ditentukan oleh `curT`. Satu timeline GSAP, di-`seek(curT)`.
3. **Dilarang CSS `transition`** dan animasi CSS `@keyframes` untuk state yang terlihat; semua lewat GSAP/fungsi waktu.
4. Mode render: `index.html?render=1` (kontrol dan garis bantu disembunyikan, skala 1:1). Mode preview boleh punya kontrol play/scrub kecil di luar kanvas.
5. Render: `node projects/_shared/scripts/render.mjs projects/<nama>` (Puppeteer → PNG per frame → `ffmpeg libx264 -crf 18 -r 30`, audio AAC 192k). Cek cepat dengan `--seconds 3`. Halaman ber-WebGL dirender dengan flag `--use-angle=swiftshader --enable-unsafe-swiftshader` bila GPU headless gagal.

---

## 7. Cek Sebelum Render

Panel **Cek Aturan Video v2** (di `index.html` atau lewat `check.mjs`) wajib **0 gagal** sebelum render penuh. Di Tahap 2 pakai `--tahap2` (envelope belum ada). Butir yang tidak bisa dicek otomatis (anti-PPT, style brief, fakta) tetap dicek manual. Semua harus "ya":

- [ ] Kanvas 1080 × 1920, `#safe` = x80 y180 870×1290.
- [ ] Semua teks/angka/lencana di dalam `x 80–950`, `y 180–1470` di setiap scene (cek screenshot akhir tiap scene dengan garis bantu).
- [ ] Header lengkap: logo RSR di kiri + pill `ChillDev` | `@ramarvctr_` di kanan (nowrap, tidak terpotong); tanpa pill topik, nomor slide, atau progress bar.
- [ ] Lolos 8 larangan struktural anti-PPT Bang Motion.
- [ ] Style brief tertulis di `style-options/` dan berbeda dari video non-seri sebelumnya (3 dari 4).
- [ ] Rama stiker: ciri wajib lengkap, ukuran sesuai, tidak menutupi teks/objek utama, perpindahan posisi bergerak.
- [ ] `seekTo()` deterministik: screenshot di detik yang sama setelah seek acak identik.
- [ ] Tidak ada CSS `transition`/`@keyframes` pada state.
- [ ] Envelope ter-inline (Tahap 3) dan stiker Rama termuat.
- [ ] Angka dan nama sesuai sumber; tidak ada data isian.
- [ ] Tidak ada error di console saat `?render=1`.
