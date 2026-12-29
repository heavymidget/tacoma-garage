// Goes through the app like a person: taps what it says on the buttons. node test/click.mjs OUTDIR
import fs from 'fs'; import { start, snap, KEY } from './lib.mjs';
const out = process.argv[2] || '/tmp/click'; fs.mkdirSync(out, { recursive: true });
const W = +(process.env.W || 390), H = +(process.env.H || 760), touch = !process.env.DESKTOP; const { g, log, end } = await start({ w: W, h: H, touch, dpr: +(process.env.DPR || 2), dark: !!process.env.DARK });
let n = 0, bad = 0; const say = (...a) => console.log(...a), wrong = (...a) => { bad++; console.log('WRONG', ...a); };
const shot = async name => { const f = `${out}/${String(n++).padStart(2, '0')}-${name}.jpg`; await snap(g, f, 1.5); };
// taps the middle of the first visible button, link or field with this text, after scrolling to it, and complains if something lies over it
export async function tap(text, scope = 'body') {
  const r = await g.evaluate((text, scope) => { const vis = e => { const b = e.getBoundingClientRect(), s = getComputedStyle(e); return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; }, own = e => (e.getAttribute('aria-label') || e.textContent || '').replace(/\s+/g, ' ').trim();
    const L = [...document.querySelector(scope).querySelectorAll('button, a, summary, input, label, select')].filter(vis), t = L.find(e => own(e) === text) || L.find(e => own(e).startsWith(text)) || L.find(e => own(e).includes(text)); if (!t) return { none: L.map(own).slice(0, 40) };
    t.scrollIntoView({ block: 'center' }); const b = t.getBoundingClientRect(), x = b.left + b.width / 2, y = b.top + b.height / 2, top = document.elementFromPoint(x, y); return { x, y, w: b.width, h: b.height, over: top && (t.contains(top) || top.contains(t)) ? null : top?.outerHTML.slice(0, 120) || 'nothing there', said: own(t), off: t.disabled }; }, text, scope);
  if (r.none) { wrong('no button', text, '| there are:', r.none.join(' / ')); return false; } if (r.over) wrong('something covers', text, r.over); if (r.off) wrong('disabled', text); if (touch && Math.min(r.w, r.h) < 32) say('small target', text, Math.round(r.w) + 'x' + Math.round(r.h));
  if (touch) await g.touchscreen.tap(r.x, r.y); else await g.mouse.click(r.x, r.y); await new Promise(r => setTimeout(r, 120)); await g.waitForFunction('garage.ready()', { timeout: 60000 }); return r.said; }
export const text = (sel = 'main') => g.evaluate(s => document.querySelector(s)?.innerText.replace(/\n+/g, ' | ') || '', sel);
export const store = k => g.evaluate((K, k) => JSON.parse(localStorage.getItem(K + k)), KEY, k);
const has = async (want, sel) => { const t = await text(sel); for (const w of [want].flat()) if (!t.includes(w)) wrong('missing', JSON.stringify(w), 'in:', t.slice(0, 400)); return t; };
export { g, shot, say, wrong, has, out };
if (process.env.PLAN) await (await import(process.env.PLAN)).default({ g, tap, text, store, shot, say, wrong, has });
say(bad ? bad + ' wrong' : 'all clicks fine', 'page messages:', log.length); await end();
