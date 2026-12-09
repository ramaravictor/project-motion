# Rekap project: tribun-koreo, koreo-suporter-proses, bali-united-kisah

Catatan: "atap stadion" bukan project kita, tetapi **video referensi** (sikatin, reel 160 detik tentang atap JIS) yang dipelajari frame demi frame untuk tata bahasa kamera dan pola narasi `koreo-suporter-proses`.

## 1. bali-united-kisah (paling awal)
Sumber: riwayat git commit `f0c8664`; folder sudah tidak ada di working tree.
- Kisah klub: 2017 juara tanpa mahkota (68 poin sama dengan Bhayangkara, kalah head-to-head), juara 2019 dan 2021/22, pindah dari Samarinda ke Gianyar 2015, jersey adidas.
- Blender: `style-options/opsi-3d-blender.py` (low-poly) lalu `opsi-3d-realis-blender.py` (realistis): Stadion Kapten I Wayan Dipta dalam 3 suasana (hook, sedih/hujan, juara) + training center (2 shot). Hasilnya **pelat** JPG di `assets/plate-*.jpg`.
- HTML: kamera virtual `SHOTS` (skala + geser awal/akhir per shot), push-through berblur antar-pelat, hujan, kembang api, debu, butiran film, caption per kata ≤ 5 kata dengan kata kunci kotak merah, jersey PNG.
- Timing: `build-timing.mjs` menyambung VO per paragraf (`vo/babN.wav`, jeda 0,6 detik) dan mengambil waktu kata dengan whisper, termasuk titik potong kamera di tengah scene (`CUTS.tc`).
- Pelajaran: pelat Blender + kamera 2D di HTML sudah cukup terasa 3D dan jauh lebih murah dari render animasi.

## 2. tribun-koreo (selesai, diunggah)
- Format 7 langkah "dari kotak abu-abu sampai merinding": geometri → material → cahaya → suporter → flare/asap → koreo → kamera maju. Style A Sinematik gelap (Big Shoulders + IBM Plex Mono, navy #0B1020 + merah #E8432E).
- Blender `tribun.py` dengan `STAGE 1–7` dan `animate(t)` deterministik: gelombang kartu, riak, lompat, bendera berkibar, flare berkedip (syal sempat dibuat lalu dihapus atas permintaan user). `anim.py` merender sekuens 15 fps, `push.py` kamera maju; diputar di canvas lewat `drawSeq`.
- Rama: pindah dari Rama Flow ke stiker pose; jersey campur krem-hijau; tidak dicerminkan (tulisan jersey terbalik).
- Hasil: `tribun-koreo.mp4` 49,6 detik, diunggah publik (Shorts 6HD6Yda0IsE). Langkah klik Publikasikan terakhir dilakukan user.
- Pelajaran: kurang gerak suporter → tambah `animate(t)`; flare banyak → matikan bayangan lampu kecil.

## 3. koreo-suporter-proses (selesai dirender)
- Topik: proses koreo suporter dari ide sampai kertas berserakan. Board 16 scene, format sikatin (rantai Masalahnya… Jadi…).
- Studi referensi: 80 frame → 10 sudut kamera → `stadion.py` stadion utuh 360°.
- Realisme: material noise/bump, sky siang, versi malam dengan sorot atap, kabut tipis. Perbaikan: rumput tertutup plaza, gedung di depan drone, kamera di baris vomitory.
- Style terpilih: A (3D) versi **malam** + tulisan B (Instrument Serif + Space Grotesk), **merah-putih**, subtitle **Indonesia + Inggris per kata**.
- Desain koreo diganti dua kali: hati-bintang merah-putih → INA → **HA ☺ HA hijau-putih-hitam** (kontras dengan subtitle merah). Board desain `board-koreo.html`: peta 148×22 kursi sesuai model, kain stiker tokoh orisinal "Pak Haha" di atas lajur hitam/putih/hijau, spanduk WANT TO SAY "HORE!". Tokoh anime dari referensi tidak disalin.
- `scene.py`: 16 frame kunci (penonton angkat/duduk/bolong, kertas datar/sebagian/berserakan, kain, gulungan, tali, kru, korlap + toa, gudang dengan meja sketsa, kardus iuran, kain setengah dicat, pintu bergembok).
- HTML: kamera push/pan/tilt/pull, whip-slide, sapuan blok merah, label 3D, pin kursi B·12·07 dari proyeksi Blender, stempel RAHASIA, 3·2·1 di kata "hitungan".
- VO 139,6 detik (Bagas), whisper 277/285 kata cocok, durasi 141,2 detik, `check.mjs` 0 gagal.
- Perbaikan pasca-render: scene 2 dan 7 kurang kontras → gudang digelapkan, sorot sempit, pelat gelap di subtitle.
- Backsound sintetis orisinal + sidechain ducking dicampur ke MP4 tanpa render ulang.
- Belum beres: kata "cat" di detik ±43 terdengar "cet" menurut whisper (perlu didengar user); fakta proses koreo belum dicek ke sumber.
