#!/bin/sh
# Render semua sekuens kamera (12 fps, 75%) -> ../seq/<builder>-<mode>/<shot>/NNNN.jpg
cd "$(dirname "$0")"
B=/Applications/Blender.app/Contents/MacOS/Blender
R=75; F=12
$B -b --factory-startup --python sekuens.py -- peta peta ../seq/peta $R $F all durasi.json 2>&1 | grep -E "frame|selesai|Error|Traceback"
$B -b --factory-startup --python sekuens.py -- peta bola ../seq/bola $R $F all durasi.json 2>&1 | grep -E "frame|selesai|Error|Traceback"
$B -b --factory-startup --python sekuens.py -- jakabaring siang ../seq/stadion $R $F all durasi-s01-separuh.json 2>&1 | grep -E "frame|selesai|Error|Traceback"
$B -b --factory-startup --python sekuens.py -- tangga siang ../seq/tangga $R $F all durasi-s01-separuh.json 2>&1 | grep -E "frame|selesai|Error|Traceback"
echo SEMUA-SELESAI
