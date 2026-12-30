// Names beside the parts while everything is taken apart, or where a tour points: a small label next to each and a line to it.
// The first ones in the list matter most. A label goes where there is room beside the parts; one that finds none stays away
const CELL = 8, GAP = 4, FAR = [16, 30, 46, 66, 92, 122], WAYS = Array.from({ length: 16 }, (_, i) => i * Math.PI / 8);

export function createNames(view, { name, onPick }) {
  const box = document.createElement('div'), lines = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), paths = ['', ''].map((_, i) => { const p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); p.setAttribute('class', i ? 'thin' : 'halo'); lines.append(p); return p; });
  box.id = 'names'; lines.setAttribute('aria-hidden', 'true'); box.append(lines); box.hidden = true; view.append(box);
  function hide() { if (box.hidden) return; box.hidden = true; for (const b of box.querySelectorAll('button')) b.remove(); }
  // around: elements that lie over the picture and must stay free
  // all: every one of them, also over a part
  function show({ found, busy, w, h, W, H }, around = [], all) {
    hide(); box.hidden = false; const frame = view.getBoundingClientRect(), kept = around.map(a => a.getBoundingClientRect()).filter(r => r.width).map(r => [r.left - frame.left - 6, r.top - frame.top - 6, r.right - frame.left + 6, r.bottom - frame.top + 6]);
    const labels = found.map(f => { const b = document.createElement('button'); b.textContent = name(f.id); b.onclick = () => onPick(f.id); box.append(b); return { ...f, b }; }); for (const l of labels) { l.w = l.b.offsetWidth; l.h = l.b.offsetHeight; }
    const cover = r => { let n = 0, all = 0; for (let y = Math.floor(r[1] / CELL); y <= r[3] / CELL; y++) for (let x = Math.floor(r[0] / CELL); x <= r[2] / CELL; x++) { all++; if (x >= 0 && y >= 0 && x < w && y < h) n += busy[y * w + x]; } return n / all; }, clash = (r, q) => r[0] < q[2] + GAP && r[2] > q[0] - GAP && r[1] < q[3] + GAP && r[3] > q[1] - GAP, cross = (a, b, c, d) => { const s = (p, q, r) => Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])); return s(a, b, c) !== s(a, b, d) && s(c, d, a) !== s(c, d, b); };
    const done = [], limit = all ? 99 : Math.max(6, Math.round(W * H / 15000)); let path = '';
    for (const l of labels) {
      let best = null; const out = Math.atan2(l.y - H / 2, l.x - W / 2); if (done.length < limit) for (const far of FAR) for (const way of WAYS) {
        const c = Math.cos(way), s = Math.sin(way), x = l.x + c * (far + l.w / 2 * Math.min(1, Math.abs(c) * 1.6)), y = l.y + s * (far + l.h / 2), r = [x - l.w / 2, y - l.h / 2, x + l.w / 2, y + l.h / 2]; if (r[0] < 4 || r[1] < 4 || r[2] > W - 4 || r[3] > H - 4) continue;
        if (l.x > r[0] - 5 && l.x < r[2] + 5 && l.y > r[1] - 5 && l.y < r[3] + 5 || kept.some(q => clash(r, q)) || done.some(d => clash(r, d.r) || d.x > r[0] - 3 && d.x < r[2] + 3 && d.y > r[1] - 3 && d.y < r[3] + 3)) continue;
        const end = [Math.max(r[0], Math.min(r[2], l.x)), l.y > r[3] ? r[3] : l.y < r[1] ? r[1] : (r[1] + r[3]) / 2]; if (done.some(d => cross([l.x, l.y], end, [d.x, d.y], d.end))) continue;
        const turn = Math.abs(Math.atan2(Math.sin(way - out), Math.cos(way - out))), bad = cover(r) * 90 + Math.hypot(end[0] - l.x, end[1] - l.y) * .5 + turn * 7; if (!best || bad < best.bad) best = { bad, r, end };
      }
      if (!best || !all && best.bad > 100) { l.b.remove(); continue; } done.push({ ...l, ...best }); l.b.style.transform = `translate(${Math.round(best.r[0])}px,${Math.round(best.r[1])}px)`;
      path += `M${l.x.toFixed(1)} ${l.y.toFixed(1)}L${best.end[0].toFixed(1)} ${best.end[1].toFixed(1)}M${(l.x - 2).toFixed(1)} ${l.y.toFixed(1)}a2 2 0 1 0 4 0a2 2 0 1 0 -4 0`;
    }
    for (const p of paths) p.setAttribute('d', path); return done.map(d => d.id);
  }
  return { show, hide };
}
