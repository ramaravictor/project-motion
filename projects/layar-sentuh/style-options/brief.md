# Layar sentuh — style brief Tahap 1 (AGENTS.md v2)

Topik: kenapa layar HP bereaksi ke jari tapi cuek ke pulpen dan sarung tangan (layar sentuh kapasitif).
Jenis: edukasi konsep · 9:16 · ± 30 dtk · VO OmniVoice suara A · Bahasa Gen-Z Jakarta ringan.
Referensi: `projects/animasi/landing-fv-touchscreen.mp4`, diambil ritmenya saja (makro → mundur ke HP → masuk ke layar, kamera kontinu). Kulitnya tidak disalin (palet hitam-kuning, caption kotak seleksi Figma, label kapital).
Aset jari, pena, dan tangan bersarung di style frame = SEMENTARA (Canvas/SVG). Diganti aset Higgsfield setelah style dipilih dan kredit tersedia.

## Draf narasi per scene

1. Hook (± 4 dtk): "Tap pakai pulpen, layar HP-mu cuek. Pakai jari, langsung nyala."
2. Penampang (± 6 dtk): "Di bawah kaca ada kawat super tipis yang nyebar medan listrik."
3. Jari (± 6 dtk): "Badanmu itu penghantar. Jari nyedot sedikit muatan, dan HP tahu titiknya."
4. Pulpen & sarung tangan (± 6 dtk): "Pulpen plastik dan sarung tangan rajut nggak ngantar listrik, jadi dianggap nggak ada."
5. Jaring kawat (± 5 dtk): "Kawatnya berbentuk jaring, makanya HP tahu posisi jarimu persis."
6. CTA (± 3 dtk): share + follow.

## Opsi A — Makro sinematik (Sinematik gelap, ritme video referensi)
- Palet: navy dalam `#05070F` (turunan: kedalaman mikroskopik), cyan medan `#46E6FF` (turunan: warna "listrik" yang bukan kuning referensi), putih dingin `#EEF6FF` teks, RGB subpiksel sebagai aksen dunia.
- Font: Schibsted Grotesk 600 (display) + IBM Plex Mono 500 (label).
- Gerak latar: debu mikro naik pelan (§7c #7) + glow biru bernapas.
- Permukaan: spotlight + tint (§7d d), dua lapis.
- Render objek: realistis (jari, pena, tangan bersarung dari Higgsfield) di atas diagram garis neon.
- Tanda tangan gerak: garis medan putus-putus yang mengalir dan menekuk ke jari.
- Penekanan kata: kata kunci berwarna cyan + ikon "riak tap" di depannya.
- Transisi: kamera kontinu (mundur dari makro ke HP, masuk lagi ke layar), satu push-through ke jaring kawat.
- Momen istimewa: kaca HP jadi tembus pandang, jaring kawat menyala mengikuti jari.
- Rama: sembunyi di scene 2–3, kiri bawah `point` di hook, kanan bawah `shocked` di sarung tangan, tengah `thumbs` di CTA.

## Opsi B — Katalog lab (Editorial terang + katalog putih)
- Palet: krem kertas `#F4F1E9`, tinta `#14171C`, terakota `#C2622D` (turunan: warna tembaga kawat), blob peach & biru muda.
- Font: Fraunces 600 (display serif) + DM Mono 500 (label).
- Gerak latar: grid bernapas (§7c #8) + blob mengambang (#3).
- Permukaan: mesh terang (§7d c) + grid.
- Render objek: cutout foto produk (Higgsfield, latar putih → multiply) + diagram garis tinta.
- Tanda tangan gerak: lensa pembesar yang meluncur dari HP ke penampang, cincin skala berputar.
- Penekanan kata: garis bawah tangan terakota.
- Transisi: lensa berpindah objek (pulpen → jari → sarung tangan), zoom masuk lewat lensa.
- Momen istimewa: lensa memperbesar layar HP sampai jaring kawat memenuhi frame.
- Rama: kanan bawah sebagian besar video, pindah ke kiri saat lensa di kanan.

## Opsi C — Kota elektron (Kartun panggung, explainer gaya 6)
- Palet: langit peach `#FFE3BF` → `#FFC2A1`, lantai kaca biru `#3D9DEB`, kawat `#1E4FC2`, elektron kuning `#FFD23F`, tinta `#1F1B3A`.
- Font: Fredoka 600 (hanya label dunia; nol caption sesuai gaya 6).
- Gerak latar: matahari berputar pelan + awan bergeser.
- Permukaan: langit berlapis (§7d e).
- Render objek: ilustrasi flat bergaris tebal. Aset Higgsfield hanya kepala/tangan bila perlu, tidak fotoreal.
- Tanda tangan gerak: elektron bermuka melompat ke jari, tidur di bawah pulpen.
- Transisi: cut/geser 96 px antar panggung (hukum kartun panggung).
- Momen istimewa: jari bersarung turun, elektron cuma melirik lalu tidur lagi.
- Catatan: paling sedikit memakai aset semi-fotoreal, jadi kurang cocok dengan keputusan "pakai aset Higgsfield".
