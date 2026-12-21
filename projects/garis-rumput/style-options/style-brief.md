# garis-rumput: Tahap 1 (pilihan style)

Topik: kenapa rumput lapangan bergaris dua warna. Seri **Edukasi Stadion #3** (setelah atap stadion dan lintasan lari).
Jenis konten: edukasi konsep. Fakta: `riset/fakta.md` (UEFA Pitch Quality Guidelines 2025 §2.11).

## Strategi retensi (dari data channel 15 Nov–12 Des 2026)

| Data channel | Keputusan di video ini |
|---|---|
| 41,9 % penonton langsung melewati | Hook 0–2 dtk berupa "salah kaprah" yang bisa dicek sendiri di layar: dua warna rumput, lalu dibalik di depan mata |
| Video terlaris 0.55–1.25 menit | Target 62–68 dtk, 9 scene, ganti visual tiap 2–3 dtk |
| Edukasi stadion median 1.625 (tertinggi) | Lanjutkan formula atap stadion: pertanyaan → salah kaprah → bukti → twist → jawaban |
| 0,06 % jadi subscriber, 99 % penonton baru | Label seri "Edukasi Stadion #3" + janji episode berikutnya di CTA |
| Komentar hampir nol | CTA pertanyaan yang bisa dijawab satu kata: "Kamu tim garis terang atau gelap?" bukan "tulis di komentar" umum |
| Penelusuran 7,9 % | Judul memuat "garis rumput lapangan bola" |

Penahan retensi:
1. **Open loop di s01**: "dan ternyata ini bukan buat gaya-gayaan" → baru dibayar di s07 (offside).
2. **Bukti visual di s03**: kamera berputar 180°, warna garis tertukar. Penonton "mengalami" sendiri.
3. **Twist angka di s06**: 5,50 m × 3 = kotak penalti. Momen "oh!" kedua.
4. **Re-hook tengah (s05)**: "Tapi kenapa harus melintang? Ada aturannya."

## Draf narasi per scene (± 64 dtk, ± 160 kata)

| # | Scene | Narasi | Rama |
|---|---|---|---|
| s01 | Hook | Rumput lapangan ini kelihatan dua warna, kan? Padahal rumputnya sama persis. Dan garisnya ternyata bukan buat gaya-gayaan. | kanan, `shh` |
| s02 | Salah kaprah | Banyak yang ngira ini dua jenis rumput, atau dicat. Dua-duanya salah. | kiri, `shrug` |
| s03 | Bukti | Lihat. Kalau kamera pindah ke sisi seberang, garis terang jadi gelap, yang gelap jadi terang. | sembunyi |
| s04 | Cara kerja | Rahasianya di mesin potong. Rodanya ada roller berat yang merebahkan rumput. Bolak-balik, rumput rebah ke arah berlawanan. | kanan, `present` |
| s05 | Cahaya | Rumput yang rebah menjauhi kamu memantulkan cahaya, jadi terang. Yang rebah ke arah kamu kelihatan ujung dan bayangannya, jadi gelap. Tapi kenapa harus melintang? Ada aturannya. | kiri, `point` |
| s06 | Aturan + angka | Di laga UEFA, lapangan dibagi delapan belas pita. Empat pita dari garis gawang lebarnya lima koma lima meter. Tiga pita pas sama kotak penalti. | kanan, `shocked` |
| s07 | Jawaban loop | Kenapa diatur sedetail itu? Biar wasit lebih gampang menilai offside. Garisnya jadi penggaris raksasa. | tengah, `point` |
| s08 | Larangan | Makanya pola diagonal atau melingkar nggak boleh di laga UEFA. | kiri, `arms-crossed` |
| s09 | CTA | Edukasi Stadion nomor tiga. Kamu tim garis terang atau gelap? Jawab di komentar, follow buat rahasia stadion berikutnya. | tengah, `point-down` |

Catatan fakta untuk naskah:
- "buat wasit menilai offside" = alasan resmi UEFA ("assist match officials with the identification of offside situations"). Tidak mengklaim VAR memakai garis rumput.
- Aturan 18 pita dan larangan diagonal berlaku untuk **laga UEFA**, bukan semua liga. Naskah menyebut "di laga UEFA".
- Penjelasan cahaya = penjelasan umum, bukan dokumen resmi.

## Opsi A: Stadion malam 3D (Blender, Sinematik gelap) — DIPILIH 14 Des 2026

- Alasan: paling dekat dengan yang user minta ("visual bagus seperti atap stadion JIS"). Lapangan nyata dengan lampu sorot, kamera drone, close-up helai rumput, mesin potong berjalan. Bukti s03 (kamera berputar, warna tertukar) bisa dirender betul secara fisika di Blender, bukan dipalsukan.
- Galeri: `01-cinematic-dark.jpg`; kerangka v2 `gaya-1.png`.
- Palet: malam `#070B14` → `#0F1A2E` (turunan: langit malam stadion), rumput terang `#7FCB4A` / gelap `#2F6B24` (diukur dari render), garis kapur `#F4F7F2`, aksen lampu sorot `#FFE7A3`, aksen data `#3DDCFF`.
- Font: Space Grotesk 600 (display) + IBM Plex Mono 500 (angka/ukuran).
- Gerak latar §7c: kamera drone 3D terus bergerak + kabut cahaya lampu.
- Permukaan §7d: render Blender + vignette + sorot.
- Render objek §7e: 3D realistis (Blender EEVEE), label ukur 2D di atasnya.
- Tanda tangan gerak: garis ukur cyan "menggambar sendiri" di atas rumput mengikuti proyeksi 3D.
- Transisi: whip-pan kamera + kilat lampu sorot.
- Momen istimewa: s03 kamera orbit 180° dan pita terang/gelap tertukar secara nyata.

## Opsi B: Kartun garis isometrik (lanjutan seri, gaya atap stadion)

- Alasan: seri "Edukasi Stadion" punya identitas visual sama, penonton atap stadion langsung kenal. Paling cepat diproduksi.
- Palet: langit `#5FB3E8`, rumput `#86B565` / `#5E9446`, outline `#1B1B1F`, aksen `#FF8A1F`.
- Font: Rubik 900 + Rubik 800 (sama dengan atap stadion).
- Catatan kebaruan: AGENTS.md 3.3 poin 4 mengizinkan seri memakai style sama. Tetap ada dunia baru (lapangan + mesin potong).

## Opsi C: Makro alam (Grainy gradient × makro rumput)

- Alasan: close-up ekstrem helai rumput seperti dokumenter alam; cahaya matahari menyapu helai yang rebah. Paling "wah" di detik pertama, tapi kurang kuat untuk diagram aturan UEFA.
- Palet: hijau dalam `#0E2A12` → `#9BE15D`, matahari `#FFD27A`, teks krem `#F5F1E3`.
- Font: Fraunces 300 (display) + Inter 500.
- Render objek: 3D makro Blender (helai rumput instanced) + DOF dangkal.

## Rekomendasi

**Opsi A**, dengan close-up makro dari opsi C di s04–s05. Alasan: user minta visual setara JIS/stadion 3D, dan momen bukti s03 jadi penahan retensi terkuat bila fisiknya benar.

## Kebaruan (vs atap stadion & Sriwijaya)
Atap stadion: Rubik, palet oranye/biru langit, kartun garis. Sriwijaya: Cormorant + Figtree, marun-emas.
Opsi A: font, palet, bahasa latar, dan tanda tangan gerak baru (4 dari 4).
