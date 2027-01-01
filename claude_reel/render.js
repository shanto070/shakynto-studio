// node render.js timing.json out.mp4 [fps]   — draws every frame with renderAt(t) in headless Chrome (no GPU needed) and pipes to ffmpeg.
// node render.js timing.json thumb.jpg thumb  — one still for the thumbnail.
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs'); const path = require('path');
(async () => {
  const timing = JSON.parse(fs.readFileSync(process.argv[2])); const out = process.argv[3]; const mode = process.argv[4] || '30';
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 720, height: 1280 } });
  p.on('pageerror', e => { console.log('PAGE ERROR', e.message); process.exitCode = 1; });
  await p.goto('file://' + path.join(__dirname, 'page.html'));
  try { await p.evaluate(t => setup(t), timing.lines); } catch (e) { console.log('PAGE ERROR in setup:', e.message); process.exit(1); }
  if (mode === 'check') {   // draw frames across the video; any error is printed as PAGE ERROR
    for (let k = 0; k <= 12; k++) { const t = timing.total * k / 12;
      try { await p.evaluate(t => renderAt(t), t); } catch (e) { console.log(`PAGE ERROR at ${t.toFixed(1)} s:`, e.message); process.exit(1); }
      if (k % 3 === 0) await p.screenshot({ path: `${out}-${k}.jpg`, type: 'jpeg', quality: 70 }); }
    console.log('CHECK OK'); await b.close(); return; }
  if (mode === 'thumb') { const L = timing.lines; await p.evaluate(t => { renderAt(t); document.getElementById('cap').innerHTML = ''; document.getElementById('title').style.opacity = 1; }, L[Math.min(10, L.length - 1)][0] + .6);
    await p.screenshot({ path: out, type: 'jpeg', quality: 92 }); await b.close(); return; }
  const fps = +mode, N = Math.ceil(timing.total * fps), t0 = Date.now();
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out]);
  for (let f = 0; f < N; f++) { await p.evaluate(t => renderAt(t), f / fps); const buf = await p.screenshot({ type: 'jpeg', quality: 90 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 300 === 0) console.log(`frame ${f}/${N}, ${((Date.now() - t0) / 1000).toFixed(0)} s`); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
})();
