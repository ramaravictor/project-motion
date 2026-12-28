#!/bin/sh
# Plate video (1296×2304, lensa ×0,833) + 4 sekuens pemain & suporter (72 frame, 12 fps). Satu Blender berurutan.
cd "$(dirname "$0")/.."
B=/Applications/Blender.app/Contents/MacOS/Blender
export LENS_K=0.8333
mkdir -p plates/_png
$B -b --factory-startup --python blender/maguwoharjo.py -- plates/_png 120 "01-drone,02-sudut-atas,06-top-down,10-samping-tiang,11-mata-kiper,12-mendongak,13-tengah,14-atap-dan-tiang,15-lampu-atap" malam 2>&1 | grep -E "total|Error|Traceback"
$B -b --factory-startup --python blender/maguwoharjo.py -- plates/_png 120 "08-udara-merapi" siang 2>&1 | grep -E "total|Error|Traceback"
for f in plates/_png/*.png; do n=$(basename "$f" .png); ffmpeg -y -loglevel error -i "$f" -q:v 3 "plates/$n.jpg"; done
echo PLATE-SELESAI
for spec in "01-drone malam" "02-sudut-atas malam" "13-tengah malam" "11-mata-kiper malam"; do
  set -- $spec
  $B -b --factory-startup --python blender/anim-pemain.py -- "plates/anim/$1-$2" 120 "$1" "$2" 72 12 2>&1 | grep -E "selesai|Error|Traceback"
done
echo SEMUA-SELESAI
