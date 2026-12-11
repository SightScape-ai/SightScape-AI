#!/bin/bash
# proxies for Nox location clips (centre-crop to 9:16), from src/
B=/home/user/SightScape-AI/layali; cd $B
for k in N_nox_camp_video N_nox_jeddah_promo N_avl N_unveiling N_IMG_4240 N_IMG_4247 N_IMG_4246 N_alfanar2 N_nox_venues_hd; do
  [ -s proxy/$k.mp4 ] && continue
  ffmpeg -nostdin -v error -y -i src/$k.mp4 -an -vf "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,format=yuv420p" -c:v libx264 -crf 16 -preset fast proxy/$k.mp4
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 proxy/$k.mp4)
  ffmpeg -nostdin -v error -y -i proxy/$k.mp4 -vf "fps=24/$d,scale=-2:300,drawtext=text='$k %{pts\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=12x2" -frames:v 1 tmp/tl/$k.jpg
  echo nox $k
done
