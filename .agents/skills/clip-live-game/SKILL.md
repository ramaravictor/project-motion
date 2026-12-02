---
name: clip-live-game
description: Potong siaran live game YouTube (GTA 6, dll.) yang sudah selesai jadi Shorts/Reels 9:16 siap posting — cari momen dari lonjakan chat live + komentar ber-timestamp + heatmap, unduh hanya potongannya, layout facecam (tumpuk atau lingkaran) + gameplay, caption per kata whisper.cpp yang bisa dikoreksi, hook 3 detik, VO narator opsional. Gunakan saat user minta "klip live stream", "clipper", "potong siaran jadi shorts", "cari momen rame di live", "bikin klip GTA 6 dari streamer", atau memberi link siaran live YouTube untuk dijadikan klip. Bukan untuk video motion graphic buatan sendiri (pakai skill-motion + AGENTS.md).
---

# Clip Live Stream Game

Rangkuman dari tiga sumber: pipeline yang sudah jalan di `projects/gta6-deankt` (8 Shorts DEANKT), panduan "Klip GTA 6 Otomatis dari Chat YouTube" (lonjakan chat), dan kelas Edwins.AI "AI Mesin Clipper" (OpenShorts; yang diambil hanya facecam lingkaran, preview konsep sebelum render, dan dokumen gaya per streamer).

Semua lokal dan gratis: `yt-dlp`, `ffmpeg-full` (butuh libass), `whisper-cli` + `~/whisper-models/ggml-large-v3-turbo-q5_0.bin`, Node 18+, Chrome (hook overlay), OmniVoice (VO, opsional). Tidak perlu Docker, Gemini, atau OpenShorts.

## Prinsip

1. **Penonton yang menunjuk momen, bukan AI menebak.** Tiga sinyal, pakai yang ada:
   - **Lonjakan chat live**: chat per 10 dtk dibanding *median* ±5 menit di sekitarnya. Skornya rasio ("12,6× lebih rame"), jadi siaran yang ramai terus tidak menang otomatis.
   - **Komentar ber-timestamp** ("5:58:04 ngakak"): bobot = 1 + like. Komentar yang berdekatan (≤30 dtk) digabung.
   - **Heatmap YouTube** ("paling sering diputar"): hanya ada di video yang cukup ditonton.
   Jangan mengarang data engagement. Kalau tidak ada sinyal sama sekali, bilang, lalu pakai transkrip.
2. **Chat telat.** Orang lihat dulu, baru ngetik. Klip dari lonjakan chat mulai **20 dtk sebelum** dan selesai **10 dtk sesudah** lonjakan; komentar mulai 20 dtk sebelum timestamp. Itu titik awal saja: setelah ditonton, klip final biasanya 50–66 dtk, mulai dari setup dan berhenti tepat setelah reaksi/punchline.
3. **Jangan unduh siaran penuh.** Ambil chat + metadata dulu, lalu unduh potongan sekitar momen saja (`--download-sections`, margin 15 dtk).
4. **Manusia menonton sebelum render.** Chat rame tidak selalu aman diposting (adegan dewasa, SARA). Tunjukkan preview konsep tiap klip dan tunggu persetujuan.
5. **Izin & kredit.** Hanya streamer yang mengizinkan siarannya diklip. Sebut nama/@ streamer di video (tag hook) dan caption.

## Alur

Folder kerja: `projects/<streamer>-<game>/` (contoh `gta6-deankt`). Satu folder per streamer; siaran baru dari streamer yang sama cukup menambah `source/` dan baris `clips.txt`.

### 1. Siapkan folder
```bash
P=projects/<nama>; S=.agents/skills/clip-live-game
mkdir -p $P/source $P/scripts
cp $S/templates/*.sh $S/templates/clips.txt $S/templates/hooks.txt $S/templates/koreksi.json $P/
cp $S/templates/scripts/* $P/scripts/
```

### 2. Ambil chat, komentar, metadata, transkrip (tanpa video)
Dari `$P`:
```bash
yt-dlp --skip-download --write-info-json --write-comments \
  --write-subs --write-auto-subs --sub-langs "live_chat,id-orig,id" --sub-format json3 \
  -o "source/%(id)s" "<LINK SIARAN>"
```
Hasil: `source/<id>.info.json` (durasi, heatmap, komentar), `source/<id>.live_chat.json`, `source/<id>.id-orig.json3`. Chat siaran 8 jam bisa 1–5 menit. Chat hanya ada kalau replay chat masih tampil di YouTube dan bukan siaran member-only.

### 3. Cari momen
```bash
node ../../.agents/skills/clip-live-game/scripts/cari-momen.mjs source --top 8 --out momen.json
```
Opsi: `--top` (8), `--sebelum` (20), `--sesudah` (10), `--jarak` antar-momen dtk (90), `--bin` (10), `--window` (300), `--min-chat` (8). Keluaran: grafik chat sepanjang siaran, daftar momen dengan sinyal tiap momen (rasio chat + kata terbanyak seperti `wkwk×75`, komentar contoh, heatmap) dan **cuplikan transkrip**, perintah `yt-dlp` siap jalan, serta baris `clips.txt` mentah.

