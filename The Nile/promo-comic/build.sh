#!/usr/bin/env bash
# Renders the cartoon-to-real clip: every frame of index.html at 30 fps, 1080x1920, then encodes the MP4.
set -euo pipefail
cd "$(dirname "$0")"
FR="${TMPDIR:-/tmp}/nile-comic-frames"; rm -rf "$FR"
node capture.js "$FR" seq 0 5.0
ffmpeg -v error -nostdin -y -framerate 30 -i "$FR/%05d.jpg" -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -movflags +faststart output/hot-mexican-burger-cartoon-to-real-test.mp4
echo "done: output/hot-mexican-burger-cartoon-to-real-test.mp4"
