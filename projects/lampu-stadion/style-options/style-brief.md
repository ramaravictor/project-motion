# Edukasi Stadion #5 · Kenapa lampu stadion dipasang di tiang setinggi itu? — Tahap 1

Latar: Stadion Maguwoharjo (Sleman) versi 3D ilustrasi dari 5 foto user (`riset/referensi/`), builder `blender/maguwoharjo.py`.
Pemain bergerak + suporter di 4 tribun (ultras selatan lompat serempak) lewat `blender/anim-pemain.py` (loop 6 dtk, 12 fps).
Fakta: `riset/fakta.md` (UEFA Stadium Lighting Guide 2023 + UEFA Guide to Quality Stadiums).

## Strategi retensi
- Hook = pertanyaan yang semua orang pernah lihat tapi tidak pernah dipikir: tiangnya kok setinggi gedung 15 lantai?
- Jebakan jawaban awal: "biar terang" → dibantah dalam 5 detik (terang bisa dari dekat, masalahnya silau dan bayangan).
- Satu benda yang terus kembali: **garis sudut** dari titik tengah lapangan ke kepala lampu. Garis ini naik-turun sepanjang video dan menjawab tiap babak.
- Angka besar di dunia 3D: `25°`, `45°`, `15°`, `2.000 lux`.
- Penutup bertanya ke penonton (komentar) + share/follow.

## Draf narasi per scene (± 2,5 kata/dtk, total ± 75 dtk)
| # | Babak | Inti VO | Sudut kamera | Rama |
|---|---|---|---|---|
| 1 | Hook | Tiang lampu Maguwoharjo setinggi gedung belasan lantai. Kenapa nggak dipasang rendah aja, biar dekat? | 12 mendongak → push ke kepala lampu | kanan, `think` |
| 2 | Jebakan | Jawaban pertama orang: biar terang. Padahal lampu rendah justru bikin masalah. | 01 drone malam, pull | kiri, `shrug` |
| 3 | Masalah 1: silau | Lampu yang rendah sejajar mata. Pemain yang sundul bola langsung menatap matahari kecil. | 11 mata kiper (simulasi lampu rendah = silau) | sembunyi |
| 4 | Aturan 25° | Makanya UEFA minta lampu dipasang minimal 25 derajat dari titik tengah lapangan. | 10 samping tiang, garis sudut menggambar | kanan, `point` |
| 5 | Hitung kasar | Tiang ini sekitar 100 meter dari tengah. Hitungan kasar kami: butuh hampir 50 meter. | 10 samping tiang + segitiga | kiri, `present` |
| 6 | Masalah 2: terlalu tinggi | Tapi jangan juga kelewat tinggi. Batas atasnya 45 derajat. | 13 tengah → kepala lampu | kanan, `arms-crossed` |
| 7 | Zona kiper | Di dekat garis gawang ada zona 15 derajat yang dihindari, biar kiper nggak silau saat menangkap bola lambung. | 11 mata kiper | kiri, `shocked` |
| 8 | Bayangan & TV | Dari empat pojok, cahaya menyilang. Bayangan pemain tipis, dan kamera TV dapat lebih dari dua ribu lux. | 02 sudut atas, sekuens pemain + suporter | kanan, `point` |
| 9 | Atap vs tiang | Stadion beratap penuh pasang lampu di cincin atap. Yang ujungnya terbuka, seperti Maguwoharjo, pakai tiang. | 08 udara Merapi siang → malam | kiri, `present-2` |
| 10 | CTA | Tiang lampu di stadion kotamu ada berapa? Tulis di komentar, share ke teman nobarmu. | 01 drone + Rama besar | tengah, `point-down` |

Catatan fakta: angka 25°, 45°, 15°, 2.000 lux dari UEFA (sumber utama). "Hampir 50 meter" adalah hitungan kasar kami dari model (tan 25° × ±107 m), bukan tinggi tiang Maguwoharjo yang asli; disebut "hitungan kasar" di VO dan layar. Alasan batas 45° tidak ditulis UEFA di halaman yang dibuka, jadi VO hanya menyebut angkanya.

## Tiga pilihan style
Video sebelumnya di seri: #4 kursi-warna = Editorial terang (Fraunces + DM Mono, krem-hijau). Pilihan di bawah beda di palet, font, bahasa latar, dan tanda tangan gerak.

### Opsi A · Sinematik gelap "Busur cahaya"
- Palet: malam `#060B16`, biru haze `#1B2A44`, putih lampu `#F4F7FF`, aksen kuning natrium `#FFC83D` (warna sorot lampu stadion), hijau Maguwoharjo `#1E8A4C` (dari kursi foto).
- Font: **Archivo Expanded 800** (display) + **IBM Plex Mono 500** (angka, derajat).
- Latar bergerak: plate 3D malam + kabut volumetrik, butiran debu berkilau di sorotan.
- Objek: busur busur derajat kuning yang menggambar sendiri dari titik tengah ke kepala lampu.
- Tanda tangan gerak: **garis sudut** tumbuh dan angka derajat menghitung naik (0° → 25°).
- Transisi: kilatan sorot lampu menyapu layar (lens wipe), bukan fade.
- Momen istimewa: 4 tiang menyala berurutan "klak-klak-klak-klak" + ultras lompat.

### Opsi B · Brutalis teknis "Gambar kerja"
- Palet: biru cetak biru `#0D2B5E`, garis putih `#EAF1FF`, merah ukur `#FF3B30`, abu kertas `#9FB2CC`.
- Font: **Space Grotesk 700** + **JetBrains Mono 500**.
- Latar: plate 3D dengan overlay grid gambar teknik, ukuran bertanda panah, label kotak.
- Tanda tangan gerak: garis ukur (dimension line) memanjang dengan panah di ujung, angka meter diketik.
- Transisi: grid bergeser per sel, frame baru masuk per kolom.
- Momen istimewa: stadion "dibelah" jadi potongan melintang, segitiga 25° dibangun.

### Opsi C · Poster color-block "Silau!"
- Palet: hijau Sleman `#0E7A3E`, kuning sorot `#FFD23F`, hitam `#111`, putih `#FFF`.
- Font: **Anton** + **Inter 600**.
- Latar: blok warna menyapu tiap ketukan, plate 3D dipotong miring di dalam blok.
- Tanda tangan gerak: kata menabrak dari tepi, blok kuning "silau" menutup layar lalu terbuka.
- Transisi: sapuan blok diagonal.
- Momen istimewa: layar memutih (silau) saat scene lampu rendah.

## Rama
Stiker 340–420 px, berpindah kiri/kanan per scene, disembunyikan di scene 3 (silau penuh). CTA 560 px tengah. Jersey krem diutamakan (`think`, `shrug`, `present`, `arms-crossed`, `shocked`, `present-2`, `point-down`); `point` berjersey hijau dipakai hanya di scene angka.

## Hal yang dihindari
- Logo/klub asli di layar: tidak ada logo PSS atau suporter bernama asli. Suporter berbaju hitam/hijau polos tanpa tulisan.
- Foto user ber-watermark tidak dipakai di video kecuali diminta + kredit.
