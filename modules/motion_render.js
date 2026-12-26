// Frame renderer for animated Shorts (modules/motion_short.py).
// Reads one JSON-encoded SVG string per line on stdin, screenshots it in headless Chromium and pipes
// the PNG frames into ffmpeg. Usage: node motion_render.js <out.mp4> <fps> <width> <height> <fonts.json> [crf] [ffmpeg -vf grade]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const readline = require('readline');

(async () => {
  const [out, fps, w, h, fontsJson, crf, look] = process.argv.slice(2);
  const fonts = JSON.parse(fs.readFileSync(fontsJson, 'utf8'));
  const css = fonts.map(f => `@font-face{font-family:'${f.family}';font-weight:${f.weight};src:url('${f.uri}')}`).join('');
  const probe = fonts.map(f => `<span style="font-family:'${f.family}';font-weight:${f.weight}">Aa</span>`).join('');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'motion-'));
  const page_file = path.join(dir, 'page.html');
  fs.writeFileSync(page_file, `<html><head><style>${css} html,body{margin:0;background:#000;overflow:hidden}</style></head>` +
    `<body><div id="probe" style="position:absolute;left:-9999px">${probe}</div><div id="r"></div></body></html>`);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +w, height: +h } });
  await page.goto('file://' + page_file);
  await page.evaluate(async (fs_) => { for (const f of fs_) await document.fonts.load(`${f.weight} 40px '${f.family}'`); await document.fonts.ready; }, fonts);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', fps, '-c:v', 'png', '-i', '-',
    ...(look ? ['-vf', look] : []), '-c:v', 'libx264', '-preset', 'medium', '-crf', crf || '16', '-pix_fmt', 'yuv420p', '-r', fps, out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  for await (const line of rl) {
    if (!line.trim()) continue;
    await page.evaluate(s => { document.getElementById('r').innerHTML = s; }, JSON.parse(line));
    const png = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(png)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg exit ' + c)))));
  await browser.close();
  fs.rmSync(dir, { recursive: true, force: true });
})().catch(e => { console.error(e); process.exit(1); });
