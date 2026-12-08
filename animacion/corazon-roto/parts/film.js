
// ---------- small helpers for this film ----------
const mixHex = (a, b, k) => { const A = rgbOf(a), B = rgbOf(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp(k)))).join(',')})`; };
const lerpCam = (a, b, e) => ({ cx: lerp(a.cx, b.cx, e), cy: lerp(a.cy, b.cy, e), k: Math.exp(lerp(Math.log(a.k), Math.log(b.k), e)) });
const pulse = (t, a, len = .35) => (t >= a && t < a + len) ? Math.sin(prog(t, a, a + len) * Math.PI) : 0;
const HAND = s => `italic 700 ${s}px "Bitstream Charter", "Caladea", Georgia, serif`;
const BOLD = s => `900 ${s}px Inter, "Liberation Sans", Arial, sans-serif`;

// hand-lettered annotation that writes itself on (p 0..1); claims its box
function write(id, text, x, y, o = {}) {
  const { size = 44, col = INK, p = 1, align = 'center', rot = 0, font = HAND, under = false } = o;
  if (p <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.font = font(size); ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.fillStyle = col;
  const full = ctx.measureText(text).width, n = Math.ceil(text.length * clamp(p * 1.15));
  const x0 = align === 'center' ? -full / 2 : align === 'right' ? -full : 0;
  ctx.textAlign = 'left'; ctx.fillText(text.slice(0, n), x0, 0);
  if (under) drawOn(resample([[x0, size * .62], [x0 + full, size * .55]], 10), clamp(p * 1.15 - .15), { w: size * .07, col: under === true ? col : under, seed: 9 });
  claim(id, 'text', x0 - 6, -size * .58, full + 12, size * 1.12);
  ctx.restore();
}
function arrow(pts, p, o = {}) {
  const { col = INK, w = 3.5, seed = 5 } = o; if (p <= 0) return;
  const P = resample(pts, 8); drawOn(P, p, { w, col, seed });
  if (p >= .98) { const [x1, y1] = P[P.length - 1], [x0, y0] = P[P.length - 4], a = Math.atan2(y1 - y0, x1 - x0);
    ink([[x1 - Math.cos(a - .45) * 22, y1 - Math.sin(a - .45) * 22], [x1, y1], [x1 - Math.cos(a + .45) * 22, y1 - Math.sin(a + .45) * 22]], { w, col, seed }); }
}
function spline(P, closed = true, seg = 8) {
  const n = P.length, get = i => closed ? P[(i + n) % n] : P[clamp(i, 0, n - 1)], out = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) { const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
    for (let k = 0; k < seg; k++) { const u = k / seg, u2 = u * u, u3 = u2 * u;
      out.push([0, 1].map(j => .5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3))); } }
  if (!closed) out.push(P[n - 1]); return out;
}
const quad = (a, c, b, n = 24) => { const o = []; for (let i = 0; i <= n; i++) { const u = i / n; o.push([(1 - u) * (1 - u) * a[0] + 2 * u * (1 - u) * c[0] + u * u * b[0], (1 - u) * (1 - u) * a[1] + 2 * u * (1 - u) * c[1] + u * u * b[1]]); } return o; };

// ---------- the voice (word timings of the recorded narration) ----------
/*WORDS*/
const norm = w => w.toLowerCase().replace(/[.,!?¿¡]/g, '');
const wt = (li, word, nth = 0) => { const h = WORDS[li].filter(w => norm(w[0]) === word); if (!h[nth]) throw new Error('no word ' + word); return h[nth][1]; };
const T = {
  golpe: wt(0, 'golpe'), dos: wt(1, 'dos'), escaner: wt(1, 'escáner'), ruptura: wt(1, 'ruptura'), fotos: wt(1, 'fotos'),
  encienden: wt(2, 'encendieron'), quema: wt(2, 'quema'),
  amor: wt(3, 'amor'), recompensa: wt(3, 'recompensa'), adicciones: wt(3, 'adicciones'),
  pierdes: wt(4, 'pierdes'), abstinencia: wt(4, 'abstinencia'), verle: wt(4, 'verle'), dosis: wt(4, 'dosis'),
  nudo: wt(5, 'nudo'), estres: wt(5, 'estrés'), vago: wt(5, 'vago'), corazonF: wt(5, 'corazón'), estomago: wt(5, 'estómago'),
  rompe: wt(6, 'rompe'), sindrome: wt(7, 'síndrome'), hormonas: wt(7, 'hormonas'), debilita: wt(7, 'debilita'), infarto: wt(7, 'infarto'),
  buena: wt(8, 'buena'), recupera: wt(8, 'recupera'), cada: wt(8, 'cada'), fuerza: wt(8, 'fuerza'), foto: wt(8, 'foto'), duela: wt(8, 'duela'),
};

// ---------- storyboard: the single source of truth ----------
// One world: a sketchbook page with seven drawings (cells), tied by one red thread.
// Every cut is a quick pan along the thread that LANDS on the cut time; the score's
// tempo map puts a downbeat (and a chord change to the tonic) on each of these.
const PAN = .5;
const CUTS = [4.72, 10.5, 21.32, 29.62, 36.70, 47.84];
const PULL = 55.95;                                   // final pull-out: the whole page, the whole chain
const CELL = { A: [-620, 0], B: [620, 0], C: [-620, 1400], E: [620, 1400], F: [-620, 2950], G: [620, 2950], H: [0, 4400] };
const ORDER = ['A', 'B', 'C', 'E', 'F', 'G', 'H'];
const base = (c, dy = -200, k = 1) => ({ cx: CELL[c][0], cy: CELL[c][1] + dy, k });
const HERO_A = { x: -150, y: -110, r: 100 };            // the protagonist in cell A (local)
const HEART_A = [CELL.A[0] + HERO_A.x - .55 * HERO_A.r, CELL.A[1] + HERO_A.y + 2.3 * HERO_A.r];

const SHOTS = [
  { cell: 'A', cam: t => lerpCam({ cx: CELL.A[0] + 40, cy: -200, k: 1.16 + .04 * prog(t, 0, 3) },
                                 { cx: HEART_A[0], cy: HEART_A[1] + 30, k: 2.4 }, ease(prog(t, T.golpe - .95, T.golpe - .1))) },      // wide -> push into the heart
  { cell: 'B', cam: t => ({ cx: CELL.B[0] - 50, cy: CELL.B[1] - 230, k: 1.1 + .08 * prog(t, CUTS[0], CUTS[1]) }) },                                                           // the scanner, slow push
  { cell: 'C', cam: t => lerpCam({ cx: CELL.C[0] - 20, cy: CELL.C[1] - 260, k: 1.13 + .04 * prog(t, CUTS[1], T.amor) }, { cx: CELL.C[0] + 30, cy: CELL.C[1] - 120, k: 1.35 }, ease(prog(t, T.amor - .3, T.amor + .6))) },
  { cell: 'E', cam: t => ({ cx: CELL.E[0] + 20, cy: CELL.E[1] - 190, k: 1.1 + .05 * prog(t, CUTS[2], CUTS[3]) }) },
  { cell: 'F', cam: t => { const near = { cx: CELL.F[0] - 40, cy: CELL.F[1] - 240, k: 1.6 };
      const e = ease(prog(t, T.nudo - .5, T.nudo + .2)) * (1 - ease(prog(t, T.estres - .2, T.estres + .5)));
      return lerpCam({ cx: CELL.F[0] + 60, cy: CELL.F[1] - 200, k: 1.1 }, near, e); } },
  { cell: 'G', cam: t => lerpCam(base('G', -470, 1.25), base('G', -60, 1.08), ease(prog(t, T.sindrome - .45, T.sindrome + .25))) },
  { cell: 'H', cam: t => lerpCam({ cx: 0, cy: CELL.H[1] - 260, k: 1.13 + .05 * prog(t, CUTS[5], PULL) }, { cx: 0, cy: 1990, k: .335 }, ease(prog(t, PULL, PULL + 1.25))) },
].map((s, i) => ({ ...s, from: i ? CUTS[i - 1] : 0, to: i < CUTS.length ? CUTS[i] : DUR }));

function camAt(t) {
  const i = SHOTS.findIndex(s => t >= s.from && t < s.to), s = SHOTS[i < 0 ? SHOTS.length - 1 : i];
  const next = SHOTS[i + 1];
  if (next && t > s.to - PAN) {                       // pan along the thread, arriving exactly on the cut
    const e = ease(prog(t, s.to - PAN, s.to)), c = lerpCam(s.cam(s.to - PAN), next.cam(next.from), e);
    c.k *= 1 - .22 * Math.sin(e * Math.PI);            // lift off the page a little mid-pan
    return c;
  }
  return s.cam(t);
}

// pins the red thread runs through (world); segment i is sewn during the pan into shot i+1
const PINS = [HEART_A, [150, -133], [-930, 650], [450, 700], [-675, 2700], [140, 2355], [0, 4110]];
// every visible action with its sound, read by the scenes and by the score
const EVENTS = [
  [T.golpe, 'crack'], [T.golpe + .45, 'split'],
  [CUTS[0] + .3, 'hum'], [T.ruptura, 'tick'], [T.fotos, 'pin'],
  [T.encienden + .1, 'swell'], [T.quema, 'sizzle'], [T.recompensa, 'bells'], [T.adicciones, 'tick'],
  [T.pierdes, 'snip'], [T.abstinencia, 'thud'], [T.verle + .75, 'plug'], [T.dosis, 'bells'],
  [T.nudo, 'creak'], [T.estres, 'zap'], [T.estomago, 'thud'],
  [T.rompe, 'alarm'], [T.sindrome + .8, 'pot'], [T.hormonas, 'fizz'], [T.debilita, 'thud'],
  [T.duela - .75, 'twinge'],
];
for (let k = 0; k < 6; k++) EVENTS.push([CUTS[5] + .35 + k * .4, 'stitch']);
const FLIPS = [0, .45, .85, 1.2, 1.5, 1.75, 1.95].map(d => T.cada + d);
FLIPS.forEach(t => EVENTS.push([t, 'flip']));
CUTS.forEach(c => EVENTS.push([c - PAN, 'pan']));
EVENTS.push([PULL, 'pan']);

// ---------- drawing pieces ----------
function heartPts(s, balloon = 0) {
  const o = [];
  for (let i = 0; i < 64; i++) {
    const a = i / 64 * Math.PI * 2; let x = 16 * Math.sin(a) ** 3, y = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a));
    if (balloon > 0 && y > 0) { const k = y / 17; x *= 1 + balloon * .7 * Math.sin(clamp(k * 1.1) * Math.PI * .85); y += balloon * 2.5 * k; }
    o.push([x * s / 16, y * s / 16]);
  }
  return o;
}
const CRACK = [[0, -5], [-1.7, -1.4], [1.3, 2.6], [-1.5, 6.4], [1.5, 10.2], [-.8, 13.8], [0, 17.2]];
const crackOf = s => CRACK.map(([x, y]) => [x * s / 16, y * s / 16]);
// the heart: the one red thing in the book
function heart(id, x, y, s, o = {}) {
  const { crack = 0, split = 0, gray = 0, stitch = 0, balloon = 0, seed = 1, beat = 1, shake = 0 } = o;
  ctx.save(); ctx.translate(x + shake * Math.sin(BOIL * 2.7) * 6, y); ctx.scale(beat, beat);
  claim(id, 'keep', -s * 1.05, -s * .82, s * 2.1, s * 1.95);
  const pts = heartPts(s, balloon), col = mixHex(RED, '#b7aa98', gray);
  const body = () => {
    withShadow(() => fill(pts, col, { seed }), 7, 9);
    ctx.save(); tracePath(pts, true); ctx.clip(); hatch(circle(s * .55, s * .45, s * .8), { angle: -.8, gap: 9, alpha: .3 + .15 * gray, seed }); ctx.restore();
    ink(arc(-s * .45, -s * .22, s * .24, Math.PI * 1.08, Math.PI * 1.62), { w: Math.max(3, s * .045), col: 'rgba(255,246,230,.9)', seed: seed + 3, passes: 1 });
    ink(pts, { w: 4.5, closed: true, seed });
  };
  const ck = crackOf(s);
  if (split > 0) {
    const d = split * s * .3;
    for (const side of [-1, 1]) {
      ctx.save(); ctx.translate(side * d, d * .25); ctx.rotate(side * split * .12);
      ctx.beginPath(); ctx.moveTo(side * s * 3, -s * 3); ctx.lineTo(0, -s * 3); ck.forEach(p => ctx.lineTo(...p)); ctx.lineTo(0, s * 3); ctx.lineTo(side * s * 3, s * 3); ctx.closePath(); ctx.clip();
      body(); ink(ck, { w: 4.5, seed: seed + 7 }); ctx.restore();
    }
  } else { body(); if (crack > 0) drawOn(resample(ck, 6), crack, { w: 5, seed: seed + 7 }); }
  if (stitch > 0) {                                  // the red thread sews it back
    const n = 6, c = tint(RED, .5);
    for (let i = 0; i < n; i++) {
      const p = clamp(stitch * n - i); if (p <= 0) break;
      const yy = lerp(-s * .2, s * .9, (i + .5) / n), xx = lerp(0, 0, 0), L = s * .16;
      drawOn([[xx - L, yy - L * .35], [xx + L, yy + L * .35]], p, { w: 5, col: c, seed: seed + i });
      if (p > .5) drawOn([[xx + L, yy - L * .35], [xx - L, yy + L * .35]], (p - .5) * 2, { w: 5, col: c, seed: seed + i + 9 });
    }
  }
  ctx.restore();
}
function smallHeart(x, y, s, a = 1) { ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); const p = heartPts(s); fill(p, RED, { seed: 3 }); ink(p, { w: 2.5, closed: true, seed: 3 }); ctx.restore(); }

// a person, as a portrait bust, front on. r = head radius. Drawn back to front.
function person(id, cx, cy, r, o = {}) {
  const { mood = 'calm', hair = 'short', hairCol = INK, shirt = '#a9bccf', lookX = 0, rot = 0, seed = 11 } = o;
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot);
  if (hair === 'long') shape(resample([[-r * 1.05, -r * .2], [-r * 1.25, r * 1.9], [r * 1.25, r * 1.9], [r * 1.05, -r * .2], [0, -r * 1.15]], 8, true), hairCol, { seed, lw: 3, line: INK, tex: false });
  const torso = resample([[-r * 2.1, r * 3.3], [-r * 1.95, r * 1.85], [-r * 1.2, r * 1.32], [0, r * 1.22], [r * 1.2, r * 1.32], [r * 1.95, r * 1.85], [r * 2.1, r * 3.3]], 9, true);
  fill(torso, shirt, { seed }); hatch(resample([[r * .6, r * 1.4], [r * 1.95, r * 1.85], [r * 2.1, r * 3.3], [r * .9, r * 3.3]], 9, true), { gap: 9, alpha: .3, seed });
  ink(torso.slice(0, -1), { w: 4, seed });
  const neck = roundRect(-r * .34, r * .6, r * .68, r * .8, r * .2); fill(neck, tint(SKIN, .88), { seed });
  ink([[-r * .34, r * .7], [-r * .34, r * 1.3]], { w: 3.5, seed }); ink([[r * .34, r * .7], [r * .34, r * 1.3]], { w: 3.5, seed });
  for (const sx of [-1, 1]) { const e = circle(sx * r * .98, r * .1, r * .17, r * .24); fill(e, SKIN, { seed }); ink(e, { w: 3, closed: true, seed }); }
  const head = circle(0, 0, r, r * 1.08); fill(head, SKIN, { seed }); hatch(circle(r * .7, r * .35, r * .55), { gap: 8, alpha: .18, seed }); ink(head, { w: 4, closed: true, seed });
  // face
  const ex = lookX * r * .18, ey = r * .08;
  for (const sx of [-1, 1]) {
    if (mood === 'shock') { ink(circle(sx * r * .36 + ex, ey, r * .12), { w: 3.5, closed: true, seed }); fill(circle(sx * r * .36 + ex * 1.3, ey, r * .05), INK); }
    else fill(circle(sx * r * .36 + ex, ey, r * .085, r * .11), INK, { seed });
    if (mood === 'sad' || mood === 'shock') ink([[sx * r * .58, -r * .3 + (mood === 'sad' ? r * .02 : -r * .08)], [sx * r * .18, -r * .22 - (mood === 'sad' ? r * .1 : 0)]], { w: 4, seed });
    else ink(arc(sx * r * .36, -r * .2, r * .16, Math.PI * 1.15, Math.PI * 1.85), { w: 3.5, seed });
  }
  if (mood === 'happy') { blush(-r * .55, r * .38, r * .2, r * .12, .5); blush(r * .55, r * .38, r * .2, r * .12, .5); ink(arc(0, r * .3, r * .3, .25, Math.PI - .25), { w: 4, seed }); }
  else if (mood === 'shock') fill(circle(0, r * .52, r * .11, r * .15), INK);
  else if (mood === 'sad') ink(arc(0, r * .7, r * .26, Math.PI * 1.2, Math.PI * 1.8), { w: 4, seed });
  else ink([[-r * .2, r * .5], [r * .2, r * .48]], { w: 4, seed });
  ink(arc(0, r * .16, r * .1, Math.PI * .3, Math.PI * .9), { w: 3, seed });     // nose
  // front hair
  if (hair === 'short') { const cap = resample([[-r * 1.02, -r * .05], [-r * .95, -r * .7], [-r * .3, -r * 1.12], [r * .5, -r * 1.06], [r * 1.02, -r * .45], [r * 1.0, -r * .05], [r * .6, -r * .5], [-r * .1, -r * .62], [-r * .7, -r * .4]], 8, true);
    shape(cap, hairCol, { seed, lw: 3, line: INK, tex: false }); }
  else { const bang = resample([[-r * 1.0, -r * .05], [-r * .9, -r * .75], [-r * .2, -r * 1.12], [r * .6, -r * 1.02], [r * 1.02, -r * .3], [r * .95, r * .2], [r * .55, -r * .55], [-r * .2, -r * .5], [-r * .75, -r * .2]], 8, true);
    shape(bang, hairCol, { seed, lw: 3, line: INK, tex: false }); }
  claim(id, 'keep', -r * 1.1, -r * 1.15, r * 2.2, r * 2.4);
  ctx.restore();
}

function polaroid(id, x, y, rot, sc = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc);
  const fr = rect(-110, -130, 220, 260); withShadow(() => fill(fr, '#f8f3e8', { seed: 4 }), 6, 8); ink(fr, { w: 3, closed: true, seed: 4 });
  const ph = rect(-92, -112, 184, 170); fill(ph, '#e9d3b8', { seed: 5 }); hatch(ph, { gap: 7, alpha: .18, seed: 5 }); ink(ph, { w: 2.5, closed: true, seed: 5 });
  // the ex and the other one, cheek to cheek
  person(id + ' ex', -28, -36, 30, { hair: 'long', hairCol: '#9c5a2e', shirt: '#e3c08f', mood: 'happy', rot: .18, seed: 21 });
  person(id + ' otro', 34, -30, 31, { hairCol: '#5a5f66', shirt: '#b3aca0', mood: 'happy', rot: -.15, seed: 22 });
  smallHeart(4, -92, 14);
  ctx.font = HAND(26); ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.fillText('tu ex', 0, 98);
  fill(rect(-45, -150, 90, 34), 'rgba(214,170,90,.55)', { seed: 8 });          // tape
  ctx.restore();
}
function flame(x, y, s, t) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s * (1 + .06 * Math.sin(BOIL * 1.7)));
  const outer = resample([[0, -150], [55, -60], [70, 20], [40, 85], [0, 100], [-40, 85], [-70, 20], [-45, -50], [-20, -100]], 8, true);
  fill(outer, OCHRE, { seed: 31 }); fill(resample([[0, -40], [30, 20], [22, 70], [0, 82], [-22, 70], [-28, 20]], 8, true), '#f6d36b', { seed: 32 });
  ink(outer, { w: 3.5, closed: true, seed: 31 });
  const cnd = rect(-38, 100, 76, 140); fill(cnd, '#f3ead8', { seed: 33 }); hatch(rect(10, 100, 28, 140), { gap: 7, alpha: .3, seed: 33 }); ink(cnd, { w: 3.5, closed: true, seed: 33 });
  ctx.restore();
}
const BRAIN = [[-230, 20], [-250, -90], [-150, -190], [-30, -190], [90, -200], [220, -140], [235, -30], [250, 60], [190, 110], [120, 115], [90, 160], [30, 160], [10, 130], [-60, 150], [-170, 140], [-210, 90]];
const GYRI = [
  [[-190, -40], [-150, -95], [-110, -30], [-70, -85], [-40, -120], [0, -60], [30, -115]],
  [[-200, 40], [-160, 0], [-120, 60], [-80, 10], [-50, -20], [-20, 40], [20, 0], [60, -40], [90, 30], [140, -20]],
  [[-150, 100], [-120, 70], [-80, 110], [-40, 80], [0, 50], [40, 100], [80, 70]],
  [[60, -150], [80, -100], [130, -130], [160, -90], [190, -50], [160, 0], [200, 10]],
  [[-90, -150], [-70, -120], [-30, -160], [0, -130]],
];
function brain(id, x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const stem = roundRect(60, 110, 48, 130, 20); fill(stem, '#e2c6b4', { seed: 41 }); ink(stem, { w: 3.5 / s, closed: true, seed: 41 });
  const cb = circle(150, 122, 78, 50); fill(cb, '#e6c1b5', { seed: 42 }); hatch(cb, { gap: 7, angle: .3, alpha: .35, seed: 42 }); ink(cb, { w: 3.5 / s, closed: true, seed: 42 });
  const out = spline(BRAIN, true, 7); withShadow(() => fill(out, '#f2d6cb', { seed: 43 }), 6, 8);
  ctx.save(); tracePath(out, true); ctx.clip(); hatch(circle(90, 90, 170), { gap: 8, alpha: .25, seed: 43 }); ctx.restore();
  GYRI.forEach((g, i) => ink(spline(g, false, 6), { w: 3.5 / s, seed: 44 + i, alpha: .85 }));
  ink(out, { w: 4.5 / s, closed: true, seed: 43 });
  claim(id, 'keep', -250, -205, 500, 450);
  ctx.restore();
}
// red wash on a brain region (marker on paper)
function wash(x, y, r, a) { if (a <= 0) return; ctx.save(); ctx.globalCompositeOperation = 'multiply'; glow(x, y, r, '215,40,60', .75 * a); ctx.restore(); }

// ---------- the seven drawings (each in its own local coordinates) ----------
const at = (cell, fn) => { ctx.save(); ctx.translate(...CELL[cell]); fn(); ctx.restore(); };

function cellA(t) {
  write('titulo1', '¿Por qué duele', 0, -640, { size: 70, p: prog(t, .05, .8) });
  write('titulo2', 'ver a tu ex con otro?', 0, -560, { size: 70, p: prog(t, .4, 1.3), under: RED });
  // across the room: the ex and the other one, close
  const hop = k => Math.sin(t * 3 + k) * 3;
  person('ex', 250, -250 + hop(0), 50, { hair: 'long', hairCol: '#9c5a2e', shirt: '#e3c08f', mood: 'happy', rot: .2, seed: 21 });
  person('otro', 348, -240 + hop(1), 53, { hairCol: '#5a5f66', shirt: '#b3aca0', mood: 'happy', rot: -.17, seed: 22 });
  for (let k = 0; k < 3; k++) { const p = (t * .35 + k / 3) % 1; smallHeart(300 + Math.sin(t * 2 + k * 2) * 26, -330 - p * 150, 14, Math.sin(p * Math.PI)); }
  write('tu ex', 'tu ex', 190, -400, { size: 40, p: prog(t, 1.0, 1.5) });
  write('otro', 'otro', 420, -400, { size: 40, p: prog(t, 1.4, 1.9) });
  ink(resample([[90, -20], [520, -20]], 10), { w: 3, seed: 61, alpha: .6 });            // the table edge they lean on
  // him, in front
  const mood = t < 1.7 ? 'calm' : t < T.golpe ? 'sad' : 'shock';
  person('él', HERO_A.x, HERO_A.y, HERO_A.r, { mood, lookX: 1.6, shirt: '#a9bccf', seed: 11 });
  heart('su corazón', HEART_A[0] - CELL.A[0], HEART_A[1] - CELL.A[1], 40, { crack: prog(t, T.golpe, T.golpe + .15), split: back(prog(t, T.golpe + .45, T.golpe + .75)), seed: 2,
    beat: 1 + .05 * Math.max(0, Math.sin(t * 9)) });
}
function cellB(t) {
  const t0 = CUTS[0];
  write('2011', '2011', -290, -610, { size: 120, p: prog(t, T.dos - .2, T.dos + .6), under: true });
  // MRI ring (front half drawn after the patient so the bed goes INTO the bore)
  const R = { x: 230, y: -250 }, ringO = circle(R.x, R.y, 165, 320), bore = circle(R.x, R.y, 70, 150);
  withShadow(() => fill(ringO, '#d6dade', { seed: 51 }), 8, 10); hatch(ringO, { gap: 9, alpha: .22, seed: 51 });
  fill(bore, '#4a4540', { seed: 52 }); ink(bore, { w: 3.5, closed: true, seed: 52 });
  const slide = ease(prog(t, t0 + .2, T.escaner + .6));
  const px = lerp(-360, 200, slide);
  const bed = roundRect(-470, -150, 830, 34, 14); fill(bed, '#ece6da', { seed: 53 }); ink(bed, { w: 3.5, closed: true, seed: 53 });
  ink(resample([[-430, -116], [-430, 120]], 10), { w: 4, seed: 54 }); ink(resample([[-160, -116], [-160, 120]], 10), { w: 4, seed: 55 });
  ink(resample([[-500, 122], [520, 122]], 10), { w: 3, seed: 56, alpha: .7 });           // floor
  // patient on the bed, head first into the bore
  const body = roundRect(px - 360, -215, 330, 66, 30); fill(body, '#b9c6d4', { seed: 57 }); hatch(body, { gap: 8, alpha: .2, seed: 57 }); ink(body, { w: 3.5, closed: true, seed: 57 });
  const hd = circle(px + 10, -190, 42, 40); fill(hd, SKIN, { seed: 58 }); ink(hd, { w: 3.5, closed: true, seed: 58 });
  fill(circle(px - 395, -200, 24, 30), SKIN, { seed: 59 }); ink(circle(px - 395, -200, 24, 30), { w: 3, closed: true, seed: 59 });
  // front half of the ring over the patient (left of centre, outside the bore): the bed goes INTO the tunnel
  ctx.save(); ctx.beginPath(); ctx.rect(R.x - 400, R.y - 400, 400, 800);
  ctx.moveTo(R.x + 70, R.y); ctx.ellipse(R.x, R.y, 70, 150, 0, 0, Math.PI * 2, true); ctx.clip('evenodd');
  fill(ringO, '#d6dade', { seed: 51 }); hatch(ringO, { gap: 9, alpha: .22, seed: 51 });
  ctx.restore();
  ink(ringO, { w: 4.5, closed: true, seed: 51 }); ink(bore, { w: 3.5, closed: true, seed: 52 });
  claim('escáner', 'keep', R.x - 170, R.y - 325, 340, 650);
  write('escaner', 'escáner cerebral', -230, -430, { size: 40, p: prog(t, T.escaner - .1, T.escaner + .6) });
  arrow([[-80, -415], [20, -420], [70, -380]], prog(t, T.escaner + .3, T.escaner + .7), { seed: 62 });
  // recently dumped: a small broken heart over the patient
  const hb = prog(t, T.ruptura, T.ruptura + .4);
  if (hb > 0) { ctx.save(); ctx.translate(px - 200, -300 - 20 * easeOut(hb)); ctx.scale(easeOut(hb), easeOut(hb)); heart('roto', 0, 0, 30, { split: 1, seed: 6 }); ctx.restore(); }
  write('ruptura', 'recién dejado', -150, 230, { size: 40, p: prog(t, T.ruptura - .1, T.ruptura + .7) });
}
function cellC(t) {
  const out = 1 - prog(t, T.amor - .3, T.amor + .1);          // the photo/burn comparison clears for the reward path
  brain('cerebro', 30, -190, 1.2);
  const lit = prog(t, T.encienden, T.encienden + .5) * (.75 + .25 * Math.sin(t * 6));
  wash(10, -215, 115, lit * out); wash(80, -360, 90, lit * out * .85);
  // the photo of the ex and a burn, both pointing at the same spot
  const pin = easeOut(prog(t, T.fotos - .05, T.fotos + .35));
  if (pin > 0 && out > 0) { ctx.save(); ctx.globalAlpha = out; polaroid('foto', -310, -600 - (1 - pin) * 300, -.12, 1.05); ctx.restore(); }
  arrow([[-240, -470], [-150, -380], [-30, -250]], prog(t, T.encienden + .2, T.encienden + .7) * (out > .99 ? 1 : 0), { col: RED, seed: 63 });
  const fl = back(prog(t, T.quema - .1, T.quema + .35));
  if (fl > 0 && out > 0) { ctx.save(); ctx.globalAlpha = out; flame(330, -610, .8 * fl, t); ctx.restore(); claim('vela', 'keep', 270, -740, 120, 340); }
  arrow([[290, -470], [200, -390], [60, -250]], prog(t, T.quema + .2, T.quema + .6) * (out > .99 ? 1 : 0), { col: RED, seed: 64 });
  if (out > 0) write('mismas', 'las mismas zonas', 30, 150, { size: 50, col: RED, p: prog(t, T.quema + .1, T.quema + .8) * out });
  // reward circuit: dopamine path from the midbrain to the front of the brain
  const path = [[80, 95], [20, 40], [-60, 0], [-140, -40], [-200, -60]].map(([x, y]) => [x * 1.2 + 30, y * 1.2 - 190]);
  const dp = prog(t, T.amor, T.recompensa + .3);
  if (dp > 0) {
    const P = resample(path, 8);
    drawOn(P, dp, { w: 9, col: OCHRE, seed: 65 });
    if (dp >= 1) for (let k = 0; k < 7; k++) { const u = ((t * .5 + k / 7) % 1), i = Math.floor(u * (P.length - 1)); fill(circle(P[i][0], P[i][1], 9), '#f5d77a', { seed: k }); }
    path.forEach(([x, y], i) => glow(x, y, 46, '230,170,50', .35 * dp));
  }
  write('recompensa', 'sistema de recompensa', 30, 150, { size: 50, col: OCHRE, p: prog(t, T.recompensa - .2, T.recompensa + .7) });
  write('adicciones', '(el mismo de las adicciones)', 30, 215, { size: 38, p: prog(t, T.adicciones - .1, T.adicciones + .7) });
}
function cellE(t) {
  // IV stand hanging from the red thread
  ink(resample([[-170, -700], [-170, 300]], 10), { w: 5, seed: 71 });
  ink(resample([[-260, 300], [-80, 300]], 10), { w: 5, seed: 72 });
  ink(arc(-170, -690, 14, Math.PI, Math.PI * 2.4), { w: 4, seed: 73 });
  const bag = roundRect(-245, -670, 150, 210, 40);
  const level = lerp(.85, .55, prog(t, CUTS[2], CUTS[3]));
  withShadow(() => fill(bag, '#f1ece2', { seed: 74 }), 6, 8);
  ctx.save(); tracePath(bag, true); ctx.clip(); fill(rect(-260, -460 - 210 * level, 180, 260), '#d8475a', { seed: 75 }); ctx.restore();
  ink(bag, { w: 4, closed: true, seed: 74 });
  write('amor', 'amor', -170, -585, { size: 46, col: '#fbf3e6', p: 1 });
  claim('bolsa', 'keep', -250, -675, 160, 220);
  // the tube: plugged into his heart, then cut, then plugged into theirs
  const H1 = [-200, 70], H2 = [255, -230];
  const cut = prog(t, T.pierdes, T.pierdes + .2), move = ease(prog(t, T.verle, T.verle + .75));
  const swing = Math.sin((t - T.pierdes) * 4) * 40 * Math.exp(-(t - T.pierdes) * 1.2) * (t > T.pierdes ? 1 : 0);
  let end;
  if (t < T.pierdes) end = [H1[0] + 20, H1[1] - 45];
  else if (move <= 0) end = [lerp(-180, -110, cut) + swing, lerp(25, -150, cut)];
  else end = [lerp(-110, H2[0] - 15, move), lerp(-150, H2[1] - 30, move)];
  const ctrl = [lerp(-170, (end[0] - 170) / 2, .4), Math.max(end[1], -430) + 40];
  const tube = quad([-170, -455], ctrl, end, 30);
  ink(tube, { w: 7, col: 'rgba(200,60,80,.9)', seed: 76, passes: 1 });
  const flowing = t < T.pierdes || move >= 1;
  if (flowing) for (let k = 0; k < 3; k++) { const i = Math.floor(((t * .9 + k / 3) % 1) * tube.length); fill(circle(tube[i][0], tube[i][1], 8), RED, { seed: k }); }
  const drain = prog(t, T.pierdes + .1, T.pierdes + 1.2);
  heart('mi corazón', H1[0], H1[1], 120, { gray: drain * .9, split: 0, seed: 7, shake: t > T.pierdes + .3 ? .6 + .4 * pulse(t, T.abstinencia, .5) : 0,
    beat: 1 + .04 * Math.max(0, Math.sin(t * 8)) * (1 - drain) });
  // abstinencia stamp
  const st = back(prog(t, T.abstinencia - .05, T.abstinencia + .25));
  if (st > 0) { ctx.save(); ctx.translate(-200, 255); ctx.rotate(-.07); ctx.scale(st, st);
    ink(rect(-195, -38, 390, 76), { w: 5, col: RED, closed: true, seed: 77 }); ctx.restore();
    write('abstinencia', 'ABSTINENCIA', -200, 255, { size: 50, font: BOLD, col: RED, rot: -.07, p: st >= 1 ? 1 : 0 }); }
  // the two of them, and the heart that now gets the dose
  const them = easeOut(prog(t, T.verle - .25, T.verle + .3));
  if (them > 0) {
    ctx.save(); ctx.globalAlpha = them;
    person('ex E', 205, 30, 44, { hair: 'long', hairCol: '#9c5a2e', shirt: '#e3c08f', mood: 'happy', rot: .18, seed: 21 });
    person('otro E', 300, 38, 46, { hairCol: '#5a5f66', shirt: '#b3aca0', mood: 'happy', rot: -.15, seed: 22 });
    heart('su corazón E', H2[0], H2[1], 60, { gray: 1 - prog(t, T.verle + .7, T.verle + 1.4), seed: 8, beat: 1 + .06 * Math.max(0, Math.sin(t * 8)) });
    ctx.restore();
    write('dosis', 'tu dosis', 330, -380, { size: 44, p: prog(t, T.dosis - .15, T.dosis + .5) });
  }
}
function cellF(t) {
  // anatomical figure, front on
  const fig = spline([[-70, -455], [-210, -410], [-262, -260], [-272, 60], [-240, 330], [0, 336], [240, 330], [272, 60], [262, -260], [210, -410], [70, -455]], true, 7);
  withShadow(() => fill(fig, '#eadbc4', { seed: 81 }), 7, 9); hatch(resample([[120, -420], [265, -250], [275, 60], [235, 330], [150, 330]], 10, true), { gap: 9, alpha: .22, seed: 81 });
  ink(fig, { w: 4, closed: true, seed: 81 });
  const neck = roundRect(-55, -520, 110, 80, 20); fill(neck, '#eadbc4', { seed: 82 }); ink([[-55, -510], [-60, -450]], { w: 4, seed: 82 }); ink([[55, -510], [60, -450]], { w: 4, seed: 82 });
  const hd = circle(0, -610, 115, 125); fill(hd, '#eadbc4', { seed: 83 }); ink(hd, { w: 4, closed: true, seed: 83 });
  brain('cerebro F', 0, -625, .34);
  // stomach
  const squeeze = 1 - .1 * pulse(t, T.estomago, .6);
  const st = spline([[-20, -40], [60, -70], [120, -30], [110, 40], [30, 70], [-40, 50], [-70, 0]].map(([x, y]) => [x * squeeze + 10, y * squeeze + 20]), true, 7);
  fill(st, '#e9b98d', { seed: 84 }); hatch(st, { gap: 8, alpha: .25, seed: 84 }); ink(st, { w: 3.5, closed: true, seed: 84 });
  claim('estómago', 'keep', -70, -60, 200, 150);
  // heart with a knot around it
  const tight = prog(t, T.nudo, T.nudo + .7), beat = 1 + .07 * Math.max(0, Math.sin(t * (8 + 4 * tight)));
  heart('corazón F', -55, -250, 62, { seed: 9, beat: beat * (1 - .08 * tight) });
  const kn = prog(t, T.nudo - .3, T.nudo + .1);
  if (kn > 0) {
    const rr = lerp(125, 92, tight), ring = circle(-55, -245, rr, rr * .85);
    drawOn(ring.concat([ring[0]]), kn, { w: 12, col: '#9a7b52', seed: 85 });
    for (let i = 0; i < 26 * kn; i++) { const a = i / 26 * Math.PI * 2, x = -55 + Math.cos(a) * rr, y = -245 + Math.sin(a) * rr * .85;
      ink([[x - 6, y - 6], [x + 6, y + 6]], { w: 3, seed: 86 + i, passes: 1 }); }
    ink([[-55 + rr * .9, -245 - rr * .3], [-55 + rr + 60, -245 - rr * .5 - 30 * tight]], { w: 10, col: '#9a7b52', seed: 87 });
    ink([[-55 + rr * .95, -245 - rr * .1], [-55 + rr + 70, -245 - 20 * tight]], { w: 10, col: '#9a7b52', seed: 88 });
  }
  // the vagus nerve: brainstem -> heart -> stomach, then a signal running down it
  const NERVE = resample([[20, -560], [10, -500], [-15, -430], [-20, -360], [-50, -320], [-30, -200], [0, -120], [30, -60], [40, -10]], 7);
  const nv = prog(t, T.estres, T.estres + 1.1);
  if (nv > 0) {
    drawOn(NERVE, nv, { w: 8, col: OCHRE, seed: 89 });
    if (nv >= 1) { const i = Math.floor(((t * .8) % 1) * (NERVE.length - 1)); glow(NERVE[i][0], NERVE[i][1], 40, '245,200,80', .9); }
  }
  write('vago', 'nervio vago', 280, -470, { size: 46, col: OCHRE, p: prog(t, T.vago - .2, T.vago + .5) });
  arrow([[230, -440], [150, -420], [40, -410]], prog(t, T.vago + .2, T.vago + .6), { col: OCHRE, seed: 90 });
}
function ecg(u, wild) {                          // u in seconds of trace
  const p = ((u / .78) % 1 + 1) % 1; let y = 0;
  if (p > .1 && p < .2) y -= Math.sin((p - .1) / .1 * Math.PI) * 10;
  if (p > .36 && p < .39) y += (p - .36) / .03 * 14; else if (p >= .39 && p < .43) y = 14 - (p - .39) / .04 * 110; else if (p >= .43 && p < .47) y = -96 + (p - .43) / .04 * 120; else if (p >= .47 && p < .5) y = 24 - (p - .47) / .03 * 24;
  if (p > .62 && p < .78) y -= Math.sin((p - .62) / .16 * Math.PI) * 20;
  const n = Math.sin(u * 47) * 50 + Math.sin(u * 113 + 1) * 35 + Math.sin(u * 19) * 40;
  return y * (1 - wild * .6) + n * wild;
}
function cellG(t) {
  // ECG strip on pink graph paper, written by a moving pen
  const X0 = -480, X1 = 480, Y = -560, t0 = CUTS[4], t1 = T.rompe + 1.0;
  const strip = rect(-500, -690, 1000, 260); fill(strip, '#f6dcd6', { seed: 91 });
  ctx.save(); ctx.beginPath(); ctx.rect(-500, -690, 1000, 260); ctx.clip(); ctx.strokeStyle = 'rgba(200,70,80,.28)'; ctx.lineWidth = 1.5;
  for (let x = -500; x <= 500; x += 25) { ctx.lineWidth = x % 125 ? 1 : 2.5; ctx.beginPath(); ctx.moveTo(x, -690); ctx.lineTo(x, -430); ctx.stroke(); }
  for (let y = -690; y <= -430; y += 25) { ctx.lineWidth = (y + 690) % 125 ? 1 : 2.5; ctx.beginPath(); ctx.moveTo(-500, y); ctx.lineTo(500, y); ctx.stroke(); }
  ctx.restore(); ink(strip, { w: 3.5, closed: true, seed: 91 });
  claim('ecg', 'keep', -500, -690, 1000, 260);
  const pen = clamp((t - t0) / (t1 - t0));
  const pts = []; for (let x = X0; x <= lerp(X0, X1, pen); x += 4) { const u = t0 + (x - X0) / (X1 - X0) * (t1 - t0); pts.push([x, Y + ecg(u, prog(u, T.rompe, T.rompe + .15))]); }
  if (pts.length > 2) ink(pts, { w: 4, seed: 92, passes: 1, amp: .4 });
  if (pen < 1 && pts.length) fill(circle(...pts[pts.length - 1], 9), INK);
  const wild = t > T.rompe && t < T.sindrome;
  if (wild && Math.floor(t * 6) % 2 === 0) write('alarma', '¡!', 430, -730, { size: 60, col: RED, font: BOLD });
  // takotsubo: the heart balloons like a Japanese octopus pot (revealed as the camera tilts down)
  if (t < T.sindrome - .1) return;
  write('sindrome', 'síndrome del corazón roto', 0, -330, { size: 62, col: INK, under: RED, p: prog(t, T.sindrome - .1, T.sindrome + .9) });
  const bal = ease(prog(t, T.debilita, T.debilita + .8)), shake = t > T.infarto - .1 && t < T.infarto + .8 ? 1 : 0;
  heart('corazón G', -230, -20, 115, { balloon: bal, seed: 10, shake, beat: 1 + .05 * Math.max(0, Math.sin(t * 9)) * (1 - bal * .7) });
  const pot = back(prog(t, T.sindrome + .7, T.sindrome + 1.1));
  if (pot > 0) {
    ctx.save(); ctx.translate(250, 20); ctx.scale(pot, pot);
    const P = spline([[-34, -150], [-30, -105], [-95, -40], [-122, 40], [-90, 112], [0, 136], [90, 112], [122, 40], [95, -40], [30, -105], [34, -150]], true, 6);
    withShadow(() => fill(P, '#c98b5e', { seed: 93 }), 7, 9); hatch(circle(70, 60, 110), { gap: 8, alpha: .3, seed: 93 }); ink(P, { w: 4, closed: true, seed: 93 });
    ink(resample([[-40, -150], [40, -150]], 8), { w: 6, seed: 94 });
    ink(quad([-10, -150], [-40, -220], [10, -230], 12).concat(quad([10, -230], [40, -235], [30, -205], 6)), { w: 6, col: '#8c4b5a', seed: 95 });   // a tentacle
    claim('vasija', 'keep', -125, -235, 250, 375);
    ctx.restore();
    write('tako', 'takotsubo', 250, 230, { size: 48, font: BOLD, p: prog(t, T.sindrome + 1, T.sindrome + 1.6) });
    write('tako2', 'vasija japonesa para pulpos', 250, 285, { size: 34, p: prog(t, T.sindrome + 1.3, T.sindrome + 2.2) });
  }
  arrow([[110, -120], [10, -170], [-90, -140]], prog(t, T.debilita + .5, T.debilita + .9), { seed: 96 });
  // stress hormones pouring in
  if (t > T.hormonas) for (let k = 0; k < 16; k++) { const p = ((t - T.hormonas) * .7 + k / 16) % 1, a = -2.6 + (k % 5) * .18;
    const r = lerp(420, 60, p); fill(circle(-230 + Math.cos(a) * r, -20 + Math.sin(a) * r * .8, 9), OCHRE, { seed: k, alpha: Math.min(1, p * 4) * (1 - prog(t, T.infarto + 1, T.infarto + 1.3)) }); }
  write('adrenalina', 'adrenalina', -360, -250, { size: 40, col: OCHRE, p: prog(t, T.hormonas + .2, T.hormonas + .8) });
}
function cellH(t) {
  const st = prog(t, CUTS[5] + .3, CUTS[5] + 2.7);
  const color = prog(t, T.recupera - .3, T.fuerza + .3), ache = pulse(t, T.duela - .75, .7);
  // calendar: days tear off
  const day = 1 + FLIPS.filter(f => t >= f).length * 4 + (t > FLIPS[FLIPS.length - 1] ? 2 : 0);
  if (t > T.cada - .4) {
    ctx.save(); ctx.translate(-330, -560);
    const board = roundRect(-110, -130, 220, 250, 18); withShadow(() => fill(board, '#f8f2e6', { seed: 101 }), 6, 8); ink(board, { w: 4, closed: true, seed: 101 });
    fill(rect(-110, -130, 220, 60), RED, { seed: 102 }); ink(rect(-110, -130, 220, 60), { w: 4, closed: true, seed: 102 });
    for (const x of [-50, 50]) ink(circle(x, -132, 10), { w: 4, closed: true, seed: 103 });
    ctx.font = BOLD(30); ctx.fillStyle = '#fbf3e6'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('DÍA', 0, -99);
    ctx.font = HAND(120); ctx.fillStyle = INK; ctx.fillText(String(Math.min(day, 30)), 0, 30);
    const last = FLIPS.filter(f => t >= f).pop();
    if (last !== undefined && t - last < .35) { const u = (t - last) / .35; ctx.save(); ctx.translate(lerp(0, 140, u), lerp(10, 220, u * u)); ctx.rotate(u * 1.2); ctx.globalAlpha = 1 - u;
      const pg = rect(-100, -60, 200, 170); fill(pg, '#f8f2e6', { seed: 104 }); ink(pg, { w: 3, closed: true, seed: 104 }); ctx.restore(); }
    claim('calendario', 'keep', -115, -145, 230, 270);
    ctx.restore();
  }
  // needle and thread sewing the heart back together
  const s = 175, hx = 0, hy = -160;
  heart('corazón H', hx, hy, s, { split: lerp(.85, 0, ease(st)), stitch: st, gray: .9 * (1 - color), seed: 12,
    beat: (1 + .03 * Math.max(0, Math.sin(t * 6))) * (1 - .05 * ache) });
  if (ache > 0) { ctx.save(); ctx.globalAlpha = ache; ink(circle(hx, hy + 20, s * 1.25, s * 1.1), { w: 4, col: RED, closed: true, seed: 105 }); ctx.restore(); }
  if (st > 0 && st < 1) { const yy = hy + lerp(-s * .2, s * .9, st), nx = Math.sin(st * 6 * Math.PI) * s * .18;
    ink([[nx - 40, yy - 60], [nx + 10, yy + 10]], { w: 5, col: '#8d8f95', seed: 106 }); }
  write('recupera', 'se recupera', 0, 120, { size: 54, col: INK, under: RED, p: prog(t, T.recupera - .3, T.recupera + .6) });
  // the photo turns up again
  const ph = easeOut(prog(t, T.foto - .15, T.foto + .3));
  if (ph > 0) polaroid('foto H', 330 + (1 - ph) * 500, -540, .14, .85);
}
const CELLS = { A: cellA, B: cellB, C: cellC, E: cellE, F: cellF, G: cellG, H: cellH };
// what a drawing looks like before/after its own scene (the page keeps the drawing once made)
const FREEZE = { A: CUTS[0] + .3, B: CUTS[1] + .3, C: CUTS[2] + .3, E: CUTS[3] + .3, F: CUTS[4] + .3, G: CUTS[5] + .3, H: DUR };
const START = { A: 0, B: CUTS[0] - PAN, C: CUTS[1] - PAN, E: CUTS[2] - PAN, F: CUTS[3] - PAN, G: CUTS[4] - PAN, H: CUTS[5] - PAN };

// ---------- the red thread ----------
function thread(t) {
  for (let i = 0; i < PINS.length - 1; i++) {
    const c = CUTS[i], p = prog(t, c - PAN - .05, c + .05); if (p <= 0) break;
    const a = PINS[i], b = PINS[i + 1], mid = [(a[0] + b[0]) / 2, Math.max(a[1], b[1]) + 260];
    drawOn(quad(a, mid, b, 40), p, { w: 6 * Math.max(1, PX * .7), col: RED, seed: 120 + i });
    fill(circle(b[0], b[1], 10 * Math.max(1, PX * .6)), tint(RED, .7), { seed: 130 + i, alpha: p >= 1 ? 1 : 0 });
  }
}

// ---------- paper that belongs to the page (moves with the camera) ----------
const TILE = 600, tile = document.createElement('canvas'); tile.width = tile.height = TILE;
(() => { const p = tile.getContext('2d'), r = rng(7); p.fillStyle = PAPER; p.fillRect(0, 0, TILE, TILE);
  for (let i = 0; i < 9000; i++) { p.fillStyle = r() < .5 ? 'rgba(90,70,50,0.06)' : 'rgba(255,255,255,0.09)'; p.fillRect(r() * TILE, r() * TILE, 1 + r() * 1.6, 1 + r() * 1.6); }
  p.strokeStyle = 'rgba(120,95,70,0.07)'; p.lineWidth = 1;
  for (let i = 0; i < 70; i++) { const x = r() * TILE, y = r() * TILE, a = r() * 6.28, l = 6 + r() * 22; p.beginPath(); p.moveTo(x, y); p.quadraticCurveTo(x + Math.cos(a) * l / 2 + 3, y + Math.sin(a) * l / 2, x + Math.cos(a) * l, y + Math.sin(a) * l); p.stroke(); }
})();
let PATTERN = null;
const vignette = document.createElement('canvas'); vignette.width = W; vignette.height = H;
(() => { const p = vignette.getContext('2d'), g = p.createRadialGradient(W / 2, H * .45, W * .45, W / 2, H * .45, H * .75);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(60,35,15,0.28)'); p.fillStyle = g; p.fillRect(0, 0, W, H); })();

// ---------- captions (voice, word by word) and the pain gauge ----------
const CHUNKS = (() => { const out = [];
  WORDS.forEach(line => { let cur = []; line.forEach((w, i) => { cur.push(w); const len = cur.map(c => c[0]).join(' ').length;
    if (i === line.length - 1 || /[.,]$/.test(w[0]) || cur.length >= 3 || len > 15) { out.push(cur); cur = []; } }); });
  return out.map((c, i) => ({ words: c, s: c[0][1], e: Math.min(out[i + 1] ? out[i + 1][0][1] : c[c.length - 1][2] + .4, c[c.length - 1][2] + .45) }));
})();
function captions(t) {
  const c = CHUNKS.find(k => t >= k.s && t < k.e); if (!c) return;
  const size = 76, y = 1600; ctx.save(); ctx.font = BOLD(size); ctx.textBaseline = 'middle';
  const words = c.words.map(w => w[0].replace(/[.,]$/, '').toUpperCase()), sp = ctx.measureText(' ').width * 2;
  const ws = words.map(w => ctx.measureText(w).width), total = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
  // wrap into at most two lines
  let lines = [[0, words.length]]; if (total > 960) { let acc = 0, k = 0; while (k < words.length && acc + ws[k] < total / 2) acc += ws[k++] + sp; lines = [[0, Math.max(1, k)], [Math.max(1, k), words.length]]; }
  const pop = easeOut(prog(t, c.s, c.s + .12)), lh = size * 1.12;
  lines.forEach(([a, b], li) => {
    const lw = ws.slice(a, b).reduce((x, y) => x + y, 0) + sp * (b - a - 1); let x = W / 2 - lw / 2; const yy = y + (li - (lines.length - 1) / 2) * lh + (1 - pop) * 14;
    for (let k = a; k < b; k++) {
      const w = c.words[k], on = t >= w[1] && t < (c.words[k + 1] ? c.words[k + 1][1] : c.e);
      if (on) { fill(roundRect(x - 12, yy - size * .52, ws[k] + 24, size * 1.04, 10), RED, { seed: 140 + k, amp: 2 }); }
      ctx.lineWidth = 12; ctx.strokeStyle = on ? 'rgba(0,0,0,0)' : PAPER; ctx.lineJoin = 'round'; ctx.strokeText(words[k], x, yy);
      ctx.fillStyle = on ? '#fbf3e6' : INK; ctx.fillText(words[k], x, yy); x += ws[k] + sp;
    }
    claim('subtítulo ' + li, 'text', W / 2 - lw / 2 - 14, yy - size * .56, lw + 28, size * 1.12);
  });
  ctx.restore();
}
const PAIN = [[0, .12], [T.golpe, .7], [T.encienden, .8], [T.pierdes, .92], [T.rompe, 1], [T.recupera, .62], [T.fuerza + .3, .3], [T.foto + .1, .48], [T.duela + .6, .36]];
function painAt(t) { for (let i = PAIN.length - 1; i >= 0; i--) if (t >= PAIN[i][0]) { const n = PAIN[i + 1]; return n ? lerp(PAIN[i][1], n[1], ease(prog(t, PAIN[i][0], Math.min(n[0], PAIN[i][0] + .6)))) : PAIN[i][1]; } return PAIN[0][1]; }
function gauge(t, cam) {
  let a = (1 - prog(t, PULL, PULL + .4)) * (1 - prog(cam.k, 1.4, 1.55));   // steps aside for close-ups,
  for (const c of [...CUTS, PULL]) a *= 1 - Math.sin(prog(t, c - PAN - .1, c + .05) * Math.PI);  // pans and the final pull-out
  if (a <= .05) return;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(800, 92);
  const box = roundRect(0, -26, 220, 52, 26); fill(box, '#f6eedd', { seed: 150 });
  ctx.save(); tracePath(box, true); ctx.clip(); fill(rect(0, -30, 220 * painAt(t), 60), RED, { seed: 151 }); hatch(rect(0, -30, 220 * painAt(t), 60), { gap: 8, alpha: .25, seed: 151 }); ctx.restore();
  ink(box, { w: 4, closed: true, seed: 150 });
  ctx.font = HAND(40); ctx.fillStyle = INK; ctx.textAlign = 'right'; ctx.textBaseline = 'middle'; ctx.fillText('dolor', -14, 0);
  if (a > .3) claim('dolor', 'text', -120, -30, 345, 60);
  ctx.restore();
}

// ---------- frame ----------
function draw(frame) {
  const t = frame / FPS;
  BOIL = Math.floor(frame / LOOK.boil); LAYOUT = [];
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = 'none'; ctx.globalAlpha = 1;
  if (!PATTERN) PATTERN = ctx.createPattern(tile, 'repeat');
  const cam = camAt(t);
  withCamera(cam, () => {
    ctx.fillStyle = PATTERN; ctx.fillRect(-1600, -1100, 3200, 6000);
    const vw = W / 2 / cam.k + 650, vh = H / 2 / cam.k + 800;
    const vis = c => Math.abs(CELL[c][0] - cam.cx) < vw && Math.abs(CELL[c][1] - cam.cy) < vh;
    thread(t);
    for (const c of ORDER) if (t >= START[c] && vis(c)) {
      const live = t < PULL && SHOTS.some(s => s.cell === c && t >= s.from && t < s.to);
      const n0 = LAYOUT.length;
      at(c, () => CELLS[c](Math.min(t, FREEZE[c])));
      if (!live) LAYOUT.length = n0;                  // only the drawing being explained claims layout
    }
  });
  ctx.drawImage(vignette, 0, 0);
  gauge(t, cam);
  captions(t);
  window.LAYOUT = LAYOUT;
}
window.draw = draw; window.FRAMES = FRAMES; window.FPS = FPS;
window.CUES = [...CUTS, PULL];
