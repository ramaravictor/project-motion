#!/bin/zsh
# Render pelat penuh 1296x2304 untuk 8 scene Borneo. Jalankan dari folder project.
B=/Applications/Blender.app/Contents/MacOS/Blender
r(){ $B -b --factory-startup --python blender/segiri.py -- assets/plate/$1.jpg 100 $2 $3 $4 2>&1 | grep -E "PROJ|SELESAI|rror"; }
r s01 hook malam crowd
r s02 sungai senja
r s03 tribun padam
r s04 lahir malam crowd
$B -b --factory-startup --python blender/peta-kb.py -- assets/plate/s05.jpg 100 2>&1 | grep -E "PROJ|SELESAI|rror"
r s06 lorong malam
r s07 layar malam crowd
r s08 fajar fajar
