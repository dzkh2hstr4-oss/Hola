
// ---------- voice ----------
/*WORDS*/
const DUR = 95.68, FRAMES = Math.round(DUR * FPS);
const norm = w => w.toLowerCase().replace(/[.,!?¿¡«»]/g, '');
const wt = (li, word, nth = 0) => { const h = WORDS[li].filter(w => norm(w[0]) === word); if (!h[nth]) throw new Error('no word ' + word + ' in line ' + li); return h[nth][1]; };
const LS = li => WORDS[li][0][1];
const LE = li => WORDS[li][WORDS[li].length - 1][2];

// ---------- helpers ----------

const BUF = document.createElement('canvas'); BUF.width = W; BUF.height = H;
function drawLayer(fn, filter) {           // draw, then replace what was drawn with a filtered copy (blur for the phone POV)
  fn(); const b = BUF.getContext('2d'); b.clearRect(0, 0, W, H); b.drawImage(cv, 0, 0);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = filter; ctx.drawImage(BUF, 0, 0); ctx.restore(); ctx.filter = 'none';
}
const mixHex = (a, b, k) => { const A = rgbOf(a), B = rgbOf(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp(k)))).join(',')})`; };
function poly(pts, col, a = 1) { ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(...pts[0]); for (const p of pts.slice(1)) ctx.lineTo(...p); ctx.closePath(); ctx.fill(); ctx.restore(); }
function rr(x, y, w, h, r, col, a = 1) { ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(x, y, w, h, r); ctx.fill(); ctx.restore(); }
function ell(x, y, rx, ry, col, a = 1) { ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, 7); ctx.fill(); ctx.restore(); }
function light(x, y, r, rgb, a) { if (a <= 0) return; ctx.save(); ctx.globalCompositeOperation = 'lighter'; glow(x, y, r, rgb, a); ctx.restore(); }
function cone(x, y, ang, len, spread, rgb, a) {     // a beam of light from (x, y)
  if (a <= 0) return; ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createLinearGradient(x, y, x + Math.cos(ang) * len, y + Math.sin(ang) * len);
  g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`); ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(ang - spread) * len, y + Math.sin(ang - spread) * len); ctx.lineTo(x + Math.cos(ang + spread) * len, y + Math.sin(ang + spread) * len); ctx.closePath(); ctx.fill(); ctx.restore();
}
const sway = (t, k) => [Math.sin(t * .7) * 6 / k, Math.cos(t * .53) * 5 / k];   // handheld drift

// ---------- timeline (all from the voice) ----------
const T = {
  nunca: LS(1), tu: LS(2), eres: wt(2, 'eres'), regla: LS(3), silbatoR: wt(3, 'silbato'), apaga: wt(3, 'apaga'), mires: wt(3, 'no'),
  dieciseis: LS(4), llueve: wt(4, 'llueve'), carretera: wt(4, 'en'), coche: wt(4, 'coche'), nadie: LS(5),
  diecisiete: LS(6), suena: wt(6, 'suena'), apagas: LS(7), todas: wt(7, 'todas'), pero: wt(7, 'pero'),
  primera: LS(8), frena: wt(8, 'frena'), justo: wt(8, 'justo'),
  abre: LS(9), alguien: wt(9, 'alguien'), camina: wt(9, 'camina'),
  chaqueta: LS(10), linterna: wt(10, 'tu', 1), cara: wt(10, 'tu', 2),
  antes: LS(11), gira: wt(11, 'gira'), mira: wt(11, 'mira'), ati: wt(11, 'a'),
  enciende: LS(12), otra1: wt(12, 'otra', 0), otra2: wt(12, 'otra', 1),
  todasV: LS(13), alguienV: wt(13, 'alguien'),
  movil: LS(14), numero: wt(14, 'número'), toca: wt(14, 'toca'), baja: wt(14, 'baja'),
  puerta: LS(15), abierta: wt(15, 'abierta'), final: LS(16),
};
T.off = DUR - 1.45;                                    // cut to black

// ---------- world layout (one valley; y grows downward, the track runs at TRACK) ----------
const TRACK = -1250, TUNNEL = 2100, CROSS = 700;
const LOCO = 260, CAR = 280, GAP = 14, NCARS = 5;
const carX = (xh, c) => xh + LOCO + GAP + (c - 1) * (CAR + GAP);      // left edge of carriage c (1..5)
const doorX = (xh, c) => carX(xh, c) + CAR / 2;
// train: pass 1 (dark, does not stop) and pass 2 (brakes so carriage 2's door is at the crossing)
const V2 = 300, TB = T.frena - .3, TS = T.justo + .5, XS = CROSS - (LOCO + GAP + CAR / 2);
const TE = TB - (TUNNEL - (XS + V2 * (TS - TB) / 2)) / V2;
function trainX(t) {
  if (t < 16) return t < .6 ? 99999 : TUNNEL - 420 * (t - .6);
  if (t < TE) return 99999;
  if (t < TB) return XS + V2 * (TS - TB) / 2 + V2 * (TB - t);
  if (t < TS) return XS + V2 * (TS - t) ** 2 / (2 * (TS - TB));
  return XS;
}
const CARPOS = [570, -1072];                           // stopped on the road, nose to the crossing
const lightsOff = (i, n) => T.apagas + .25 + (hash2(i, 7) * .8 + i / n * .5);
const ROOM = t => t < T.todas ? 1 : 0;                  // booth / lamp lights
const crossingOn = t => t > T.suena && t < DUR;
// the double: out of the car, up to the door, turns, boards
const DBL = { out: T.abre + .6, door: T.camina + 1.6, turn: T.gira - .2, board: LE(11) + .4 };
function dblState(t) {
  if (t < DBL.out) return null;
  const walk = prog(t, DBL.out + .3, DBL.door), x = lerp(CARPOS[0] - 70, CROSS, ease(walk)), y = lerp(CARPOS[1] + 30, TRACK - 2, ease(walk));
  if (t < DBL.board) return { x, y, view: t < DBL.turn ? 'back' : 'front', phase: walk < 1 && walk > 0 ? t * 9 : 0, eyes: prog(t, T.ati - .1, T.ati + .3) };
  return { x: CROSS, y: TRACK - 2, inside: true };
}

