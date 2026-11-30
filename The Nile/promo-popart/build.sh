#!/usr/bin/env bash
# Rebuilds the pop art comic edit: extracts the Seedance frames (git-ignored), renders every frame of
# index.html at 30 fps (1080x1920) and encodes output/the-nile-pop-art-comic-edit-1080x1920.mp4
set -euo pipefail
cd "$(dirname "$0")"
for c in mix-grill pizza; do rm -rf "clips/$c" && mkdir -p "clips/$c" && ffmpeg -v error -nostdin -i "clips/$c-raw.mp4" -q:v 1 -qmin 1 "clips/$c/%03d.jpg"; done
FR="${TMPDIR:-/tmp}/nile-popart-frames"; rm -rf "$FR"
DUR=$(node -e "
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage();
  await p.goto('file://' + require('path').resolve('index.html') + '?capture=1'); await p.waitForSelector('body[data-ready=\"1\"]');
  console.log(await p.evaluate(() => NILE_POPART.duration)); await b.close(); })();")
node capture.js "$FR" seq 0 "$DUR"
ffmpeg -v error -nostdin -y -framerate 30 -i "$FR/%05d.jpg" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart output/the-nile-pop-art-comic-edit-1080x1920.mp4
echo "done: output/the-nile-pop-art-comic-edit-1080x1920.mp4 ($DUR s)"
