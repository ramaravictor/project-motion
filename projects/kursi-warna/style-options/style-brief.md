# kursi-warna: Tahap 1 (pilihan style)

Topik: kenapa kursi stadion warna-warni. Seri **Edukasi Stadion #4** (atap stadion, lintasan lari, garis rumput). Slot Rab 23 Des 2026.
Fakta: `riset/fakta.md`.

## Strategi retensi
- Hook 0–2 dtk berupa tebakan yang bisa dicek di layar: dua tribun kosong, satu terlihat "penuh".
- Bukti visual: stadion yang sama dirender dua kali (kursi satu warna vs mosaik). Penonton "mengalami" ilusinya.
- Twist: di Tokyo efek "penuh" itu kebetulan (kata arsiteknya sendiri), dan di GBK warnanya bendera.
- CTA pertanyaan satu kata: "Tim kursi satu warna atau warna-warni?"

## Draf narasi per scene (± 62 dtk, ± 150 kata)

| # | Scene | Narasi | Rama |
|---|---|---|---|
| s01 | Hook | Dua tribun ini sama-sama kosong. Tapi yang kanan kelihatan penuh, kan? Edukasi Stadion nomor empat. | kanan, `shh` |
| s02 | Salah kaprah | Banyak yang ngira kursi warna-warni itu cuma biar ramai. Ternyata ada triknya. | kiri, `think` |
| s03 | Bukti | Lihat. Kursi satu warna: kursi kosong langsung kelihatan bolong. Kursi acak: bolongnya hilang. | sembunyi |
| s04 | Cara kerja | Warna acak mirip baju penonton yang beda-beda. Dari jauh, mata dan kamera nggak bisa bedain kursi kosong sama orang. | kanan, `present` |
| s05 | Tokyo | Stadion Nasional Jepang karya Kengo Kuma punya enam puluh delapan ribu kursi lima warna, makin terang ke atas. | kiri, `point` |
| s06 | Twist | Olimpiade dua ribu dua puluh digelar tanpa penonton. Tapi di TV stadionnya kelihatan ramai. Kata Kuma, itu kebetulan. | kanan, `shocked` |
| s07 | GBK | Di GBK lain lagi. Kursi merah, putih, abu-abu disusun jadi bendera Merah Putih yang berkibar. | tengah, `cheer` |
| s08 | Bonus | Bonusnya, kursi yang pudar kena matahari atau baru diganti juga nggak kelihatan beda. | kiri, `arms-crossed` |
| s09 | CTA | Kamu tim kursi satu warna atau warna-warni? Jawab di komentar, follow buat rahasia stadion berikutnya. | tengah, `point-down` |

Catatan fakta naskah:
- Tokyo: efek penuh disebut kebetulan, bukan tujuan desain (kutipan Kuma, 11Alive).
- GBK: "ilusi bendera Merah Putih yang sedang berkibar" (Kompas).
- s08 penjelasan umum, tanpa angka.
- Stadion 3D fiktif; bukan replika Tokyo/GBK. Saat menyebut Tokyo/GBK pakai foto berlisensi CC (kredit di layar) atau kartu warna, bukan model palsu.

## Opsi A: Stadion siang 3D + garis ukur "mata kamera" (Blender, Editorial terang)
- Alasan: bukti terkuat. Stadion yang sama dirender dua kali, ganti pola kursi dengan sapuan; penonton melihat sendiri bolongnya hilang.
- Galeri: `09-visual-journalism.jpg`; kerangka v2 `gaya-3.png`.
- Palet: langit siang `#EEF2EE` → `#D9E4DC` (turunan: render siang), tinta `#16201A`, oranye kursi `#D9450D` (diukur dari render satu warna), aksen hijau mosaik `#4E7A2A` (dari palet MOSAIK).
- Font: Fraunces 600 (display serif) + DM Mono 500 (angka, label).
- Gerak latar §7c #1: kamera virtual bernapas di atas render + kabut tipis bergeser.
- Permukaan §7d e: langit berlapis + vignette terang.
- Render objek §7e: realistis (Blender EEVEE), label 2D di atasnya.
- Tanda tangan gerak: bingkai bidik kamera (sudut viewfinder + crosshair) yang menyorot satu blok kursi dan "memindai".
- Transisi: sapuan pola kursi (satu warna → mosaik) bergerak per kolom seperti piksel diganti.
- Momen istimewa: s03, wipe kolom per kolom mengubah tribun bolong jadi "penuh".

## Opsi B: Piksel mosaik raksasa (Poster color-block, 2D)
- Alasan: kursi = piksel. Tiap scene medan warna dari palet kursi, kursi jadi grid kotak yang berganti pola.
- Galeri: `02-kinetic-colorblock.jpg`; kerangka v2 `gaya-2.png`.
- Palet: oranye `#E4561B`, hijau `#2F5D2A`, krem `#F1EBDD`, coklat `#3A2416`.
- Font: Bricolage Grotesque 800 + JetBrains Mono 600.
- Gerak latar §7c #12: medan warna snap di ketukan, diisi grid kursi yang bergeser.
- Render objek §7e: flat solid.
- Tanda tangan: kotak kursi meletup per sel membentuk huruf/bendera.
- Momen istimewa: s07, ribuan sel membentuk bendera berkibar.

## Opsi C: Siaran TV malam (Sinematik gelap + bingkai siaran)
- Alasan: ilusinya terjadi "di TV". Video memakai bahasa siaran: bingkai kamera broadcast, lampu sorot malam, kamera zoom.
- Galeri: `01-grainy-gradient.jpg`; kerangka v2 `gaya-1.png`.
- Palet: malam `#0A0F1C`, lampu `#FFE3A0`, merah REC `#FF3B30`, mosaik kursi.
- Font: Sora 600 + IBM Plex Mono 500.
- Gerak latar §7c #1: render malam + flare lampu bergeser.
- Tanda tangan: zoom kamera TV (bingkai dengan angka zoom ×1 → ×8).
- Momen istimewa: s06, potongan "siaran" Olimpiade fiktif dengan tribun kosong yang tampak penuh.

Kebaruan vs garis-rumput (Sinematik gelap, Space Grotesk + Plex Mono, kamera drone, garis ukur cyan): A beda palet, font, latar, tanda tangan (4/4); B 4/4; C beda font, tanda tangan, palet (3/4).
