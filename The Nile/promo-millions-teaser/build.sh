#!/usr/bin/env bash
# Rebuilds the Strawberry Millions teaser (and the teaser + milkshake clip joined together).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf clips/sauce && mkdir -p clips/sauce && ffmpeg -v error -nostdin -i clips/sauce-raw.mp4 -q:v 1 -qmin 1 clips/sauce/%03d.jpg
echo "window.CLIP_FRAMES = $(ls clips/sauce | wc -l);" > clips.js
FR="${TMPDIR:-/tmp}/nile-millions-teaser"; rm -rf "$FR"
node capture.js "$FR" seq 0 6.4
ffmpeg -v error -nostdin -y -framerate 30 -i "$FR/%05d.jpg" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart output/the-nile-strawberry-millions-teaser-1080x1920.mp4
# teaser followed by the milkshake clip, as one video (the teaser ends on the milkshake clip's first frame)
ffmpeg -v error -nostdin -y -i output/the-nile-strawberry-millions-teaser-1080x1920.mp4 -i ../promo-poster-clip/output/the-nile-strawberry-millions-milkshake-poster-1080x1920.mp4 \
  -filter_complex "[0:v]fps=30,format=yuv420p,setsar=1[a];[1:v]fps=30,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]" -map "[v]" \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart output/the-nile-strawberry-millions-teaser-plus-milkshake-1080x1920.mp4
echo done
