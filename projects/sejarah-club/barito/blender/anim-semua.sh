#!/bin/sh
# Render semua sekuens pemain (satu Blender sekaligus, berurutan). 72 frame × 12 fps = loop 6 dtk, 1296×2304.
cd "$(dirname "$0")/.."
B=/Applications/Blender.app/Contents/MacOS/Blender
for spec in "02-sudut-atas siang" "02-sudut-atas malam" "04-aksi malam" "07-balik-gawang malam" "05-tele-pemain siang" "04-aksi siang"; do
  set -- $spec
  $B -b --factory-startup --python blender/anim-pemain.py -- "plates/anim/$1-$2" 120 "$1" "$2" 72 12 2>&1 | grep -E "selesai|Error|Traceback"
done
echo SEMUA-SELESAI
