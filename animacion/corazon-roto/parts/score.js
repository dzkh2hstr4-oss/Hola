
// ---------- score (Web Audio, written for this film) ----------
// D minor, music box over a bowed pad, a heartbeat that comes and goes. Tempo map:
// each section between cuts gets a whole number of beats near 84 BPM, so every cut
// is a downbeat; each section walks to the dominant (A) and the cut arrives on the
// tonic. The break: when the heart "breaks for real" everything stops but the pad.
// The last section turns to D major (the heart is sewn back).
const SEGS = [0, ...CUTS, PULL, DUR];
const BEATS = [];
SEGS.slice(0, -1).forEach((a, i) => { const d = SEGS[i + 1] - a, n = Math.max(3, Math.round(d / (60 / 84)));
  for (let k = 0; k < n; k++) BEATS.push({ t: a + k * d / n, seg: i, k, n, len: d / n }); });
window.SCORE = ac => {
  const r = rng(99), SR = ac.sampleRate;
  const master = ac.createGain(); master.gain.value = .55; master.connect(ac.destination);
  const ir = ac.createBuffer(2, SR * 2.6, SR);
  for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = (r() * 2 - 1) * Math.pow(1 - i / d.length, 3.2); }
  const verb = ac.createConvolver(); verb.buffer = ir; const wet = ac.createGain(); wet.gain.value = .32; verb.connect(wet); wet.connect(master);
  const dry = ac.createGain(); dry.connect(master); dry.connect(verb);
  const nb = ac.createBuffer(1, SR * 2, SR), nd = nb.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = r() * 2 - 1;
  const fq = m => 440 * Math.pow(2, (m - 69) / 12);
  function tone(type, f, t, dur, v, { a = .005, dest = dry, f2 = null, filt = null } = {}) {
    const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t);
    if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur * .6);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    let node = o; if (filt) { const bq = ac.createBiquadFilter(); bq.type = 'lowpass'; bq.frequency.value = filt; o.connect(bq); node = bq; }
    node.connect(g); g.connect(dest); o.start(t); o.stop(t + dur + .05);
  }
  function noise(t, dur, v, type = 'bandpass', f = 2000, q = 1, { a = .003, f2 = null } = {}) {
    const s = ac.createBufferSource(), bq = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = nb;
    bq.type = type; bq.frequency.setValueAtTime(f, t); if (f2) bq.frequency.exponentialRampToValueAtTime(f2, t + dur); bq.Q.value = q;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    s.connect(bq); bq.connect(g); g.connect(dry); s.start(t, r() * 1.5); s.stop(t + dur + .05);
  }
  const box = (m, t, v) => { tone('sine', fq(m), t, 1.6, v); tone('sine', fq(m) * 3.01, t, .5, v * .18); tone('sine', fq(m) * 5.4, t, .18, v * .07); };
  const heartbeat = (t, v) => { tone('sine', 72, t, .22, v, { f2: 44 }); tone('sine', 64, t + .19, .2, v * .7, { f2: 40 }); };
  const CH = { Dm: [62, 65, 69, 38], Bb: [58, 62, 65, 34], F: [60, 65, 69, 41], C: [60, 64, 67, 36], Gm: [58, 62, 67, 43], A: [61, 64, 69, 33], D: [62, 66, 69, 38] };
  const PROG = [['Dm', 'Bb', 'F', 'C'], ['Dm', 'Bb', 'F', 'C'], ['Dm', 'Gm', 'Bb', 'C'], ['Dm', 'Bb', 'Gm', 'C'], ['Dm', 'Gm', 'Bb', 'F'], ['Dm', 'Bb', 'F', 'Gm'], ['Dm', 'F', 'C', 'Bb'], ['D', 'D', 'D', 'D']];
  const LAYERS = [['pad', 'box', 'bass'], ['pad', 'box', 'bass', 'heart'], ['pad', 'box', 'bass', 'heart'], ['pad', 'box', 'bass', 'heart', 'hat'],
                  ['pad', 'box', 'bass', 'heart', 'hat'], ['pad', 'box', 'bass', 'heart', 'hat'], ['pad', 'box', 'bass', 'heart'], ['pad', 'box', 'bass']];
  const inBreak = t => t >= T.rompe + .1 && t < T.sindrome - .05;
  const chordOf = B => { const bars = Math.ceil(B.n / 4), bar = Math.floor(B.k / 4);
    if (B.seg === SEGS.length - 2) return 'D'; return bar === bars - 1 && bars > 1 ? 'A' : PROG[B.seg][bar % 4]; };
  BEATS.forEach((B, i) => {
    const L = LAYERS[B.seg], ch = CH[chordOf(B)], t = B.t, nb8 = B.len / 2, onBar = B.k % 4 === 0;
    const brk = inBreak(t) || inBreak(t + B.len * .5);
    if (L.includes('pad') && onBar) {
      const dur = B.len * Math.min(4, B.n - B.k) + .5;
      ch.slice(0, 3).forEach(m => [-.004, .004].forEach(d => tone('triangle', fq(m - 12) * (1 + d), t, dur, .024, { a: .6, filt: 1100 })));
    }
    if (brk) { if (onBar || B.k === 0) tone('sine', fq(50), t, B.len * 2, .05, { a: .3 }); return; }
    if (L.includes('bass') && (onBar || B.k % 4 === 2)) tone('sine', fq(ch[3]), t, B.len * 1.8, B.k === 0 ? .1 : onBar ? .13 : .1, { a: .01 });
    if (L.includes('box')) { const tones = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24], pat = [0, 2, 1, 2, 3, 2, 1, 2];
      for (let e = 0; e < 2; e++) { const idx = pat[(B.k % 4) * 2 + e]; box(tones[idx], t + e * nb8, (e ? .045 : B.k === 0 ? .065 : .055) * (B.seg === 7 ? .8 : 1)); } }
    if (L.includes('heart') && B.k % 2 === 0 && B.k > 0) heartbeat(t, B.seg === 4 ? .5 : B.seg === 6 ? .22 : .34);
    if (L.includes('hat')) { noise(t + nb8, .05, .035, 'highpass', 7000, .7); if (B.seg === 5 && B.k % 2) noise(t, .06, .03, 'highpass', 7000, .7); }
  });
  // ECG beeps in the hospital until the heart breaks
  for (let t = CUTS[4] + .15; t < T.rompe; t += .78) tone('sine', 1046, t, .14, .07, { a: .003 });
  // sounds for every visible action
  const SFX = {
    crack: t => { noise(t, .18, .5, 'bandpass', 2600, .8); noise(t + .04, .12, .35, 'bandpass', 1400, 1.2); tone('sine', 90, t, .35, .35, { f2: 40 }); },
    split: t => { noise(t, .3, .25, 'lowpass', 900, .7); tone('triangle', 220, t, .5, .08, { f2: 110 }); },
    hum: t => { tone('sawtooth', 55, t, 4.5, .025, { a: 1.2, filt: 300 }); tone('sine', 110, t, 4.5, .02, { a: 1.2 }); },
    tick: t => noise(t, .04, .22, 'bandpass', 3500, 2),
    pin: t => { noise(t, .05, .3, 'bandpass', 4200, 3); tone('sine', 1800, t, .08, .05); },
    swell: t => { tone('triangle', fq(74), t, 1.4, .05, { a: .6 }); tone('triangle', fq(77), t, 1.4, .04, { a: .7 }); },
    sizzle: t => { for (let k = 0; k < 14; k++) noise(t + k * .045 + r() * .02, .04, .08 + r() * .08, 'highpass', 5000, 1); noise(t, .7, .07, 'highpass', 6000, .5, { a: .1 }); },
    bells: t => [74, 78, 81, 86].forEach((m, k) => box(m, t + k * .09, .05)),
    snip: t => { noise(t, .03, .4, 'bandpass', 5000, 4); noise(t + .09, .03, .35, 'bandpass', 4200, 4); },
    thud: t => tone('sine', 70, t, .45, .4, { f2: 38 }),
    plug: t => tone('sine', 520, t, .18, .18, { f2: 180 }),
    creak: t => { const o = ac.createOscillator(), lfo = ac.createOscillator(), lg = ac.createGain(), g = ac.createGain(); o.type = 'sawtooth'; o.frequency.value = 85; lfo.frequency.value = 23; lg.gain.value = 30;
      lfo.connect(lg); lg.connect(o.frequency); const bq = ac.createBiquadFilter(); bq.type = 'bandpass'; bq.frequency.value = 600; bq.Q.value = 3; o.connect(bq); bq.connect(g); g.connect(dry);
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.08, t + .2); g.gain.exponentialRampToValueAtTime(.0001, t + .9); o.start(t); lfo.start(t); o.stop(t + 1); lfo.stop(t + 1); },
    zap: t => { tone('sawtooth', 1400, t, .35, .05, { f2: 300, filt: 3000 }); noise(t, .25, .06, 'bandpass', 3000, 2); },
    alarm: t => { for (let k = 0; k < 6; k++) tone('square', k % 2 ? 880 : 988, t + k * .17, .14, .03, { filt: 2500 }); },
    pot: t => { tone('sine', 196, t, .6, .2); noise(t, .2, .2, 'bandpass', 380, 6); },
    fizz: t => { for (let k = 0; k < 18; k++) noise(t + k * .08 + r() * .03, .03, .05, 'bandpass', 3000 + r() * 4000, 3); },
    stitch: t => { noise(t, .03, .14, 'bandpass', 2800, 3); tone('sine', fq(86), t + .02, .25, .025); },
    flip: t => noise(t, .12, .12, 'bandpass', 1800, .6, { f2: 900 }),
    twinge: t => { tone('sine', fq(81), t, 1, .05); tone('sine', fq(82), t, 1, .045); },
    pan: t => noise(t, PAN + .05, .07, 'bandpass', 600, .8, { a: PAN * .75, f2: 2400 }),
  };
  EVENTS.forEach(([t, name]) => SFX[name] && SFX[name](t));
  master.gain.setValueAtTime(.55, DUR - 1.2); master.gain.linearRampToValueAtTime(0, DUR);
};

// live preview when opened directly in a browser (render.mjs loads the page with ?render)
if (!new URLSearchParams(location.search).has('render')) {
  let start = performance.now();
  const loop = () => { draw(Math.floor((performance.now() - start) / 1000 * FPS) % FRAMES); requestAnimationFrame(loop); };
  loop();
  addEventListener('click', () => { const ac = new AudioContext(); window.SCORE(ac); start = performance.now() + 50; }, { once: true });
}
</script>
</body>
</html>
