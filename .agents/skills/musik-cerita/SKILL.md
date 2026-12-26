---
name: musik-cerita
description: Membuat musik latar (backsound) orisinal yang mengikuti isi cerita video, scene demi scene. Skill membaca vo-script.txt dan batas scene, memberi label suasana per scene (pembuka, tumbuh, puncak, duka, tegang, bangkit, penutup), lalu merender musik synth deterministik bebas hak cipta dan mencampurnya dengan ducking saat VO bicara. Gunakan saat user minta "buatkan musik latar", "backsound", "bgm", "musik sesuai cerita", "musik ikut alur video", "musik untuk kisah klub", "ganti musik jadi lebih sendu/santai", atau memberi referensi musik dari video lain untuk ditiru rasanya. Melengkapi AGENTS.md (bagian 5.4) dan blender-video-3d (mix-bgm.sh); kalau bentrok, AGENTS.md menang.
metadata:
  version: "1.0.0"
  updated: "2026-12-26"
  sumber: barito (Kisah Klub #21), bgm_kisah_2menit, bgm_tech_90bpm_lembut
---

# Musik latar yang mengikuti cerita

Alur: **cerita → rencana suasana (`bgm-plan.json`) → musik (`assets/bgm.mp3`) → campur ke MP4 dengan ducking**.
Musik dibuat dari synth di numpy: gratis, offline, deterministik, dan aman hak cipta. Warnanya ambient/elektronik (pad, arpeggio, bass, drum ringan), bukan orkestra atau gitar asli.

Musik dikerjakan di **Tahap 3**, setelah `vo.mp3` dan batas scene final ada. Sebelum itu batas scene hanya estimasi.

## 1. Draf rencana dari cerita

```bash
~/omnivoice/.venv/bin/python -I .agents/skills/musik-cerita/scripts/plan-bgm.py projects/<nama> [--jenis kisah|dev] [--bnd 0,11.5,...]
```

- Membaca paragraf `vo-script.txt` (satu paragraf = satu scene, baris `#` dilewati).
- Batas scene diambil berurutan dari: `--bnd`, `BND0` di `index.html` (bila jumlahnya cocok), `silencedetect` pada `vo.mp3` (sama dengan `envelope.mjs`), lalu estimasi 2,5 kata/detik.
- Label suasana dari kata kunci, ditulis ke `projects/<nama>/bgm-plan.json`. Scene pertama selalu `pembuka`, terakhir `penutup`.

**Label kata kunci hanya draf. Wajib baca ceritanya sendiri dan koreksi plan.** Contoh di Barito: "Salahudin membangkitkan" benar `bangkit`, tetapi scene deskriptif (kota, logo, stadion) sebaiknya `tumbuh` intensitas rendah, dan scene "pendiri wafat" perlu `duka` dengan intensitas paling rendah.

## 2. Format `bgm-plan.json`

```json
{
 "durasi": 158.6, "jenis": "kisah", "seed": "barito",
 "bpm": null, "kunci": null, "akhir": "fade",
 "bagian": [
  {"t0": 0, "t1": 11.5, "mood": "pembuka", "intensitas": 0.55, "teks": "Tahun dua ribu delapan..."}
 ],
 "momen": [{"t": 100.55, "jenis": "sorak"}]
}
```

| Mood | Isi musik | Cocok untuk |
|---|---|---|
| `pembuka` | pad + arpeggio jarang | asal-usul, hook pembuka |
| `tumbuh` | + bass 4 ketuk + melodi lembut | perkembangan, fakta, deskripsi |
| `puncak` | + drum penuh, melodi lebih jelas, fill tom otomatis saat masuk | juara, gol, rekor, rilis |
| `duka` | pad pelan + bass 1 ketuk, tanpa arpeggio/drum | jatuh, degradasi, wafat, tragedi |
| `tegang` | bass berdenyut, tom rendah, nada tinggi waswas | sanksi, kerusuhan, konflik, krisis |
| `bangkit` | drum penuh kembali | comeback, kebangkitan |
| `penutup` | pad + arpeggio jarang, resolusi ke akor dasar | CTA, akhir cerita |
| `netral` | drum lembut setengah tempo | konten dev/AI di bawah VO |

- `intensitas` 0,3–1,1 mengatur keras-lembut; transisi antar-scene dihaluskan 1,5 detik.
- `momen`: `sorak` (sorakan penonton 6 detik, taruh di kalimat "juara"/"gol"; **hapus untuk kisah sedih**), `fill` (fill tom). Field opsional `vol`.
- `bpm`/`kunci` `null` = dipilih dari hash `seed` (kisah: minor 76–88 BPM; dev: 86–94 BPM). Isi bila user minta tempo/kunci tertentu, mis. `"bpm": 90, "kunci": "Gm"`. Kunci yang tersedia: `Cm C#m Dm Ebm Em Fm F#m Gm G#m Am Bbm Bm`.
- `akhir`: `fade` (default, tanpa ledakan; user tidak suka hentakan di akhir) atau `hit`.
- Aturan kebaruan: `seed` default nama folder project, jadi tiap video punya kunci/progresi/tempo berbeda. Seri (part-1, part-2) pakai `seed` yang sama.

## 3. Render musik

```bash
~/omnivoice/.venv/bin/python -I .agents/skills/musik-cerita/scripts/make-bgm.py projects/<nama>/bgm-plan.json projects/<nama>/assets/bgm.mp3
```

Butuh numpy, jadi pakai Python venv OmniVoice, bukan `python3` sistem. Cetakan akhir menyebut kunci, BPM, dan progresi yang dipakai.

Cek hasilnya per bagian (volume harus naik-turun sesuai mood):

```bash
~/omnivoice/.venv/bin/python -I -c "
import json,librosa,numpy as np
p=json.load(open('projects/<nama>/bgm-plan.json')); y,sr=librosa.load('projects/<nama>/assets/bgm.mp3',sr=22050)
r=librosa.feature.rms(y=y)[0]; tt=librosa.times_like(r,sr=sr)
[print(f\"{b['t0']:6.1f} {b['mood']:8s} {20*np.log10(r[(tt>=b['t0']+1)&(tt<b['t1']-.5)].mean()+1e-9):6.1f} dB\") for b in p['bagian']]"
```

Acuan Barito: duka ±−40 dB, tumbuh ±−32 dB, puncak ±−22 dB.

## 4. Campur ke video

`render.mjs` hanya mencampur VO + SFX, tidak mengenal musik. Musik dicampur sesudahnya dengan `mix-bgm.sh` dari skill blender-video-3d (sidechain: musik mengecil saat VO bicara, gambar tidak dirender ulang):

```bash
node projects/_shared/scripts/render.mjs projects/<nama> \
 && mv projects/<nama>/<nama>.mp4 projects/<nama>/<nama>-tanpa-musik.mp4 \
 && sh .agents/skills/blender-video-3d/scripts/mix-bgm.sh projects/<nama>/<nama>-tanpa-musik.mp4 \
      projects/<nama>/assets/bgm.mp3 projects/<nama>/vo.mp3 projects/<nama>/<nama>.mp4 0.28
```

- Volume: **0,28** untuk kisah pelan (jeda ±−29,5 dB); 0,55 terlalu keras. Konten dev yang lebih padat: 0,2–0,25.
- Render ulang = campur ulang. VO diganti = jalankan ulang `plan-bgm.py` (batas scene berubah), koreksi, render musik lagi.
- Hapus `<nama>-tanpa-musik.mp4` setelah MP4 final dicek.

## 5. Revisi dari masukan user

| Masukan | Ubah |
|---|---|
| "terlalu ngebut" | turunkan `bpm` (mis. 80–90) |
| "terlalu ngebit/ramai" | ganti `puncak`/`bangkit` jadi `tumbuh`, atau `netral` untuk dev |
| "kurang sedih" | `duka` + intensitas 0,3, hapus `sorak` |
| "kurang greget di bagian X" | naikkan intensitas scene itu, tambah `momen` `fill` |
| "ada ledakan di akhir" | `"akhir": "fade"` |

## 6. Meniru rasa musik dari video referensi

1. Unduh audio ke folder kosong sendiri (`/tmp/<id>/`), mis. `yt-dlp -x --audio-format wav`.
2. Ukur tempo, kunci, dan kurva energi dengan librosa. Audio yang bercampur VO membuat deteksi akor tidak andal; percayai tempo dan kunci saja.
3. **Jangan menyalin melodi lagu orang lain.** Isi `bpm`/`kunci` di plan agar rasanya mirip, lalu biarkan mesin membuat komposisi baru.
4. Hapus folder unduhan setelah selesai.

## 7. Opsi suara lebih "asli" (berbayar)

Bila user butuh orkestra/gitar sungguhan, pakai plan yang sama untuk menulis prompt per bagian ke skill `higgsfield-generate` (Seed Audio), misalnya "sad piano and soft strings, 82 BPM, F# minor, 15 seconds, no drums". **Tanya user dulu** karena memakai kredit, dan hasilnya kurang presisi soal timing; sambung per bagian dengan crossfade ffmpeg.

## Isi `scripts/`

| File | Fungsi |
|---|---|
| `plan-bgm.py` | draf `bgm-plan.json` dari `vo-script.txt` + batas scene |
| `make-bgm.py` | mesin musik deterministik dari plan → `.wav`/`.mp3` |
