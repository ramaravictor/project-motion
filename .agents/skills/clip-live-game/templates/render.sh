#!/usr/bin/env bash
# Render semua klip di clips.txt jadi Short 1080x1920 + caption per kata.
# Urutan: bash transcribe.sh -> isi koreksi.json -> bash render.sh [-> bash hook.sh]
# Ganti layout tanpa edit file: LAYOUT=bulat bash render.sh
set -e
cd "$(dirname "$0")"
F=${FFMPEG:-/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg}   # butuh ffmpeg dengan libass (filter subtitles)
source ./layout.sh
mkdir -p shorts work/main

grep -v '^#' clips.txt | while IFS='|' read -r name src st d; do
  [ -z "$name" ] && continue
  echo "== $name"
  if [ -f "work/cap/$name.id.json" ]; then   # siaran bahasa asing: subtitle terjemahan per kalimat
    python3 -I scripts/make_ass_id.py "work/cap/$name.id.json" "work/cap/$name.ass"
  else
    python3 -I scripts/make_ass.py "work/cap/$name.json" "work/cap/$name.ass" koreksi.json "$name"
  fi
  FC="$(layout_fc "$d");[base]subtitles=work/cap/$name.ass:fontsdir=/System/Library/Fonts/Supplemental,fps=30,format=yuv420p[v];$(audio_fc "$d" 0.15)"
  # koreksi.json "bisu": [[a,b],...] detik di klip -> audio dibisukan (sensor kata kasar)
  BISU=$(python3 -I -c "import json,sys;k=json.load(open('koreksi.json')).get(sys.argv[1],{}).get('bisu',[]);print('+'.join(f'between(t,{a},{b})' for a,b in k))" "$name")
  [ -n "$BISU" ] && FC="${FC%\[au\]},volume=0:enable='$BISU'[au]"
  $F -v error -y -ss "$st" -t "$d" -i "source/$src.mp4" -filter_complex "$FC" -map "[v]" -map "[au]" \
    -t "$d" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "shorts/$name.mp4" </dev/null
  cp "shorts/$name.mp4" "work/main/$name.mp4"   # sumber versi tanpa hook untuk hook.sh
done
for f in shorts/*.mp4; do echo "$(basename "$f") $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")"; done
