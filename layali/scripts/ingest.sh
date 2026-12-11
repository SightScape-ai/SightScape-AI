#!/bin/bash
# ingest.sh <id> <key> <outdir-for-meta/strips>  : download, probe, make 4-frame strip, delete original
id=$1; key=$2; B=/home/user/SightScape-AI/layali; T=$B/tmp; mkdir -p $T
f=$T/$key
[ -s $B/meta/$key.json ] && exit 0
curl -sSL --retry 3 -o "$f" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" || exit 1
info=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate:stream_side_data=rotation:format=duration -of json "$f")
d=$(echo "$info" | python3 -I -c "import json,sys;print(json.load(sys.stdin)['format'].get('duration','0'))")
echo "{\"id\":\"$id\",\"key\":\"$key\",\"probe\":$info}" > $B/meta/$key.json
fl=""; for p in 0.12 0.37 0.62 0.87; do t=$(python3 -I -c "print($d*$p)"); fl="$fl -ss $t -i $f"; done
ffmpeg -nostdin -v error -y $fl -filter_complex "[0]scale=-2:200[a];[1]scale=-2:200[b];[2]scale=-2:200[c];[3]scale=-2:200[d];[a][b][c][d]hstack=4,drawtext=text='$key  %{eif\:$d\:d}s':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black" -frames:v 1 -q:v 4 $B/strips/$key.jpg 2>/dev/null
[ "${KEEP:-0}" = 1 ] || rm -f "$f"
