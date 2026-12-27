#!/usr/bin/env node
// Projects the 3D brain of brain/shape.js to the flat drawing used by the README hero.
//   node tools/brain_points.js   ->  tools/brain.json (then run python3 build.py)
const fs = require('fs'), path = require('path');
const B = require('../brain/shape.js'), meta = JSON.parse(fs.readFileSync(path.join(__dirname, 'brain_repos.json')));
const links = new Function(fs.readFileSync(path.join(__dirname, '../brain/data.js'), 'utf8') + ';return BRAIN.links')();
const TH = Math.PI / 2 - .42, PH = 1.38, S = 236, CX = 930, CY = 222;
const d = [Math.sin(PH) * Math.sin(TH), Math.cos(PH), Math.sin(PH) * Math.cos(TH)];
const l = Math.hypot(d[0], d[2]), r = [d[2] / l, 0, -d[0] / l], u = [d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], f = x => +x.toFixed(1);
const at = p => [f(CX + dot(p, r) * S), f(CY - dot(p, u) * S)], R = B.rng(4);
const light = [-.4, .55, .85].map(v => v / 1.09);

const dots = Array.from({ length: 3 }, () => Array.from({ length: 4 }, () => []));
for (const q of [...B.sample('cortex', 12000, 1, .02, .024), ...B.sample('cerebellum', 1500, 2, .05, .02), ...B.sample('stem', 200, 3, 0, .034)]) {
  const n = [dot(q.n, r), dot(q.n, u), dot(q.n, d)];
  if (n[2] < .04) continue;
  const lit = Math.max(0, dot(n, light)), b = q.f * (.25 + .75 * lit) * Math.min(1, .35 + n[2]);
  dots[Math.floor(R() * 3)][Math.min(3, Math.floor(b * 4.6))].push(at(q.p));
}
const sulci = [];
for (const line of B.traceSulci(200, 5)) {
  let run = [];
  const flush = () => { if (run.length > 5) sulci.push(run.filter((_, i) => i % 3 === 0 || i === run.length - 1)); run = []; };
  for (const q of line) dot(q.n, d) > .1 ? run.push(at(q.p)) : flush();
  flush();
}
const fibres = [], ends = B.sample('cortex', 90, 21);
for (let i = 0; i + 1 < ends.length; i += 2) {
  const a = ends[i].p, b = i % 6 < 2 ? [0, -.8, -.36] : ends[i + 1].p, m = i % 6 < 2 ? [0, 0, -.12] : a.map((v, k) => (v + b[k]) * .2);
  fibres.push([at(a), at(m), at(b)]);
}
const neurons = meta.repos.map(n => {
  const c = at(n.pos), trees = [];
  const grow = (x, y, a, len, depth) => {
    const pts = [[f(x), f(y)]];
    for (let i = 0; i < 4; i++) { a += (R() - .5) * .55; x += Math.cos(a) * len / 4; y += Math.sin(a) * len / 4; pts.push([f(x), f(y)]); }
    (trees[depth] ||= []).push(pts);
    if (depth < 3) for (let i = 0; i < 2; i++) grow(x, y, a + (i ? 1 : -1) * (.3 + R() * .5), len * (.62 + R() * .25), depth + 1);
  };
  for (let i = 0; i < 7; i++) grow(c[0], c[1], i * 6.283 / 7 + R() * .5, 15 + R() * 6, 0);
  return { id: n.id, c, trees };
});
const pos = Object.fromEntries(neurons.map(n => [n.id, n.c])), p3 = Object.fromEntries(meta.repos.map(n => [n.id, n.pos]));
const synapses = links.map(k => [pos[k.a], at(p3[k.a].map((v, i) => (v + p3[k.b][i]) * .36)), pos[k.b]]);
fs.writeFileSync(path.join(__dirname, 'brain.json'), JSON.stringify({ dots, sulci, fibres, neurons, synapses }));
console.log('dots', dots.flat().reduce((a, b) => a + b.length, 0), 'sulci', sulci.length, pos);
