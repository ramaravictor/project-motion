---
name: blender-video-3d
description: Membuat video vertikal 9:16 dengan latar 3D buatan Blender (stadion, tribun, gudang, kota low-poly hingga realistis) yang digerakkan di HTML + GSAP, lalu dirender jadi MP4 lewat kontrak seekTo repo ini. Gunakan saat user minta "animasi 3D", "pakai Blender", "buat stadion/tribun 3D", "koreo suporter 3D", "kamera bergerak keliling tribun", "seperti video sikatin/atap stadion", atau ingin latar 3D realistis di video explainer bola. Skill ini melengkapi skill-motion (gaya) dan AGENTS.md (aturan video); kalau bentrok, AGENTS.md menang.
metadata:
  version: "1.0.0"
  updated: "2026-12-09"
  sumber: tribun-koreo, koreo-suporter-proses, bali-united-kisah
---

# Blender → HTML (GSAP) → MP4

Pola kerja: **Blender membuat dunia 3D dan merender gambar**, **HTML + GSAP menggerakkan kamera, teks, dan Rama di atas gambar itu**, `render.mjs` merekam HTML jadi MP4. Blender tidak dipakai untuk teks atau UI; HTML tidak dipakai untuk geometri 3D.

Three.js termuat di template, tetapi di ketiga project tidak dipakai (0 pemanggilan `THREE.`). Pakai Three.js hanya bila butuh 3D yang benar-benar berubah tiap frame dan murah dihitung di browser (partikel, objek sederhana). Untuk stadion, ribuan kursi, dan cahaya realistis, Blender jauh lebih baik.

Selalu ikuti alur 3 tahap AGENTS.md (berhenti di Tahap 1 dan Tahap 2). Skill ini mengisi *cara* membangunnya.

## 0. Sebelum mulai

1. Baca `AGENTS.md`, lalu `skill-motion/SKILL.md` untuk style brief dan anti-PPT.
2. Kalau user memberi video referensi, unduh dengan `yt-dlp`, potret satu frame tiap 2 detik (`ffmpeg -vf fps=0.5`), dan tulis **tata bahasa kamera** serta **pola narasinya** (lihat §6). Jangan menebak isi video yang belum dilihat.
3. Kalau ada desain koreo/kain/spanduk, buat **board desain terpisah** (`board-koreo.html`) dan minta persetujuan sebelum dipasang ke 3D (§3).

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

## 5. VO, timing kata, render, musik

1. VO OmniVoice suara Bagas (AGENTS.md §5.2). Jalankan di latar belakang; kerjakan 3D sambil menunggu.
2. `ffmpeg -i vo.wav -ar 16000 -ac 1 vo16.wav` → `whisper-cli -m ~/whisper-models/ggml-large-v3-turbo-q5_0.bin -f vo16.wav -l id -ml 1 -sow -ojf -of vo`.
3. `python3 scripts/align-whisper.py vo.json vo-script.txt wt.json` → waktu tiap kata per paragraf (difflib; kata yang tidak cocok diinterpolasi). Batas scene = titik tengah antara akhir paragraf dan awal paragraf berikutnya. Jeda dari `envelope.mjs` saja tidak cukup karena ada jeda di tengah kalimat.
4. Daftar kata yang beda dengan whisper (opcodes difflib). Beda tulis (`hp`/`ha pe`, `siapapun`) aman; beda bunyi (`cat`→`cet`) laporkan ke user untuk didengar.
5. Tanam `TIMING = {BND, WT}` di HTML, jalankan `envelope.mjs`, `check.mjs`, cek `render.mjs --seconds 3`, lalu render penuh di latar belakang (±13 menit untuk 141 detik).
6. Backsound orisinal (aman hak cipta): `python3 scripts/make-bgm.py bgm.wav <durasi> <detik_puncak> <detik_cta>` → `assets/bgm.mp3`, lalu `sh scripts/mix-bgm.sh video.mp4 assets/bgm.mp3 vo.mp3 out.mp4` (sidechain: musik mengecil saat VO bicara, tanpa render ulang gambar). Ukur: volume saat VO bicara harus sama dengan versi tanpa musik; di jeda naik ke ±−35 dB. Audio mono dibuat stereo dengan `pan=stereo|c0=c0|c1=c0` (bukan `aformat`, yang menurunkan 3 dB), dan `alimiter level=0`.
7. Catat bahwa musik dicampur di luar `render.mjs`: render ulang = campur ulang.

## 6. Pola narasi yang terbukti (format sikatin)

Hook berupa batasan yang terdengar mustahil → rantai **"Masalahnya… Jadi…"** dengan istilah kunci yang berdiri besar di dunia 3D → analogi sehari-hari yang lucu (piksel telat datang, hujan tidak ikut rapat) → puncak (reveal) → punchline sehari-hari → CTA share/follow. Angka hitungan kasar disebut "kami hitung kasar"; fakta yang belum dicek dilaporkan sebagai belum dicek.

## 7. Checklist serah

- [ ] Video board (`board.html`) disetujui sebelum Blender disentuh (§0b)
- [ ] Board desain koreo/kain/spanduk disetujui sebelum dipasang ke 3D (§3)
- [ ] Semua sudut kamera dilihat sendiri, tidak ada objek menutupi kamera atau celah
- [ ] Subtitle terbaca di scene terang dan gelap
- [ ] Tidak ada tokoh/logo milik pihak lain yang disalin
- [ ] `check.mjs` 0 gagal, render 3 detik lolos, MP4 1080×1920 30 fps
- [ ] Kata VO yang terdengar beda dilaporkan
- [ ] `vo.wav` dan file sementara dihapus

Rekap project sumber: `references/rekap-project.md`.