Baca cuplikan transkrip untuk membuang momen yang jelas tidak lucu (ngobrol teknis, minta donasi) sebelum mengunduh.

### 4. Unduh potongan
Jalankan perintah `yt-dlp --download-sections ...` yang dicetak. Nama sumber `source/kHMMSS.mp4` = jam mulai potongan (konvensi gta6-deankt).

### 5. Ukur layout (sekali per streamer)
Ambil satu frame dan cari kotak facecam & gameplay:
```bash
ffmpeg -ss 30 -i source/<x>.mp4 -frames:v 1 work/frame.png
ffmpeg -i work/frame.png -vf "drawgrid=w=40:h=40:t=1:c=red@0.5" work/grid.png
```
Isi `layout.sh`: `CAM` (facecam), `GAME` (gameplay untuk layout tumpuk, rasio ≈1080:1160), `GAME_FULL` (gameplay 9:16 untuk layout bulat). Hindari banner sponsor dan overlay donasi (DEANKT: banner di x ≥ 945, facecam `440:380:0:180`, game `470:505:470:110` pada sumber 1280×720).

Dua layout:
- `tumpuk` (default): latar blur, facecam atas 760px, gameplay bawah 1160px. Cocok saat reaksi wajah = isi utama.
- `bulat` (dari kelas): gameplay penuh 9:16 + facecam lingkaran berbingkai putih (`BULAT`, `BX`, `BY`). Cocok saat aksi gameplay = isi utama. Jaga lingkaran di atas, jauh dari caption (caption di y ≈ 1450).

Cek cepat 2 detik sebelum render semua: `source layout.sh; LAYOUT=bulat` lalu satu ffmpeg pendek dengan `$(layout_fc 2)` dan lihat frame-nya.

### 6. Preview konsep (BERHENTI, tunggu persetujuan)
Isi `clips.txt` (`nama|sumber|mulai|durasi`) setelah menonton tiap potongan. Tampilkan ke user per klip: judul/hook, timestamp asli di siaran, durasi, alasan dipilih (sinyal dari `momen.json`), layout, dan frame contoh (contact sheet: `ffmpeg -i ... -vf "fps=1/5,scale=270:-1,tile=6x2"`). Jangan render sebelum disetujui.

### 7. Caption per kata
```bash
bash transcribe.sh        # cetak daftar kata bernomor per klip
```
Isi prompt kosakata `P` di `transcribe.sh` dengan nama streamer, karakter/tempat di game, dan slang yang sering muncul; ini paling berpengaruh ke akurasi. Lalu perbaiki di `koreksi.json` memakai nomor kata: `"fix": {"27": "duitnya"}` mengganti kata, `"drop": [[0, 9]]` membuang rentang (obrolan di luar momen, salah dengar, kata kasar yang mau disensor). Caption: Arial Black 84, huruf besar, maks 3 kata per baris, kata yang diucapkan berwarna kuning, posisi bawah dalam safe zone.

### 8. Render
```bash
bash render.sh                 # layout tumpuk
LAYOUT=bulat bash render.sh    # layout bulat
```
Hasil `shorts/<nama>.mp4`: 1080×1920 30 fps, H.264 CRF 18, AAC 192k, loudnorm −14 LUFS, fade in/out.

### 9. Hook 3 detik (disarankan)
Detik pertama menentukan semuanya. Isi `hooks.txt`: baris `tag|GTA VI · NAMA STREAMER` lalu `nama|sumber|detik-mulai-punchline−0,3|teks HTML` (`<br>`, `<b>kuning</b>`, emoji). Teks pendek dan memancing rasa penasaran tanpa membocorkan punchline ("Ngotot dari kanan… <b>keretanya malah di depan</b>").
```bash
bash hook.sh   # cuplikan punchline 3 dtk + teks besar, disambung di depan; versi tanpa hook di work/main/
```

### 10. VO narator (opsional, gaya "Lazy Wolf")
Satu kalimat konteks sebelum punchline, suara stream dikecilkan saat narator bicara. Tulis `vo-narator.txt` (`nama|kalimat`, ditulis seperti diucapkan: `GTA enam`), tunggu persetujuan, lalu:
```bash
~/omnivoice/.venv/bin/python scripts/gen-vo.py ../_shared/voices/ref-suara-bagas.wav vo-narator.txt narator 1.05
```
Hasil di `work/hook/<nama>-narator.wav`, dicampur ke klip dengan ffmpeg (`sidechaincompress` atau `volume` 0.25 pada audio stream di rentang VO).

