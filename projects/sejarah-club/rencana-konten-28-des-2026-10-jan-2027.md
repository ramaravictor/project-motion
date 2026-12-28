# Rencana konten Shorts ChillDev United, 28 Des 2026 – 10 Jan 2027

Dasar rencana: data YouTube Studio per 26 Des 2026 (84 Shorts publik, metrik sejak dipublikasikan, ditarik lewat `yt-statistik.mjs` + `yt-analitik.mjs`).

## Evaluasi 14–26 Des 2026

| Periode | Video | Median views | Median tetap menonton | Median rata-rata tonton | Subscriber / 1 rb views | Komentar |
|---|---|---|---|---|---|---|
| s/d 29 Nov | 57 | 1.147 | 52,2 % | 13,9 dtk | 0,72 | 22 |
| 30 Nov–13 Des | 15 | 1.459 | 60,4 % | 22,1 dtk | 0,86 | 8 |
| 14–26 Des | 12 | 1.466 | 64,8 % | 25,0 dtk | 0,95 | 12 |

| Jenis (semua waktu) | Video | Median views | Tetap menonton | Subscriber | Subs / 1 rb views | Komentar |
|---|---|---|---|---|---|---|
| Kisah klub | 19 | 1.690 | 68,6 % | 38 | 0,96 | 20 |
| Berita / laga | 6 | 1.448 | 58,5 % | 8 | 0,93 | 0 |
| Edukasi stadion | 10 | 1.411 | 57,4 % | 13 | 0,88 | 6 |
| Drama / bisnis bola | 10 | 1.270 | 47,8 % | 6 | 0,48 | 1 |
| Tech awam | 7 | 1.091 | 50,6 % | 5 | 0,64 | 1 |
| Dev / AI | 26 | 839 | 46,6 % | 19 | 0,94 | 12 |
| Klip nostalgia | 3 | 4.242 | 66,3 % | 1 | 0,08 | 2 |

Temuan:
1. **Kisah klub tetap pilar**: median views, retensi, subscriber, dan komentar tertinggi.
2. **Rencana 14–26 Des bekerja tipis**: retensi naik (60 → 65 %), subscriber per 1 rb views naik (0,86 → 0,95), komentar naik (8 → 12, tapi 7 dari PSIS saja). Median views datar.
3. **Klub besar mengalahkan 3D**: 5 kisah terlaris (PSS Sleman 6.402, Arema 4.220, Persib 3.042, Persija 2.483, Persik 2.724) semuanya klub berbasis massa besar. Kisah 3D 14–26 Des median 1.566, kisah 2D sebelumnya 1.833.
4. **Nama klub di awal judul**: 4 kisah terlaris membuka judul dengan nama klub. Judul baru yang membuka dengan kontradiksi tanpa nama klub ("Klub ini nggak punya stadion…", "Nomor punggung 1…", "Dari Divisi Dua…") lebih rendah.
5. **Durasi panjang tidak merugikan**: kisah > 120 dtk punya subs / 1 rb views tertinggi (1,33) dan rata-rata tonton 46,7 dtk. Persela (147 dtk) ditonton rata-rata 53 %.
6. **Klip nostalgia** banyak views tapi hampir tidak mendatangkan subscriber. Dev/AI dan kartun tetap terlemah.
7. **Edukasi rumput** lemah (tetap 38 %), edukasi kursi dan atap lebih baik.

Batasan data: metrik sejak dipublikasikan, jadi video lama punya waktu lebih lama mengumpulkan views; video 24–26 Des baru berumur 1–3 hari. Jumlah per kelompok kecil (3–26 video). Kategori ditentukan dari judul.

## Tambahan data 28 Des 2026

Sumber: Studio Insight › Audiens dan Riset (28 hari terakhir, dibaca lewat `yt-hub.mjs` + screenshot), dan daftar publik 71 video panjang channel THNK diurutkan dengan `swipe.py` (yt-viral).

**Audiens (28 hari)**: audiens bulanan 25,0 rb, subscriber +41. Penonton baru 95,1 %, sesekali 4,9 %, **rutin 0,0 %**. Waktu tonton dari subscriber 0,2 %. Usia 25–34 37,1 %, 35–44 23,4 %, 13–17 19,8 %. Laki-laki 80,4 %. Ponsel 80,0 %, TV 17,6 % (rasio menonton bersama 1,74). Indonesia 95,9 %.

**Video yang membuat penonton baru kembali (90 hari)**: PSS Sleman dan Persib Dulu vs Sekarang (tinggi); Persib 5 dari 5 di Asia, 98 tahun Persija, PSPS Pekanbaru (sedang).

**Jam buka YouTube** (dibaca dari warna heatmap, perkiraan): Senin–Jumat puncak ± 17.00–21.00, Sabtu ± 12.00–21.00, Minggu ± 11.00–16.00.

**Tab Riset**: Short "alasan lampu stadion GBLA" 402 rb views (channel 49,7 rb subscriber); "Persib pernah nyaris degradasi" 46 rb (channel 3,23 rb subscriber).

**THNK** (median ± 1.000 views, angka dibulatkan oleh daftar publik): video teratas semuanya kisah era lama dengan satu momen per video. Dari Indonesia: Persib nyaris degradasi 2006 (112x median), eksperimen Polandia Persib 2003 (74x), Arema di Liga Champions Asia 2007 & 2011 (24x), Bali United (20x), PSIS & Persik (9,5x). Video yang mengikuti berita terbaru ada di dasar. Ini video panjang ± 8 menit, jadi yang ditiru topik dan sudutnya, bukan angkanya.

