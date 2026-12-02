# Pola gerak: runtuh → rewind → solusi

Momen istimewa untuk video edukasi konsep (gaya explainer 5 Aksi kontinu / 6 Kartun panggung): solusi lama dipaksa sampai gagal, objek runtuh, waktu diputar balik dengan glitch VHS, lalu solusi baru muncul. Total ± 3,5 detik.

- **Sumber timing**: dibedah dengan skill reanimate dari explainer stadion berbahasa Spanyol (Instagram, rekaman layar user, 27 Nov 2026), klip 51,5–55,0 s.
- **Sudah diuji**: tiruan GSAP 5 ronde, timing lolos `compare.ts` (selisih puncak 0,067 s, batas 0,08 s). Contoh kode: [`runtuh-rewind.html`](runtuh-rewind.html) di folder ini (halaman mandiri 1080×1920, `seekTo()` deterministik; buka `?t=1.5` untuk melihat satu titik waktu). Salinan dari uji tiruan ronde 5, jadi bagian "solusi tumbuh" masih memakai `set`; terapkan perbaikan di tabel bawah saat dipakai.
- **Yang diambil hanya timing.** Dunia, objek, palet, dan font tetap dari topik video sendiri (AGENTS.md 3.3 poin 4 dan 3.4).

## Timeline (detik relatif dari awal momen)

| Waktu | Beat | Gerak | Catatan GSAP |
|---|---|---|---|
| 0,00–0,40 | **Retak** | objek melengkung pelan, retakan merah muncul; caption 1 hilang per kata kiri → kanan mulai 0,20 | `power1.in`, getar kecil `yoyo` 0,033 s di 0,30 |
| 0,40–0,54 | **Patah** | sentakan cepat, ± 1/3 jarak jatuh dalam 0,14 s | `ease: 'none'` |
| 0,54–1,08 | **Jatuh** | sisa jarak, isi objek ikut jatuh berurutan | `ease: 'none'`, stagger 0,02; caption 2 per kata (step) mulai 0,60 |
| 0,92–1,12 | **Benturan** | debu tipis + guncangan kecil, jangan terlalu ramai | debu opacity ≤ 0,3, `sine.out` 0,2 s |
| 1,13–1,33 | **Diam** | layar tenang, beri waktu penonton melihat kehancuran | tanpa gerak selain latar |
| 1,40–1,90 | **Glitch VHS + rewind** | scanline merah/biru tipis, geser horizontal ± 10 px per frame, ikon ⏪; objek naik kembali 1,47–1,87 | glitch dihitung dari `floor(t·30)` + hash, bukan `Math.random`; caption 2 hilang 1,40, caption "⏪ solusinya?" 1,67 |
| 1,93–2,30 | **Solusi tumbuh** | panah gaya muncul, bagian baru menyala kuning lalu kembali ke warna material | **pakai tween ± 0,3 s**, bukan `set` (di uji tiruan `set` membuat bagian ini 270 ms terlalu singkat) |
| 2,33–2,60 | **Kamera mundur** | sudut samping mengecil + memudar, sudut atas masuk dari scale 2,2 → 1 | `power2.out` 0,27–0,33 s; ke beat berikutnya |
| 2,86–3,20 | **Gerak sisa** | kamera baru bernapas sedikit (scale 1 → 1,04 → 1) | `sine.inOut` yoyo, lalu diam |

## Catatan pakai

- Pasang beat di kata VO: "ambruk" ≈ patah (0,40), "solusinya?" ≈ glitch (1,40). Geser seluruh blok ke `t0` scene, jangan ubah jarak antar-beat.
- Sambungan dua tween dan titik balik `yoyo` membuat satu frame terbaca "diam". Untuk patah → jatuh, kurva `power1.in` tunggal atau overlap 1 frame menghindari celah itu.
- SFX: `sfx_glitch` di awal glitch (1,40), `sfx_whoosh` di kamera mundur (2,33), volume 0,14–0,16.
- Rama: pose `shocked` di patah, `point` saat solusi tumbuh; jangan menutupi objek yang runtuh.
