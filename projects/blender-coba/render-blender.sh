#!/bin/bash
# Pasang latar (perbaiki_latar.py) + render ulang frame Blender transparan bab 1–6 ke stadion-babN/frames/.
# Pakai (dari root repo): caffeinate -i bash projects/blender-coba/render-blender.sh
set -u
cd "$(dirname "$0")"
B=$PWD
EXPECT=(0 540 510 480 450 540 600)
for k in 1 2 3 4 5 6; do
  f=stadion-bab$k.blend; [ $k -eq 1 ] && f=stadion-bab1-v2.blend
  cd $B/stadion-bab$k
  rm -rf frames && mkdir frames
  /opt/homebrew/bin/blender -b $f -P $B/perbaiki_latar.py -P export_render.py -- "Stadion Bab $k" > render.log 2>&1
  code=$?
  n=$(ls frames | wc -l | tr -d ' ')
  echo "bab $k Blender: exit $code · $n/${EXPECT[$k]} frame · $(grep -c -E 'Error|Traceback' render.log) error · $(date +%H:%M)"
  [ "$n" -eq "${EXPECT[$k]}" ] || { echo "GAGAL: frame bab $k tidak lengkap"; exit 1; }
done
echo "BLENDER_OK"
