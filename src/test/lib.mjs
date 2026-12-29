// Opens the app in Chrome without a graphics card and takes pictures of it
import p from 'puppeteer-core'; import fs from 'fs'; import http from 'http'; import path from 'path';
const HERE = path.dirname(new URL(import.meta.url).pathname), A = process.env.APP || path.join(HERE, '../../app'), T = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css' };
// what the app puts in front of its names in the browser's storage
const cars = fs.readFileSync(path.join(A, 'cars/index.js'), 'utf8');
export const KEY = 'garage-' + cars.match(/id: '([^']+)'/)[1] + '~';
// the address of the folder with the vehicle's data
export const AT = '/' + cars.match(/at: '([^']+)'/)[1];
const CHROME = process.env.CHROME || ['/usr/bin/google-chrome', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(f => fs.existsSync(f));
export async function start({ w = 1280, h = 760, dpr = 1, dark = false, touch = false, wait = true, saved = {}, before } = {}) {
  const srv = http.createServer((q, s) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') u = '/index.html'; fs.readFile(path.join(A, u), (e, d) => { if (e) { s.writeHead(404); return s.end(); } if (u === '/index.html') d = Buffer.from(d.toString().replace(/<link rel="(preconnect|stylesheet)" href="https[^>]*>/g, '')); s.writeHead(200, { 'content-type': T[path.extname(u)] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
  const b = await p.launch({ executablePath: CHROME, args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], protocolTimeout: 600000 }), g = await b.newPage(), log = [];
  g.on('console', m => { if (!/GPU stall|404|swiftshader/i.test(m.text())) { log.push(m.text()); console.log('>', m.text().slice(0, 300)); } }); g.on('pageerror', e => { log.push(e.message); console.log('ERR', e.message, (e.stack || '').split('\n')[1] || ''); });
  if (before) await g.evaluateOnNewDocument(before); // code that runs before the page's own, such as a stand-in for the account storage
  await g.evaluateOnNewDocument(s => { for (const k in s) try { localStorage.setItem(k, JSON.stringify(s[k])); } catch {} }, saved);
  await g.setViewport({ width: w, height: h, deviceScaleFactor: dpr, isMobile: touch, hasTouch: touch }); await g.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }]); await g.goto(`http://localhost:${srv.address().port}/`);
  if (wait) { await g.waitForFunction('window.garage', { timeout: 290000 }); await g.evaluate(() => garage.debug.stop()); await g.waitForFunction('window.garage.loaded()', { timeout: 290000 }); await g.evaluate(() => garage.debug.stop()); }
  return { g, b, log, end: async () => { await b.close(); srv.close(); } };
}
// one picture of the page as it is, with the 3D view drawn once
export async function snap(g, file, t = 2.2) {
  await g.waitForFunction('garage.ready()', { timeout: 240000 });
  await g.evaluate(async t => { document.getElementById('snap')?.remove(); garage.debug.set(t); garage.debug.draw(1000, true); const i = Object.assign(new Image(), { id: 'snap' }); i.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'; i.src = garage.debug.renderer.domElement.toDataURL('image/png'); document.getElementById('gl').after(i); await i.decode(); }, t);
  await g.screenshot({ path: file, type: 'jpeg', quality: 86 }); await g.evaluate(() => document.getElementById('snap')?.remove());
}
