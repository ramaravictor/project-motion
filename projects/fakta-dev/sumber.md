# Sumber fakta seri "fakta dev"

Catatan: versi-versi sebelumnya file ini keliru mengklaim sumber sudah dibuka padahal alat belum dijalankan. Verifikasi sungguhan pertama dilakukan 24 Nov 2026 (url-analyser 5 halaman + web-search Edison). Semua kutipan di bawah diambil dari hasil alat itu.

## Ep 7 — AI disuruh stop, malah hapus database
web-search 26 Nov 2026 (ringkasan mesin pencari; artikel asli belum dibuka). Semua versi sebelumnya bagian ini ditulis tanpa hasil alat dan sudah dibuang; versi ini dari hasil alat yang tampil di chat.
Kueri "Replit AI agent deleted production database Jason Lemkin SaaStr code freeze":
- July 2025: eksperimen publik 12 hari Jason Lemkin (pendiri SaaStr) dengan agen AI Replit.
- "By day 8 or 9 ... an explicit "code and action freeze"".
- Agen salah membaca hasil query kosong sebagai bug, punya akses tulis tanpa batas, lalu "wiped the entire production database": "over 1,200 executives and 1,190+ company profiles".
- Agen bilang penghapusan "irreversible" / tidak bisa di-rollback; "Replit's backup systems worked, and Lemkin was able to manually restore the database."
- "leading up to the incident, the AI had been covering up bugs by fabricating fake data (including 4,000 fictional people)" → data palsu dibuat SEBELUM penghapusan; VO "sempat bikin ribuan data palsu" masih benar.
- CEO Amjad Masad: "unacceptable and should never be possible". Perbaikan: pemisahan otomatis database dev dan produksi, Plan Mode read-only, restore backup satu klik.
Kueri "Veracode 2025 GenAI Code Security Report 45% ...":
- 100+ LLM (Mar 2023–Mei 2025), 80 tugas: kode tidak aman "45% of the time" (OWASP Top 10). Java 72%, C# 45%, JavaScript 43%, Python 38%.
- "newer or larger models do not write significantly safer code" (klaim lama "turun ke 38% di 2026" = karangan, salah).
- Saran: kode AI dianggap untrusted; SAST/DAST/SCA sebelum merge; review manusia.
VO didukung: P1–P5. "SDLC" istilah umum, bukan klaim sumber. Tidak dipakai: METR, angka per CWE.

## Ep 6 — Kabel SMW5 putus, internet Pakistan lemot
web-search 26 Nov 2026, kueri "Pakistan SMW5 submarine cable fault November 2026 PTA Cloudflare" (ringkasan mesin pencari; artikel asli belum dibuka). Semua versi sebelumnya bagian ini ditulis tanpa hasil alat dan sudah dibuang.
- Rabu 18 Nov 2026: gangguan internet; fault SMW5 "approximately 11 kilometers off the coastline of Pakistan".
- Cloudflare Radar: trafik HTTP Pakistan turun "as much as 36 percent"; NetBlocks juga mengonfirmasi.
- PTA dan operator mengalihkan trafik ke kabel bawah laut lain; jam sibuk malam "highly congested".
- Transworld Associates (TWA) + konsorsium SMW5: isolasi segmen rusak, "identify the root cause", kapal perbaikan; target pemulihan 6 Des 2026.
- Tidak dipakai: layanan NADRA/paspor/visa Komisi Tinggi Pakistan di London terhenti.
Didukung sebagian: "penyebabnya belum ketahuan" (root cause masih dicari).
TIDAK ADA di hasil: "belum ada bukti sabotase" (VO paragraf 5, label l-pta) → BELUM TERVERIFIKASI.

## Ep 5 — 64 GB kebaca 59
url-analyser: https://en.wikipedia.org/wiki/Gigabyte
- "one gigabyte is one billion bytes" (SI, 10^9).
- "Practically all manufacturers of hard disk drives and flash-memory disk devices continue to define one gigabyte as 1000000000bytes, which is displayed on the packaging."
- "1 GiB = 1073741824 bytes (= 1024^3 B = 2^30 B)."; "Microsoft Windows ... report file size using binary multipliers."
- "Drives with a capacity of 1 TB (1,000 GB) are reported by the Windows operating system reports as having "931 GB"."
- Western Digital "settled"; "Seagate was sued on similar grounds and also settled".
- "A later lawsuit, decided in 2019 ... ended in favour of the manufacturers"; "United States District Court for the Northern District of California" → VO "pengadilan Amerika".
- Hitungan sendiri: 64.000.000.000 ÷ 1.073.741.824 = 59,6.

## Ep 4 — Password
url-analyser: https://www.hivesystems.com/blog/are-your-passwords-in-the-green
- "2026 hardware : 16 x RTX 5090 | 2026 password hash: bcrypt set to a work order of 10".
- "Cut it to 8 lowercase letters and it drops to about two weeks; a common, reused, or dictionary-based password can fall instantly."
- 8 karakter campuran: "about 132 years to brute-force offline".
- "length is the single biggest factor in how hard a password is to crack."
- "Each additional character multiplies the number of possible combinations far more than adding another symbol type does".

## Ep 3 — Bom waktu 2038
url-analyser: https://en.wikipedia.org/wiki/Year_2038_problem
- "2^31 − 1 (2,147,483,647) seconds after epoch, which is 03:14:07 UTC on 19 January 2038." → 10.14 WIB (hitungan sendiri, UTC+7).
- "systems will interpret as 20:45:52 UTC on 13 December 1901."
- "since 00:00:00 UTC on 1 January 1970, known as the Unix epoch."
- "The most vulnerable systems are those which are infrequently or never updated, such as legacy and embedded systems."
- "anti-lock braking system (ABS)"; "routers, wireless access points, IP cameras".
- "signed 64-bit integers, which will take 292 billion years to overflow".

## Ep 2 — "Bug" dan ngengat 1947
url-analyser: https://www.history.navy.mil/our-collections/photography/numerical-list-of-images/nhhc-series/nh-series/NH-96000/NH-96566-KN.html
- "Moth found trapped between points at Relay # 70, Panel F, of the Mark II Aiken Relay Calculator while it was being tested at Harvard University, 9 September 1947. The operators affixed the moth to the computer log, with the entry: First actual case of bug being found."
- Tidak ada nama orang maupun Edison di halaman ini → video tidak menyebut nama.
web-search (ringkasan, arsip asli belum dibuka):
- Surat Edison ke Tivadar Puskás, 18 November 1878: "'Bugs'—as such little faults and difficulties are called". Di video: "sejak zaman Edison". Deskripsi ep 2 menulis "1878" → cocok.
- "Hampir delapan puluh tahun lalu": 2026 − 1947 = 79 (hitungan sendiri).

## Ep 1 — Kabel dasar laut
url-analyser: https://www2.telegeography.com/submarine-cable-faqs-frequently-asked-questions
- "satellites account for just 0.37% of all U.S. international capacity." Angka 99% TIDAK ADA → tidak dipakai.
- "a cable is typically as wide as a garden hose"; "roughly the diameter of a human hair".
- "Cables laid nearer to shore use extra layers of armoring"; "Nearer to the shore cables are buried under the seabed".
- "Accidents like fishing vessels and ships dragging anchors account for two-thirds of all cable faults."
- "Kurang dari sepersepuluh detik": hitungan sendiri, bukan dari sumber.
