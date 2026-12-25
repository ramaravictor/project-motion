---
name: blender-video-3d
description: Membuat video vertikal 9:16 dengan latar 3D buatan Blender (stadion, tribun, gudang, kota low-poly hingga realistis) yang digerakkan di HTML + GSAP, lalu dirender jadi MP4 lewat kontrak seekTo repo ini. Gunakan saat user minta "animasi 3D", "pakai Blender", "buat stadion/tribun 3D", "koreo suporter 3D", "kamera bergerak keliling tribun", "seperti video sikatin/atap stadion", "kisah klub / sejarah klub" (stadion 3D + peta lokasi 2D + logo dari masa ke masa), atau ingin latar 3D realistis di video explainer bola. Skill ini melengkapi skill-motion (gaya) dan AGENTS.md (aturan video); kalau bentrok, AGENTS.md menang.
metadata:
  version: "1.1.0"
  updated: "2026-12-25"
  sumber: tribun-koreo, koreo-suporter-proses, bali-united-kisah, madura (Kisah Klub #19), persela (Kisah Klub #20)
---

# Blender → HTML (GSAP) → MP4

Pola kerja: **Blender membuat dunia 3D dan merender gambar**, **HTML + GSAP menggerakkan kamera, teks, dan Rama di atas gambar itu**, `render.mjs` merekam HTML jadi MP4. Blender tidak dipakai untuk teks atau UI; HTML tidak dipakai untuk geometri 3D.

Three.js termuat di template, tetapi di ketiga project tidak dipakai (0 pemanggilan `THREE.`). Pakai Three.js hanya bila butuh 3D yang benar-benar berubah tiap frame dan murah dihitung di browser (partikel, objek sederhana). Untuk stadion, ribuan kursi, dan cahaya realistis, Blender jauh lebih baik.

Selalu ikuti alur 3 tahap AGENTS.md (berhenti di Tahap 1 dan Tahap 2). Skill ini mengisi *cara* membangunnya.

## 0. Sebelum mulai

1. Baca `AGENTS.md`, lalu `skill-motion/SKILL.md` untuk style brief dan anti-PPT.
2. Kalau user memberi video referensi, unduh dengan `yt-dlp`, potret satu frame tiap 2 detik (`ffmpeg -vf fps=0.5`), dan tulis **tata bahasa kamera** serta **pola narasinya** (lihat §6). Jangan menebak isi video yang belum dilihat.
3. Kalau ada desain koreo/kain/spanduk, buat **board desain terpisah** (`board-koreo.html`) dan minta persetujuan sebelum dipasang ke 3D (§3).
4. **Kisah/sejarah klub** (lihat §2c, §4b, §6b): sejak awal kumpulkan (a) fakta bersumber di `riset/fakta.md` dengan kolom status, (b) **logo tiap masa** (Wikipedia, atau minta infografik evolusi logo ke user), (c) **lokasi kota** untuk peta 2D, (d) foto asli. Naskah yang hanya membahas satu tokoh/tragedi akan dinilai "kurang sejarah klubnya".

## 0b. Video board dulu (WAJIB, BERHENTI sebelum 3D)

Jangan menulis satu baris Python Blender sebelum user menyetujui video board. Ubah 3D itu mahal, ubah board murah.

Urutan: **video board → disetujui → studi sudut kamera / preview stadion → disetujui → Tahap 1 style (AGENTS.md) → Tahap 2 → Tahap 3.**

Buat `projects/<nama>/board.html` (halaman biasa, bukan video) berisi satu kartu per scene:
- babak (Hook / Masalah n / Solusi n / Puncak / Punchline / CTA) dan judul scene;
- **VO lengkap** per scene + estimasi waktu (2,5 kata/detik), total durasi dan jumlah kata di atas halaman;
- caption 1–3 kata dengan kata kunci ditandai `[…]`;
- callout/istilah yang berdiri di dunia 3D (mis. `1 KURSI = 1 PIKSEL`, `B · 12 · 07`);
- **sketsa komposisi SVG 270×480** (rasio 9:16) dengan tombol garis safe zone;
- catatan kamera (sudut dari §2 + geraknya: drone push-in, tilt, pull, top-down…);
- pose dan posisi Rama, SFX;
- panel pola narasi dan frame video referensi (bila ada), serta daftar foto referensi user;
- catatan jujur: fakta yang belum dicek, klub/desain fiktif, hal yang dihindari (flare, logo asli).

Potret board (`style-options/board.png`), serahkan path-nya, lalu **berhenti dan tunggu** persetujuan atau revisi. Revisi board (urutan scene, VO, kamera) diselesaikan di sini, bukan setelah 3D jadi.

## 1. Membangun dunia di Blender (prosedural, numpy)

Jalankan headless, cepat, dan bisa diulang:
```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python blender/stadion.py -- <out> <RES%> [kamera,..] [siang|malam]
```
Contoh lengkap: `scripts/stadion.py` (mangkuk stadion 360°: 2 tingkat, concourse, tangga, vomitory + terowongan, atap space frame + membran, fasad, lapangan bermarka, layar, kota; ±600 ribu face, bangun 0,2 detik).

Teknik inti:
- **Kelas `Mesh` numpy**: kumpulkan ribuan box/batang/quad dalam array, lalu satu objek lewat `foreach_set` (`co`, `vertex_index`, `loop_start`). Jangan `bpy.ops.mesh.primitive_*` per kursi, itu ribuan kali lebih lambat.
- **Warna per face** di atribut `FLOAT_COLOR` domain `FACE` bernama `c`, dibaca node Attribute di material. Satu material bisa mewarnai 400 ribu kursi berbeda (mosaik, VIP, variasi hash).
- **Denah** sebagai fungsi `path(d)` (persegi panjang membulat di-offset keluar). Jumlah titik per potongan dikunci (`COUNTS`) supaya strip baris bersebelahan bisa disambung jadi quad.
- **Acak deterministik**: `hsh(i) = frac(sin(i·12.9898+78.233)·43758.5453)` atau `random.Random(seed)`. Hasil render harus sama setiap dijalankan.
- **Scene per adegan** (`scene.py`) meng-`exec` bagian bangun dari `stadion.py`, lalu menambah objek adegan (penonton, kertas, kain, tali, korlap, gudang) dan menyalakan/mematikan objek per scene lewat `hide_render`. Satu file, 16 kamera, sekali jalan.
- **Proyeksi titik 3D ke layar** untuk menempelkan label HTML ke objek: `world_to_camera_view` → `[x·1080, (1−y)·1920]`, cetak di log (`PROJ s05 kursi [540, 960]`), lalu pakai di `SCENES[].pin.p`.

### Realisme (kalau user minta "realistis")
- Material: noise **Object coords** + ColorRamp untuk variasi warna, Bump tipis; beton kasar (rough .88), plastik kursi (rough .36, sedikit coat), baja metalik (.75), rumput (bump .35).
- Siang: `ShaderNodeTexSky` (baca enum `sky_type`, pakai yang bukan PREETHAM/HOSEK), matahari 34° + kabut volume sangat tipis (density ±0.0005).
- Malam: dunia hampir hitam, SPOT di cincin atap ke lapangan, AREA isi besar tanpa bayangan, kabut ±0.0012.
- EEVEE: `taa_render_samples 64`, raytracing SCREEN, fast GI, AgX + "Medium High Contrast". Bungkus tiap `setattr` dengan try/except (nama properti beda antar versi).
- Waktu render: siang/malam ±2–6 detik per frame 1080×1920. Kalau satu render tiba-tiba ratusan detik, ukur ulang sekali sebelum menyimpulkan mahal.

### Jebakan yang sudah terjadi
| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Rumput terlihat abu-abu | bidang plaza lebih tinggi dari lapangan | turunkan plaza/tanah di bawah z lapangan |
| Gedung menutupi kamera drone | kota acak di garis pandang | kosongkan koridor pandang kamera saat membangkitkan gedung |
| Celah abu-abu di tribun | kamera di baris vomitory / terlalu rendah | pindah ke baris tanpa vomitory, setinggi kepala duduk |
| Mosaik kertas tidak kelihatan | kertas rebah di dudukan, tertutup sandaran | kertas **berdiri menutup sandaran**, menghadap lapangan |
| Merah kertas menyatu dengan kursi oranye | warna terlalu dekat | pakai warna kontras dengan kursi (hijau/putih/hitam) |
| "Shadow buffer full" | banyak lampu kecil berbayangan | `use_shadow=False` untuk flare/lampu kecil |
| Scene terang, teks putih tidak terbaca | lampu/lantai/kertas pucat | gelapkan lantai & meja, sorot sempit ke objek, plus pelat gelap di subtitle (§4) |
| NameError lewat MCP Blender | tiap panggilan namespace baru | definisikan ulang variabel di tiap panggilan |
| Shader node tidak ketemu | nama node dilokalkan | cari lewat `n.type == "BSDF_PRINCIPLED"`, bukan nama |
| Angka/teks di objek (nomor jersey) tidak terlihat | ditaruh di belakang kain, tanda offset normal terbalik | offset ke arah depan: `+ normal * .05 * s`, cek dari kamera |
| Peta 3D Cycles render 15+ jam, Mac lag | peta dibuat di Blender | peta = citra satelit 2D di HTML (§2c); Blender hanya untuk stadion/properti |

Setelah render: susun **contact sheet** (`ffmpeg -pattern_type glob -i '*.png' -vf "scale=270:480,tile=8x2"`) dan **lihat sendiri** tiap frame yang mencurigakan dalam ukuran besar. Jangan menyatakan hasil benar sebelum dilihat.

## 2. Tata bahasa kamera (jangan satu POV)

Daftar sudut dari studi video referensi (sikatin "atap stadion"), semuanya ada di `CAMS` `stadion.py`:

| Sudut | Kegunaan |
|---|---|
| Drone / aerial | establishing, hook, CTA |
| Sudut atas (pojok tingkat atas) | menyeberang mangkuk diagonal |
| Top-down menembus atap | peta, grid, alamat kursi |
| Balik kursi (over the shoulder) | "dari mata penonton" |
| Sepanjang baris (tele) | ritme kursi, kru memasang |
| Lapangan ke ujung (setinggi mata) | reveal koreo |
| Mendongak (worm's eye) | atap, rangka |
| Terowongan / vomitory (one-point) | rahasia, masuk stadion |
| Pojok lapangan | tribun melengkung |
| Bibir tingkat atas | melihat tingkat bawah |

Gerak kamera tidak dirender di Blender untuk tiap frame (lambat). Cukup **satu frame kunci per scene** (resolusi penuh, JPG q3), lalu HTML yang menggerakkannya (§4). Animasi Blender sungguhan (kartu bergelombang, orang lompat, kamera maju) hanya untuk momen istimewa: render sekuens JPG 15 fps (`scripts/anim-sekuens.py`, `scripts/push-kamera.py`, keduanya memakai `scripts/tribun.py` dengan `animate(t)` deterministik) dan putar di canvas dengan `drawSeq(t)`.

## 2b. Dunia selain stadion

Polanya sama untuk kota, gudang, jalan raya, ruang server, kelas, pasar. Tulis builder baru `blender/<dunia>.py` dengan kerangka:

1. **Header CLI** `-- <out> <RES%> [kamera,..] [siang|malam]`, hapus semua objek, `T0 = time.time()`.
2. **Ukuran nyata dalam meter** (pintu 2,1 m, meja 0,75 m, lantai gedung 3,5 m, jalur jalan 3,5 m, rak server 2 m). Skala yang benar membuat lensa dan sudut kamera terasa nyata.
3. **Lantai/tanah dan dinding** dari `Mesh.boxes`; lantai di z sedikit di bawah 0, objek di atas 0 (cegah tumpang tindih seperti rumput tertutup plaza).
4. **Objek berulang** (kursi, rak, mobil, jendela, orang) sebagai array posisi + `boxes/bars` sekali panggil; variasi warna lewat `hsh(i)`, bukan acak.
5. **Material** lewat `mat_attr` (beton, plastik, logam, kain, kaca = rough rendah + metal 0).
6. **Cahaya**: siang = sky + matahari; malam/ruang dalam = AREA lemah untuk isi + SPOT sempit ke objek utama (ruang dalam terang = teks sulit terbaca).
7. **Daftar kamera `CAMS`** `(nama, lokasi, target, lensa)`, minimal 6 sudut berbeda.
8. **Sheet dan cek visual** sebelum lanjut.

Sudut kamera per jenis dunia:

| Dunia | Sudut wajib |
|---|---|
| Kota / jalan | drone tinggi, street level setinggi mata, top-down persimpangan, tele sepanjang jalan, dari dalam kendaraan, mendongak ke gedung |
| Ruang dalam (gudang, kelas, server) | sudut ruangan 16–18 mm, top-down meja/lantai, tele sepanjang lorong/rak, close-up objek, dari pintu (one-point), dari balik objek (over the shoulder) |
| Lapangan terbuka / alam | drone, setinggi mata, rendah dekat tanah, siluet terhadap langit |

Catatan lensa: 16–20 mm untuk ruang sempit dan kesan megah, 24–30 mm untuk umum, 35–50 mm untuk tele/kompresi. Kamera jangan menembus dinding: cek `clip_start` dan posisi kamera terhadap objek.

`scripts/scene-contoh.py` menunjukkan cara memakai builder dunia + objek adegan per scene; salin ke project lalu ganti objek dan dict `SC`.

Stadion klub sungguhan (Persela, Surajaya): minta foto udara dari user, lalu salin `stadion.py` jadi `blender/<stadion>.py` dan sesuaikan bentuknya (satu tingkat, tribun utama beratap lengkung, fasad, menara lampu lattice, warna kursi klub, sawah/rumah sekitar). Tambah kamera `udara-ref` yang meniru sudut foto user. Properti cerita (ruang ganti dengan loker bernomor, loker nomor 1 kosong, jersey berbingkai, rak trofi + sorot) dibangun di koordinat jauh dari stadion (mis. `R0 = (0, −1500, 0)`) supaya tidak saling terlihat.

## 2c. Peta lokasi 2D (bukan Blender)

Peta kota/rute dibuat di HTML dari **citra satelit NASA (domain publik)**, bukan 3D:
- Ambil sekali lewat NASA GIBS WMS (`BlueMarble_ShadedRelief_Bathymetry`, malam `VIIRS_Black_Marble`) untuk satu kotak lon/lat, simpan di `assets/nasa/` + `KREDIT.txt`. Kotak Jawa yang sudah ada: `projects/sejarah-club/madura/assets/nasa/relief.jpg` (lon 105.5–114.5, lat −5.5 – −9, 4096×1593); salin, jangan unduh ulang.
- `geo(lon, lat) = [(lon − lon0)/dLon · W, (lat0 − lat)/dLat · H]`. Koordinat kota dari Wikipedia.
- Zoom **eksponensial** `sc = s0 · (s1/s0)^p` (terasa seperti kamera turun), pusat bergeser linear dari pulau ke kota.
- Titik kota (cincin emas berdenyut), garis putus-putus jarak (`±49 km`), label laut/kota tetangga muncul tepat di kata VO.
- **Label wajib di-clamp ke safe zone** (`x = clamp(x, 84, 944 − lebar)`); label kota yang ikut zoom mudah keluar `x 950` (gagal `check.mjs`).
- Peta dipasang sebagai "pelat" scene (`map: true`), jadi transisi iris dan kamera tetap sama dengan scene lain.

## Isi `scripts/`

| File | Fungsi |
|---|---|
| `stadion.py` | builder stadion mangkuk 360° + 10 kamera, mode siang/malam |
| `scene-contoh.py` | frame kunci per scene (exec stadion.py + penonton, kertas, kain, gudang, proyeksi pin) |
| `tribun.py` | tribun satu sisi STAGE 1–7 + `animate(t)` (kartu, lompat, bendera, flare) |
| `anim-sekuens.py` | render sekuens animasi 15 fps dari `tribun.py` |
| `push-kamera.py` | sekuens kamera maju + DOF dari `tribun.py` |
| `align-whisper.py` | waktu kata whisper → kata script per paragraf |
| `make-bgm.py` | backsound orisinal deterministik |
| `mix-bgm.sh` | campur musik ke MP4 dengan ducking saat VO |
| `sisip-vo.py` | sisipkan paragraf VO baru ke `vo.mp3` lama tanpa generate ulang semua (§5b) |

Salin script ke `projects/<nama>/blender/` sebelum diubah; jangan mengedit salinan di skill untuk satu project.

## 3. Desain koreo/kain/spanduk: board dulu, lalu tekstur

1. Buat `board-koreo.html` yang menggambar desain di canvas. **Peta kursi harus memakai geometri kursi yang sama** dengan model (jumlah kolom, celah tangga, lubang vomitory). Contoh: 148 kolom × 22 baris, huruf ditaruh di zona yang tidak terpotong vomitory, baris diregangkan 1,3× supaya tidak gepeng dari lapangan, huruf diberi garis tepi satu kursi.
2. Hitung jumlah kertas per warna di board (angka dari model, bukan fakta lapangan).
3. Setelah disetujui, ekspor dari board: `canvas.toDataURL()` → `assets/koreo/kain.png`, `spanduk.png`, dan grid → `mosaik.json`.
4. Di Blender: `mosaic(x, baris)` membaca `mosaik.json`; kain dan spanduk di-*sample* dari PNG ke warna per face (konversi sRGB → linear, piksel alpha < .5 dibuang supaya spanduk berbentuk). Board dan 3D jadi satu sumber.

**Hak cipta**: tiru komposisi, warna, gaya huruf, dan tata letak referensi, tetapi **jangan salin tokoh/karakter atau logo milik orang lain** (anime, maskot klub). Ganti dengan tokoh buatan sendiri dan katakan terus terang ke user. Teks spanduk boleh disalin bila user minta persis.

## 4. HTML + GSAP di atas frame Blender

Mulai dari `projects/_template/index.html` (header, Rama stiker, panel cek). Lapisan dunia:

- `#bgs`: satu `<img>` per scene. `camAt(i, t)` memberi `{sc, x, y}` dari jenis gerak: `push` (zoom pelan), `panL/panR`, `tiltU`, `pull` (mundur cepat, untuk reveal). Ini "kamera virtual" 2D di atas render 3D.
- Transisi: **whip-slide** (frame baru masuk dari samping dengan blur sin), sapuan blok warna di babak "Masalahnya…", sapuan cahaya lampu sorot tiap ganti scene, debu deterministik. Bali United memakai push-through berblur antar-pelat (`SHOTS` dengan `a`/`b` = skala & geser awal/akhir) plus hujan, kembang api, butiran.
- Pelat lebih besar dari kanvas (mis. 1296×2304) supaya zoom/pan tidak memperlihatkan tepi.
- Label 3D (`perspective rotateY rotateX` + text-shadow bertumpuk), stempel, hitung mundur 3·2·1 tepat di kata VO, dan **pin** yang mengikuti titik proyeksi Blender lewat `mapPt(cam, p)`.
- Subtitle per kata: tiap kata muncul di waktu whisper-nya; kata kunci `[...]` diberi warna; baris bahasa kedua (EN) kecil di bawah garis, kata-katanya tersebar sepanjang durasi baris ID.
- Scene terang (`bright: true`): lapisan gelap ekstra + **pelat gelap** di belakang subtitle.
- Semua elemen yang disembunyikan harus di-reset (`display none` + `transform/opacity ''`), kalau tidak `seekTo` tidak deterministik (gagal "46/49 titik identik").
- Asal transform kata = `0 100%` supaya efek scale tidak keluar safe zone.
- `window.OPENER.ready` baru `true` setelah semua `img.decode()` selesai.

Cek: `node projects/_shared/scripts/check.mjs projects/<nama> [--tahap2]` harus 0 gagal. Potret akhir tiap scene dengan Puppeteer (`seekTo(t1 − 0.5)`) dan susun jadi sheet untuk user.

### 4b. Pola dari kisah klub (Persela)
- **Struktur file**: `world.js` berisi data (`PARA`, `DEF`, `BND`, `LINES`, `CLIP`, `SFX`) + `renderWorld(t)`; `make-index.py` menyuntikkannya ke `_template/index.html` (path `../_shared/` → `../../_shared/` untuk folder bersarang). Setiap kali `make-index.py` jalan, **jalankan ulang `envelope.mjs`** (envelope di `world.js` kosong).
- **Tanda tangan transisi** dari tema cerita: iris berbentuk angka "1" (poligon `ONE`) yang membesar membuka scene baru, garis emas mengikuti tepinya, angka 1 emas menggambar diri di scene kunci. Pilih bentuk dari benda inti cerita, bukan fade.
- **Kliping arsip** (`.clip`, kertas + selotip, serif miring + mono) dan **stempel** (scale 1.9 → 1, SFX pop) untuk fakta, tanggal, judul berita. Terbang masuk cukup ±60 px; lemparan 900 px membuat kliping keluar safe zone saat dicek.
- **Foto asli** sebagai kliping polaroid dengan keterangan + kredit di dalam kliping. Potong banner/teks orang lain dari foto (mis. "HATTRICK JUARA 2009, 2010, 2012", header fanpage) bila isinya belum terverifikasi; watermark asli jangan dihapus.
- **Logo dari masa ke masa**: deret logo tiap era + tahun, keterangan sumber tahun ("tahun menurut infografik penggemar"), lalu logo sekarang membesar dengan **garis penunjuk** ke tiap elemen (bintang, keris, lele, bandeng). Potong logo dari infografik dengan profil piksel non-latar per baris/kolom, bukan tebakan koordinat. Perbesar logo sendiri sebelum menulis naskah: pembacaan model visual bisa salah (lele + bandeng terbaca "dua lele").
- **Tragedi/kematian orang nyata**: Rama `sembunyi`, tanpa SFX benturan, nada VO tenang. Bila user minta animasi benturan, pakai **siluet polos tanpa wajah/nomor** yang melambat dan **berhenti sebelum kontak** (cek celah di potongan ukuran penuh, bukan sheet kecil), lalu memudar ke gelap.
- **Menyisipkan scene di tengah**: semua indeks tetap (`SCENES[7]`, `si === 7`, `GOLD_POS.s09`, filter SFX per `id`, CLIP `s:`) harus digeser. Petakan lama→baru dengan fungsi dan `assert` tiap penggantian; cari sisa dengan `grep -n "SCENES\[" world.js`.
- **Kecerahan per scene**: `dim` (pelat dipakai ulang, mis. ruang ganti diredupkan jadi latar logo), `dark` (lampu padam bertahap), `tint` (desaturasi top-down).

## 5. VO, timing kata, render, musik

1. VO OmniVoice suara Bagas (AGENTS.md §5.2). Jalankan di latar belakang; kerjakan 3D sambil menunggu.
2. `ffmpeg -i vo.wav -ar 16000 -ac 1 vo16.wav` → `whisper-cli -m ~/whisper-models/ggml-large-v3-turbo-q5_0.bin -f vo16.wav -l id -ml 1 -sow -ojf -of vo`.
3. `python3 scripts/align-whisper.py vo.json vo-script.txt wt.json` → waktu tiap kata per paragraf (difflib; kata yang tidak cocok diinterpolasi). Batas scene = titik tengah antara akhir paragraf dan awal paragraf berikutnya. Jeda dari `envelope.mjs` saja tidak cukup karena ada jeda di tengah kalimat.
4. Daftar kata yang beda dengan whisper (opcodes difflib). Beda tulis (`hp`/`ha pe`, `siapapun`) aman; beda bunyi (`cat`→`cet`) laporkan ke user untuk didengar.
5. Tanam `TIMING = {BND, WT}` di HTML, jalankan `envelope.mjs`, `check.mjs`, cek `render.mjs --seconds 3`, lalu render penuh di latar belakang (±13 menit untuk 141 detik).
6. Backsound orisinal (aman hak cipta): `python3 scripts/make-bgm.py bgm.wav <durasi> <detik_puncak> <detik_cta>` → `assets/bgm.mp3`, lalu `sh scripts/mix-bgm.sh video.mp4 assets/bgm.mp3 vo.mp3 out.mp4` (sidechain: musik mengecil saat VO bicara, tanpa render ulang gambar). Ukur: volume saat VO bicara harus sama dengan versi tanpa musik; di jeda naik ke ±−35 dB. Audio mono dibuat stereo dengan `pan=stereo|c0=c0|c1=c0` (bukan `aformat`, yang menurunkan 3 dB), dan `alimiter level=0`.
7. Catat bahwa musik dicampur di luar `render.mjs`: render ulang = campur ulang. Rantai yang dipakai: `render.mjs && mv video.mp4 video-tanpa-musik.mp4 && sh mix-bgm.sh video-tanpa-musik.mp4 assets/bgm.mp3 vo.mp3 video.mp4 0.28`. Volume musik 0,55 terlalu keras untuk kisah pelan (jeda −24,7 dB); 0,28 memberi ±−29,5 dB.
8. `make-bgm.py` butuh numpy: jalankan dengan `~/omnivoice/.venv/bin/python -I`, bukan `python3` sistem.
9. **Sesuaikan musik dengan alur**: salin `make-bgm.py` ke project, beri batas bagian dari `BND` (mis. `RISE, DUKA, DUKA_END`): drum hanya di bagian naik, bagian duka cuma pad pelan (bass 1 ketuk), **matikan sorakan penonton** untuk kisah sedih. Kalau scene disisipkan, geser batas ini juga.

### 5b. Revisi VO tanpa generate ulang
- **Batas scene**: whisper kadang meleset di batas paragraf (gap 0,24 dtk padahal OmniVoice menyisipkan 0,6). Bandingkan dengan jeda ±1 dtk dari `envelope.mjs` (silencedetect) dan pakai titik tengahnya di batas yang meleset. `align-whisper.py` menulis `st` sebagai **daftar per kata**: pakai `st[0]` untuk awal paragraf.
- **Tambah paragraf** setelah VO jadi: tulis paragraf di `vo-script.txt`, buat script sementara satu paragraf, generate dengan `omnivoice-clone.py`, lalu
  `python3 scripts/sisip-vo.py vo.mp3 vo-baru.mp3 20.58:lok.wav 35.42:logo.wav` (detik = batas lama tempat sisip). Batas lama sesudahnya digeser +panjang yang dicetak. Simpan salinan `vo.mp3` lama sampai hasilnya dicek. Transkrip ulang bagian baru dengan whisper untuk cek ucapan.
- Nama yang konsisten salah ucap (whisper: "Choirul" → "Kuyerul", "Glagah" → "Gelagah") dilaporkan ke user untuk didengar; perbaiki ejaan hanya di paragraf itu lalu sisipkan ulang.

## 6. Pola narasi yang terbukti (format sikatin)

Hook berupa batasan yang terdengar mustahil → rantai **"Masalahnya… Jadi…"** dengan istilah kunci yang berdiri besar di dunia 3D → analogi sehari-hari yang lucu (piksel telat datang, hujan tidak ikut rapat) → puncak (reveal) → punchline sehari-hari → CTA share/follow. Angka hitungan kasar disebut "kami hitung kasar"; fakta yang belum dicek dilaporkan sebagai belum dicek.

## 6b. Pola narasi kisah klub (Persela, 13 scene ±147 dtk)

Hook misteri ("Nomor punggung satu ... nggak akan dipakai lagi") → lahir + tanggal berdiri → **letak kota** (peta) → julukan/legenda (pakai "konon") → **logo dari masa ke masa** → kebangkitan (juara kasta bawah, promosi) → era terbaik (peringkat, gelar) → stadion + suporter → tokoh/tragedi (pelan) → dampak (dunia, nomor dipensiunkan) → kondisi sekarang (degradasi, liga, pelatih) → CTA pertanyaan ke penonton + follow.

Fakta:
- Angka yang beda antar sumber tidak disebut tepat: kapasitas → "belasan ribu kursi", tahun gelar yang beda ID/EN → cukup "lima gelar", tahun logo → "sekitar 2009–2010".
- Fakta dari ringkasan mesin pencari saja (arti bintang/bandeng, "logo mirip lambang kabupaten") tidak masuk VO.
- Wikimedia Commons: cek isi foto, bukan nama file. File CC0 bernama "Choirul huda" ternyata orang lain.
- Foto dari situs klub/fanpage/tangkapan siaran TV bukan lisensi bebas: pakai hanya bila user memintanya, beri kredit di layar, dan sampaikan risiko klaim hak cipta. CC BY/BY-SA wajib kredit nama fotografer.

## 7. Checklist serah

- [ ] Video board (`board.html`) disetujui sebelum Blender disentuh (§0b)
- [ ] Board desain koreo/kain/spanduk disetujui sebelum dipasang ke 3D (§3)
- [ ] Semua sudut kamera dilihat sendiri, tidak ada objek menutupi kamera atau celah
- [ ] Subtitle terbaca di scene terang dan gelap
- [ ] Tidak ada tokoh/logo milik pihak lain yang disalin
- [ ] `check.mjs` 0 gagal, render 3 detik lolos, MP4 1080×1920 30 fps
- [ ] Kata VO yang terdengar beda dilaporkan
- [ ] `vo.wav` dan file sementara dihapus
- [ ] Kisah klub: logo tiap masa, peta lokasi 2D, foto asli berkredit, fakta beda sumber ditulis aman (§6b)
- [ ] Teks kecil (angka, tahun, kredit) dicek di frame **ukuran penuh** atau crop dari MP4 final; sheet kecil sering salah baca
- [ ] `check.mjs` gagal "stiker tidak termuat" semua sekaligus = halaman belum selesai memuat: jalankan ulang sekali sebelum memperbaiki apa pun
- [ ] Jangan mulai render penuh sebelum `check.mjs` 0 gagal; kalau terlanjur, hentikan (TaskStop), perbaiki, render ulang
- [ ] Musik dicampur ulang setelah render ulang; volume VO sama dengan versi tanpa musik

Rekap project sumber: `references/rekap-project.md`.
