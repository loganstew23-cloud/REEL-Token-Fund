#!/usr/bin/env bash
# Parallel render: splits the frames into N chunks (one browser each), joins them and adds the audio.
# usage: scripts/render_par.sh out/<slug> [audio.wav] [N=nproc]   -> out/<slug>/short.mp4
set -e; P=$1; A=$2; N=${3:-$(nproc)}; cd "$(dirname "$0")/.."
D=$(grep -oP 'export const duration = \K[0-9.]+' "$P/scenes.js"); FPS=$(grep -oP 'export const fps = \K[0-9]+' "$P/scenes.js" || echo 30); F=$(python3 -c "print(round($D*$FPS))"); C=$(( (F + N - 1) / N ))
rm -f "$P"/.seg_*.mp4 "$P/.segs.txt"; pids=()
for i in $(seq 0 $((N-1))); do a=$((i*C)); b=$(((i+1)*C));
  PORT=$((5180+i)) FRAMES=$a:$b SEG="$P/.seg_$i.mp4" node scripts/render.mjs "$P" > "/tmp/render_seg_$i.log" 2>&1 & pids+=($!); echo "file '.seg_$i.mp4'" >> "$P/.segs.txt"; done
for p in "${pids[@]}"; do wait $p; done
ffmpeg -y -v error -f concat -safe 0 -i "$P/.segs.txt" -c copy "$P/.video.mp4"
if [ -n "$A" ]; then ffmpeg -y -v error -i "$P/.video.mp4" -i "$A" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart "$P/short.mp4";
else ffmpeg -y -v error -i "$P/.video.mp4" -c copy -movflags +faststart "$P/short.mp4"; fi
rm -f "$P"/.seg_*.mp4 "$P/.segs.txt" "$P/.video.mp4"; echo "Done: $P/short.mp4"
