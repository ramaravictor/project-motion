# Ep 2 · Mesin uang klub Liga Indonesia — catatan untuk sesi berikutnya (10 Des 2026)

Script sumber: `../script_video_board_3d_bisnis_hak_siar_liga_indonesia_ep_2.md`
Board: `board.html` (12 kartu, baris "Gerak 3D" per kartu), potret `style-options/board.png`.

## Permintaan user
- "buat animasi motion animasi 3d nya jangan hanya scene gambar diam". Objek dan kamera harus bergerak di Blender dan dirender per frame, tidak boleh frame diam yang di-zoom seperti Ep 1.
- "lakukan yg terbaik". Semua pertanyaan board diputuskan oleh Claude, lihat di bawah.

## Keputusan (ambil saat user bilang "lakukan yg terbaik")
1. Animasi **30 fps**, sekuens JPG per shot dari Blender (`animate(t)` deterministik + jalur kamera), diputar di canvas HTML lewat `drawSeq(t)`. Render penuh di latar belakang.
2. Durasi: VO penuh, tetapi kartu 3, 6, dan 10 dipadatkan sedikit. Target ±70 dtk (Ep 1 = 80,6 dtk).
3. Kartu 8: "…bisa tembus **puluhan miliar** semusim". Sisi kanan timbangan tanpa angka. Rp 50 M yang ketemu adalah *batas belanja* PT LIB 2024/25, bukan biaya nyata.
4. Grafik dana 3 pilar: 2022 "Rp 5 M+" (CNN Indonesia, 24 Jul 2022) → 2025/26 Rp 19 M → 2026/27 Rp 27 M (detik + CNN, terverifikasi).
4b. Rp 27 M = porsi TETAP; bonus variabel (rating TV, posisi akhir, pemain U-23) di ATAS 27 M. Kotak kaca: 27 M ke wadah TETAP, bonus mengalir ke VARIABEL. Jumlah klub tidak disebut sumber: stadion mini tanpa angka.
5. Kartu 11: "**salah satu** musuh terbesar".
6. Gaya seri "Brankas emas" dari Ep 1: hijau #0B1411/#1C3229, emas #E9B949, krem #F6F1E4; font Bodoni Moda + Sora. Tahap 1 cukup satu style frame konfirmasi.
7. SFX yang belum ada (cash register, record scratch, power-up chime, error buzz, crowd roar) dibuat sintetis dengan `_shared/scripts/synth-sfx.mjs`.
8. CTA: penutup script dipakai apa adanya ("tonton siaran resminya, penuhin stadionnya, stop beli jersey KW").
9. ORI vs KW memakai jersey generik. Jersey Persib asli hanya untuk kartu sponsor.

## Fakta
- Rp 27 M per klub 2026/27: cocok dengan judul berita detikSport (27 Agu 2026) dan CNN Indonesia (26 Agu 2026).
  - https://sport.detik.com/sepakbola/liga-indonesia/d-8636926/dana-kontribusi-dari-i-league-meningkat-tiap-klub-dapat-rp-27-miliar
  - https://www.cnnindonesia.com/olahraga/20260826200345-142-1396663/ileague-naikkan-subsidi-ke-klub-super-league-jadi-rp27-miliar
  - TERBACA 10 Des: naik Rp 8 M dari Rp 19 M; Ferry Paulus, RUPS Jakarta 26 Agu 2026; variabel = hak siar per rating TV, posisi akhir klasemen, insentif U-23 (mengganti wajib 45 menit). Jumlah klub tidak disebut.
- Insentif pemain U-23: https://sport.detik.com/sepakbola/liga-indonesia/d-8541172/i-league-siapkan-insentif-untuk-klub-yang-beri-menit-bermain-pemain-u-23
- Pencarian berita yang jalan: Google News RSS lewat curl (`news.google.com/rss/search?q=...&hl=id&gl=ID&ceid=ID:id`). Dekoder link ada di `/tmp/ep2fakta/dec.py` (sementara).

## Langkah berikutnya
1. ~~Baca dua artikel~~ (selesai).
2. Perbarui VO di `board.html` sesuai keputusan 2–5.
3. Builder `ep-2/blender/ep2.py`: exec helper dari `../blender/siar.py` / `stadion.py`, set baru (mesin uang besar/kecil, pipa ke stadion mini, pilar, kotak kaca + tuas, timbangan, jersey sponsor, brankas KLUB, ORI/KW, stadion penuh suporter), dan `animate(t)` per set. Lampu per set (`LGRP`) seperti Ep 1 supaya render ±2 dtk/frame.
4. Studi gerak 25% tiap shot → tunjukkan ke user (BERHENTI).
5. Style frame konfirmasi, `vo-script.txt` → persetujuan user (BERHENTI), lalu VO Bagas, kunci timing animasi ke kata VO, render sekuens penuh, HTML, MP4.
