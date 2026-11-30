// Renders the promo screen to frames for previews.
//   node capture.js <outdir> png t1,t2,...          -> PNG stills at those times (seconds into the loop)
//   node capture.js <outdir> seq <t0> <t1> [fps]    -> numbered JPEG frames (default 30 fps)
// Video slides and the cheese drip are stepped frame by frame, so every frame is exact.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const [out, mode, a, b, c] = process.argv.slice(2);
(async () => {
  const br = await chromium.launch({ args: ['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'] });
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(__dirname, 'index.html') + '?capture=1');
  await p.waitForSelector('body[data-ready="1"]', { timeout: 120000 });
  await p.evaluate(() => Promise.all([...document.querySelectorAll('video')].map(v => v.readyState >= 2 ? 0 : new Promise(r => { v.addEventListener('loadeddata', r, { once: true }); v.load(); }))));
  const cdp = await p.context().newCDPSession(p);
  const fps = +(c || 30);
  const times = mode === 'seq' ? Array.from({ length: Math.round((+b - +a) * fps) }, (_, i) => +a + i / fps) : a.split(',').map(Number);
  fs.mkdirSync(out, { recursive: true }); let i = 0;
  for (const t of times) {
    await p.evaluate(t => { NILE_PROMO.master.time(t); }, t);
    await p.evaluate(() => Promise.all([...document.querySelectorAll('video')].map(v => v.seeking ? new Promise(r => { v.addEventListener('seeked', r, { once: true }); setTimeout(r, 3000); }) : 0)));
    await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    const png = mode === 'png';
    const r = await cdp.send('Page.captureScreenshot', { format: png ? 'png' : 'jpeg', quality: png ? undefined : 97 });
    fs.writeFileSync(png ? `${out}/t${t}.png` : `${out}/${String(i).padStart(5, '0')}.jpg`, Buffer.from(r.data, 'base64')); i++;
  }
  console.log(JSON.stringify({ frames: i, errors: errs })); await br.close();
})();
