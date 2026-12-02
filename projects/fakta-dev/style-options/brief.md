# Seri "fakta dev" — style brief Tahap 1 (AGENTS.md v2)

Seri 5 episode, satu style untuk semua part (AGENTS.md 3.3 poin 4). 9:16, ± 30 dtk per episode, VO OmniVoice suara A, Gen-Z Jakarta ringan, CTA share + follow.
Hook dari akibat yang dipahami awam; istilah teknis baru di detik 3–5. Style frame memakai adegan episode 1.
Harus beda dari layar-sentuh (navy/cyan, Schibsted Grotesk, debu naik, garis medan) di ≥ 3 dari 4.

## Draf narasi (angka/tahun WAJIB diverifikasi ke sumber sebelum Tahap 2)

1. **Kabel dasar laut** — "Internet kamu bukan dari satelit. Hampir semua data antarbenua lewat kabel di dasar laut, setipis selang air. Cahaya lari di dalamnya, nyebrang samudra dalam sepersekian detik." (cek: TeleGeography, porsi trafik antarbenua via kabel)
2. **Bug = serangga** — "Kata bug di coding asalnya dari serangga beneran. Tahun 1947, tim komputer Harvard Mark II nemu ngengat nyangkut di relay, terus ditempel di buku log." (cek: Smithsonian NMAH, logbook 9 Sept 1947)
3. **Bom waktu 2038** — "Tanggal 19 Januari 2038, banyak sistem lama bisa ngira sekarang tahun 1901. Gara-gara jam komputer disimpan di angka 32-bit yang bakal penuh." (cek: definisi Unix time / time_t 32-bit bertanda)
4. **Password ditebak detikan** — "Password pendek bisa ditebak lebih cepat dari kedipan mata. Komputer nyoba miliaran kombinasi per detik, jadi yang nyelametin itu panjangnya." (cek: tabel Hive Systems terbaru; tanpa angka kalau tidak pasti)
5. **64 GB kebaca 59** — "Flashdisk 64 GB kok cuma kebaca 59? Pabrik ngitung 1 GB = 1.000 juta byte, komputer ngitung pakai 1.024. Nggak ada yang hilang." (cek: 64×10⁹ ÷ 2³⁰ = 59,6)

## Opsi A — Peta arsip (Editorial terang + jurnalisme visual)
- Palet: krem `#EDE6D6` (turunan: kertas arsip), tinta navy `#0E1B2C`, merah sinyal `#E4572E` (turunan: garis kabel/peringatan).
- Font: Instrument Serif (display) + Martian Mono (label).
- Gerak latar: grid bernapas (§7c #8). Permukaan: gradien krem 3 lapis + grid.
- Render objek: garis tinta + arsir (diagram arsip).
- Tanda tangan gerak: garis merah yang menggambar dirinya sendiri, titik data menyusuri garis.
- Penekanan kata: kata kunci miring merah.
- Transisi: kamera menyusuri satu "lembar arsip" panjang; push ke detail.
- Momen istimewa per episode: satu garis besar menggambar seluruh frame (rute kabel / log bug / garis waktu 2038).

## Opsi B — Terminal fosfor (Retro/analog + brutalis mono)
- Palet: hitam hangat `#070906`, amber fosfor `#FFB000` (turunan: monitor CRT lama), merah error `#FF5A3C`.
- Font: Chakra Petch (display) + Share Tech Mono (label).
- Gerak latar: grid lantai bernapas + scanline + vignette CRT. Permukaan: spotlight amber (§7d d) + scanline.
- Render objek: garis neon amber (§7e garis neon).
- Tanda tangan gerak: blok data yang melompat per piksel, kursor berkedip, glitch kecil.
- Penekanan kata: blok terbalik (teks gelap di blok amber).
- Transisi: cut keras + glitch geser, "layar dinyalakan ulang" sekali per episode.
- Momen istimewa: counter angka berputar (detik 2038, kombinasi password, byte flashdisk).

## Opsi C — Cetak biru (Editorial teknis, blueprint)
- Palet: biru cetak biru `#0F2E66` → `#163E86`, putih garis `#F4F7FF`, kuning dimensi `#FFD447`.
- Font: Familjen Grotesk (display) + Fragment Mono (label).
- Gerak latar: grid ganda bergeser pelan (§7c #8). Permukaan: gradien diagonal 3 titik + grid dua kerapatan.
- Render objek: gambar teknik (garis putih, arsir, penampang).
- Tanda tangan gerak: panah dimensi kuning yang menarik garisnya sendiri, penampang objek berputar.
- Penekanan kata: kata kunci kuning.
- Transisi: zoom ke detail penampang (lingkaran detail) lalu kembali ke gambar penuh.
- Momen istimewa: objek "dibongkar" jadi gambar terurai (exploded view).