// ---------- shots: one world, many cameras; every cut is in CUES ----------
const S = (from, cam) => ({ from, cam });
const SHOTS = [
  S(0, t => ({ cx: 900, cy: -900, k: .42 + .03 * prog(t, 0, T.nunca) })),                                        // the valley, a dark train crossing
  S(T.nunca - .1, t => ({ cx: trainX(t) + 760, cy: TRACK - 60, k: 1.9 })),                                         // tracking the dark windows
  S(T.tu - .1, t => ({ cx: -640, cy: -420, k: .82 + .05 * prog(t, T.tu, T.eres) })),                                // the factory
  S(T.eres - .1, t => ({ cx: -150, cy: -150, k: 3.1 + .3 * prog(t, T.eres, T.regla) })),                           // you, in the booth
  S(T.regla - .1, t => ({ cx: 30, cy: -160, k: 5.4 + .4 * prog(t, T.regla, T.dieciseis) })),                       // the rule
  S(T.dieciseis - .1, t => ({ cx: -5, cy: -207, k: 8.5 })),                                                         // 3:16
  S(T.llueve - .1, t => ({ cx: -40, cy: -230, k: 1.45 })),                                                          // rain on the booth
  S(T.carretera - .1, t => ({ cx: 570, cy: -1110, k: 2.2 + .6 * prog(t, T.carretera, T.nadie) })),                // the car up the mountain road
  S(T.nadie - .1, t => ({ cx: 570, cy: -1080, k: 4.2 + .3 * prog(t, T.nadie, T.diecisiete) })),                   // nobody goes up there
  S(T.diecisiete - .1, t => ({ cx: -5, cy: -207, k: 8.5 })),                                                        // 3:17
  S(T.suena - .1, t => ({ cx: 1150, cy: -1050, k: .62 + .04 * prog(t, T.suena, T.apagas) })),                     // the whistle, the tunnel
  S(T.apagas - .1, t => ({ cx: -640, cy: -420, k: .82 })),                                                          // lights out
  S(T.pero - .1, t => ({ cx: 450, cy: -800, k: .45 })),                                                             // only the headlights
  S(T.primera - .1, t => ({ cx: 760, cy: -1180, k: 1.25 })),                                                        // the train brakes
  S(T.abre - .1, t => ({ cx: 640, cy: -1180, k: 2.2 })),                                                            // the door of the car
  S(T.chaqueta - .1, t => ({ cx: CROSS, cy: TRACK - 62, k: 8.5 })),                                                 // your jacket
  S(T.linterna - .1, t => ({ cx: CROSS + 22, cy: TRACK - 20, k: 12 })),                                             // your torch
  S(T.cara - .1, t => ({ cx: CROSS - 49, cy: TRACK - 64, k: 13 })),                                                 // your face, in the window
  S(T.antes - .1, t => ({ cx: CROSS, cy: TRACK - 70, k: 4.2 + .6 * prog(t, T.antes, T.ati) })),                    // he turns
  S(T.ati - .1, t => ({ cx: CROSS, cy: TRACK - 88, k: 17 })),                                                       // at you
  S(T.enciende - .1, t => ({ cx: 1070, cy: TRACK - 110, k: 1.6 })),                                                  // windows light up
  S(T.todasV - .1, t => ({ cx: lerp(500, 1500, prog(t, T.todasV, LE(13) + .4)), cy: TRACK - 60, k: 2.2 })),         // someone in every one
  S(T.movil - .1, t => ({ phone: true, cx: 300, cy: -800, k: .55 })),                                               // your phone
  S(T.puerta - .1, t => ({ cx: -520, cy: -120, k: 3.6 })),                                                          // the factory door
  S(T.final - .1, t => ({ cx: -520, cy: -95, k: 3.6 + 2.2 * ease(prog(t, T.final, T.off)) })),                     // you didn't open it
  S(T.off, t => ({ black: true, cx: 0, cy: 0, k: 1 })),
].map((s, i, a) => ({ ...s, to: a[i + 1] ? a[i + 1].from : DUR }));
const shotAt = t => SHOTS.find(s => t >= s.from && t < s.to) || SHOTS[SHOTS.length - 1];
const EVENTS = [];                                       // [time, sound] — filled below, read by the score

