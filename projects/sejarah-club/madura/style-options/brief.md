# Style brief: Madura United (Tahap 1, 19 Des 2026)

Latar semua opsi: render Blender dua dunia, `blender/peta.py` (Jawa–Madura malam, rute 8 kali pindah, Suramadu) dan
`blender/stadion.py` (Gelora Madura Ratu Pamelingan, fasad oranye versi foto 2022, tribun utama kursi ungu, sapi karapan).
Foto asli berlisensi bebas di `assets/foto/` (kredit di KREDIT.txt), tampil sebagai kartu foto dengan kredit kecil.
Hook: "peringkat 5 Super League, 24 poin" (cek ulang sebelum render) lalu 2016 → 1986, 8× pindah.

Pembanding non-seri sebelumnya: Kediri (Unbounded + Familjen, ungu/kuning, blok miring −4°),
PSIS (IM Fell + Courier Prime, meja arsip kraft), Borneo (Anton + Manrope), Sriwijaya (Cormorant + Figtree).

## Opsi A: Poster karapan (Poster color-block + Aksi kontinu)
- Galeri: 02-kinetic-colorblock + 05-continuous-action
- Palet: merah Madura #C8231A, emas #E3B23C, krem #F6EFE2, tanah gelap #120D0B
- Font: Archivo Black (judul) + Archivo 500/700
- Latar (§7c #12): pita merah-emas miring −6° menyapu tiap ketukan di atas render; (§7d a+f) render + bidang solid
- Objek (§7e): realistis (render) + foto asli berbingkai krem miring
- Tanda tangan gerak: kata kunci di pita emas "menabrak" dari kiri secepat sapi karapan
- Transisi: sapi 3D berlari melintas frame sebagai wipe antar-scene
- Momen istimewa: s09 sapi melintas, pita merah tersobek jadi tulisan SAPEH KERRAB

## Opsi B: Peta perantauan (Jurnalisme visual + Sinematik gelap)
- Galeri: 09-visual-journalism + format-baru/gaya-1
- Palet: laut malam #08131F, pantai cyan #7FD8FF, rute oranye #FF5A1F/#FF7A2E, krem #F2EEE6
- Font: DM Serif Display (judul) + Space Grotesk 500/700
- Latar (§7c #8): kamera drone terus terbang di atas peta, garis rute menggambar sendiri; vignette bernapas
- Objek (§7e): realistis (render) + kartu foto putih miring
- Tanda tangan gerak: penghitung 8 lingkaran menyala satu per satu tiap token pindah kota
- Transisi: kamera mengikuti token (tidak ganti layar), turun ke stadion lewat Suramadu
- Momen istimewa: s08 token menyeberang Suramadu, foto asli jembatan larut ke jembatan 3D

## Opsi C: Ukir Pamelingan (Mewah gelap + Kertas & cetak)
- Galeri: 10-vintage-sketch + format-baru/gaya-4
- Palet: gelap #0E0A08, oranye fasad #E0601F, emas ukir #C9A04A, krem #F3E7D0
- Font: Syne 700/800 (angka tahun) + Work Sans 500/600
- Latar (§7c #5): sapuan cahaya hangat menyusur fasad + pita motif ukir Madura bergeser pelan
- Objek (§7e): realistis (render) + foto berbingkai emas
- Tanda tangan gerak: tahun dicoret garis oranye lalu tahun baru terketuk dari bawah
- Transisi: pita ukir menyapu horizontal sebagai wipe
- Momen istimewa: s01 2016 dicoret jadi 1986, huruf MADURA UNITED FC di fasad 3D menyala satu per satu

## Rencana Rama (semua opsi)
s01 kanan shocked · s02 kiri present · s03 kanan cheer · s04 kiri shocked · s05 kanan point · s06 kiri shrug ·
s07 kanan facepalm · s08 kiri point · s09 kanan cheer · s10 kiri thumbs · s11 kanan sad · s12 kiri shocked ·
s13 kanan heart · s14 tengah point-down. Tinggi 400–420 px, CTA 520 px.

## Kebaruan
- A: font Archivo, palet merah-emas, pita miring, tanda tangan tabrakan kata → 4/4 (beda dari Kediri: miring −6°, merah bukan ungu).
- B: font DM Serif/Space Grotesk, palet laut-cyan-oranye, rute menggambar, penghitung → 4/4.
- C: font Syne/Work Sans, palet oranye-emas gelap, sapuan cahaya fasad, coret tahun → 4/4.

---

## TERPILIH (19 Des 2026): Opsi B, Peta perantauan (semua scene)
- Babak peta s01–s08: render `blender/peta.py`, token + rute + label kota 3D (pins), penghitung 8 pindah sebagai benang merah.
- Babak stadion s09–s14: render `blender/stadion.py` dengan palet teks yang sama (cyan/oranye/krem, DM Serif + Space Grotesk).
- Transisi: garis pindai cyan tiap scene; iris oranye dari token saat s08 → s09 (menyeberang ke Madura).
- Tahap 2: satu still Blender per scene (`blender/anim.py ... still`). Tahap 3: sekuens penuh per shot dari `shots.json` (durasi VO asli).
