#!/bin/bash
# download a Drive clip, make a 1080x1920/30fps proxy (keeps audio) + 12-frame timeline
id=$1; key=$2; B=/home/user/SightScape-AI/layali; P=$B/proxy; mkdir -p $P $B/tmp/dl $B/tmp/tl
[ -s $P/$key.mp4 ] && exit 0
f=$B/tmp/dl/$key
curl -sSL --retry 3 -o "$f" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" || exit 1
pre=""; [ "$key" = N_nox_jeddah_promo ] && pre="crop=1920:868:0:106,"
ffmpeg -nostdin -v error -y -i "$f" -vf "${pre}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,format=yuv420p" -c:v libx264 -crf 17 -preset veryfast -c:a aac -b:a 160k $P/$key.mp4 && rm -f "$f"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $P/$key.mp4)
ffmpeg -nostdin -v error -y -i $P/$key.mp4 -vf "fps=12/$d,scale=-2:300,drawtext=text='$key %{pts\:hms}':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=12x1" -frames:v 1 $B/tmp/tl/$key.jpg
echo "done $key $d"
