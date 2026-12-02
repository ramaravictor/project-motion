# atap-stadion: Tahap 1 (pilihan style)

Topik: kenapa atap stadion modern bisa lebar tanpa tiang di depan penonton.
Jenis konten: edukasi konsep. Momen istimewa: pola `_shared/pola-gerak/runtuh-rewind.md`.

Catatan anti-salin: video referensi (explainer stadion, Instagram) hanya dipakai untuk ritme dan pola runtuh → rewind. Tidak diambil: gaya 3D isometrik, caption kapital hitam, analogi roda sepeda, urutan bab (tribun → oval → hujan), contoh Maracanã. Analogi diganti raket badminton.

## Draf narasi per scene (± 55–60 dtk)

| # | Scene | Narasi | Rama |
|---|---|---|---|
| s01 | Hook | Atap stadion selebar ini, tapi nggak ada satu tiang pun di depan penonton. Kok bisa? | kanan bawah, `point` |
| s02 | Atap bertiang | Cara paling gampang: pasang tiang. Masalahnya, yang duduk di belakang tiang cuma lihat tiang | kiri bawah, `present` |
| s03 | Kantilever | Jadi tiangnya dibuang, atap ditahan dari belakang aja, kayak papan loncat di kolam | kanan bawah, `point` |
| s04 | Runtuh | Tapi makin panjang atapnya, makin berat ujungnya. Melengkung, retak, dan ambruk | kanan bawah, `shocked` |
| s05 | Rewind | Gimana kalau atapnya bukan ditopang, tapi ditarik? | sembunyi (glitch) |
| s06 | Raket | Lihat raket badminton. Bingkainya ditekan, senarnya ditarik, dan dua-duanya saling menahan | kiri bawah, `present` |
| s07 | Atap kabel | Stadion meniru itu: cincin besar di luar, kabel ke tengah, cincin kecil di dalam. Atapnya menggantung | tengah bawah, `point` |
| s08 | Penutup | Atap yang kuat itu bukan yang paling tebal, tapi yang paling seimbang. Share ke temanmu yang suka bola | tengah bawah, `thumbs` |

Fakta: belum ada nama stadion atau angka. Kalau di Tahap 2 ada stadion yang disebut, wajib dicek sumbernya dulu.

## Opsi A: Kartun panggung (explainer 6)

- Alasan: ceritanya sebab-akibat fisik (atap melendut, runtuh, ditarik). Panggung hidup dengan hujan, penonton, papan skor cocok untuk penonton awam bola.
- Galeri: `docs/gallery/06-cartoon-stage.jpg`; kerangka v2 `format-baru/gaya/gaya-8.png`.
- Palet: langit `#6FC3EE` → `#CFEFFB` (turunan: langit siang stadion), lapangan `#3FA34D` (turunan: rumput), atap merah RSR `#E2231A` (brand), aksen LED `#FFD23F` / `#FF7A3D` (turunan: papan skor).
- Font: Lilita One (display, tampil di papan skor LED sebagai teks diegetik) + Nunito Sans 800.
- Gerak latar §7c: #7 partikel/hujan turun + awan bergeser; cuaca berganti mengikuti cerita (hujan = masalah, cerah = solusi).
- Permukaan latar §7d: e. langit berlapis + glow matahari.
- Render objek §7e: flat solid.
- Tanda tangan gerak: teks muncul di papan skor LED, bergulir per baris.
- Transisi: cut / geser 96 px antar panggung; satu push-through saat masuk ke raket.
- Momen istimewa: runtuh → rewind VHS di s04–s05.

## Opsi B: Gambar teknik (Editorial terang × Sketsa vintage)

- Alasan: struktur dijelaskan seperti insinyur menggambar di kertas milimeter; garis ukur, panah gaya, dan diagram momen membuat konsepnya terasa pintar.
- Galeri: `docs/gallery/10-vintage-sketch.jpg`; kerangka v2 `format-baru/gaya/gaya-3.png`.
- Palet: kertas `#EFE8D6` / `#FBF7EC` (turunan: kertas kalkir), tinta navy `#1F2A44` (turunan: tinta teknik), garis ukur oranye brand `#FF5500`, gaya/beban merah `#E2231A` (brand RSR).
- Font: Instrument Serif (display) + DM Mono (label ukur).
- Gerak latar §7c: #8 grid milimeter bernapas + garis yang menggambar sendiri.
- Permukaan latar §7d: d. spotlight + tint di atas grid 2 lapis.
- Render objek §7e: garis (line-art) dengan blok tipis.
- Tanda tangan gerak: garis tergambar `stroke-dashoffset`, lalu label ukur menyusul.
- Transisi: kamera meluncur ke bagian lain lembar gambar; satu zoom ke detail sambungan.
- Momen istimewa: runtuh → rewind, gambar teknik "dihapus" mundur seperti penghapus.