// ---------- drawing: background ----------
function sky(t) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#05080d'); g.addColorStop(.6, '#0c1520'); g.addColorStop(1, '#101b26');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
const RIDGES = [
  { p: .3, y: -300, amp: 900, seed: 3, a: '#17222e', b: '#111a24', step: 260 },
  { p: .55, y: -380, amp: 700, seed: 5, a: '#121c26', b: '#0d151d', step: 200 },
];
function ridge(L, x0, x1) {
  const r = rng(L.seed), pts = [];
  for (let x = x0; x <= x1; x += L.step) pts.push([x, L.y - L.amp * (.35 + .65 * r()) ]);
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[i + 1], mx = (ax + bx) / 2, my = Math.min(ay, by) - L.amp * .1 * r();
    poly([[ax, ay], [mx, my], [mx, L.y + 2000], [ax, L.y + 2000]], L.a);
    poly([[mx, my], [bx, by], [bx, L.y + 2000], [mx, L.y + 2000]], L.b);
  }
}
const MOUNT = (() => { const r = rng(11), pts = []; for (let x = -3000; x <= 3200; x += 230) pts.push([x, -1700 - 650 * r() - (x > 1200 ? 300 : 0)]); return pts; })();
function mountain() {
  for (let i = 0; i < MOUNT.length - 1; i++) {
    const [ax, ay] = MOUNT[i], [bx, by] = MOUNT[i + 1], mx = (ax + bx) / 2;
    poly([[ax, ay], [bx, by], [mx, TRACK - 120]], i % 2 ? '#111a22' : '#16212b');
    poly([[ax, ay], [mx, TRACK - 120], [ax, TRACK - 60]], '#0f171e');
    poly([[bx, by], [mx, TRACK - 120], [bx, TRACK - 60]], '#131c25');
  }
  poly([[-3000, TRACK - 120], [3200, TRACK - 120], [3200, TRACK], [-3000, TRACK]], '#121a22');
  // retaining wall + ground falling to the valley
  poly([[-3000, TRACK + 18], [3200, TRACK + 18], [3200, -150], [-3000, -150]], '#0e151c');
  for (let x = -3000; x < 3200; x += 120) poly([[x, TRACK + 18], [x + 120, TRACK + 18], [x + 60, TRACK + 220]], '#111921');
}
function tunnel(front) {
  if (!front) { ell(TUNNEL + 80, TRACK - 60, 110, 120, '#020304'); poly([[TUNNEL - 30, TRACK - 60], [TUNNEL + 190, TRACK - 60], [TUNNEL + 190, TRACK + 4], [TUNNEL - 30, TRACK + 4]], '#020304'); return; }
  // portal stones around the mouth, drawn over the train
  ctx.save(); ctx.strokeStyle = '#2a333b'; ctx.lineWidth = 34; ctx.beginPath(); ctx.ellipse(TUNNEL + 80, TRACK - 60, 128, 138, 0, Math.PI, 0); ctx.stroke();
  ctx.fillStyle = '#2a333b'; ctx.fillRect(TUNNEL - 65, TRACK - 62, 34, 66); ctx.fillRect(TUNNEL + 191, TRACK - 62, 34, 66); ctx.restore();
  poly([[TUNNEL + 225, TRACK - 260], [3200, TRACK - 300], [3200, TRACK + 4], [TUNNEL + 225, TRACK + 4]], '#121a22');
}
function track(t) {
  ctx.fillStyle = '#20262c'; ctx.fillRect(-3000, TRACK - 2, 6200, 14);
  ctx.fillStyle = '#3a4048'; for (let x = -3000; x < 3200; x += 26) ctx.fillRect(x, TRACK + 4, 12, 8);
  ctx.fillStyle = '#6d747c'; ctx.fillRect(-3000, TRACK - 4, 6200, 3);
}
function road() {
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const R = [[180, -520], [CROSS, TRACK + 10], [CROSS + 60, TRACK - 90], [CROSS + 320, TRACK - 260], [CROSS + 80, TRACK - 470], [CROSS + 360, TRACK - 640]];
  ctx.strokeStyle = '#1d242b'; ctx.lineWidth = 70; ctx.beginPath(); ctx.moveTo(...R[0]); R.slice(1).forEach(p => ctx.lineTo(...p)); ctx.stroke();
  ctx.strokeStyle = '#4b4a40'; ctx.lineWidth = 4; ctx.setLineDash([24, 26]); ctx.stroke(); ctx.restore();
}
function crossing(t) {
  for (const x of [CROSS - 95, CROSS + 95]) {
    ctx.fillStyle = '#c8c8c0'; ctx.fillRect(x - 4, TRACK - 130, 8, 128);
    ctx.save(); ctx.translate(x, TRACK - 132); ctx.rotate(.6); ctx.fillStyle = '#d8d6cf'; ctx.fillRect(-34, -5, 68, 10); ctx.rotate(-1.2); ctx.fillRect(-34, -5, 68, 10); ctx.restore();
    rr(x - 26, TRACK - 104, 52, 22, 11, '#15181b');
    const on = crossingOn(t), ph = Math.floor(t * 2.4) % 2;
    for (const s of [-1, 1]) { const lit = on && (s < 0) === (ph === 0); ell(x + s * 13, TRACK - 93, 8, 8, lit ? DANGER : '#3a1414'); if (lit) light(x + s * 13, TRACK - 93, 70, '255,40,40', .55); }
  }
}

