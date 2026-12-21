#!/bin/sh
# Render semua sekuens -> ../seq/<shot>/NNNN.jpg (stadion 75 % 12 fps, s04 potong 75 % 15 fps)
cd "$(dirname "$0")"
B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b --factory-startup --python sekuens.py -- ../seq 75 12 all durasi.json 2>&1 | grep -aE "frame|selesai|Error|Traceback"
$B -b --factory-startup --python potong.py -- ../seq/s04 75 0-108 2>&1 | grep -aE "total|Error|Traceback"
echo SEMUA-SELESAI
