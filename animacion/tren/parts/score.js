
// ---------- score (Web Audio, written for this film) ----------
// A minor, no melody: a low bowed drone that changes chord on every cut, a clock tick on
// every beat (the clock is the film's engine: 3:16, 3:17), rain all the way through, and the
// world's own sounds (train, whistle, crossing bell, brakes, steps, phone). Tempo map: each
// section between cuts gets a whole number of beats near 60 BPM, so every cut is a downbeat.
const SEGS = [0, ...window.CUES, DUR];
const BEATS = [];
SEGS.slice(0, -1).forEach((a, i) => { const d = SEGS[i + 1] - a, n = Math.max(1, Math.round(d / 1.0));
  for (let k = 0; k < n; k++) BEATS.push({ t: a + k * d / n, seg: i, k, n, len: d / n }); });
window.SCORE = ac => {
  const r = rng(317), SR = ac.sampleRate;
  const master = ac.createGain(); master.gain.value = .6; master.connect(ac.destination);
  const ir = ac.createBuffer(2, SR * 3.2, SR);
  for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = (r() * 2 - 1) * Math.pow(1 - i / d.length, 2.6); }
  const verb = ac.createConvolver(); verb.buffer = ir; const wet = ac.createGain(); wet.gain.value = .38; verb.connect(wet); wet.connect(master);
  const dry = ac.createGain(); dry.connect(master); dry.connect(verb);
  const nb = ac.createBuffer(1, SR * 4, SR), nd = nb.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = r() * 2 - 1;
  const fq = m => 440 * Math.pow(2, (m - 69) / 12);
  function tone(type, f, t, dur, v, { a = .005, dest = dry, f2 = null, filt = null, hold = 0 } = {}) {
    const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t);
    if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur * .6);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); if (hold) g.gain.setValueAtTime(v, t + a + hold);
    g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    let node = o; if (filt) { const bq = ac.createBiquadFilter(); bq.type = 'lowpass'; bq.frequency.value = filt; o.connect(bq); node = bq; }
    node.connect(g); g.connect(dest); o.start(t); o.stop(t + dur + .05);
  }
  function noise(t, dur, v, type = 'bandpass', f = 2000, q = 1, { a = .003, f2 = null, hold = 0, dest = dry } = {}) {
    const s = ac.createBufferSource(), bq = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = nb; s.loop = true;
    bq.type = type; bq.frequency.setValueAtTime(f, t); if (f2) bq.frequency.exponentialRampToValueAtTime(f2, t + dur); bq.Q.value = q;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); if (hold) g.gain.setValueAtTime(v, t + a + hold);
    g.gain.exponentialRampToValueAtTime(.0001, t + dur);
    s.connect(bq); bq.connect(g); g.connect(dest); s.start(t, r() * 3); s.stop(t + dur + .05);
  }
  // rain: a constant bed (two bands) the whole film
  noise(0, DUR, .05, 'lowpass', 1400, .4, { a: .8, hold: DUR - 2 }); noise(0, DUR, .025, 'highpass', 5000, .3, { a: .8, hold: DUR - 2 });
  // drone: one chord per section, slow swell, overlapping into the next
  const CH = [[45, 52, 57, 60], [41, 48, 53, 57], [38, 45, 50, 53], [40, 47, 52, 56], [45, 52, 57, 60], [41, 48, 53, 56], [44, 51, 56, 59]];
  const inPhone = t => t >= T.movil - .1;
  SEGS.slice(0, -1).forEach((a, i) => {
    const d = SEGS[i + 1] - a; if (a >= T.off) return;
    const ch = CH[i % CH.length], v = (a > T.suena ? .03 : .022) * (inPhone(a) ? .6 : 1);
    ch.forEach((m, j) => [-.003, .003].forEach(dt => tone(j === 0 ? 'sawtooth' : 'triangle', fq(m) * (1 + dt), a, d + 1.2, v * (j ? .6 : .8), { a: .25, filt: j === 0 ? 450 : 900, hold: Math.max(0, d - .3) })));
  });
  // the clock: tick on every beat (tock on the off-beat once the whistle has sounded)
  BEATS.forEach(B => {
    if (B.t >= T.off) return;
    const v = (B.t > T.suena ? .11 : .08) * (B.k === 0 ? 1.5 : 1);
    noise(B.t, .035, v, 'bandpass', 3800, 3); tone('sine', 1900, B.t, .03, v * .25);
    if (B.t > T.suena && B.len > .7) noise(B.t + B.len / 2, .03, v * .55, 'bandpass', 2600, 3);
    if (B.k === 0 && B.seg > 0) { tone('sine', 98, B.t, .9, .1, { a: .01, f2: 62 }); noise(B.t, .08, .14, 'bandpass', 1100, 1.2); }       // a soft low pulse on each cut
  });
  // train passing (dark), then arriving and braking
  const rumble = (t0, t1, v, fin = 1.5) => { noise(t0, t1 - t0 + fin, v, 'lowpass', 220, .8, { a: 1.2, hold: t1 - t0 - 1 }); };
  rumble(.6, T.nunca + 8, .22, 3);
  BEATS.filter(B => B.t > 1.2 && B.t < T.nunca + 8).forEach(B => [0, .5].forEach(h => { const t = B.t + h * B.len; noise(t, .05, .09, 'bandpass', 900, 2); }));
  rumble(TE - 1, TS, .26, 2);
  BEATS.filter(B => B.t > TE && B.t < TB).forEach(B => [0, .5].forEach(h => noise(B.t + h * B.len, .05, .09, 'bandpass', 900, 2)));
  for (let t = TB + .3; t < TS; ) { const spd = Math.max(.15, (TS - t) / (TS - TB)); noise(t, .05, .08, 'bandpass', 900, 2); t += .5 / spd; }
  // crossing bell from the whistle on, quieter under the phone, gone at the door
  for (let t = T.suena + .3, k = 0; t < T.puerta - .1; t += 1 / 2.4, k++) { const v = inPhone(t) ? .012 : .03; tone('triangle', k % 2 ? 1320 : 1180, t, .35, v); tone('sine', 2650, t, .12, v * .3); }
  const SFX = {
    thunder: t => { noise(t, 4, .3, 'lowpass', 220, .6, { a: .08 }); noise(t + .05, 1.6, .18, 'lowpass', 900, .5, { a: .02 }); },
    whistle: t => { [[0, 1.5], [1.7, 1.1]].forEach(([d, len]) => { [fq(69), fq(73), fq(76)].forEach(f => tone('sawtooth', f, t + d, len, .03, { a: .08, filt: 1800, hold: len - .4 })); noise(t + d, len, .03, 'bandpass', 1400, 2, { a: .1, hold: len - .5 }); }); },
    clunk: t => { tone('sine', 90, t, .25, .2, { f2: 50 }); noise(t, .06, .15, 'bandpass', 1500, 1.5); },
    brake: t => { tone('sawtooth', 2900, t, TS - t + .4, .025, { a: .3, f2: 2300, filt: 4500, hold: TS - t - .6 }); tone('sawtooth', 3350, t + .2, TS - t, .018, { a: .3, filt: 5000, hold: TS - t - .8 }); noise(t, TS - t + .5, .06, 'highpass', 3000, .7, { a: .2, hold: TS - t - .4 }); },
    cardoor: t => { noise(t, .12, .2, 'bandpass', 700, 1.2); tone('sine', 120, t + .45, .2, .2, { f2: 70 }); noise(t + .45, .08, .18, 'bandpass', 500, 1); },
    steps: t => { for (let s = t; s < DBL.door; s += .48) noise(s, .09, .09, 'bandpass', 380 + r() * 120, 1.5); },
    sting: t => { tone('sawtooth', fq(41), t, 2.5, .05, { a: .6, filt: 500 }); tone('triangle', fq(65), t, 2.5, .025, { a: .8 }); tone('triangle', fq(66), t, 2.5, .022, { a: .8 }); },
    hit: t => { tone('sine', 90, t, 2.2, .1, { a: .12, f2: 50 }); noise(t, 1.6, .07, 'lowpass', 500, .7, { a: .1 }); tone('sawtooth', fq(53), t, 2, .03, { filt: 900 }); tone('sawtooth', fq(54), t, 2, .03, { filt: 900 }); },
    click: t => { noise(t, .03, .16, 'bandpass', 2400, 3); tone('sine', 180, t, .2, .09, { f2: 120 }); },
    clickall: t => { for (let k = 0; k < 8; k++) noise(t + k * .045, .03, .1, 'bandpass', 2000 + k * 120, 3); tone('triangle', fq(57), t, 2.5, .03, { a: .4 }); },
    buzz: t => { for (let k = 0; k < 3; k++) tone('square', 160, t + k * .5, .3, .045, { filt: 400, hold: .2 }); },
    msg: t => { tone('sine', 1480, t, .18, .05); tone('sine', 1980, t + .08, .2, .04); },
    creak: t => { const o = ac.createOscillator(), lfo = ac.createOscillator(), lg = ac.createGain(), g = ac.createGain(); o.type = 'sawtooth'; o.frequency.value = 70; lfo.frequency.value = 17; lg.gain.value = 25;
      lfo.connect(lg); lg.connect(o.frequency); const bq = ac.createBiquadFilter(); bq.type = 'bandpass'; bq.frequency.value = 520; bq.Q.value = 3; o.connect(bq); bq.connect(g); g.connect(dry);
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.045, t + .5); g.gain.exponentialRampToValueAtTime(.0001, t + 1.6); o.start(t); lfo.start(t); o.stop(t + 1.7); lfo.stop(t + 1.7); },
    end: t => { tone('sine', 50, t, 1.4, .12, { f2: 36 }); },
  };
  EVENTS.forEach(([t, name]) => SFX[name] && SFX[name](t));
  master.gain.setValueAtTime(.6, DUR - 1); master.gain.linearRampToValueAtTime(0, DUR);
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
