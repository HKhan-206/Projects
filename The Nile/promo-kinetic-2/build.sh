#!/usr/bin/env bash
# Rebuilds kinetic photo edit 2: extracts the Seedance frames (git-ignored), renders every frame of
# index.html at 30 fps (1080x1920) and encodes output/the-nile-kinetic-photo-edit-2-1080x1920.mp4
set -euo pipefail
cd "$(dirname "$0")"
for c in donner:donner-drizzle chips:chips; do d=${c%%:*}; r=${c##*:}; rm -rf "clips/$d" && mkdir -p "clips/$d" && ffmpeg -v error -nostdin -i "clips/$r-raw.mp4" -q:v 1 -qmin 1 "clips/$d/%03d.jpg"; done
FR="${TMPDIR:-/tmp}/nile-k2-frames"; rm -rf "$FR"
node capture.js "$FR" seq 0 14.05
ffmpeg -v error -nostdin -y -framerate 30 -i "$FR/%05d.jpg" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart output/the-nile-kinetic-photo-edit-2-1080x1920.mp4
echo "done: output/the-nile-kinetic-photo-edit-2-1080x1920.mp4"
