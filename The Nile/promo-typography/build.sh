#!/usr/bin/env bash
# Renders a typography slide: ./build.sh pizza  ->  output/the-nile-slogan-pizza-typography-1080x1920.mp4
set -euo pipefail
cd "$(dirname "$0")"
NAME="${1:-pizza}"
FR="${TMPDIR:-/tmp}/nile-typo-$NAME"; rm -rf "$FR"
DUR=$(node -e "
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage();
  await p.goto('file://' + require('path').resolve('$NAME.html') + '?capture=1'); await p.waitForSelector('body[data-ready=\"1\"]');
  console.log(await p.evaluate(() => NILE_TYPO.duration)); await b.close(); })();")
node capture.js "$NAME.html" "$FR" seq 0 "$DUR"
ffmpeg -v error -nostdin -y -framerate 30 -i "$FR/%05d.jpg" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart "output/the-nile-slogan-$NAME-typography-1080x1920.mp4"
echo "done: output/the-nile-slogan-$NAME-typography-1080x1920.mp4 ($DUR s)"
