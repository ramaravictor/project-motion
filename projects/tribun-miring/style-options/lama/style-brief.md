# tribun-miring: Tahap 1 (pilihan style)

Topik: kenapa tribun stadion dibuat miring. Seri **Edukasi Stadion #6**, slot Rab 6 Jan 2027 (rencana konten).
Dunia: **three.js penuh** (r128), satu potongan tribun 3D yang disusuri kamera. Fakta: `../riset/fakta.md`.

## Strategi retensi
- Hook dari pengalaman semua orang: duduk di belakang orang tinggi, lapangan ketutup kepala.
- Satu benda yang terus kembali: **garis pandang** dari mata satu penonton ke tepi lapangan, melewati kepala orang di depannya.
- Angka di dunia 3D: `90 mm`, `120 mm`, `34°`, `25°`, `190 m`.
- Judul menyebut stadion yang dikenal (aturan 9 rencana konten); kemiringan stadion asli belum diverifikasi, jadi tidak disebut angkanya.
- Penutup: pertanyaan memecah penonton + episode berikutnya + share/follow.

## Draf narasi per scene (± 2,5 kata/dtk, total ± 70 dtk)
| # | Babak | Inti VO | Kamera | Rama |
|---|---|---|---|---|
| 1 | Hook | Pernah nonton di GBK, terus lapangannya ketutup kepala orang di depan? Itu yang mau dicegah sama tribun miring. Edukasi Stadion nomor enam. | dari mata penonton, kepala depan menutup lapangan | kanan, `think` |
| 2 | Kalau datar | Bayangin tribunnya datar. Baris kesepuluh cuma lihat punggung dan kepala. | tribun datar, kamera naik ke baris 10 | kiri, `facepalm` |
| 3 | Garis pandang | Makanya tiap baris dinaikkan. Tarik garis dari matamu ke pinggir lapangan. Garis itu harus lewat di atas kepala orang di depanmu. | garis pandang menggambar | sembunyi |
| 4 | Nilai C | Jarak garis itu ke ubun-ubun orang di depan disebut nilai C. Pedoman Uefa minta sembilan puluh milimeter, idealnya seratus dua puluh. | close-up kepala + penggaris | kanan, `point` |
| 5 | Melengkung | Tapi baris atas lebih jauh dari lapangan. Jadi anak tangganya makin tinggi ke atas. Tribun sebenarnya sedikit melengkung. | samping, kurva muncul | kiri, `present` |
| 6 | Batas curam | Kenapa nggak dibuat curam banget aja? Pedoman keselamatan stadion Inggris membatasi tribun duduk tiga puluh empat derajat. | garis rake + busur derajat | kanan, `arms-crossed` |
| 7 | Tribun berdiri | Buat tribun berdiri, batasnya lebih rendah lagi: dua puluh lima derajat. Kalau orang terdorong, makin curam makin bahaya. | ultras berdiri, sudut turun | kiri, `shocked` |
| 8 | 190 m | Dan sejauh apa pun, kursi yang lebih dari seratus sembilan puluh meter dari lapangan nggak dihitung kapasitas di turnamen Uefa. | wide, penggaris jarak | kanan, `present-2` |
| 9 | CTA | Kamu tim tribun bawah dekat lapangan, atau tribun atas lihat semua? Tulis di komentar. Besok: momen kelam Persib. Share ke teman nobarmu. | wide, Rama besar | tengah, `point-down` |

Catatan fakta: 90/120 mm, rumus, lengkung, dan 190 m dari UEFA Guide to Quality Stadiums hal. 51–53. 34° dan 25° dari Green Guide (dikutip dokumen CCFC Trust 2012), disebut "pedoman keselamatan stadion Inggris". Penjelasan "makin curam makin bahaya" adalah penjelasan umum, bukan kutipan.

## Video edukasi sebelumnya (pembanding kebaruan)
- #3 garis-rumput, #4 kursi-warna (Editorial terang, Fraunces + DM Mono, krem-hijau, render Blender), #5 lampu-stadion (Sinematik gelap, Archivo Expanded + IBM Plex Mono, malam + kuning natrium, plate Blender).
- Semua opsi di bawah berbeda di palet, font, bahasa latar, dan tanda tangan gerak; dan baru kali ini dunianya three.js langsung, bukan plate Blender.

## Opsi A · Gambar teknik (Brutalis mono × Sinematik gelap)
- Alasan: topiknya geometri dan milimeter; tribun dibaca seperti blueprint arsitek.
- Galeri: `gaya-6.png` (brutalis mono) + `03-saas-ui-tour.jpg` untuk ritme anotasi.
- Palet: biru blueprint `#0B2547` (turunan: kertas cetak biru arsitek), garis `#CFE2FF` (turunan), aksen oranye ukur `#FF6A2B` (turunan: warna pena markup), biru sekunder `#6FA3E6`.
- Font: Big Shoulders Display 800 (angka) + Martian Mono 500 (label).
- Gerak latar §7c #8: grid blueprint bernapas. Permukaan §7d a + f: glow + grain.
- Render objek §7e: garis neon di gelap (isi gelap + edge). Kamera ortografik.
- Tanda tangan gerak: garis dimensi (panah ukur) yang menggambar sendiri lalu angkanya menghitung.
- Transisi: kamera ortho berputar 90° ke tampak samping (potongan), dan zoom ke kepala.
- Momen istimewa: semua 12 garis pandang menyala bergantian dari bawah ke atas.

## Opsi B · Tribun tanah liat (Pastel ceria × Soft 3D)
- Alasan: penonton 25–44 tahun nonton bareng di TV; warna lembut terbaca jauh, tokoh bulat ramah.
- Galeri: `04-flat-vector.jpg` + `06-cartoon-stage.jpg`.
- Palet: krem peach `#FFF1E2`, tangga `#F2C9A5`, kursi mint `#7FCFB6`, penonton coral `#F59E8B` / lilac `#B9A3E3`, aksen biru `#3D6BFF` (penonton terpilih + garis pandang). Semua turunan: pastel kontras dengan rumput.
- Font: Baloo 2 700 + Space Mono.
- Gerak latar §7c #3: blob warna mengambang. Permukaan §7d c: mesh terang.
- Render objek §7e: clay (MeshStandard roughness .82, bayangan lembut).
- Tanda tangan gerak: penonton "tumbuh" naik kenyal per baris saat tribun dibangun.
- Transisi: kamera mengorbit dan menyelam ke mata penonton biru.
- Momen istimewa: tribun datar berubah miring sekaligus, semua kepala muncul dari balik punggung.

## Opsi C · Poster tribun (Poster color-block × Flat)
- Alasan: angka 34° dan 25° adalah pukulan; poster suporter, merah-krem seperti spanduk tribun.
- Galeri: `02-kinetic-colorblock.jpg`; kerangka v2 `gaya-2.png`.
- Palet: merah `#D7263D`, krem `#F3ECDF`, hitam `#141414`, kuning `#FFD23F`, rumput `#2E7D4F` (turunan: warna spanduk dan syal suporter).
- Font: Anton + Barlow Condensed 700.
- Gerak latar §7c #12: medan warna berganti dipicu ketukan. Permukaan: blok diagonal + grain.
- Render objek §7e: flat (Lambert bertingkat).
- Tanda tangan gerak: angka raksasa menabrak dari tepi, tribun ikut miring mengikuti angka.
- Transisi: blok merah menyapu dari tepi, lalu cut ke sudut lain.
- Momen istimewa: busur derajat menyapu 0° → 34° dan tribun ikut menegak.
- Catatan: logo RSR merah tenggelam di blok merah, perlu blok atas digeser atau logo diberi alas.
