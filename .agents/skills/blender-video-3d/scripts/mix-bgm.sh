#!/bin/sh
# Campur musik ke MP4 jadi tanpa render ulang gambar. Musik mengecil otomatis saat VO bicara (sidechain).
# Pakai: sh mix-bgm.sh <video.mp4> <bgm.mp3> <vo.mp3> <out.mp4> [vol=0.55]
V="$1"; M="$2"; VO="$3"; O="$4"; G="${5:-0.55}"
ffmpeg -y -loglevel error -i "$V" -i "$M" -i "$VO" -filter_complex \
"[1:a]volume=$G[m];[2:a]pan=stereo|c0=c0|c1=c0[vk];[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[0:a]pan=stereo|c0=c0|c1=c0[a0];[a0][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95:level=0[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "$O"
