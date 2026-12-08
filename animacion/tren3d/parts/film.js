
// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => t * t * (3 - 2 * t);
const easeOut = t => 1 - (1 - t) ** 3;
const prog = (t, a, b) => clamp((t - a) / (b - a));
function hash2(a, b) { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; }
function vnoise(x, y) { const xi = Math.floor(x), yi = Math.floor(y), u = ease(x - xi), v = ease(y - yi);
  return lerp(lerp(hash2(xi, yi), hash2(xi + 1, yi), u), lerp(hash2(xi, yi + 1), hash2(xi + 1, yi + 1), u), v); }
const fbm = (x, y) => vnoise(x, y) * .55 + vnoise(x * 2.1, y * 2.1) * .3 + vnoise(x * 4.3, y * 4.3) * .15;
function rng(seed) { let a = seed | 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ---------- voice ----------
/*WORDS*/
const DUR = /*DUR*/, FRAMES = Math.round(DUR * FPS);
const norm = w => w.toLowerCase().replace(/[.,!?¿¡«»:]/g, '');
const wt = (li, word, nth = 0) => { const h = WORDS[li].filter(w => norm(w[0]) === word); if (!h[nth]) throw new Error('no word ' + word + ' in line ' + li); return h[nth][1]; };
const LS = li => WORDS[li][0][1], LE = li => WORDS[li][WORDS[li].length - 1][2];
const T = {
  nunca: LS(1), tu: LS(2), eres: wt(2, 'eres'), regla: LS(3), silbatoR: wt(3, 'silbato'), apaga: wt(3, 'apaga'), mires: wt(3, 'no'),
  dieciseis: LS(4), llueve: wt(4, 'llueve'), carretera: wt(4, 'en'), nadie: LS(5),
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
T.off = LS(17) - .3;                                    // the question: what do you do?
T.puertaTren = wt(17, 'la'); T.subes = LS(18); T.ventanaO = wt(18, 'o'); T.entras = LS(19); T.lleva = wt(19, 'y');
T.que = LS(20); T.qA = wt(20, 'la', 0); T.qB = wt(20, 'o'); T.sigueme = LS(21);

// ---------- the world, in metres: the booth at the origin looking down -z, the track on a ledge up the mountain ----------
const LEDGE = 16, TRACKZ = -104, RAIL = LEDGE + .25, TUNNEL = 140, CROSS = 0;
const LOCO = 16, CARL = 20, GAP = 1, NCARS = 5;
const carX0 = c => LOCO + GAP + (c - 1) * (CARL + GAP);                 // local x where carriage c starts (front of train at 0, heading -x)
const V1 = 25, V2 = 15, XS = -(carX0(2) + CARL / 2);                     // stopped: carriage 2's door at the crossing
const TB = T.frena - .3, TS = T.justo + .5;
const TE = TB - (TUNNEL - (XS + V2 * (TS - TB) / 2)) / V2;
function trainX(t) {
  if (t < T.tu + .3) return t < .6 ? 9999 : TUNNEL - V1 * (t - .6);
  if (t < TE) return 9999;
  if (t < TB) return XS + V2 * (TS - TB) / 2 + V2 * (TB - t);
  if (t < TS) return XS + V2 * (TS - t) ** 2 / (2 * (TS - TB));
  return XS;
}
const CAR = { x: 0, z: -96.6 };
const DOOR = { x: 0, z: TRACKZ + 1.6 + .45 };                            // where he stands, facing the door
const DBL = { out: T.abre + .9, door: T.camina + 2.2, turn: T.gira - .25, board: T.enciende + .4 };
const lightsOff = (i, n) => T.apagas + .25 + hash2(i, 7) * .8 + i / n * .5;

function hgt(x, z) {
  let h = LEDGE * ease(clamp((z + 50) / -45));
  if (z < -113) { const k = clamp((-113 - z) / 25); h += (-113 - z) * 1.05 + k * 22 * fbm(x / 38, z / 38); }
  const ax = Math.abs(x); if (ax > 150) h += (ax - 150) * .75 + 10 * fbm(x / 30, z / 30) * clamp((ax - 150) / 40);
  if (z > -48 && z < 60) h += .25 * fbm(x / 6, z / 6) - .12;
  return h;
}

// ---------- renderer ----------
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
R.setPixelRatio(1); R.setSize(W, H, false);
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.25; R.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x070b11); scene.fog = new THREE.FogExp2(0x101a26, .0055);
const cam = new THREE.PerspectiveCamera(50, W / H, .03, 3000); scene.add(cam);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const Mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .85, metalness: 0, ...o });
const Basic = (color, o = {}) => new THREE.MeshBasicMaterial({ color, ...o });
function mesh(geo, mat, x = 0, y = 0, z = 0, parent = scene, shadow = true) { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = shadow; m.receiveShadow = true; parent.add(m); return m; }
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);

