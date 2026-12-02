#!/bin/bash
# pakai: render_gen.sh <folder> <durasi> <detik-cta> <detik-kick-naik>
set -e
N=$1; D=$2; GOAL=$3; KU=$4; FO=$(python3 -c "print($D-0.8)")
cd /Users/ramaravictor/rvctr_remotion_demo/projects/futsal-ffi-pssi/$N
ffmpeg -loglevel error -y \
 -f lavfi -i "aevalsrc=0.20*sin(2*PI*55*t)*(0.7+0.3*sin(2*PI*0.25*t))+0.12*sin(2*PI*82.41*t)+0.07*sin(2*PI*110*t)*(0.5+0.5*sin(2*PI*0.125*t)):s=44100:d=$D" \
 -f lavfi -i "aevalsrc=0.55*sin(2*PI*(48+40*exp(-mod(t\,0.5)*30))*mod(t\,0.5))*exp(-mod(t\,0.5)*14):s=44100:d=$D" \
 -f lavfi -i "anoisesrc=color=white:amplitude=0.5:r=44100:d=$D:seed=7" \
 -f lavfi -i "anoisesrc=color=pink:amplitude=0.5:r=44100:d=$D:seed=3" \
 -i vo.mp3 \
 -filter_complex "[0]lowpass=f=400,volume=0.9[drone];[1]volume='if(lt(t,$KU),0.6,0.85)':eval=frame[kick];[2]highpass=f=7000,volume='0.35*exp(-mod(t+0.25,0.5)*40)':eval=frame[hat];[3]bandpass=f=900:width_type=h:w=1400,volume='0.10+0.9*exp(-max(0,t-$GOAL)*1.2)*gte(t,$GOAL)':eval=frame[crowd];[drone][kick][hat][crowd]amix=inputs=4:normalize=0,afade=t=in:d=0.3,afade=t=out:st=$FO:d=0.8,volume=0.22[bgm];[4]aformat=channel_layouts=mono[sc];[bgm][sc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350:makeup=1[out]" \
 -map "[out]" -ar 44100 -ac 1 bgm.wav
cd /Users/ramaravictor/rvctr_remotion_demo
P=projects/futsal-ffi-pssi/$N
node projects/_shared/scripts/render.mjs $P --out $P/_tanpa-bgm.mp4 2>&1 | tail -1
ffmpeg -loglevel error -y -i $P/_tanpa-bgm.mp4 -i $P/bgm.wav -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0:duration=first[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k $P/$N.mp4
rm -f $P/_tanpa-bgm.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 $P/$N.mp4
ffmpeg -hide_banner -i $P/$N.mp4 -vn -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
ls -lh $P/$N.mp4
