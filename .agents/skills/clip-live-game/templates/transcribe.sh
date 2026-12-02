#!/usr/bin/env bash
# Potong audio tiap klip di clips.txt, transkrip per kata (whisper-cli), cetak daftar kata bernomor.
# Nomor kata dipakai di koreksi.json ("fix" ganti kata, "drop" buang rentang kata).
set -e
cd "$(dirname "$0")"
F=${FFMPEG:-/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg}
M=${WHISPER_MODEL:-~/whisper-models/ggml-large-v3-turbo-q5_0.bin}
# Prompt kosakata: slang streamer, nama karakter/tempat di game, nama streamer. Sangat menaikkan akurasi.
P="Live stream game bahasa Indonesia gaul. Guys, bro, anjay, anjir, gokil, kocak, wkwk, GG."
mkdir -p work/cap
grep -v '^#' clips.txt | while IFS='|' read -r name src st d; do
  [ -z "$name" ] && continue
  $F -v error -y -ss "$st" -t "$d" -i "source/$src.mp4" -vn -ar 16000 -ac 1 "work/cap/$name.wav" </dev/null
  whisper-cli -m "$M" -l id -ml 1 -sow -oj --prompt "$P" -of "work/cap/$name" -f "work/cap/$name.wav" >/dev/null 2>&1
  python3 -I -c "
import json
d=json.load(open('work/cap/$name.json'))
w=[s['text'].strip() for s in d['transcription'] if s['text'].strip()]
print('=== $name (%d kata)'%len(w))
print(' '.join('%d:%s'%(i,x) for i,x in enumerate(w)))
"
done