## Opsi C: Maket clay (Pastel ceria × soft 3D)

- Alasan: stadion sebagai maket mainan di atas meja; bisa diangkat, diputar, dilihat dari atas. Paling menonjol di feed.
- Galeri: `docs/gallery/12-more-combinations.jpg`; kerangka v2 `format-baru/gaya/gaya-7.png` (arah bentuk bercahaya).
- Palet: meja `#E7CFB0` → `#C79E74` (turunan: kayu/karton), tribun terakota `#E9A58C`, cincin tekan biru `#6E93D6`, cincin tarik oranye brand `#FF5500`.
- Font: Bagel Fat One (display) + Figtree 700.
- Gerak latar §7c: #1 permukaan meja + kamera bernapas + sapuan cahaya lampu meja.
- Permukaan latar §7d: d. spotlight + tint di atas gradien meja.
- Render objek §7e: soft 3D / clay (gradien radial + bayangan lembut).
- Tanda tangan gerak: bagian maket "dipasang" dari atas dengan mantul kenyal.
- Transisi: maket berputar ke sudut lain (atas ↔ samping); satu angkat-kamera ke atas.
- Momen istimewa: runtuh → rewind, potongan clay melompat balik ke tempatnya.

## Opsi D: Isometrik ala referensi (dipilih arahnya oleh user, 27 Nov 2026)

User memilih "gaya + alur cerita mirip referensi" (pengecualian sadar atas AGENTS.md 3.4 untuk video ini). Ilustrasi tetap digambar sendiri; narasi ditulis ulang dalam bahasa Indonesia.

- Style frame: `opsi-d-1.png` (isometrik + judul bab), `opsi-d-2.png` (potongan samping + caption per kata).
- Palet: langit hujan `#8FA3B8` → cerah `#5FB3E8` (cuaca = penanda cerita), rumput `#86B565`, beton `#D9DCE3` / `#A9AFBC`, atap oranye `#F2A33A`, penonton merah RSR `#E2231A` / biru `#2F6FE0` / kuning `#FFD23F`, sorotan caption `#FF8A1F`.
- Font: Rubik 900 (judul bab kapital, outline putih) + Rubik 800 (caption per kata, putih outline gelap).
- Gerak latar: hujan/awan/matahari, cuaca berganti dengan pemicu cerita.
- Render objek: flat isometrik + potongan samping 2D.
- Tanda tangan gerak: caption per kata (step), judul bab pop 0,25 s.
- Transisi: kamera snap 0,15–0,25 s antar 4 sudut (iso, atas, potongan samping, mata penonton); diagram samping berotasi jadi iso.
- Momen istimewa: runtuh → rewind VHS (`_shared/pola-gerak/runtuh-rewind.md`).

Alur (± 80–90 dtk): lapangan → tribun datar, barisan belakang lihat nucas → tiap baris jadi anak tangga (TRIBUN) → empat tribun lurus, sudut kosong, lihat dari samping → tribun menyatu jadi oval (STADION OVAL) → hujan, semua basah → atap bertiang, tiang menghalangi → tiang depan dibuang, ditahan dari belakang (KANTILEVER) → harus menjorok jauh, berat, melengkung, ambruk → rewind "solusinya?" → roda sepeda tidur: cincin luar, jari-jari kabel, cincin dalam → saling menyeimbangkan, atap menggantung (ATAP RODA SEPEDA) → membran tembus cahaya tahan hujan → tanpa satu tiang di depan → penutup.

## Kebaruan (vs video sebelumnya)

Font terbaru yang dihindari: Anybody, Unbounded, Familjen Grotesk, Bodoni Moda, Fredoka. Ketiga opsi memakai font, palet, dan bahasa latar baru.