// ---------- the train ----------
function train(t) {
  const xh = trainX(t); if (xh > 5000) return;
  const y0 = TRACK - 8, h = 92, ONE = { '2,0': T.enciende + .5, '3,2': T.otra1, '1,3': T.otra2 };
  const lit = (c, k) => { const a = ONE[c + ',' + k]; return Math.max(a ? prog(t, a, a + .1) : 0, prog(t, T.todasV - .2, T.todasV)); };
  const pass2 = t > 16;
  ctx.save(); ctx.beginPath(); ctx.rect(-4000, -4000, TUNNEL + 4040, 8000); ctx.clip();
  // locomotive (front at left)
  poly([[xh + 30, y0 - h], [xh + LOCO, y0 - h], [xh + LOCO, y0], [xh, y0], [xh, y0 - 46]], '#262d33');
  poly([[xh + 30, y0 - h], [xh + LOCO, y0 - h], [xh + LOCO, y0 - h + 14], [xh + 22, y0 - h + 14]], '#323a41');
  rr(xh + 40, y0 - h + 22, 50, 28, 4, '#0a0d10');
  ctx.fillStyle = '#7c1d1d'; ctx.fillRect(xh, y0 - 24, LOCO, 8);
  ell(xh + 10, y0 - 34, 9, 9, pass2 || t < 16 ? '#fff7d8' : '#333');
  for (let c = 1; c <= NCARS; c++) {
    const x = carX(xh, c);
    poly([[x, y0 - h], [x + CAR, y0 - h], [x + CAR, y0], [x, y0]], '#22292f');
    poly([[x, y0 - h], [x + CAR, y0 - h], [x + CAR, y0 - h + 12], [x, y0 - h + 12]], '#2d353c');
    ctx.fillStyle = '#121619'; ctx.fillRect(x - GAP, y0 - h + 20, GAP, h - 30);
    const Ld = pass2 ? lit(c, -1) : 0;
    for (let k = 0; k < 4; k++) {                           // windows: two each side of the door
      const wx = x + [22, 72, 172, 222][k], wy = y0 - h + 24, L = pass2 ? lit(c, k) : 0;
      rr(wx, wy, 38, 32, 3, L > 0 ? mixHex('#0b0f13', '#f2e2b0', L) : '#0b0f13');
      if (L > 0) { light(wx + 19, wy + 16, 60, '255,225,160', .35 * L);
        if (t > T.alguienV - .3 || ONE[c + ',' + k]) { ell(wx + 19, wy + 15, 7, 8, '#050607'); rr(wx + 7, wy + 22, 24, 12, 5, '#050607'); } }
      else if (!pass2) { ctx.save(); ctx.globalAlpha = .12; ctx.fillStyle = '#9fb3c8'; ctx.fillRect(wx + 4, wy + 3, 6, 26); ctx.restore(); }
    }
    // door (carriage 2 opens for him)
    const dx = x + CAR / 2 - 20, open = c === 2 && t > DBL.door - .3 && t < DBL.board + .7;
    rr(dx, y0 - h + 16, 40, h - 18, 3, open ? '#0c0a07' : '#1a2025');
    if (open) light(dx + 20, y0 - 40, 80, '255,210,140', .25);
    const dl = c === 2 && t > DBL.board + .7 ? 1 : Ld;
    rr(dx + 6, y0 - h + 22, 28, 26, 2, dl > 0 ? mixHex('#0b0f13', '#f2e2b0', dl) : '#0b0f13');
    if (c === 2 && t > DBL.board + .7) { ell(dx + 20, y0 - h + 34, 7, 8, '#050607'); rr(dx + 9, y0 - h + 41, 22, 8, 4, '#050607'); }
    for (const wx of [x + 40, x + CAR - 40]) { ell(wx - 14, y0 + 2, 11, 11, '#0c0f12'); ell(wx + 14, y0 + 2, 11, 11, '#0c0f12'); }
  }
  // headlight
  if (t < 16 || pass2) { light(xh + 8, y0 - 34, 160, '255,240,200', .55); cone(xh + 4, y0 - 34, Math.PI, 900, .13, '255,240,200', .18); }
  // brake sparks
  if (t > TB && t < TS + .2) { const r = rng(Math.floor(t * 30)); for (let i = 0; i < 26; i++) { const wx = carX(xh, 1 + Math.floor(r() * 5)) + (r() < .5 ? 40 : CAR - 40);
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(255,${180 + r() * 60 | 0},90,${.5 + r() * .5})`; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(wx, y0 + 6); ctx.lineTo(wx + 20 + r() * 40, y0 - r() * 30); ctx.stroke(); ctx.restore(); } }
  ctx.restore();
}

// ---------- the car ----------
function car(t) {
  if (t < T.llueve - 3) return;
  const [x, y] = CARPOS;
  // headlights shining up the road onto the track (and onto the stopped train)
  cone(x - 22, y - 34, -1.0, 380, .24, '255,250,230', .32); cone(x + 22, y - 34, -.95, 380, .24, '255,250,230', .32);
  light(x, y - 150, 120, '255,250,230', .18);
  poly([[x - 52, y - 8], [x - 46, y - 46], [x + 46, y - 46], [x + 52, y - 8]], '#2b3036');
  poly([[x - 36, y - 46], [x - 28, y - 72], [x + 28, y - 72], [x + 36, y - 46]], '#22272c');
  poly([[x - 30, y - 50], [x - 24, y - 68], [x + 24, y - 68], [x + 30, y - 50]], '#0b0e11');
  for (const s of [-1, 1]) { rr(x + s * 40 - 9, y - 34, 18, 9, 3, '#b3121b'); light(x + s * 40, y - 30, 38, '255,30,30', .45); }
  rr(x - 52, y - 10, 104, 12, 4, '#15181b'); rr(x - 50, y - 2, 20, 14, 5, '#0a0c0e'); rr(x + 30, y - 2, 20, 14, 5, '#0a0c0e');
  // wiper sweeping the rear window
  const a = -1.2 + Math.abs(Math.sin(t * 2.2)) * 1.6; ctx.save(); ctx.translate(x, y - 50); ctx.rotate(a); ctx.fillStyle = '#5c636b'; ctx.fillRect(0, -1.5, 26, 3); ctx.restore();
  // driver door swings open
  const open = prog(t, T.abre, T.abre + .6);
  if (open > 0) poly([[x - 50, y - 44], [x - 50 - 46 * open, y - 50], [x - 50 - 46 * open, y - 6], [x - 50, y - 8]], '#3a4047');
}

// ---------- people ----------
// a person in the guard's yellow raincoat, h tall, standing at (x, feet)
function person(x, feet, h, o = {}) {
  const { view = 'front', phase = 0, eyes = 0, torch = true, beam = 0, coat = JACKET, sil = false } = o;
  const s = h / 100, k = Math.sin(phase);
  ctx.save(); ctx.translate(x, feet); ctx.scale(s, s);
  const C = sil ? '#050607' : null;
  // legs
  rr(-13 + k * 4, -40, 11, 40, 4, C || '#1d2430'); rr(2 - k * 4, -40, 11, 40, 4, C || '#232b38');
  rr(-15 + k * 4, -4, 14, 5, 2, C || '#0b0b0b'); rr(1 - k * 4, -4, 14, 5, 2, C || '#0b0b0b');
  // coat
  poly([[-20, -80], [20, -80], [24, -36], [-24, -36]], C || coat);
  poly([[6, -80], [20, -80], [24, -36], [10, -36]], C || mixHex(coat, '#000000', .25));
  if (!sil) { ctx.fillStyle = '#d9dde0'; ctx.fillRect(-22, -54, 45, 4); }
  // arms
  rr(-27, -79, 9, 36, 4, C || mixHex(coat, '#000000', .1)); rr(18, -79, 9, 36, 4, C || mixHex(coat, '#000000', .3));
  if (torch && !sil) { rr(19, -48, 7, 16, 2, '#2b2f33'); ell(22.5, -32, 3.5, 2, '#fff6cf'); if (beam > 0) cone(22.5, -30, 1.75, 260, .2, '255,246,210', .25 * beam); }
  // head
  if (view === 'front') {
    ell(0, -91, 10, 11.5, C || '#e2b48f');
    if (!sil) {
      poly([[-12, -95], [-11, -104], [0, -107], [11, -104], [12, -95], [8, -99], [-8, -99]], coat);            // hood
      ell(-3.6, -91, 1.4, 1.7, '#111'); ell(3.6, -91, 1.4, 1.7, '#111');
      ctx.fillStyle = '#5a3b2a'; ctx.fillRect(-6, -95.2, 4.5, 1); ctx.fillRect(1.5, -95.2, 4.5, 1); ctx.fillRect(-2.2, -85, 4.4, .9);
      if (eyes > 0) { ell(-3.6, -91, 1.1, 1.3, '#f7fbff', eyes); ell(3.6, -91, 1.1, 1.3, '#f7fbff', eyes); light(-3.6, -91, 5, '220,240,255', .5 * eyes); light(3.6, -91, 5, '220,240,255', .5 * eyes); }
    }
  } else { ell(0, -92, 11, 12.5, C || coat); poly([[-11, -92], [11, -92], [9, -80], [-9, -80]], C || mixHex(coat, '#000', .15)); }
  claim('cara', 'keep', -12, -106, 24, 28);
  ctx.restore();
}

// ---------- the factory, the booth, the lamp ----------
function factory(t) {
  poly([[-1560, -720], [-300, -720], [-300, 0], [-1560, 0]], '#1a2129');
  for (let i = 0; i < 6; i++) { const x = -1560 + i * 210; poly([[x, -720], [x + 210, -720], [x + 210, -820]], '#20282f'); poly([[x + 160, -720], [x + 210, -720], [x + 210, -820]], '#151b21'); }
  for (const [cx, top] of [[-1320, -1180], [-1120, -1080]]) {
    poly([[cx - 40, -820], [cx + 40, -820], [cx + 30, top], [cx - 30, top]], '#1d242b'); ctx.fillStyle = '#7c1d1d'; ctx.fillRect(cx - 32, top + 30, 64, 14);
    for (let p = 0; p < 5; p++) { const u = (t * .08 + p / 5) % 1; ell(cx + u * 160 + Math.sin(u * 6 + p) * 20, top - u * 380, 30 + u * 90, 22 + u * 60, '#2b333b', .25 * (1 - u)); }
  }
  let n = 0; const rows = 4, cols = 9;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const i = n++, x = -1500 + c * 125, y = -650 + r * 125, on = t < lightsOff(i, rows * cols) ? 1 : 0;
    rr(x, y, 80, 58, 3, on ? '#f0c878' : '#0d1116');
    if (on) light(x + 40, y + 29, 110, '255,200,110', .22);
    else if (t < lightsOff(i, rows * cols) + .25) light(x + 40, y + 29, 60, '255,200,110', .3 * (1 - (t - lightsOff(i, rows * cols)) / .25));
    ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fillRect(x + 38, y, 4, 58);
  }
  // the side door: shut, then open on darkness (a red glow deep inside)
  const open = t > T.puerta - .1 ? 1 : 0;
  poly([[-562, -170], [-478, -170], [-478, 0], [-562, 0]], '#0c1014');
  if (!open) { rr(-556, -164, 72, 162, 2, '#2a3139'); ell(-494, -80, 3, 3, '#8a8f95'); }
  else {
    rr(-556, -164, 72, 162, 2, '#000000'); light(-520, -60, 60, '255,20,20', .12 + .05 * Math.sin(t * 3));
    poly([[-478, -168], [-436, -182], [-436, 14], [-478, 0]], '#2a3139');                                   // door leaf, swung out
    const who = prog(t, T.final + 1.0, T.final + 1.8);
    if (who > 0) person(-520, 0, 120, { sil: true, torch: false, view: 'front' }), ctx.globalAlpha = 1;
    if (who > 0) { ell(-523.6, -109, 1.3, 1.5, '#ff3a3a', who); ell(-516.4, -109, 1.3, 1.5, '#ff3a3a', who); light(-520, -109, 14, '255,40,40', .5 * who); }
    claim('puerta', 'keep', -562, -170, 84, 170);
  }
  ctx.font = '800 30px Inter'; ctx.fillStyle = '#39424b'; ctx.textAlign = 'center'; ctx.fillText('SALIDA', -520, -186);
}
function digits(str, x, y, sz, col) {                    // 7-segment display; (x, y) top-left
  const SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg' };
  const w = sz * .55, th = sz * .1; let cx = x;
  for (const ch of str) {
    if (ch === ':') { rr(cx + th, y + sz * .28, th, th, 1, col); rr(cx + th, y + sz * .66, th, th, 1, col); cx += th * 3.5; continue; }
    const on = SEG[ch] || '', P = { a: [cx + th, y, w - 2 * th, th], b: [cx + w - th, y + th, th, sz / 2 - 1.5 * th], c: [cx + w - th, y + sz / 2 + th / 2, th, sz / 2 - 1.5 * th],
      d: [cx + th, y + sz - th, w - 2 * th, th], e: [cx, y + sz / 2 + th / 2, th, sz / 2 - 1.5 * th], f: [cx, y + th, th, sz / 2 - 1.5 * th], g: [cx + th, y + sz / 2 - th / 2, w - 2 * th, th] };
    for (const s in P) rr(...P[s], th / 2, on.includes(s) ? col : 'rgba(255,40,40,.07)');
    cx += w + th * 1.6;
  }
}
function booth(t) {
  const on = ROOM(t);
  poly([[-280, -282], [140, -282], [130, -262], [-270, -262]], '#2b323a');
  poly([[-260, -262], [120, -262], [120, 0], [-260, 0]], '#d7d2c4');
  poly([[60, -262], [120, -262], [120, 0], [60, 0]], '#bcb6a7');
  // window with you inside
  rr(-240, -222, 170, 122, 3, on ? '#e9c98f' : '#0b0f13');
  ctx.save(); ctx.beginPath(); ctx.rect(-240, -222, 170, 122); ctx.clip();
  person(-152, -40, 150, { torch: false, coat: on ? JACKET : '#3a3420' });
  if (!on) { ctx.fillStyle = 'rgba(5,8,12,.7)'; ctx.fillRect(-240, -222, 170, 122); }
  ctx.fillStyle = 'rgba(160,190,220,.08)'; ctx.fillRect(-240, -222, 170, 122);
  ctx.restore();
  ctx.fillStyle = '#9b958a'; ctx.fillRect(-243, -104, 176, 6);
  if (on) light(-155, -160, 220, '255,200,120', .2);
  // the clock
  rr(-52, -232, 94, 52, 5, '#0a0a0a'); claim('reloj', 'keep', -52, -232, 94, 52);
  digits(t < T.diecisiete + .05 ? '3:16' : '3:17', -44, -224, 36, DANGER); light(-5, -206, 60, '255,40,40', .12);
  // the rule
  rr(-50, -166, 160, 124, 4, '#e8e4d8'); ctx.fillStyle = '#b81d1d'; ctx.fillRect(-50, -166, 160, 22);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '900 13px Inter'; ctx.fillStyle = '#fff'; ctx.fillText('REGLA DE NOCHE', 30, -155);
  const L = [['Cuando suene el silbato:', '600 10px Inter', '#222', T.silbatoR], ['APAGA TODAS', '900 15px Inter', '#111', T.apaga], ['LAS LUCES', '900 15px Inter', '#111', T.apaga],
             ['NO MIRES', '900 15px Inter', '#b81d1d', T.mires], ['A LAS VÍAS', '900 15px Inter', '#b81d1d', T.mires]];
  L.forEach(([s, f, c, at], i) => { if (t < at - .1) return; ctx.font = f; ctx.fillStyle = c; ctx.globalAlpha = prog(t, at - .1, at + .2); ctx.fillText(s, 30, -127 + i * 17); ctx.globalAlpha = 1; });
  claim('regla', 'keep', -50, -166, 160, 124);
  // lamp post
  ctx.fillStyle = '#2b3138'; ctx.fillRect(236, -440, 8, 440); rr(212, -448, 56, 12, 4, '#2b3138');
  if (on) { ell(240, -434, 18, 5, '#ffe1a8'); cone(240, -432, Math.PI / 2, 470, .42, '255,200,120', .2); light(240, -8, 260, '255,200,120', .14); }
}
function ground() { poly([[-3000, -150], [3200, -150], [3200, 2500], [-3000, 2500]], '#0b120f'); ctx.fillStyle = '#121b16'; for (let x = -3000; x < 3200; x += 80) ctx.fillRect(x, -150, 40, 6); }

// ---------- the whole world under one camera ----------
function world(t, cam) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); sky(t);
  ctx.globalAlpha = .9; light(W * .78, H * .12, 260, '170,190,210', .12); ctx.globalAlpha = 1;
  for (const L of RIDGES) { const k = Math.pow(cam.k, L.p);                      // parallax layers
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-cam.cx * L.p, -cam.cy * L.p); ridge(L, -4000, 4000); ctx.restore(); }
  ctx.restore();
  mountain(); tunnel(false); road(); track(t); train(t); tunnel(true); crossing(t); car(t);
  const d = dblState(t);
  if (d && !d.inside) person(d.x, d.y, 100, { view: d.view, phase: d.phase, eyes: d.eyes, beam: d.view === 'back' ? 1 : 0 });
  ground(); factory(t); booth(t);
  // your face in the dark train window (only the window by his door, while he stands there)
  if (d && !d.inside && t > T.cara - .3 && t < T.antes + .5) {
    const wx = CROSS - 68, wy = TRACK - 8 - 92 + 24;
    ctx.save(); ctx.beginPath(); ctx.rect(wx, wy, 38, 32); ctx.clip(); ctx.globalAlpha = .38;
    person(wx + 19, wy + 105, 110, { torch: false, coat: '#a08a5a' }); ctx.restore();
  }
}

// ---------- screen-space layers: rain, fog, phone, captions ----------
function rain(t, k) {
  ctx.save(); ctx.strokeStyle = '#a9bdd2'; ctx.lineCap = 'round';
  for (let i = 0; i < 240; i++) {
    const sp = 1500 + hash2(i, 2) * 900, len = 30 + hash2(i, 3) * 50, yy = ((hash2(i, 1) * H * 1.3 + t * sp) % (H * 1.3)) - 150;
    const x = hash2(i, 4) * W * 1.3 - yy * .12;
    ctx.globalAlpha = .12 + hash2(i, 5) * .25; ctx.lineWidth = 1 + hash2(i, 6) * 1.6;
    ctx.beginPath(); ctx.moveTo(x, yy); ctx.lineTo(x - len * .12, yy + len); ctx.stroke();
  }
  ctx.restore();
}
function fog() { const g = ctx.createLinearGradient(0, H * .55, 0, H); g.addColorStop(0, 'rgba(30,45,60,0)'); g.addColorStop(1, 'rgba(30,45,60,.35)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const v = ctx.createRadialGradient(W / 2, H / 2, W * .4, W / 2, H / 2, H * .72); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.6)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H); }
function phone(t) {
  const buzz = t > T.movil && t < T.movil + 1.4 ? Math.sin(t * 90) * 5 * (Math.floor(t * 4) % 2) : 0;
  ctx.save(); ctx.translate(540 + buzz, 1080); ctx.rotate(-.05);
  // hand
  rr(-250, 180, 160, 360, 70, '#c99572'); rr(170, 40, 90, 70, 35, '#d4a27f'); rr(175, 130, 85, 70, 35, '#c99572'); rr(165, 220, 85, 70, 35, '#bf8b69');
  rr(-235, -440, 470, 900, 64, '#0a0b0d'); rr(-220, -425, 440, 870, 52, '#11151b');
  claim('móvil', 'keep', -235, -440, 470, 900);
  const scr = prog(t, T.movil, T.movil + .3);
  if (scr > 0) {
    ctx.globalAlpha = scr; rr(-220, -425, 440, 870, 52, '#161c24');
    ctx.font = '600 76px Inter'; ctx.fillStyle = '#e8ecf2'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('3:18', 0, -300);
    if (t > T.numero - .1) { rr(-200, -200, 400, 120, 26, 'rgba(255,255,255,.12)'); ell(-140, -140, 34, 34, '#5a6470');
      ctx.font = '700 27px Inter'; ctx.textAlign = 'left'; ctx.fillStyle = '#fff'; ctx.fillText('Número desconocido', -95, -158); ctx.font = '500 23px Inter'; ctx.fillStyle = '#b8c0ca'; ctx.fillText('ahora', -95, -122); }
    if (t > T.toca - .15) { const p = easeOut(prog(t, T.toca - .15, T.toca + .1)); ctx.save(); ctx.translate(-80, 10); ctx.scale(p, p); rr(-110, -42, 230, 84, 32, '#2d3540'); ctx.font = '700 36px Inter'; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText('Te toca.', 5, 2); ctx.restore(); }
    if (t > T.baja - .15) { const p = easeOut(prog(t, T.baja - .15, T.baja + .1)); ctx.save(); ctx.translate(-115, 120); ctx.scale(p, p); rr(-75, -42, 150, 84, 32, '#2d3540'); ctx.font = '700 36px Inter'; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.fillText('Baja.', 0, 2); ctx.restore(); }
    ctx.globalAlpha = 1; light(0, 0, 500, '120,150,190', .08 * scr);
  }
  ctx.restore();
}
const CHUNKS = (() => { const out = [];
  WORDS.forEach(line => { let cur = []; line.forEach((w, i) => { cur.push(w); const len = cur.map(c => c[0]).join(' ').length;
    if (i === line.length - 1 || /[.]$/.test(w[0]) || (/[,]$/.test(w[0]) && len > 10) || len > 22) { out.push(cur); cur = []; } }); });
  return out.map((c, i) => ({ words: c, s: c[0][1], e: Math.min(out[i + 1] ? out[i + 1][0][1] : 1e9, c[c.length - 1][2] + .6) }));
})();
function captions(t) {     // the reference look: sentence builds up at the top; spoken words grey, the current one bold white
  const c = CHUNKS.find(k => t >= k.s && t < k.e); if (!c) return;
  const y = 300, size = 58; ctx.save(); ctx.textBaseline = 'middle';
  const shown = c.words.filter(w => t >= w[1]);
  const fonts = shown.map((w, i) => (i === shown.length - 1 ? '800 ' : '500 ') + size + 'px Inter');
  const ws = shown.map((w, i) => { ctx.font = fonts[i]; return ctx.measureText(w[0]).width; }), sp = size * .3;
  const lines = [[]]; let acc = 0; ws.forEach((w, i) => { if (acc + w > 900 && lines[lines.length - 1].length) { lines.push([]); acc = 0; } lines[lines.length - 1].push(i); acc += w + sp; });
  lines.forEach((L, li) => { const lw = L.reduce((a, i) => a + ws[i] + sp, -sp); let x = W / 2 - lw / 2; const yy = y + li * size * 1.2;
    L.forEach(i => { ctx.font = fonts[i]; ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 12; ctx.fillStyle = i === shown.length - 1 ? '#ffffff' : '#a7adb3'; ctx.fillText(shown[i][0], x, yy); x += ws[i] + sp; });
    claim('subtítulo ' + li, 'text', W / 2 - lw / 2 - 6, yy - size * .6, lw + 12, size * 1.2); });
  ctx.restore();
}

// ---------- frame ----------
function draw(frame) {
  const t = frame / FPS;
  LAYOUT = []; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
  const shot = shotAt(t), cam = shot.cam(t);
  if (cam.black) {
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    ctx.font = '800 64px Inter'; ctx.fillStyle = '#e9edf1'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.globalAlpha = prog(t, T.off + .25, T.off + .7);
    ctx.fillText('Continuará…', W / 2, H / 2); ctx.globalAlpha = 1; claim('fin', 'text', W / 2 - 220, H / 2 - 40, 440, 80);
    window.LAYOUT = LAYOUT; return;
  }
  const [dx, dy] = sway(t, cam.k), c2 = { cx: cam.cx + dx, cy: cam.cy + dy, k: cam.k };
  if (cam.phone) drawLayer(() => withCamera(c2, () => world(t, c2)), 'blur(14px) brightness(.55)');
  else withCamera(c2, () => world(t, c2));
  if (cam.phone) LAYOUT = LAYOUT.filter(b => b.id === 'móvil');
  rain(t, cam.k); fog();
  // lightning: once at the start, once when he looks at you
  for (const [a, b] of [[1.1, 1.35], [T.ati, T.ati + .25]]) if (t > a && t < b) { ctx.fillStyle = `rgba(200,220,255,${.35 * (1 - (t - a) / (b - a)) * (Math.floor(t * 30) % 2 ? 1 : .4)})`; ctx.fillRect(0, 0, W, H); }
  if (cam.phone) phone(t);
  if (!cam.phone) LAYOUT = LAYOUT.filter(b => b.x + b.w > 0 && b.y + b.h > 0 && b.x < W && b.y < H && b.w < W * 1.2);
  captions(t);
  window.LAYOUT = LAYOUT;
}
window.draw = draw; window.FRAMES = FRAMES; window.FPS = FPS;
window.CUES = SHOTS.slice(1).map(s => s.from);
// sounds of the world
EVENTS.push([1.15, 'thunder'], [T.ati + .3, 'thunder']);
EVENTS.push([T.suena, 'whistle']);
for (let x = 0; x < 36; x++) EVENTS.push([lightsOff(x, 36), x % 6 ? '' : 'clunk']);
EVENTS.push([T.todas, 'clunk']);
EVENTS.push([TB, 'brake'], [T.abre, 'cardoor'], [DBL.out + .3, 'steps'], [T.gira, 'sting'], [T.ati, 'hit']);
EVENTS.push([T.enciende + .5, 'click'], [T.otra1, 'click'], [T.otra2, 'click'], [T.todasV - .1, 'clickall']);
EVENTS.push([T.movil, 'buzz'], [T.toca, 'msg'], [T.baja, 'msg'], [T.puerta + .5, 'creak'], [T.final + 1.0, 'hit'], [T.off, 'end']);