### 11. Cek & laporan
- Tonton tiap Short: caption sinkron, facecam/gameplay tidak terpotong, tidak ada banner sponsor, audio tidak pecah.
- Laporkan path, durasi (`ffprobe`), dan timestamp asli tiap klip.
- Posting yang skornya paling tinggi dulu; caption sebut streamer + `#gta6 #gta6clips` (sesuaikan game). Selama minggu rilis, ulangi tiap hari dengan siaran baru.
- Hapus `work/cek*`, `work/frame.png`, dan file sementara lain setelah final; simpan `source/` hanya selama masih dipakai (potongan bisa diunduh ulang).

## Campaign clipper (Motion Klip, dll.)
Kalau klip mau disubmit ke campaign berbayar, baca channel `<campaign>-announcement` dan `<campaign>-bahan-dan-rules` **sebelum memilih momen**:
- **Brief** menentukan momen apa yang eligible (campaign brand parfum hanya menerima momen soal produknya; campaign gaming menerima momen game apa saja).
- **Watermark & outro** dari Drive campaign, sering berupa video bumper (`.mov` ProRes alfa atau H.264 berlatar hitam → `colorkey`). Crop ke kotak logo (cari dengan `alphaextract,bbox` pada log level info) sebelum diskalakan. Posisi mengikuti video panduan: biasanya tengah, jauh dari UI dan pinggir.
- **Watermark bisa beda per platform** → render versi terpisah (contoh `projects/gta6-windah/platform.sh`).
- **Hashtag urutan persis**, platform yang diizinkan, batas claim per video, video wajib tetap tayang.
- Kata kasar disensor di caption **dan** audio (`"bisu"` di `koreksi.json`).
Di luar campaign (Shorts untuk AdSense): tidak terikat brief, tetapi tambahkan nilai tambah (VO narator, hook, caption) karena kebijakan reused content, dan pastikan izin streamer.

## Gaya per streamer
Setelah Short pertama disetujui, tulis `projects/<nama>/GAYA.md` (padanan `PANDUAN-CLIPPER.md` dari kelas): koordinat layout, layout pilihan, prompt kosakata whisper, tag hook, panjang klip yang disukai, kata yang selalu di-drop/disensor, dan catatan revisi user. Siaran berikutnya dari streamer yang sama cukup mengikuti file itu.

## Error umum
| Gejala | Penyebab / solusi |
|---|---|
| `No such filter: 'subtitles'` | ffmpeg tanpa libass; pakai `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` (`FFMPEG=` untuk ganti). |
| Chat tidak terunduh / "no subtitles for the requested languages" | Siaran masih live, replay chat dimatikan, atau member-only. Pastikan dengan `curl -s -A "Mozilla/5.0" -H "Accept-Language: en" "<link>" \| grep -o "Live chat replay is not available"` (contoh: DEANKT `K7eBGTB7BQk`). Lanjut dengan komentar/heatmap. |
| Rasio chat kecil (≤3×) | Normal untuk streamer besar (Windah ±200 ribu pesan/4 jam): chat ramai terus sehingga median tinggi. Urutan tetap berguna; jangan bandingkan angkanya dengan streamer kecil (10×+). |
| Momen bertanda ⚠ chat kompak | Satu kata mendominasi (`gg`, `exit`, nama warna): biasanya vote/perintah/ucapan, bukan momen lucu. Baca transkripnya dulu. |
| `chat —` dan `komentar —` | Tidak ada sinyal penonton. Jangan mengarang; baca transkrip atau minta user menunjuk momen. |
| Klip mulai setelah kejadian | Naikkan `--sebelum` (25–30) atau geser `mulai` di `clips.txt`. |
| Caption ngawur | Lengkapi prompt kosakata `P`, lalu koreksi lewat `koreksi.json`. |
| Satu kalimat berulang puluhan kali di transkrip | Halusinasi whisper saat cutscene/musik tanpa ucapan (Windah `k04826`: "kalo dia ada di tempat" ×60). Buang rentangnya lewat `drop`; cek kalimat asli di transkrip potongan penuh. |
| `Connection reset by peer` / HTTP 403 saat unduh potongan | URL video YouTube kedaluwarsa atau koneksi putus. Ulangi potongan yang gagal saja dengan `--retries 10 --fragment-retries 10 --downloader-args "ffmpeg_i:-reconnect 1 -reconnect_streamed 1 -reconnect_on_network_error 1"`. |
| Menentukan titik potong | Jangan menebak dari judul momen. Baca transkrip per kata + contact sheet per detik (`fps=1,drawtext=text='%{eif\:t+MULAI\:d}s',tile=6x6`) di sekitar puncak, baru isi `clips.txt` dan `hooks.txt`. |
| Lingkaran facecam berisi area kosong | Gunakan `layout.sh` dari skill ini (satu aliran `pad` + `geq`); versi `color` + `alphamerge` membuat bagian tengah transparan. |
