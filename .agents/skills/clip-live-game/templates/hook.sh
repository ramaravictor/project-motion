#!/usr/bin/env bash
# Tambah hook 3 detik (cuplikan punchline + teks besar) di depan tiap Short.
# Butuh shorts/<nama>.mp4 dari render.sh dan hooks.txt. Versi tanpa hook disimpan di work/main/.
set -e
cd "$(dirname "$0")"
F=${FFMPEG:-/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg}
source ./layout.sh
node scripts/hook-overlays.mjs
mkdir -p work/main work/hook
D=3
grep -v '^#' hooks.txt | grep -v '^tag|' | while IFS='|' read -r name src st text; do
  [ -z "$name" ] && continue
  echo "== $name"
  [ -f "work/main/$name.mp4" ] || { echo "jalankan render.sh dulu"; exit 1; }
  FC="$(layout_fc $D);[base][1:v]overlay=0:0,fps=30,format=yuv420p[v];$(audio_fc $D 0.1)"
  $F -v error -y -ss "$st" -t $D -i "source/$src.mp4" -loop 1 -t $D -i "work/hook/$name.png" -filter_complex "$FC" \
    -map "[v]" -map "[au]" -c:v libx264 -crf 18 -preset medium -t $D -c:a aac -b:a 192k "work/hook/$name.mp4" </dev/null
  # sambung lewat filter concat (re-encode); concat -c copy membuat durasi video/audio melenceng
  $F -v error -y -i "work/hook/$name.mp4" -i "work/main/$name.mp4" -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
    -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "shorts/$name.mp4" </dev/null
done
for f in shorts/*.mp4; do echo "$(basename "$f") $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")"; done
