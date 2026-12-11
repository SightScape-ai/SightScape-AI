#!/bin/bash
# sheet.sh out.jpg strip1.jpg strip2.jpg ... : stack strips (each scaled to width 1600)
out=$1; shift; n=$#; args=""; f=""
for s in "$@"; do args="$args -i $s"; done
for i in $(seq 0 $((n-1))); do f="$f[$i]scale=1600:-2:force_original_aspect_ratio=decrease,pad=1600:ih:0:0[p$i];"; done
for i in $(seq 0 $((n-1))); do f="$f[p$i]"; done
ffmpeg -nostdin -v error -y $args -filter_complex "${f}vstack=inputs=$n" -q:v 5 $out