// ---------- textures, all drawn here ----------
function canvasTex(w, h, paint, repeat) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); paint(g, w, h);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; if (repeat) { tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(...repeat); } tx.userData = { c, g }; return tx; }
const GRASS = canvasTex(512, 512, (g, w, h) => { const r = rng(5); g.fillStyle = '#3c5a2c'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26000; i++) { const x = r() * w, y = r() * h, l = 3 + r() * 9, a = -1.9 + r() * .8; g.strokeStyle = `hsl(${88 + r() * 30},${30 + r() * 25}%,${16 + r() * 26}%)`; g.lineWidth = .8 + r();
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); } }, [260, 200]);
const RADIAL = canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.35, 'rgba(255,255,255,.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
const ROAD = canvasTex(64, 256, (g, w, h) => { const r = rng(9); g.fillStyle = '#26282b'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(${r() < .5 ? 0 : 255},${r() < .5 ? 0 : 255},255,.05)`; g.fillRect(r() * w, r() * h, 1.5, 1.5); }
  g.fillStyle = '#c9b76a'; g.fillRect(w / 2 - 1.5, 0, 3, h * .5); }, [1, 40]);
const SIL = canvasTex(128, 256, (g, w, h) => { g.fillStyle = '#020203'; g.beginPath(); g.ellipse(64, 70, 22, 26, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(10, 256); g.lineTo(18, 140); g.quadraticCurveTo(64, 92, 110, 140); g.lineTo(118, 256); g.fill(); });
function digits(g, str, x, y, sz, col) {                      // 7-segment display
  const SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg' };
  const w = sz * .55, th = sz * .11; let cx = x;
  for (const ch of str) {
    if (ch === ':') { g.fillStyle = col; g.fillRect(cx + th, y + sz * .27, th, th); g.fillRect(cx + th, y + sz * .65, th, th); cx += th * 3.5; continue; }
    const on = SEG[ch] || '', P = { a: [cx + th, y, w - 2 * th, th], b: [cx + w - th, y + th, th, sz / 2 - 1.5 * th], c: [cx + w - th, y + sz / 2 + th / 2, th, sz / 2 - 1.5 * th],
      d: [cx + th, y + sz - th, w - 2 * th, th], e: [cx, y + sz / 2 + th / 2, th, sz / 2 - 1.5 * th], f: [cx, y + th, th, sz / 2 - 1.5 * th], g: [cx + th, y + sz / 2 - th / 2, w - 2 * th, th] };
    for (const s in P) { g.fillStyle = on.includes(s) ? col : 'rgba(255,40,40,.08)'; g.fillRect(...P[s]); }
    cx += w + th * 1.7;
  }
}
const CLOCKTX = ['3:16', '3:17', '3:20'].map(s => canvasTex(256, 112, (g, w, h) => { g.fillStyle = '#050505'; g.fillRect(0, 0, w, h); g.shadowColor = '#ff2020'; g.shadowBlur = 14; digits(g, s, 40, 18, 76, '#ff3030'); }));
const SIGN = canvasTex(512, 400, () => {});
let signKey = '';
function paintSign(t) {
  const L = [['Cuando suene el silbato:', '600 30px Inter, sans-serif', '#222', T.silbatoR], ['APAGA TODAS LAS LUCES', '900 40px Inter, sans-serif', '#111', T.apaga], ['NO MIRES A LAS VÍAS', '900 42px Inter, sans-serif', '#b81d1d', T.mires]];
  const vis = L.map(l => Math.round(prog(t, l[3] - .15, l[3] + .25) * 8) / 8), key = vis.join(); if (key === signKey) return; signKey = key;
  const { g } = SIGN.userData; g.fillStyle = '#e9e5d9'; g.fillRect(0, 0, 512, 400); g.fillStyle = '#b81d1d'; g.fillRect(0, 0, 512, 78);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 44px Inter, sans-serif'; g.fillStyle = '#fff'; g.fillText('REGLA DE NOCHE', 256, 42);
  L.forEach(([s, f, c], i) => { g.globalAlpha = vis[i]; g.font = f; g.fillStyle = c; g.fillText(s, 256, 140 + i * 80); }); g.globalAlpha = 1;
  g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 6; g.strokeRect(3, 3, 506, 394); SIGN.needsUpdate = true;
}
paintSign(0);
const PHONE = canvasTex(360, 760, () => {});
function paintPhone(t) {
  const { g } = PHONE.userData, w = 360, h = 760; g.fillStyle = '#0d1218'; g.fillRect(0, 0, w, h);
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1b2633'); gr.addColorStop(1, '#0a0e13'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#eef2f6'; g.font = '300 92px Inter, sans-serif'; g.fillText('3:18', w / 2, 150);
  g.font = '500 22px Inter, sans-serif'; g.fillStyle = '#aab4bf'; g.fillText('martes, 14 de noviembre', w / 2, 215);
  const card = (y, a, title, body) => { if (a <= 0) return; g.globalAlpha = a; g.fillStyle = 'rgba(255,255,255,.14)'; g.beginPath(); g.roundRect(18, y, w - 36, 104, 22); g.fill();
    g.fillStyle = '#4c5866'; g.beginPath(); g.arc(58, y + 52, 22, 0, 7); g.fill(); g.textAlign = 'left'; g.fillStyle = '#fff'; g.font = '700 22px Inter, sans-serif'; g.fillText(title, 94, y + 36);
    g.font = '500 24px Inter, sans-serif'; g.fillStyle = '#dfe5ea'; g.fillText(body, 94, y + 70); g.globalAlpha = 1; g.textAlign = 'center'; };
  card(300, prog(t, T.movil, T.movil + .25), 'Número desconocido', 'Llamada perdida');
  card(420, prog(t, T.toca - .15, T.toca + .1), 'Número desconocido', 'Te toca.');
  card(540, prog(t, T.baja - .15, T.baja + .1), 'Número desconocido', 'Baja.');
  PHONE.needsUpdate = true;
}
const DOORGLOW = canvasTex(128, 256, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); const gr = g.createRadialGradient(64, 150, 0, 64, 150, 120); gr.addColorStop(0, 'rgba(120,0,0,.55)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });

// light effects: visible beams, glows, pools of light on the ground
function beam(color, I, len, rad) {
  const geo = new THREE.ConeGeometry(rad, len, 40, 1, true); geo.translate(0, -len / 2, 0);
  const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ uniforms: { c: { value: new THREE.Color(color) }, I: { value: I } },
    vertexShader: 'varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv=uv; vec4 mv=modelViewMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }',
    fragmentShader: 'uniform vec3 c; uniform float I; varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ float e=pow(abs(dot(vN,vV)),1.6); gl_FragColor=vec4(c, clamp(I*pow(vUv.y,1.5)*e,0.,1.)); }',
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  m.castShadow = false; m.userData.I = I; return m;
}
const aim = (m, d) => m.quaternion.setFromUnitVectors(V(0, -1, 0), d.clone().normalize());
function glow(color, size, op = 1) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: RADIAL, color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: op })); s.scale.set(size, size, 1); s.userData.op = op; return s; }
function pool(color, r, x, y, z, op = .5) { const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), Basic(color, { map: RADIAL, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, opacity: op }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.userData.op = op; scene.add(m); return m; }

// ---------- sky and land ----------
const moonL = new THREE.HemisphereLight(0x8fa3c4, 0x1d2618, 1.1); scene.add(moonL);
const moonD = new THREE.DirectionalLight(0x9fb4d8, .9); moonD.position.set(-80, 120, 60); scene.add(moonD);
{ const sky = new THREE.Mesh(new THREE.SphereGeometry(1500, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: 'varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 p; void main(){ float h=clamp(p.y,0.,1.); vec3 c=mix(vec3(.045,.065,.09),vec3(.012,.016,.025),pow(h,.6)); float m=pow(max(dot(p,normalize(vec3(-.4,.35,-.85))),0.),60.); gl_FragColor=vec4(c+vec3(.10,.12,.15)*m,1.); }' }));
  scene.add(sky); }
{ const g = new THREE.PlaneGeometry(1400, 900, 280, 180); g.rotateX(-Math.PI / 2); g.translate(0, 0, -200);
  const p = g.attributes.position, col = [];
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = hgt(x, z); p.setY(i, y);
    const rock = clamp((y - 20) / 30) * .85 + clamp((-113 - z) / 20) * .4, n = fbm(x / 12, z / 12);
    const c = new THREE.Color().setRGB(lerp(.75 + .35 * n, .42, rock), lerp(.85 + .3 * n, .42, rock), lerp(.7 + .2 * n, .44, rock)); col.push(c.r, c.g, c.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
  const land = mesh(g, Mat(0xffffff, { map: GRASS, vertexColors: true, roughness: .95 }), 0, 0, 0, scene, false); }
// pines on the slopes and around the valley
{ const r = rng(21), spots = [];
  for (let i = 0; i < 2600 && spots.length < 900; i++) { const x = -420 + r() * 840, z = 40 - r() * 330;
    if (Math.abs(x) < 18 && z > -125) continue; if (z > -118 && z < -88 && Math.abs(x) < 300) continue; if (x < -20 && x > -85 && z > -40 && z < 20) continue;
    if (Math.abs(x) < 40 && z > -45) continue; if (z > -48 && Math.abs(x) < 120 && r() < .8) continue; spots.push([x, hgt(x, z), z, .7 + r() * .7]); }
  const fol = new THREE.InstancedMesh(new THREE.ConeGeometry(2.2, 7, 7), Mat(0x16281c, { flatShading: true }), spots.length * 2);
  const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(.18, .25, 2.4, 6), Mat(0x2a1f17), spots.length);
  const o = new THREE.Object3D(); let k = 0;
  spots.forEach(([x, y, z, s], i) => { o.position.set(x, y + 1.2 * s, z); o.scale.setScalar(s); o.rotation.set(0, i, 0); o.updateMatrix(); trunk.setMatrixAt(i, o.matrix);
    [[4.6, 1], [7.4, .72]].forEach(([dy, sc]) => { o.position.set(x, y + dy * s, z); o.scale.setScalar(s * sc); o.updateMatrix(); fol.setMatrixAt(k++, o.matrix); }); });
  fol.castShadow = trunk.castShadow = true; scene.add(fol, trunk); }

// ---------- the track, the tunnel, the level crossing, the road ----------
{ const bal = mesh(box(900, .5, 4.4), Mat(0x2c2b2a), -310, LEDGE, TRACKZ, scene, false);
  for (const s of [-.72, .72]) mesh(box(900, .16, .1), Mat(0x8a8f96, { metalness: .8, roughness: .35 }), -310, RAIL, TRACKZ + s, scene, false);
  const sl = new THREE.InstancedMesh(box(.26, .14, 2.5), Mat(0x3b2e25), 1100), o = new THREE.Object3D();
  for (let i = 0; i < 1100; i++) { o.position.set(TUNNEL - i * .7, LEDGE + .2, TRACKZ); o.updateMatrix(); sl.setMatrixAt(i, o.matrix); } scene.add(sl);
  // mountain spur over the track and its tunnel mouth
  mesh(box(400, 34, 26), Mat(0x2b3036, { flatShading: true }), TUNNEL + 200, LEDGE + 15, TRACKZ - 4, scene, false);
  const r = rng(33); for (let i = 0; i < 26; i++) { const g = new THREE.IcosahedronGeometry(1, 1), p = g.attributes.position;
    for (let j = 0; j < p.count; j++) p.setXYZ(j, p.getX(j) * (1 + .25 * hash2(j, i)), p.getY(j) * (1 + .25 * hash2(i, j)), p.getZ(j));
    g.computeVertexNormals(); const m = mesh(g, Mat(0x30363c, { flatShading: true }), TUNNEL + 8 + r() * 120, LEDGE + 18 + r() * 26, TRACKZ - 6 + (r() - .5) * 20, scene, false); m.scale.set(10 + r() * 14, 8 + r() * 12, 8 + r() * 10); }
  const stone = Mat(0x4a4d50); mesh(box(2, 8, 1.4), stone, TUNNEL - 1, LEDGE + 4, TRACKZ - 3.3); mesh(box(2, 8, 1.4), stone, TUNNEL - 1, LEDGE + 4, TRACKZ + 3.3); mesh(box(2, 1.8, 8), stone, TUNNEL - 1, LEDGE + 8.6, TRACKZ);
  mesh(new THREE.PlaneGeometry(5.2, 7.6), Basic(0x000000), TUNNEL - .02, LEDGE + 3.8, TRACKZ, scene, false).rotation.y = -Math.PI / 2;
}
const tunnelGlow = glow(0xffe2b0, 16, 0); tunnelGlow.position.set(TUNNEL - 3, LEDGE + 3, TRACKZ); scene.add(tunnelGlow);
const tunnelL = new THREE.PointLight(0xffe2b0, 0, 40, 1.6); tunnelL.position.set(TUNNEL - 4, LEDGE + 3, TRACKZ + 1); scene.add(tunnelL);
{ // road: from the valley up the slope, over the crossing
  const pts = [], uvs = [], idx = []; let n = 0;
  for (let z = -10; z >= -128; z -= 1) { const y = hgt(0, z) + .06; pts.push(-3, y, z, 3, y, z); uvs.push(0, -z / 3, 1, -z / 3); if (n) idx.push(2 * n - 2, 2 * n - 1, 2 * n, 2 * n - 1, 2 * n + 1, 2 * n); n++; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); g.setIndex(idx); g.computeVertexNormals();
  const tx = ROAD.clone(); tx.repeat.set(1, 1); tx.needsUpdate = true; mesh(g, Mat(0xffffff, { map: tx, roughness: .55, metalness: .1 }), 0, 0, 0, scene, false);
  mesh(box(6, .1, 4.6), Mat(0x2a2a2a), 0, LEDGE + .3, TRACKZ, scene, false);
}
const XING = [];
for (const x of [-4.2, 4.2]) {
  const z = TRACKZ + 3.2, white = Mat(0xe8e6df), red = Mat(0xa01818);
  mesh(new THREE.CylinderGeometry(.07, .07, 3.6, 10), white, x, LEDGE + 1.8, z);
  for (const a of [.75, -.75]) { const b = mesh(box(1.5, .18, .04), white, x, LEDGE + 3.5, z); b.rotation.z = a; }
  mesh(box(.9, .32, .2), Mat(0x111111), x, LEDGE + 2.75, z);
  for (const s of [-1, 1]) { const l = mesh(new THREE.CircleGeometry(.12, 20), Basic(0x330606), x + s * .24, LEDGE + 2.75, z + .11, scene, false); const gl = glow(0xff2a2a, 2.2, 0); gl.position.copy(l.position); gl.position.z += .05; scene.add(gl); XING.push({ l, gl, s }); }
}
const xingL = new THREE.PointLight(0xff2020, 0, 14, 1.5); xingL.position.set(0, LEDGE + 3, TRACKZ + 4); scene.add(xingL);

// ---------- people (you, and your double, and what waits in the factory) ----------
function person(o = {}) {
  const { coat = 0xe7b322, pants = 0x2a3346, skin = 0xd9a684, sil = false } = o;
  const M = c => sil ? Basic(0x020203) : Mat(c, { roughness: .6 });
  const g = new THREE.Group(), P = {};
  const cap = (r, l, m) => new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 6, 12), m);
  for (const s of [-1, 1]) { const hip = new THREE.Group(); hip.position.set(s * .1, .93, 0); g.add(hip);
    const leg = cap(.075, .72, M(pants)); leg.position.y = -.44; hip.add(leg); const shoe = new THREE.Mesh(box(.12, .09, .26), M(0x151515)); shoe.position.set(0, -.88, .04); hip.add(shoe); P[s < 0 ? 'hipL' : 'hipR'] = hip; }
  const coatM = M(coat), body = new THREE.Mesh(new THREE.CylinderGeometry(.2, .28, .72, 18), coatM); body.position.y = 1.08; g.add(body);
  const chest = cap(.2, .22, coatM); chest.position.y = 1.34; chest.scale.z = .75; g.add(chest);
  if (!sil) { const band = new THREE.Mesh(new THREE.CylinderGeometry(.262, .27, .05, 18, 1, true), Mat(0xdfe3e6, { emissive: 0x9aa0a6, emissiveIntensity: .25, roughness: .3 })); band.position.y = .93; g.add(band);
    const band2 = band.clone(); band2.scale.set(.86, 1, .86); band2.position.y = 1.32; g.add(band2); }
  for (const s of [-1, 1]) { const sh = new THREE.Group(); sh.position.set(s * .27, 1.46, 0); g.add(sh);
    const arm = cap(.065, .5, coatM); arm.position.y = -.3; sh.add(arm); const hand = new THREE.Mesh(new THREE.SphereGeometry(.055, 12, 10), M(skin)); hand.position.y = -.62; sh.add(hand);
    P[s < 0 ? 'armL' : 'armR'] = sh; P[s < 0 ? 'handL' : 'handR'] = hand; }
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(.05, .06, .1, 10), M(skin)); neck.position.y = 1.56; g.add(neck);
  const head = new THREE.Group(); head.position.y = 1.7; g.add(head); P.head = head;
  const skull = new THREE.Mesh(new THREE.SphereGeometry(.115, 24, 18), M(skin)); skull.scale.set(1, 1.13, 1.02); head.add(skull);
  const hood = new THREE.Mesh(new THREE.SphereGeometry(.142, 24, 18, Math.PI / 2 + .95, Math.PI * 2 - 1.9, 0, Math.PI * .7), coatM); hood.material = coatM.clone(); hood.material.side = THREE.DoubleSide; hood.rotation.x = -.15; hood.position.set(0, .02, -.02); head.add(hood);
  if (!sil) {
    const hair = new THREE.Mesh(new THREE.SphereGeometry(.118, 20, 12, 0, Math.PI * 2, 0, Math.PI * .32), Mat(0x2a1c14)); hair.position.y = .012; hair.rotation.x = .25; head.add(hair);
    const nose = new THREE.Mesh(new THREE.SphereGeometry(.018, 10, 8), M(skin)); nose.position.set(0, -.01, .113); head.add(nose);
    const mouth = new THREE.Mesh(box(.04, .006, .01), Basic(0x5a2a22)); mouth.position.set(0, -.06, .108); head.add(mouth);
    for (const s of [-1, 1]) { const brow = new THREE.Mesh(box(.04, .008, .01), Basic(0x2a1c14)); brow.position.set(s * .04, .045, .108); head.add(brow); }
  }
  P.eyes = [-1, 1].map(s => { const e = new THREE.Mesh(new THREE.SphereGeometry(.0135, 12, 10), sil ? Basic(0x000000) : Mat(0x161616, { emissive: 0xdfefff, emissiveIntensity: 0, roughness: .2 })); e.position.set(s * .04, .012, .104); head.add(e); return e; });
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  g.userData.P = P; return g;
}
function pose(g, { walk = 0, armR = 0 } = {}) {
  const P = g.userData.P, k = Math.sin(walk);
  P.hipL.rotation.x = .45 * k; P.hipR.rotation.x = -.45 * k; P.armL.rotation.x = -.35 * k; P.armR.rotation.x = armR || .35 * k;
  g.children.forEach(c => { if (c === P.head) return; }); g.position.y += Math.abs(Math.cos(walk)) * .025 * (walk ? 1 : 0);
}
// your double, with a torch
const dbl = person(); scene.add(dbl);
const torch = new THREE.Mesh(new THREE.CylinderGeometry(.03, .035, .24, 12), Mat(0x23262a, { metalness: .6, roughness: .4 })); torch.rotation.x = Math.PI / 2; torch.position.set(0, -.64, .1); dbl.userData.P.armR.add(torch);
const torchLens = new THREE.Mesh(new THREE.CircleGeometry(.03, 16), Basic(0xfff6d8)); torchLens.position.set(0, -.64, .225); dbl.userData.P.armR.add(torchLens);
const torchL = new THREE.SpotLight(0xfff1d0, 0, 18, .32, .5, 1.4); torchL.position.set(0, -.64, .24); dbl.userData.P.armR.add(torchL);
const torchT = new THREE.Object3D(); torchT.position.set(0, -1.6, 3); dbl.userData.P.armR.add(torchT); torchL.target = torchT;
const torchB = beam(0xfff1d0, .5, 5, 1.6); torchB.position.copy(torchL.position); dbl.userData.P.armR.add(torchB); aim(torchB, V(0, -.3, 1));
// the one in the factory doorway
const lurker = person({ sil: true }); lurker.position.set(-29.62, 0, -2); lurker.rotation.y = Math.PI / 2; scene.add(lurker);
lurker.userData.P.eyes.forEach(e => { e.material = Basic(0xff2020); });
const lurkGlow = [-1, 1].map(s => { const gl = glow(0xff2020, .25, 0); lurker.userData.P.eyes[s < 0 ? 0 : 1].add(gl); return gl; });

// ---------- the factory ----------
const FWIN = [];
{ const F = new THREE.Group(); scene.add(F);
  const wall = Mat(0x5b5f63, { roughness: .9 }), dark = Mat(0x2c3034);
  mesh(box(40, 18, 30), wall, -50, 9, -10, F); for (let i = 0; i < 5; i++) { const r = mesh(new THREE.CylinderGeometry(3, 3, 40, 3, 1, false, 0, Math.PI), dark, -50, 18, -22 + i * 6, F); r.rotation.z = Math.PI / 2; r.scale.set(1, 1, .6); }
  for (const [x, z, h] of [[-62, -18, 38], [-55, -18, 32]]) { mesh(new THREE.CylinderGeometry(1.3, 1.8, h, 16), Mat(0x6a6460), x, h / 2, z, F); mesh(new THREE.CylinderGeometry(1.32, 1.52, 2, 16), Mat(0x8a1d1d), x, h - 4, z, F); }
  const win = (x, y, z, ry, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.8), new THREE.MeshStandardMaterial({ color: 0x0b0e12, emissive: 0xffb860, emissiveIntensity: 1.1, roughness: .3, metalness: .4 }));
    m.position.set(x, y, z); m.rotation.y = ry; F.add(m); FWIN.push({ m, i }); };
  let i = 0; for (let r = 0; r < 4; r++) for (let c = 0; c < 9; c++) win(-67 + c * 4.2, 3.2 + r * 3.6, 5.02, 0, i++);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) win(-29.98, 3.2 + r * 3.6, -22 + c * 4.2, Math.PI / 2, i++);
  FWIN.n = i;
  // the side door: shut, then open on darkness
  mesh(new THREE.PlaneGeometry(2.2, 3.2), Basic(0xffffff, { map: DOORGLOW }), -29.97, 1.6, -2, F, false).rotation.y = Math.PI / 2;
  const leaf = new THREE.Group(); leaf.position.set(-29.9, 0, -.9); F.add(leaf); mesh(box(.08, 3.1, 2.2), Mat(0x39424a, { metalness: .5, roughness: .5 }), 0, 1.55, -1.1, leaf); F.userData.leaf = leaf;
  mesh(box(.3, .5, 3), Mat(0x1d2024), -29.85, 3.45, -2, F);
  const sign = canvasTex(256, 64, (g) => { g.fillStyle = '#1a6b3a'; g.fillRect(0, 0, 256, 64); g.fillStyle = '#e9fff0'; g.font = '800 40px Inter, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('SALIDA', 128, 34); });
  mesh(new THREE.PlaneGeometry(1.1, .28), Basic(0xffffff, { map: sign }), -29.7, 3.45, -2, F, false).rotation.y = Math.PI / 2;
  scene.userData.F = F;
}
const factoryL = new THREE.PointLight(0xffb860, 0, 40, 1.2); factoryL.position.set(-40, 8, 14); scene.add(factoryL);
const doorL = new THREE.PointLight(0xff1a1a, 0, 6, 2); doorL.position.set(-31, 1.6, -2); scene.add(doorL);

// ---------- your booth, the lamp ----------
const BOOTH = new THREE.Group(); scene.add(BOOTH);
{ const w = Mat(0xd8d2c2, { roughness: .9 }), trim = Mat(0x3b4148);
  mesh(box(3, .1, 3), Mat(0x4a4540), 0, .05, 0, BOOTH);
  mesh(box(.12, 2.6, 3), w, -1.5, 1.3, 0, BOOTH); mesh(box(.12, 2.6, 3), w, 1.5, 1.3, 0, BOOTH); mesh(box(3, 2.6, .12), w, 0, 1.3, 1.5, BOOTH);
  mesh(box(3, 1.05, .12), w, 0, .525, -1.5, BOOTH); mesh(box(3, .45, .12), w, 0, 2.375, -1.5, BOOTH); mesh(box(.45, 1.1, .12), w, -1.275, 1.6, -1.5, BOOTH); mesh(box(.45, 1.1, .12), w, 1.275, 1.6, -1.5, BOOTH);
  mesh(box(3.6, .16, 3.6), trim, 0, 2.68, 0, BOOTH); mesh(box(2.1, .05, .2), trim, 0, 1.06, -1.55, BOOTH);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 1.1), new THREE.MeshStandardMaterial({ color: 0x9fb8cc, transparent: true, opacity: .12, roughness: .05, metalness: .2, depthWrite: false })); glass.position.set(0, 1.6, -1.47); BOOTH.add(glass);
  mesh(box(2.7, .06, .7), Mat(0x5a4a3a), 0, .9, -1.05, BOOTH); mesh(box(.06, .86, .6), Mat(0x3c3128), -1.2, .45, -1.05, BOOTH); mesh(box(.06, .86, .6), Mat(0x3c3128), 1.2, .45, -1.05, BOOTH);
  const clock = mesh(box(.36, .16, .1), [0, 0, 0, 0, 1, 0].map(k => k ? Basic(0xffffff, { map: CLOCKTX[0] }) : Mat(0x111111)), .75, 1.01, -1.15, BOOTH); clock.rotation.x = -.2; BOOTH.userData.clock = clock;
  const sign = mesh(new THREE.PlaneGeometry(.7, .55), Mat(0xffffff, { map: SIGN, roughness: .7 }), -1.43, 1.6, -.55, BOOTH, false); sign.rotation.y = Math.PI / 2;
  const bulb = mesh(new THREE.SphereGeometry(.06, 12, 8), Basic(0xffe0a8), 0, 2.45, 0, BOOTH, false); BOOTH.userData.bulb = bulb;
  // your forearms on the desk (first person)
  const arms = new THREE.Group(); BOOTH.add(arms); BOOTH.userData.arms = arms;
  for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.CapsuleGeometry(.07, .42, 6, 12), Mat(0xe7b322, { roughness: .6 })); a.rotation.set(Math.PI / 2, 0, s * .35); a.position.set(s * .27, .97, -.75); arms.add(a);
    const h = new THREE.Mesh(new THREE.SphereGeometry(.058, 14, 10), Mat(0x1c1d20, { roughness: .7 })); h.scale.set(1.15, .42, 1.6); h.position.set(s * .2, .95, -1.0); arms.add(h); }
  const cup = mesh(new THREE.CylinderGeometry(.045, .04, .11, 16), Mat(0xe9e9e9), -.55, .985, -1.15, BOOTH);
}
const boothL = new THREE.PointLight(0xffd29a, 3.2, 4.5, 1.8); boothL.position.set(0, 2.35, 0); scene.add(boothL);
const boothPool = pool(0xffc070, 3.2, 0, .04, -3.6, .22);
const LAMP = { x: 4.2, z: -6 };
mesh(new THREE.CylinderGeometry(.08, .11, 7.2, 12), Mat(0x2c3238, { metalness: .5 }), LAMP.x, 3.6, LAMP.z);
mesh(box(1.4, .08, .08), Mat(0x2c3238, { metalness: .5 }), LAMP.x - .7, 7.1, LAMP.z);
mesh(new THREE.CylinderGeometry(.08, .32, .22, 16), Mat(0x2c3238, { metalness: .5 }), LAMP.x - 1.35, 7.0, LAMP.z);
const lampL = new THREE.SpotLight(0xffcf8a, 160, 22, .62, .65, 1.6); lampL.position.set(LAMP.x - 1.35, 6.85, LAMP.z); lampL.target.position.set(LAMP.x - 1.35, 0, LAMP.z); scene.add(lampL, lampL.target);
lampL.castShadow = true; lampL.shadow.mapSize.set(1024, 1024); lampL.shadow.camera.near = .5; lampL.shadow.camera.far = 20; lampL.shadow.bias = -.0005;
const lampB = beam(0xffcf8a, .32, 6.8, 4.6); lampB.position.copy(lampL.position); aim(lampB, V(0, -1, 0)); scene.add(lampB);
const lampG = glow(0xffd9a0, 1.4); lampG.position.set(LAMP.x - 1.35, 6.82, LAMP.z); scene.add(lampG);
const lampPool = pool(0xffc070, 5.5, LAMP.x - 1.35, .05, LAMP.z, .3);

// ---------- the car ----------
const CARG = new THREE.Group(); CARG.position.set(CAR.x, hgt(CAR.x, CAR.z), CAR.z); scene.add(CARG);
{ const paint = Mat(0x5a6a7c, { metalness: .25, roughness: .4 }), glassM = Mat(0x0b0f14, { metalness: .9, roughness: .08 });
  mesh(box(1.86, .62, 4.4), paint, 0, .62, 0, CARG); mesh(box(1.66, .56, 2.3), paint, 0, 1.2, .25, CARG);
  mesh(box(1.6, .48, .04), glassM, 0, 1.2, -.88, CARG).rotation.x = -.35; mesh(box(1.6, .46, .04), glassM, 0, 1.2, 1.41, CARG).rotation.x = .3;
  for (const s of [-1, 1]) mesh(box(.04, .42, 2.0), glassM, s * .835, 1.22, .25, CARG);
  for (const [x, z] of [[-.86, -1.35], [.86, -1.35], [-.86, 1.35], [.86, 1.35]]) { const w = mesh(new THREE.CylinderGeometry(.34, .34, .24, 18), Mat(0x111111), x, .34, z, CARG); w.rotation.z = Math.PI / 2; }
  for (const s of [-1, 1]) { mesh(box(.34, .14, .05), Basic(0xfffbea), s * .66, .7, -2.21, CARG, false); mesh(box(.36, .12, .05), Basic(0xff1a1a), s * .66, .76, 2.21, CARG, false);
    const g1 = glow(0xfff6dc, 1.6, .9); g1.position.set(s * .66, .7, -2.35); CARG.add(g1); const g2 = glow(0xff2020, 1.0, .8); g2.position.set(s * .66, .76, 2.3); CARG.add(g2);
    const b = beam(0xfff6dc, .24, 14, 2.6); b.position.set(s * .66, .7, -2.25); aim(b, V(s * .04, -.08, -1)); CARG.add(b); }
  const door = new THREE.Group(); door.position.set(-.94, 0, -.55); CARG.add(door); mesh(box(.06, .9, 1.25), paint, 0, .82, .62, door); CARG.userData.door = door;
  const wiper = new THREE.Group(); wiper.position.set(0, .98, 1.5); CARG.add(wiper); mesh(box(.65, .03, .03), Mat(0x0a0a0a), .32, 0, 0, wiper, false); CARG.userData.wiper = wiper;
}
const headL = new THREE.SpotLight(0xfff4dc, 12, 40, .42, .5, 1.5); headL.position.set(CAR.x, CARG.position.y + .75, CAR.z - 2.3); headL.target.position.set(CAR.x, LEDGE + 1, TRACKZ - 6); scene.add(headL, headL.target);
const headPool = pool(0xfff4dc, 4, CAR.x, LEDGE + .45, CAR.z - 6.5, .25);

// ---------- the train ----------
const TRAIN = new THREE.Group(); TRAIN.position.set(9999, RAIL, TRACKZ); scene.add(TRAIN);
const TW = [];   // windows: { m, c, k, sil }
const DOORS = []; let reflector = null, door2Glass = null;
{ const body = Mat(0x56616d, { metalness: .2, roughness: .55 }), roof = Mat(0x343b44, { metalness: .2, roughness: .6 }), stripe = Mat(0x8a1d1d, { roughness: .5 });
  const glassOff = () => new THREE.MeshStandardMaterial({ color: 0x0a0d11, emissive: 0xffbf70, emissiveIntensity: 0, metalness: .85, roughness: .12 });
  // locomotive
  mesh(box(LOCO, 3.6, 3.2), body, LOCO / 2, 2.6, 0, TRAIN); mesh(box(LOCO, .3, 3.0), roof, LOCO / 2, 4.5, 0, TRAIN); mesh(box(LOCO + .02, .32, 3.22), stripe, LOCO / 2, 1.5, 0, TRAIN);
  mesh(box(.1, 1.0, 2.6), Mat(0x07090b, { metalness: .9, roughness: .1 }), -.01, 3.4, 0, TRAIN);
  const hl = mesh(new THREE.CircleGeometry(.22, 20), Basic(0xfff6dc), -.06, 2.2, 0, TRAIN, false); hl.rotation.y = -Math.PI / 2;
  const hg = glow(0xfff2d0, 5, .9); hg.position.set(-.4, 2.2, 0); TRAIN.add(hg); TRAIN.userData.hg = hg;
  const tb = beam(0xfff2d0, .3, 40, 6); tb.position.set(-.1, 2.2, 0); aim(tb, V(-1, -.05, 0)); TRAIN.add(tb); TRAIN.userData.tb = tb;
  const tl = new THREE.SpotLight(0xfff2d0, 900, 90, .3, .5, 1.4); tl.position.set(-.2, 2.2, 0); const tt = new THREE.Object3D(); tt.position.set(-40, 0, 0); TRAIN.add(tl, tt); tl.target = tt; TRAIN.userData.tl = tl;
  for (let c = 1; c <= NCARS; c++) { const x0 = carX0(c);
    mesh(box(CARL, 3.6, 3.2), body, x0 + CARL / 2, 2.6, 0, TRAIN); mesh(box(CARL, .3, 3.0), roof, x0 + CARL / 2, 4.5, 0, TRAIN); mesh(box(CARL + .02, .2, 3.22), stripe, x0 + CARL / 2, 1.45, 0, TRAIN);
    mesh(box(GAP, 3, 2.4), Mat(0x15181b), x0 - GAP / 2, 2.6, 0, TRAIN);
    for (const wx of [x0 + 2.5, x0 + 5, x0 + CARL - 2.5, x0 + CARL - 5]) for (const s of [-1, 1]) { const w = mesh(box(1.5, .5, .7), Mat(0x111214), wx, .55, s * .9, TRAIN, false); }
    [2.4, 5.6, 14.4, 17.6].forEach((wx, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.15), glassOff()); m.position.set(x0 + wx, 3.0, 1.615); TRAIN.add(m);
      const sil = new THREE.Mesh(new THREE.PlaneGeometry(.6, 1.15), Basic(0xffffff, { map: SIL, transparent: true, alphaTest: .5 })); sil.position.set(x0 + wx + (hash2(c, k) - .5) * 1.2, 2.95, 1.625); sil.visible = false; TRAIN.add(sil);
      TW.push({ m, c, k, sil }); });
    const dark = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.6), new THREE.MeshStandardMaterial({ color: 0x050505, emissive: 0xffd9a0, emissiveIntensity: 0 })); dark.position.set(x0 + 10, 2.1, 1.605); TRAIN.add(dark);
    const d = new THREE.Group(); d.position.set(x0 + 10, 0, 1.62); TRAIN.add(d); mesh(box(1.4, 2.6, .04), Mat(0x58626c, { metalness: .5, roughness: .4 }), 0, 2.1, 0, d, false);
    const dg = new THREE.Mesh(new THREE.PlaneGeometry(.8, .75), glassOff()); dg.position.set(0, 1.95, .03); d.add(dg);
    DOORS.push({ d, dark, dg, c }); if (c === 2) door2Glass = dg;
  }
  reflector = new THREE.Reflector(new THREE.PlaneGeometry(.8, .75), { textureWidth: 1024, textureHeight: 1024, color: 0x8a96a4 });
  reflector.position.copy(door2Glass.position); reflector.position.z += .006; DOORS[1].d.add(reflector); reflector.visible = false;
}
const trainIn = new THREE.PointLight(0xffd9a0, 0, 26, 1.4); trainIn.position.set(0, RAIL + 3, TRACKZ + 4); scene.add(trainIn);
// brake sparks
const SPARKS = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(600 * 3), 3)),
  new THREE.PointsMaterial({ color: 0xffb860, size: .09, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })); scene.add(SPARKS);

// ---------- rain (3D streaks around the camera) ----------
const NR = 3200, RAIN = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(NR * 6), 3)),
  new THREE.LineBasicMaterial({ color: 0xaabbd0, transparent: true, opacity: .38, depthWrite: false })); RAIN.frustumCulled = false; scene.add(RAIN);
function rain(t) {
  const p = RAIN.geometry.attributes.position.array, c = cam.position, f = new THREE.Vector3(); cam.getWorldDirection(f);
  const span = clamp(cam.userData.span || 14, 6, 60), cx = c.x + f.x * span * .7, cy = c.y, cz = c.z + f.z * span * .7;
  for (let i = 0; i < NR; i++) { const x = cx + (hash2(i, 1) - .5) * span * 2, z = cz + (hash2(i, 2) - .5) * span * 2, y = cy + span * .6 - ((hash2(i, 3) * span * 1.6 + t * 11) % (span * 1.6)), l = .35 + hash2(i, 4) * .3 * span / 14;
    p.set([x, y, z, x - .06 * l, y - l, z + .02 * l], i * 6); }
  RAIN.geometry.attributes.position.needsUpdate = true;
}

// ---------- phone (its own little scene, composited over a blurred world) ----------
const pScene = new THREE.Scene(), pCam = new THREE.PerspectiveCamera(36, W / H, .01, 10); pCam.position.set(0, -.01, .42); pCam.lookAt(0, 0, 0);
pScene.add(new THREE.HemisphereLight(0x8090a8, 0x201810, .12));
const pLight = new THREE.PointLight(0xbfd4ff, .12, 1, 2); pLight.position.set(0, 0, .12); pScene.add(pLight);
const PH = new THREE.Group(); pScene.add(PH);
{ const skin = Mat(0xd9a684, { roughness: .55 }), sleeve = Mat(0xe7b322, { roughness: .6 });
  mesh(box(.078, .16, .009), Mat(0x0c0d0f, { metalness: .6, roughness: .25 }), 0, 0, 0, PH, false);
  mesh(new THREE.PlaneGeometry(.071, .152), Basic(0xffffff, { map: PHONE }), 0, 0, .0047, PH, false);
  const cap = (r, l) => new THREE.CapsuleGeometry(r, l, 6, 12);
  const palm = mesh(box(.085, .1, .03), skin, .005, -.065, -.016, PH, false); palm.rotation.z = .1;
  [[-.043, -.025, .045, .5], [-.045, -.005, .045, .3], [-.044, .015, .04, .2], [-.041, .033, .032, .15]].forEach(([x, y, l, a]) => { const f = mesh(cap(.0068, l), skin, x, y, .002, PH, false); f.rotation.z = a; });
  const th = mesh(cap(.0085, .04), skin, .044, -.045, .006, PH, false); th.rotation.z = -.5;
  const arm = mesh(cap(.045, .2), sleeve, .03, -.2, -.05, PH, false); arm.rotation.z = .25;
  PH.rotation.set(-.12, .1, -.06);
}

// ---------- shots: handheld cameras in one world; most of them are your eyes ----------
const BOOTHEYE = [0, 1.62, .55];
const S = (from, f) => ({ from, f });
const SHOTS = [
  S(0, t => ({ p: [lerp(30, 24, prog(t, 0, T.nunca)), 13, 32], l: [-22, 10, -70], fov: 62 })),                                                     // the valley at night, a dark train
  S(T.nunca - .08, t => ({ p: [-26, LEDGE + 1.6, TRACKZ + 9], l: [-4, LEDGE + 2.4, TRACKZ], fov: 52 })),                                         // it passes: every window dark
  S(T.tu - .08, t => ({ p: [lerp(-8, -11, prog(t, T.tu, T.eres)), 3.2, 30], l: [-44, 7, -6], fov: 52 })),                                         // the factory below
  S(T.eres - .08, t => ({ p: BOOTHEYE, l: [lerp(0, .1, prog(t, T.eres, T.regla)), lerp(1.2, 1.5, prog(t, T.eres, T.regla)), -10], fov: 62, pov: 'booth' })), // your eyes: the booth
  S(T.regla - .08, t => ({ p: [-.3, 1.6, .2], l: [-1.43, 1.6, -.55], fov: lerp(56, 46, prog(t, T.regla, T.dieciseis)), pov: 'booth' })),         // the rule on the wall
  S(T.dieciseis - .08, t => ({ p: [.45, 1.45, -.45], l: [.75, 1.0, -1.15], fov: 34, pov: 'booth' })),                                             // 3:16
  S(T.llueve - .08, t => ({ p: [8.5, 1.9, -9], l: [0, 1.5, -.8], fov: 46 })),                                                                        // rain on the booth
  S(T.carretera - .08, t => ({ p: BOOTHEYE, l: [0, LEDGE + 1.4, CAR.z], fov: lerp(16, 9, ease(prog(t, T.carretera, T.nadie))), pov: 'booth' })), // you look up: a car on the mountain road
  S(T.nadie - .08, t => ({ p: [2.3, LEDGE + 1.3, CAR.z - 5.4], l: [-.2, LEDGE + .9, CAR.z + .6], fov: 46 })),                                               // nobody goes up there
  S(T.diecisiete - .08, t => ({ p: [.45, 1.45, -.45], l: [.75, 1.0, -1.15], fov: 34, pov: 'booth' })),                                           // 3:17
  S(T.suena - .08, t => ({ p: [98, LEDGE + 2.6, TRACKZ + 8.5], l: [TUNNEL, LEDGE + 4, TRACKZ], fov: 46 })),                                          // the whistle from the tunnel
  S(T.apagas - .08, t => ({ p: [9, 2.6, 16], l: [-40, 6, -6], fov: 58 })),                                                                        // lights out
  S(T.pero - .08, t => ({ p: BOOTHEYE, l: [0, 10, -90], fov: 30, pov: 'booth' })),                                                                // only the headlights
  S(T.primera - .08, t => ({ p: [-30, LEDGE + 1.7, TRACKZ + 8], l: [0, LEDGE + 2.2, TRACKZ], fov: 50 })),                                         // the train brakes
  S(T.abre - .08, t => ({ p: [-6.5, LEDGE + 1.75, CAR.z + 4.5], l: [-.8, LEDGE + 1.2, CAR.z - 2], fov: 46 })),                                    // the car door
  S(T.chaqueta - .08, t => ({ p: [.7, LEDGE + 1.75, DOOR.z + 3.3], l: [0, LEDGE + 1.75, DOOR.z], fov: 40 })),                                     // your jacket
  S(T.linterna - .08, t => ({ p: [-1.3, LEDGE + 1.45, DOOR.z + 1.4], l: [-.3, LEDGE + 1.05, DOOR.z - .1], fov: 40 })),                               // your torch
  S(T.cara - .08, t => ({ p: [.36, LEDGE + 2.16, DOOR.z + .62], l: [0, LEDGE + 2.16, TRACKZ + 1.62], fov: 32, refl: true })),                       // your face, in the glass
  S(T.antes - .08, t => ({ p: [0, LEDGE + 1.6, DOOR.z + lerp(4.6, 3.6, prog(t, T.antes, T.ati))], l: [0, LEDGE + 1.35, DOOR.z], fov: 40 })),     // he turns
  S(T.ati - .08, t => ({ p: [0, LEDGE + 1.975, DOOR.z + 1.05], l: [0, LEDGE + 1.968, DOOR.z], fov: lerp(28, 24, prog(t, T.ati, T.enciende)) })),   // at you
  S(T.enciende - .08, t => ({ p: [3, LEDGE + 3.2, TRACKZ + lerp(42, 38, prog(t, T.enciende, T.todasV))], l: [3, LEDGE + 3, TRACKZ], fov: 55 })),                                                 // you see windows light up
  S(T.todasV - .08, t => ({ p: [lerp(-26, 14, prog(t, T.todasV, LE(13) + .5)), LEDGE + 3.4, TRACKZ + 15], l: [lerp(-20, 20, prog(t, T.todasV, LE(13) + .5)), LEDGE + 3.4, TRACKZ], fov: 50 })), // someone in every one
  S(T.movil - .08, t => ({ p: BOOTHEYE, l: [0, .9, -6], fov: 60, pov: 'booth', phone: true })),                                                  // your phone
  S(T.puerta - .08, t => ({ p: [lerp(-19, -22, prog(t, T.puerta, T.final)), 1.66, -2], l: [-30, 1.5, -2], fov: 58, pov: 'walk' })),                // you walk to the factory door
  S(T.final - .08, t => ({ p: [lerp(-22.4, -24.4, ease(prog(t, T.final, T.off))), 1.66, -2], l: [-30, 1.3, -2], fov: 58, pov: 'walk' })),          // you didn't open it
  S(T.off, t => ({ p: [.45, 1.45, -.45], l: [.75, 1.0, -1.15], fov: 34, pov: 'booth' })),                                                         // 3:20
  S(T.puertaTren - .08, t => ({ p: [lerp(3.5, 2, prog(t, T.puertaTren, T.subes)), LEDGE + 2.0, TRACKZ + lerp(13, 9.5, prog(t, T.puertaTren, T.subes))], l: [0, LEDGE + 2.3, TRACKZ], fov: 50 })), // the door is still open
  S(T.subes - .08, t => ({ p: [lerp(9, 6, ease(prog(t, T.subes, T.ventanaO))), LEDGE + 1.9, DOOR.z + lerp(6, 4.2, ease(prog(t, T.subes, T.ventanaO)))], l: [0, LEDGE + 2.3, TRACKZ + 1.6], fov: 50 })),      // if you get on
  S(T.ventanaO - .08, t => ({ p: [lerp(-28, -8, prog(t, T.ventanaO, T.entras)), LEDGE + 3.4, TRACKZ + 12], l: [lerp(-22, -2, prog(t, T.ventanaO, T.entras)), LEDGE + 3.3, TRACKZ], fov: 48 })), // standing in a window
  S(T.entras - .08, t => ({ p: [lerp(-18, -21.5, prog(t, T.entras, T.lleva)), 1.7, 2], l: [-30, 1.5, -2], fov: 48 })),                                             // if you go in
  S(T.lleva - .08, t => ({ p: [lerp(-27.3, -28.5, ease(prog(t, T.lleva, T.que))), 1.73, -2], l: [-29.6, 1.715, -2], fov: 30 })),                                     // he has been waiting
  S(T.que - .08, t => ({ p: [14, lerp(30, 44, prog(t, T.que, DUR)), lerp(42, 50, prog(t, T.que, DUR))], l: [-6, 8, -62], fov: 56, cards: true })),                  // what do you do?
].map((s, i, a) => ({ ...s, to: a[i + 1] ? a[i + 1].from : DUR }));
const shotAt = t => SHOTS.find(s => t >= s.from && t < s.to) || SHOTS[SHOTS.length - 1];
const EVENTS = [];

// your own torch, when you walk (first person)
const myTorch = new THREE.SpotLight(0xfff1d0, 0, 22, .36, .55, 1.4); const myT = new THREE.Object3D(); cam.add(myTorch, myT); myTorch.target = myT; myTorch.position.set(.25, -.3, 0); myT.position.set(0, -.6, -8);
const myArm = new THREE.Group(); cam.add(myArm); myArm.position.set(.25, -.33, -.45);
{ const a = new THREE.Mesh(new THREE.CapsuleGeometry(.06, .4, 6, 12), Mat(0xe7b322, { roughness: .6 })); a.rotation.x = Math.PI / 2 - .25; a.position.set(.03, -.05, .2); myArm.add(a);
  const h = new THREE.Mesh(new THREE.SphereGeometry(.055, 14, 10), Mat(0xd9a684)); h.position.set(0, .0, -.04); myArm.add(h);
  const tch = new THREE.Mesh(new THREE.CylinderGeometry(.028, .033, .22, 12), Mat(0x23262a, { metalness: .6, roughness: .4 })); tch.rotation.x = Math.PI / 2; tch.position.set(0, .03, -.12); myArm.add(tch);
  const lens = glow(0xfff6d8, .12); lens.position.set(0, .03, -.24); myArm.add(lens); }
const myBeam = beam(0xfff1d0, .14, 7, 2.2); myBeam.position.set(.25, -.28, -.7); cam.add(myBeam); aim(myBeam, V(-.03, -.05, -1));

// ---------- set the world for time t ----------
function world(t, shot, c) {
  const trainOn = trainX(t) < 9000, xh = trainX(t), pass2 = t > T.tu + .3;
  TRAIN.position.x = xh; TRAIN.visible = trainOn;
  const hd = trainOn ? 1 : 0; TRAIN.userData.tl.intensity = 500 * hd; TRAIN.userData.hg.material.opacity = .7 * hd; TRAIN.userData.tb.material.uniforms.I.value = .14 * hd;
  // windows: one, another, another, then all; silhouettes standing in them
  const ONE = { '2,0': T.enciende + .6, '3,0': T.otra1, '2,3': T.otra2 }; let anyLit = 0;
  TW.forEach(w => { const a = ONE[w.c + ',' + w.k], L = pass2 ? Math.max(a ? prog(t, a, a + .12) : 0, prog(t, T.todasV - .25, T.todasV)) : 0;
    w.m.material.emissiveIntensity = 1.6 * L; w.sil.visible = L > .5 && (!!a || t > T.alguienV - .4); anyLit = Math.max(anyLit, L); });
  trainIn.position.x = xh + carX0(2) + 10; trainIn.intensity = 30 * anyLit;
  DOORS.forEach(D => { const open = D.c === 2 ? Math.max(prog(t, T.antes - .2, T.antes + .5) * (1 - prog(t, DBL.board + .8, DBL.board + 1.6)), prog(t, T.off, T.off + .8)) : 0;
    D.d.position.x = carX0(D.c) + 10 + 1.45 * open; D.dark.material.emissiveIntensity = Math.min(.9, open * .35 + (t > T.todasV ? .55 : 0));
    D.dg.material.emissiveIntensity = t > T.todasV - .2 ? 1.2 : 0; });
  reflector.visible = !!shot.refl; door2Glass.visible = !shot.refl;
  // brake sparks
  const sp = SPARKS.geometry.attributes.position.array, braking = t > TB && t < TS + .15;
  SPARKS.visible = braking && trainOn; if (SPARKS.visible) { const r = rng(Math.floor(t * 30)); for (let i = 0; i < 600; i++) { const c = 1 + Math.floor(r() * 5), wx = xh + carX0(c) + [2.5, 5, CARL - 5, CARL - 2.5][Math.floor(r() * 4)], u = r();
      sp.set([wx + u * 1.6, RAIL + .2 + u * u * .6 + r() * .1, TRACKZ + (r() < .5 ? 1.5 : -1.5) + (r() - .5) * .3], i * 3); } SPARKS.geometry.attributes.position.needsUpdate = true; }
  // tunnel glow before the second train
  const tg = pass2 ? prog(t, T.suena - .6, TE + .5) * (1 - prog(t, TE + 1, TE + 3)) : 0; tunnelGlow.material.opacity = tg; tunnelL.intensity = 60 * tg;
  // level crossing from the whistle on
  const on = t > T.suena && t < DUR, ph = Math.floor(t * 2.4) % 2;
  XING.forEach(X => { const lit = on && (X.s < 0) === (ph === 0); X.l.material.color.setHex(lit ? 0xff3030 : 0x330606); X.gl.material.opacity = lit ? 1 : 0; });
  xingL.intensity = on ? 6 : 0;
  // lights out
  const out = t >= T.todas;
  boothL.intensity = out ? 0 : 3.2; BOOTH.userData.bulb.material.color.setHex(out ? 0x222222 : 0xffe0a8); boothPool.material.opacity = out ? 0 : .22;
  lampL.intensity = out ? 0 : 160; lampB.material.uniforms.I.value = out ? 0 : .32; lampG.material.opacity = out ? 0 : 1; lampPool.material.opacity = out ? 0 : .3;
  let litW = 0; FWIN.forEach(w => { const off = lightsOff(w.i, FWIN.n), k = t < off ? 1 : 0; w.m.material.emissiveIntensity = 1.1 * k; litW += k; });
  factoryL.intensity = 120 * litW / FWIN.n;
  BOOTH.userData.clock.material[4].map = CLOCKTX[t < T.diecisiete ? 0 : t < T.off - .2 ? 1 : 2];
  BOOTH.userData.arms.visible = shot.pov === 'booth';
  paintSign(t);
  // the car
  const cd = prog(t, T.abre, T.abre + .7); CARG.userData.door.rotation.y = -1.05 * ease(cd) * (1 - prog(t, DBL.door, DBL.door + .6));
  CARG.userData.wiper.rotation.z = -.2 - Math.abs(Math.sin(t * 2.1)) * 1.3; CARG.visible = true;
  // your double
  dbl.visible = t > DBL.out && t < DBL.board + 1.0;
  if (dbl.visible) {
    const a = [CAR.x - 1.45, CAR.z + .2], b = [CAR.x - 1.45, CAR.z - 3.7], d = [DOOR.x, DOOR.z], u = prog(t, DBL.out, DBL.door), k = 3.9 / (3.9 + 1.9);
    let x, z, dir; if (u < k) { const v = u / k; x = a[0]; z = lerp(a[1], b[1], v); dir = Math.PI; } else { const v = (u - k) / (1 - k); x = lerp(b[0], d[0], v); z = lerp(b[1], d[1], v); dir = Math.atan2(d[0] - b[0], d[1] - b[1]); }
    const inside = prog(t, DBL.board, DBL.board + .9); if (inside > 0) { z = lerp(DOOR.z, TRACKZ + .3, inside); dir = Math.PI; }
    const turn = ease(prog(t, DBL.turn, DBL.turn + .9)) * (1 - prog(t, DBL.board - .5, DBL.board));
    let rot = u < 1 ? dir : lerp(Math.PI, 2 * Math.PI, turn); if (inside > 0) rot = Math.PI;
    dbl.position.set(x, z < TRACKZ + 2.3 ? LEDGE + .25 : hgt(x, z) + .06, z); if (inside > 0) dbl.position.y = LEDGE + .25 + .85 * clamp(inside * 3);
    dbl.rotation.y = rot; const walking = (u > 0 && u < 1) || (inside > 0 && inside < 1);
    pose(dbl, { walk: walking ? t * 7.5 : 0, armR: -1.05 });
    const eyes = prog(t, T.ati - .05, T.ati + .35); dbl.userData.P.eyes.forEach(e => e.material.emissiveIntensity = 4 * eyes);
    torchL.intensity = 2; torchB.material.uniforms.I.value = .3;
  }
  // the factory door and what is in it
  scene.userData.F.userData.leaf.rotation.y = t > T.puerta - .1 ? -1.9 : 0;
  const who = prog(t, T.final + .9, T.final + 1.5); lurker.visible = who > 0; lurkGlow.forEach(g => g.material.opacity = who); doorL.intensity = t > T.puerta - .1 ? 2.5 + Math.sin(t * 3) : 0;
  // you
  const walkPOV = shot.pov === 'walk'; myArm.visible = myBeam.visible = walkPOV; myTorch.intensity = walkPOV ? 90 : 0;
  // lightning
  const fl = flash(t); moonL.intensity = 1.1 + 6 * fl; moonD.intensity = .9 + 4 * fl;
  rain(t);
}
const FLASHES = () => [[1.1, 1.45], [T.ati, T.ati + .35]];
function flash(t) { for (const [a, b] of FLASHES()) if (t > a && t < b) return (1 - (t - a) / (b - a)) * (Math.floor(t * 30) % 3 ? 1 : .3); return 0; }

// ---------- 2D on top: captions, glass, lens ----------
const GRAIN = [0, 1, 2].map(s => { const c = document.createElement('canvas'); c.width = 540; c.height = 960; const g = c.getContext('2d'), im = g.createImageData(540, 960), r = rng(70 + s);
  for (let i = 0; i < im.data.length; i += 4) { const v = r() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); return c; });
const CHUNKS = (() => { const out = [];
  WORDS.forEach(line => { let cur = []; line.forEach((w, i) => { cur.push(w); const len = cur.map(c => c[0]).join(' ').length;
    if (i === line.length - 1 || /[.]$/.test(w[0]) || (/[,]$/.test(w[0]) && len > 10) || len > 22) { out.push(cur); cur = []; } }); });
  return out.map((c, i) => ({ words: c, s: c[0][1], e: Math.min(out[i + 1] ? out[i + 1][0][1] : 1e9, c[c.length - 1][2] + .6) }));
})();
let LAYOUT = [];
const claim = (id, kind, x, y, w, h) => LAYOUT.push({ id, kind, x, y, w, h });
function captions(t) {
  const c = CHUNKS.find(k => t >= k.s && t < k.e); if (!c) return;
  const y = 300, size = 58; ctx.save(); ctx.textBaseline = 'middle';
  const shown = c.words.filter(w => t >= w[1]);
  const fonts = shown.map((w, i) => (i === shown.length - 1 ? '800 ' : '500 ') + size + 'px Inter, sans-serif');
  const ws = shown.map((w, i) => { ctx.font = fonts[i]; return ctx.measureText(w[0]).width; }), sp = size * .3;
  const lines = [[]]; let acc = 0; ws.forEach((w, i) => { if (acc + w > 900 && lines[lines.length - 1].length) { lines.push([]); acc = 0; } lines[lines.length - 1].push(i); acc += w + sp; });
  lines.forEach((L, li) => { const lw = L.reduce((a, i) => a + ws[i] + sp, -sp); let x = W / 2 - lw / 2; const yy = y + li * size * 1.2;
    L.forEach(i => { ctx.font = fonts[i]; ctx.shadowColor = 'rgba(0,0,0,.85)'; ctx.shadowBlur = 14; ctx.fillStyle = i === shown.length - 1 ? '#ffffff' : '#a7adb3'; ctx.fillText(shown[i][0], x, yy); x += ws[i] + sp; });
    claim('subtítulo ' + li, 'text', W / 2 - lw / 2 - 6, yy - size * .6, lw + 12, size * 1.2); });
  ctx.restore();
}
function claimObj(id, obj) {                    // a key object's box on screen
  if (!obj.visible) return; const b = new THREE.Box3().setFromObject(obj); if (b.isEmpty()) return;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, front = false;
  for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) { const p = V(x, y, z).project(cam); if (p.z < 1) front = true;
    const sx = (p.x + 1) / 2 * W, sy = (1 - p.y) / 2 * H; x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); y0 = Math.min(y0, sy); y1 = Math.max(y1, sy); }
  x0 = Math.max(0, x0); y0 = Math.max(0, y0); x1 = Math.min(W, x1); y1 = Math.min(H, y1);
  if (front && x1 > x0 && y1 > y0 && (x1 - x0) < W * .9) claim(id, 'keep', x0, y0, x1 - x0, y1 - y0);
}
function glassDrops(t) {   // rain on the booth window, when you look through it
  ctx.save(); for (let i = 0; i < 70; i++) { const x = hash2(i, 11) * W, y0 = hash2(i, 12) * H, slide = hash2(i, 13) < .3 ? ((t * (40 + hash2(i, 14) * 90) + hash2(i, 15) * H) % H) : y0, r = 3 + hash2(i, 16) * 7;
    const g = ctx.createRadialGradient(x - r * .3, slide - r * .3, 0, x, slide, r); g.addColorStop(0, 'rgba(255,255,255,.35)'); g.addColorStop(.7, 'rgba(160,180,200,.08)'); g.addColorStop(1, 'rgba(0,0,0,.25)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, slide, r * .8, r, 0, 0, 7); ctx.fill(); } ctx.restore();
}
function lens(t, frame) {
  const v = ctx.createRadialGradient(W / 2, H / 2, W * .35, W / 2, H / 2, H * .7); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.62)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.globalAlpha = .045; ctx.globalCompositeOperation = 'overlay'; ctx.drawImage(GRAIN[frame % 3], 0, 0, W, H); ctx.restore();
  const f = flash(t); if (f > 0) { ctx.fillStyle = `rgba(190,210,255,${.35 * f})`; ctx.fillRect(0, 0, W, H); }
}

// ---------- the end: what do you do? two cards, A and B, as the narrator reads them ----------
const THUMB = {};
function thumb(key, tt, p, l, fov, pov) {     // a still of the world, rendered once and kept
  if (THUMB[key]) return THUMB[key];
  cam.fov = fov; cam.updateProjectionMatrix(); cam.position.set(...p); cam.lookAt(...l); cam.userData.span = 10;
  world(tt, { pov }); R.render(scene, cam);
  const c = document.createElement('canvas'); c.width = c.height = 330; const g = c.getContext('2d');
  g.drawImage(R.domElement, 0, (H - W) / 2, W, W, 0, 0, 330, 330); return THUMB[key] = c;
}
function card(t, y, img, letter, lines, active, at) {
  const a = easeOut(prog(t, at - .2, at + .25)); if (a <= 0) return;
  const x = 46, w = W - 92, h = 370;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(0, (1 - a) * 40);
  ctx.fillStyle = 'rgba(12,13,16,.92)'; ctx.beginPath(); ctx.roundRect(x, y, w, h, 34); ctx.fill();
  ctx.lineWidth = active ? 8 : 3; ctx.strokeStyle = active ? '#e3262b' : 'rgba(255,255,255,.18)'; ctx.stroke();
  ctx.save(); ctx.beginPath(); ctx.roundRect(x + 20, y + 20, 330, 330, 22); ctx.clip(); ctx.drawImage(img, x + 20, y + 20); ctx.restore();
  ctx.fillStyle = '#e3262b'; ctx.font = '900 104px Inter, sans-serif'; ctx.textBaseline = 'top'; ctx.fillText(letter, x + 390, y + 34);
  ctx.fillStyle = '#fff'; ctx.font = '800 60px Inter, sans-serif'; lines.forEach((l, i) => ctx.fillText(l, x + 390, y + 166 + i * 72));
  ctx.restore(); claim('tarjeta ' + letter, 'keep', x, y, w, h);
}
function cards(t) {
  const A = thumb('A', T.off + 4, [3, LEDGE + 2.6, TRACKZ + 14], [1, LEDGE + 3, TRACKZ], 46, null);
  const B = thumb('B', T.final + 3, [-26.6, 1.7, -2], [-30, 1.45, -2], 52, 'walk');
  const out = 1 - prog(t, T.sigueme - .1, T.sigueme + .5);
  if (out <= 0) return;
  ctx.save(); ctx.globalAlpha = out;
  ctx.fillStyle = `rgba(0,0,0,${.35 * prog(t, T.qA - .3, T.qA + .2)})`; ctx.fillRect(0, 0, W, H);
  card(t, 470, A, 'A', ['Subes', 'al tren'], t >= T.qA - .1 && t < T.qB - .1, T.qA);
  card(t, 880, B, 'B', ['Entras en', 'la fábrica'], t >= T.qB - .1, T.qB);
  ctx.restore();
}

// ---------- frame ----------
const UP = V(0, 1, 0);
function draw(frame) {
  const t = frame / FPS; LAYOUT = [];
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
  const shot = shotAt(t), c = shot.f(t);
    if (c.cards) { cards(-1); }                // make sure the two stills exist before this frame's world is set
  // handheld: a slow drift (more when it is you holding the camera), a step bob when you walk
  const hand = c.pov ? 1.8 : 1, k = 50 / c.fov;
  cam.fov = c.fov; cam.updateProjectionMatrix(); cam.position.set(...c.p);
  if (c.pov === 'walk') cam.position.y += Math.sin(t * 7.4) * .025;
  cam.lookAt(...c.l); cam.rotateY((vnoise(t * .5, 1) - .5) * .02 * hand / k); cam.rotateX((vnoise(t * .5, 7) - .5) * .016 * hand / k); cam.rotateZ((vnoise(t * .4, 13) - .5) * .008 * hand);
  cam.userData.span = clamp(V(...c.p).distanceTo(V(...c.l)) * .35, 8, 40) * (c.fov < 20 ? .5 : 1);
  world(t, c);
  if (c.phone) {
    R.render(scene, cam); ctx.filter = 'blur(16px) brightness(.45)'; ctx.drawImage(R.domElement, 0, 0); ctx.filter = 'none';
    paintPhone(t); const buzz = t > T.movil && t < T.movil + 1.5 && Math.floor(t * 5) % 2 ? Math.sin(t * 95) * .004 : 0;
    PH.position.set(buzz, -.005 + (vnoise(t * .5, 3) - .5) * .006, 0); pLight.intensity = .12;
    const bg = scene.background; R.setClearColor(0x000000, 0); R.render(pScene, pCam); ctx.drawImage(R.domElement, 0, 0);
    claim('móvil', 'keep', 270, 540, 540, 1000);
  } else {
    R.render(scene, cam); ctx.drawImage(R.domElement, 0, 0);
    claimObj('cara', dbl.userData.P.head); if (c.pov === 'booth') claimObj('reloj', BOOTH.userData.clock);
  }
  if (c.pov === 'booth' && !c.phone && c.l[2] < -5) glassDrops(t);
  lens(t, frame);
  if (c.cards) cards(t);
  if (t > DUR - 1.3) { ctx.fillStyle = `rgba(0,0,0,${prog(t, DUR - 1.3, DUR - .2)})`; ctx.fillRect(0, 0, W, H); }
  captions(t);
  window.LAYOUT = LAYOUT;
}
window.draw = draw; window.FRAMES = FRAMES; window.FPS = FPS;
window.CUES = SHOTS.slice(1).map(s => s.from);
EVENTS.push([1.1, 'thunder'], [T.ati + .3, 'thunder'], [T.suena, 'whistle']);
for (let x = 0; x < 36; x++) EVENTS.push([lightsOff(x * 2, FWIN.n), x % 6 ? '' : 'clunk']);
EVENTS.push([T.todas, 'clunk'], [TB, 'brake'], [T.abre, 'cardoor'], [DBL.out + .3, 'steps'], [T.gira, 'sting'], [T.ati, 'hit']);
EVENTS.push([T.enciende + .6, 'click'], [T.otra1, 'click'], [T.otra2, 'click'], [T.todasV - .2, 'clickall']);
EVENTS.push([T.movil, 'buzz'], [T.toca, 'msg'], [T.baja, 'msg'], [T.puerta + .5, 'creak'], [T.final + .9, 'hit'], [T.off, 'end'], [T.puertaTren, 'click'], [T.lleva, 'hit'], [T.que, 'sting'], [T.qA, 'msg'], [T.qB, 'msg']);
