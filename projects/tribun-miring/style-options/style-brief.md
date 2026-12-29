# tribun-miring: Tahap 1 (pilihan style, menu channel AGENTS.md §3.1)

Topik: kenapa tribun stadion dibuat miring. Seri **Edukasi Stadion #6**, slot Rab 6 Jan 2027.
Dunia: three.js r128, tiap opsi punya dunia, kamera, dan komposisi sendiri. Fakta: `../riset/fakta.md`.
Opsi lama (satu builder, tiga kulit) disimpan di `lama/` sebagai catatan keputusan.

## Draf narasi (9 scene, ± 70 dtk)
Sama dengan `lama/style-brief.md`: hook kepala menutup lapangan → tribun datar → garis pandang → nilai C 90/120 mm → tribun melengkung → batas 34° duduk → 25° berdiri → 190 m → CTA + "Besok: momen kelam Persib".

## Opsi A · S7 Maket arsitek
- Konsep: potongan melintang tribun dari kertas & kardus di meja kerja. Kamera mengitari maket seperti arsitek; garis pandang ditarik pensil, penggaris mengukur.
- Kamera: perspektif sempit (28°) dari atas-samping, fokus miniatur (blur atas-bawah).
- Komposisi: teks tulisan tangan kiri atas, maket diagonal kiri bawah → kanan atas.
- Palet: kertas `#F7F2E8`, kardus `#C79F68`, meja `#B8875A`, pensil merah `#C8402A` (turunan: alat gambar arsitek), rumput flanel `#86AE6B`.
- Font: Kalam 700 (tulisan tangan) + Karla 600.
- Gerak latar: lampu meja hangat bernapas + vignette. Render: clay/kertas berbayang lembut.
- Tanda tangan gerak: garis pensil menggambar sendiri, potongan maket diangkat per baris.
- Transisi: kamera menyelam ke potongan berikutnya; maket dibelah.
- Momen istimewa: anak tangga ditinggikan satu per satu dan kepala muncul di atas garis pensil.

## Opsi B · S8 Papan taktik pelatih
- Konsep: dua potongan tribun digambar kapur di papan (datar di atas, miring di bawah), kepala penonton = magnet pion 3D. Perbandingan langsung dalam satu frame.
- Kamera: papan miring sedikit, kamera hampir frontal, bergeser antar-potongan.
- Komposisi: judul spidol miring di atas, dua diagram bertumpuk.
- Palet: papan `#2C5A44`, kapur `#F4F1E8`, kuning garis pandang `#FFE36B`, merah silang `#FF6B5E`, magnet biru `#2D6CDF` / kuning `#F2C230` (turunan: alat pelatih).
- Font: Permanent Marker + Work Sans 600.
- Gerak latar: debu kapur dan noda hapusan bergeser. Render: kapur 2D + magnet glossy 3D.
- Tanda tangan gerak: kapur menggambar garis, magnet meluncur dan "klik" ke posisi.
- Transisi: penghapus menyapu papan; kamera geser ke sudut papan lain.
- Momen istimewa: magnet baris datar dipindahkan naik satu per satu sampai garis kapur lolos.

## Opsi C · S9 Stadion malam 3D
- Konsep: kamera di balik bahu penonton baris 9 di stadion malam. Garis pandangnya menyala kuning ke tepi lapangan, kurung C di atas kepala depan. Penonton "mengalami" sendiri.
- Kamera: orang pertama (50°), nanti whip ke drone untuk 34° dan 190 m.
- Komposisi: angka besar kiri atas, lapangan dan tribun seberang di tengah, kepala depan di bawah.
- Palet: malam `#0B1426`, kursi merah `#6E1820`, rumput `#247B41`, garis pandang `#FFD34E`, lampu `#FFF6DC`.
- Font: Unbounded 700 + Manrope 600.
- Gerak latar: kabut + lampu sorot + titik suporter seberang berkilau. Render: 3D realistis gelap.
- Tanda tangan gerak: garis pandang menyala dari mata ke lapangan, angka menghitung naik.
- Transisi: kamera terbang dari mata penonton ke drone di atas tribun.
- Momen istimewa: semua baris menyalakan garis pandangnya bersamaan dari bawah ke atas.

## Rama per scene (semua opsi)
1 kanan `think` · 2 kiri `facepalm` · 3 sembunyi · 4 kanan `point` · 5 kiri `present` · 6 kanan `arms-crossed` · 7 kiri `shocked` · 8 kanan `present-2` · 9 tengah `point-down`.

## Pilihan user (29 Des 2026): gabungan A + C
- Dunia C (S9 Stadion malam 3D, Unbounded + Manrope, gelap #0B1426, kuning #FFD34E) untuk pengalaman penonton: s01, s06–s09.
- Dunia A (S7 Maket arsitek, Kalam + Karla, krem #F4EBDB, merah #C8402A) untuk geometri: s02–s05.
- Pindah dunia bermotivasi: s01 → s02 kamera naik dari POV ke maket; akhir s05 kamera menyelam ke kepala figur merah, muncul dari mata penonton di stadion (s06).
- Tinggi baris maket dihitung dari nilai C (hasilnya melengkung sungguhan), sudut tribun stadion dihitung dari 34° / 25°.
- Rama: 1 kanan think · 2 kiri facepalm · 3 sembunyi · 4 kanan present-2 · 5 kiri present · 6 kanan arms-crossed · 7 kiri shocked · 8 kanan present · 9 tengah point-down (540px).

## Revisi user (29 Des 2026): GBLA + font seri + blueprint
- Stadion = **Gelora Bandung Lautan Api** (ilustrasi perkiraan sendiri, bukan dari foto/data ukur), dirender three.js dengan resep ala Blender (PBR, IBL, bayangan lembut, DOF, bloom, ACES).
- Font semua scene disamakan dengan frame maket yang dikirim user: **Kalam 700** (judul) + **Karla 600** (label), teks putih, aksen jingga #FFB43A.
- Maket pindah dari meja kayu krem ke **kertas blueprint biru sinematik** (#0D2A50–#1B4C82, grid putih kebiruan, kabut), model foam putih, figur kertas putih, penonton yang disorot jingga, garis teknik putih berpendar.