Temuan tambahan:
8. **Penonton tidak kembali** (rutin 0 %). Tuas utama: klub besar yang dibahas berulang, dan pengait ke episode berikutnya.
9. **Satu momen kelam klub besar** punya permintaan yang terbukti di channel lain, dan klub besar bisa dipakai berkali-kali.
10. **Edukasi stadion menang kalau menyebut stadion yang dikenal** (lampu GBLA).

## Aturan main baru

1. 1 video per hari, jam 19.00. **Uji coba sejak 3 Jan: Minggu tayang 11.00** (puncak heatmap Minggu lebih awal).
2. Per minggu: 5 kisah klub, 1 edukasi stadion, 1 slot berita atau kompilasi. **Mulai 5 Jan: 3 kisah klub + 2 episode seri baru "Momen Klub Besar"** (nama seri boleh diganti). Dev/AI, kartun, dan klip nostalgia diistirahatkan.
3. **Prioritas klub berbasis massa besar** atau berprestasi panjang; klub kecil diselipkan sebagai pembanding.
4. **Judul dimulai nama klub**, lalu kontradiksi + angka. Contoh pola: "PSMS Medan: …, kini … 📜 Kisah Klub #22".
5. Durasi kisah 90–150 dtk boleh; isi harus padat, bukan dipanjang-panjangkan.
6. 3D Blender penuh untuk 2 video per minggu (klub besar); sisanya motion graphic 2D dengan foto CC/arsip, supaya produksi lebih cepat.
7. CTA pertanyaan yang memecah suporter + komentar tersemat yang menyebut episode berikutnya (tetap). **Kalimat terakhir VO juga menyebut episode besok**, misalnya "Besok: momen kelam Persija."
8. **Seri Momen Klub Besar**: satu kejadian dengan tahun yang jelas per episode, hanya klub berbasis massa besar (Persib, Persija, Persebaya, Arema, PSS, PSM, dan sejenisnya). Judul dimulai nama klub + tahun + kontradiksi, misalnya "Persib 2006: …". Durasi 60–120 dtk. Fakta diriset dari sumber asli, bukan dari video channel lain.
9. **Judul edukasi stadion menyebut nama stadion yang dikenal** (GBLA, GBK, JIS, Gelora Bung Tomo, Maguwoharjo), bukan hanya topiknya.

## Jadwal

| Tanggal | Jenis | Topik | Latar | Status |
|---|---|---|---|---|
| Sen 28 Des | Kisah klub #22 | PSMS Medan | 3D | belum |
| Sel 29 Des | Kisah klub #23 | PSIM Yogyakarta | 2D | belum |
| Rab 30 Des | Edukasi stadion | Kenapa lampu stadion dipasang di tiang setinggi itu? Judul menyebut Maguwoharjo | 3D (builder 17 Mei) | belum |
| Kam 31 Des | Kompilasi | "Klub paling dramatis 2026" dari Kisah Klub #13–#21, CTA voting | pelat lama | belum |
| Jum 1 Jan | Kisah klub #24 | Persiraja Banda Aceh | 2D | belum |
| Sab 2 Jan | Slot berita | laga/berita nyata; kalau kosong: Kisah Dewa United | – | opsional |
| Min 3 Jan | Kisah klub #25 | Bhayangkara FC (juara 2017, pindah kota) · **tayang 11.00** | 2D | belum |
| Sen 4 Jan | Kisah klub #26 | Mitra Kukar | 3D | belum |
| Sel 5 Jan | Momen Klub Besar #1 | Persib nyaris degradasi 2006 | 3D | belum |
| Rab 6 Jan | Edukasi stadion | Kenapa tribun stadion dibuat miring? Pakai stadion yang dikenal (mis. GBLA/GBK) | 3D | belum |
| Kam 7 Jan | Momen Klub Besar #2 | Arema di Liga Champions Asia | 2D | belum |
| Jum 8 Jan | Slot berita | laga/berita nyata | – | opsional |
| Sab 9 Jan | Kisah klub #27 | Persebaya Surabaya (belum punya Kisah Klub) | 2D | belum |
| Min 10 Jan | Kisah klub #28 | PSM Makassar atau Persija (momen/sudut ditentukan saat riset) · **tayang 11.00** | 2D | belum |

Cadangan (klub kecil, diselipkan sebagai pembanding): Malut United, PSBS Biak, Persiba Balikpapan, Gresik United.

Topik di atas belum diriset; fakta tiap klub dan momen dicek sebelum script, seperti biasa. Tahun dan isi momen (mis. "2006" untuk Persib) baru dianggap benar setelah dicek ke sumber.

## Titik evaluasi

- **Kam 31 Des**: bandingkan Barito (judul tanpa nama klub di awal) dengan PSMS (nama klub di awal).
- **Min 3 Jan**: kompilasi vs kisah biasa (views, subscriber, komentar voting).
- **Min 10 Jan**: 3D vs 2D di periode ini; subscriber / 1 rb views ≥ 1,0 sebagai target.
- **Min 10 Jan**: Momen Klub Besar #1–#2 vs kisah klub minggu yang sama (views, tetap menonton, subscriber); Minggu 11.00 vs 19.00; persentase penonton sesekali + rutin di tab Audiens naik dari 4,9 %.
