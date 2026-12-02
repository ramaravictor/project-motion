#!/bin/bash
# Render ulang bab 1–6 (HTML + vo.mp3 + SFX lewat render.mjs), lalu gabung jadi stadion-lengkap.mp4.
# Pakai (dari root repo): caffeinate -i bash projects/blender-coba/render-semua.sh
set -u
cd "$(dirname "$0")/../.."
B=projects/blender-coba
for k in 1 2 3 4 5 6; do
  node projects/_shared/scripts/render.mjs $B/stadion-bab$k > $B/stadion-bab$k/render-html.log 2>&1 \
    || { echo "GAGAL render bab $k"; tail -5 $B/stadion-bab$k/render-html.log; exit 1; }
  grep -i -E "halaman|PERINGATAN" $B/stadion-bab$k/render-html.log | head -3
  echo "bab $k: $(ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 $B/stadion-bab$k/stadion-bab$k.mp4 | tr '\n' ' ')"
done
inputs=(); chain=""
for k in 1 2 3 4 5 6; do inputs+=(-i "$B/stadion-bab$k/stadion-bab$k.mp4"); chain="$chain[$((k-1)):v][$((k-1)):a]"; done
ffmpeg -y -v error -nostdin "${inputs[@]}" -filter_complex "${chain}concat=n=6:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -ar 44100 -ac 1 $B/stadion-lengkap.mp4 || { echo "GAGAL gabung"; exit 1; }
echo "GABUNG_OK: $(ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 $B/stadion-lengkap.mp4 | tr '\n' ' ')"
