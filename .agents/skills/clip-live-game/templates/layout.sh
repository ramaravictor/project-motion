# Layout 9:16 dipakai render.sh dan hook.sh. Ukur koordinat SEKALI per streamer (SKILL.md langkah 5).
# Semua koordinat dalam piksel video sumber, format w:h:x:y.
LAYOUT=${LAYOUT:-tumpuk}        # tumpuk = facecam atas + gameplay bawah | bulat = gameplay penuh + facecam lingkaran
CAM="440:380:0:180"             # kotak facecam
GAME="470:505:470:110"          # gameplay untuk tumpuk (rasio ≈ 1080:1160); hindari banner sponsor/overlay donasi
GAME_FULL="405:720:640:0"       # gameplay untuk bulat (rasio 9:16)
BULAT=420; BX=330; BY=210       # diameter & posisi lingkaran facecam di kanvas 1080x1920 (jangan tutup caption di bawah)

# layout_fc <durasi> -> potongan filter_complex yang berakhir di label [base]
layout_fc() {
  if [ "$LAYOUT" = bulat ]; then
    local r=$((BULAT / 2)) R=$((BULAT / 2 + 8)) D=$((BULAT + 16))
    # Satu aliran: kamera RGBA diberi bingkai putih 8px (pad), lalu alfa lingkaran lewat geq.
    # Tanpa sumber color/alphamerge, jadi tidak ada masalah sinkron frame.
    echo "[0:v]split=2[b][c];\
[b]crop=$GAME_FULL,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[game];\
[c]crop=$CAM,scale=$BULAT:$BULAT:force_original_aspect_ratio=increase,crop=$BULAT:$BULAT,setsar=1,\
pad=$D:$D:8:8:white,format=rgba,\
geq=r='if(gt(hypot(X-$R,Y-$R),$((r - 2))),255,r(X,Y))':g='if(gt(hypot(X-$R,Y-$R),$((r - 2))),255,g(X,Y))':b='if(gt(hypot(X-$R,Y-$R),$((r - 2))),255,b(X,Y))':a='if(lte(hypot(X-$R,Y-$R),$R),255,0)'[cam];\
[game][cam]overlay=$((BX - 8)):$((BY - 8)):format=auto[base]"
  else
    echo "[0:v]split=3[a][b][c];\
[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=10:2,scale=1080:1920,eq=brightness=-0.3[bg];\
[b]crop=$CAM,scale=-2:760[cam];\
[c]crop=$GAME,scale=1080:1160,setsar=1[game];\
[bg][cam]overlay=(W-w)/2:0[t];[t][game]overlay=0:760[base]"
  fi
}

# audio_fc <durasi> <fade-in> -> label [au], loudness -14 LUFS (standar Shorts/Reels)
audio_fc() {
  echo "[0:a]aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=$2,afade=t=out:st=$(echo "$1 - 0.3" | bc):d=0.3,atrim=0:$1,asetpts=PTS-STARTPTS[au]"
}
