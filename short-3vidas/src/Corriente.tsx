import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {loadFont as loadAnton} from '@remotion/google-fonts/Anton';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {WORDS, KEY} from './words';

const {fontFamily: ANTON} = loadAnton();
const {fontFamily: INTER} = loadInter('normal', {weights: ['700', '900']});

const YEL = '#FFD21F';
const RED = '#FF2A2A';
const GREEN = '#2BE07A';

// Tiempos clave (segundos), sacados de la voz
const T = {
  situacion: 4.1,
  tira: 8.8,
  quiz: 10.35,
  optA: 11.44,
  optB: 14.64,
  optC: 17.12,
  eligen: 19.6,
  aMal: 20.72,
  explica: 23.08,
  olimpico: 27.4,
  estrecho: 29.49,
  paralelo: 30.68,
  bBien: 31.44,
  flota: 34.52,
  remate: 38.3,
  cansa: 40.0,
};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.45, 0, 0.25, 1);

const useSec = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return f / fps;
};

// Posición del nadador según el tiempo (escena vista desde arriba)
const swimmerPos = (s: number): [number, number] => {
  const key: [number, number, number][] = [
    // t, x, y
    [0, 540, 1150],
    [3.9, 540, 860],
    [4.1, 540, 1180],
    [8.8, 540, 1180],
    [10.2, 540, 980],
    [19.5, 540, 900],
    [23, 540, 720],
    [29.5, 540, 700],
    [32.4, 830, 700],
    [34.4, 830, 1160],
    [34.6, 540, 760],
    [41.4, 540, 740],
  ];
  for (let i = 0; i < key.length - 1; i++) {
    const [t0, x0, y0] = key[i];
    const [t1, x1, y1] = key[i + 1];
    if (s >= t0 && s <= t1) {
      const p = ease((s - t0) / Math.max(t1 - t0, 0.001));
      return [x0 + (x1 - x0) * p, y0 + (y1 - y0) * p];
    }
  }
  const last = key[key.length - 1];
  return [last[1], last[2]];
};

const Beach: React.FC = () => {
  const s = useSec();
  const ripOn = interpolate(s, [0, 0.4, 3.9, 4.1, T.tira - 0.2, T.tira + 0.4], [1, 1, 1, 0, 0, 1], clamp);
  const ripLabel = interpolate(s, [T.explica + 0.6, T.explica + 1.1, T.flota, T.flota + 0.3], [0, 1, 1, 0], clamp);
  const narrow = interpolate(s, [T.estrecho, T.estrecho + 0.4, T.flota, T.flota + 0.3], [0, 1, 1, 0], clamp);
  const pathShow = interpolate(s, [T.paralelo, T.paralelo + 0.4, T.flota, T.flota + 0.3], [0, 1, 1, 0], clamp);
  const [sx, sy] = swimmerPos(s);
  const stroke = Math.sin(s * 9);
  const danger = s > T.tira && s < T.paralelo + 1.5;
  const shoreY = 1240;
  const waveOff = (s * 60) % 120;

  // flechas de la corriente subiendo
  const arrows = Array.from({length: 7}, (_, i) => {
    const y = shoreY - 40 - (((i * 110 + s * 260) % 720));
    return y;
  });

  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute'}}>
      <defs>
        <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#06233d" />
          <stop offset="0.6" stopColor="#0b4f7a" />
          <stop offset="1" stopColor="#1690b5" />
        </linearGradient>
        <linearGradient id="rip" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#03111f" stopOpacity="0.1" />
          <stop offset="0.5" stopColor="#041a2c" stopOpacity="0.85" />
          <stop offset="1" stopColor="#3b6a6a" stopOpacity="0.9" />
        </linearGradient>
        <linearGradient id="sand" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f2d38b" />
          <stop offset="1" stopColor="#d9a95a" />
        </linearGradient>
      </defs>
      <rect x={0} y={0} width={1080} height={1920} fill="url(#sea)" />
      {/* olas rompiendo a los lados (no en el canal) */}
      {[0, 1, 2, 3, 4].map((i) => {
        const y = shoreY - 80 - ((i * 120 + waveOff) % 600);
        const op = interpolate(y, [shoreY - 700, shoreY - 300, shoreY - 60], [0, 0.7, 0.9]);
        return (
          <g key={i} opacity={op}>
            <path d={`M -20 ${y} Q 120 ${y - 18} 260 ${y} T 450 ${y}`} stroke="white" strokeWidth={10} fill="none" strokeLinecap="round" opacity={1 - ripOn * 0.0} />
            <path d={`M 630 ${y} Q 770 ${y - 18} 900 ${y} T 1100 ${y}`} stroke="white" strokeWidth={10} fill="none" strokeLinecap="round" />
            <path d={`M 450 ${y} L 630 ${y}`} stroke="white" strokeWidth={10} strokeLinecap="round" opacity={1 - ripOn} />
          </g>
        );
      })}
      {/* canal de la corriente */}
      <g opacity={ripOn}>
        <path d={`M 455 ${shoreY} C 470 1000 430 760 480 520 L 600 520 C 650 760 610 1000 625 ${shoreY} Z`} fill="url(#rip)" />
        {arrows.map((y, i) => (
          <path key={i} d={`M 540 ${y} l -34 40 M 540 ${y} l 34 40 M 540 ${y} L 540 ${y + 70}`} stroke={danger ? RED : '#9fd8ff'} strokeWidth={9} strokeLinecap="round" fill="none" opacity={interpolate(y, [520, 620, shoreY - 80, shoreY], [0, 0.9, 0.9, 0], clamp)} />
        ))}
      </g>
      {/* etiqueta de corriente */}
      <g opacity={ripLabel}>
        <rect x={340} y={430} width={400} height={74} rx={14} fill={RED} />
        <text x={540} y={482} textAnchor="middle" fontFamily={ANTON} fontSize={44} fill="white">CORRIENTE DE RESACA</text>
      </g>
      {/* "es estrecho": medida del ancho */}
      <g opacity={narrow}>
        <path d={`M 455 1010 L 625 1010 M 455 985 L 455 1035 M 625 985 L 625 1035`} stroke={YEL} strokeWidth={8} />
        <text x={540} y={1080} textAnchor="middle" fontFamily={ANTON} fontSize={44} fill={YEL}>ESTRECHA</text>
      </g>
      {/* camino de escape */}
      <g opacity={pathShow}>
        <path d={`M 560 700 L 830 700 L 830 1150`} stroke={GREEN} strokeWidth={10} strokeDasharray="22 18" fill="none" strokeDashoffset={-s * 80} />
        <path d={`M 830 1170 l -26 -40 M 830 1170 l 26 -40`} stroke={GREEN} strokeWidth={10} strokeLinecap="round" />
      </g>
      {/* arena */}
      <path d={`M 0 ${shoreY} Q 270 ${shoreY - 25 + Math.sin(s * 2) * 8} 540 ${shoreY} T 1080 ${shoreY} L 1080 1920 L 0 1920 Z`} fill="url(#sand)" />
      <path d={`M 0 ${shoreY} Q 270 ${shoreY - 25 + Math.sin(s * 2) * 8} 540 ${shoreY} T 1080 ${shoreY}`} stroke="white" strokeWidth={14} fill="none" opacity={0.85} />
      {/* sombrilla */}
      <g transform={`translate(190 ${shoreY + 170})`}>
        <circle r={90} fill={RED} />
        <path d="M -90 0 A 90 90 0 0 1 0 -90 L 0 0 Z M 0 90 A 90 90 0 0 1 -90 0 L 0 0 Z" fill="white" opacity={0.9} />
        <circle r={10} fill="#333" />
      </g>
      {/* nadador visto desde arriba */}
      <g transform={`translate(${sx} ${sy})`}>
        <circle r={70 + 8 * Math.sin(s * 4)} fill="white" opacity={0.18} />
        <path d={`M -34 0 Q -60 ${-30 * stroke} -78 ${-10 + 25 * stroke}`} stroke="#ffcf9e" strokeWidth={14} strokeLinecap="round" fill="none" />
        <path d={`M 34 0 Q 60 ${30 * stroke} 78 ${-10 - 25 * stroke}`} stroke="#ffcf9e" strokeWidth={14} strokeLinecap="round" fill="none" />
        <ellipse rx={36} ry={30} fill={YEL} stroke="#222" strokeWidth={4} />
        <circle cy={18} r={22} fill="#ffcf9e" stroke="#222" strokeWidth={4} />
        <path d="M -20 10 Q 0 -6 20 10" fill="#3a2a1a" />
      </g>
    </svg>
  );
};

const Hearts: React.FC = () => {
  const s = useSec();
  const {fps} = useVideoConfig();
  const f = useCurrentFrame();
  const lost = s >= T.aMal;
  const shake = lost && s < T.aMal + 0.5 ? Math.sin(s * 80) * 12 : 0;
  const breakP = spring({frame: f - Math.round(T.aMal * fps), fps, config: {damping: 12}});
  return (
    <div style={{position: 'absolute', top: 120, width: '100%', display: 'flex', justifyContent: 'center', gap: 26}}>
      {[0, 1, 2].map((i) => {
        const isLost = i === 2 && lost;
        return (
          <div key={i} style={{fontSize: 92, transform: `translateX(${i === 2 ? shake : 0}px) scale(${isLost ? 1 - 0.25 * breakP : 1})`, filter: isLost ? 'grayscale(1) brightness(0.5)' : 'drop-shadow(0 6px 0 #00000066)'}}>
            <svg width={100} height={90} viewBox="0 0 100 90">
              <path d="M50 85 L10 45 A22 22 0 0 1 50 15 A22 22 0 0 1 90 45 Z" fill={isLost ? '#555' : RED} stroke="#1a0000" strokeWidth={6} />
              {isLost && <path d="M50 18 L42 40 L56 52 L46 80" stroke="#111" strokeWidth={7} fill="none" />}
            </svg>
          </div>
        );
      })}
    </div>
  );
};

const Hook: React.FC = () => {
  const s = useSec();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p2 = spring({frame: f - Math.round(2.7 * fps), fps, config: {damping: 10}});
  const op = interpolate(s, [3.7, 4.1], [1, 0], clamp);
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 300, opacity: op}}>
      <div style={{fontFamily: ANTON, fontSize: 100, color: 'white', textAlign: 'center', lineHeight: 1.05, textShadow: '0 8px 0 #000a', padding: '0 60px'}}>
        CUANTO MÁS NADAS HACIA LA ORILLA…
      </div>
      <div style={{fontFamily: ANTON, fontSize: 150, color: RED, textAlign: 'center', marginTop: 24, transform: `scale(${p2})`, textShadow: '0 10px 0 #000'}}>
        MÁS TE ALEJAS
      </div>
    </AbsoluteFill>
  );
};

const Option: React.FC<{letter: string; title: string; sub: string; at: number; state: 'neutral' | 'bad' | 'good'}> = ({letter, title, sub, at, state}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - Math.round(at * fps), fps, config: {damping: 13}});
  const border = state === 'bad' ? RED : state === 'good' ? GREEN : letter === 'A' && false ? YEL : '#ffffff55';
  const bg = state === 'bad' ? '#5a0a0acc' : state === 'good' ? '#0b4d2bcc' : '#0d0d12dd';
  return (
    <div style={{opacity: p, transform: `translateX(${(1 - p) * -120}px)`, display: 'flex', alignItems: 'center', gap: 26, background: bg, border: `6px solid ${border}`, borderRadius: 22, padding: '18px 28px', width: 880, boxShadow: state === 'good' ? `0 0 40px ${GREEN}` : 'none'}}>
      <div style={{width: 84, height: 84, borderRadius: 14, background: state === 'neutral' ? 'white' : border, color: state === 'neutral' ? '#111' : 'white', fontFamily: ANTON, fontSize: 62, display: 'grid', placeItems: 'center'}}>{letter}</div>
      <div style={{flex: 1}}>
        <div style={{fontFamily: ANTON, fontSize: 54, color: 'white', lineHeight: 1}}>{title}</div>
        <div style={{fontFamily: INTER, fontWeight: 700, fontSize: 30, color: '#ffffffbb', marginTop: 6}}>{sub}</div>
      </div>
      <div style={{fontFamily: ANTON, fontSize: 80, color: border}}>{state === 'bad' ? '✕' : state === 'good' ? '✓' : ''}</div>
    </div>
  );
};

const Quiz: React.FC = () => {
  const s = useSec();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inP = spring({frame: f - Math.round(T.quiz * fps), fps, config: {damping: 11}});
  const hide = interpolate(s, [T.explica - 0.2, T.explica + 0.2, T.paralelo + 0.4, T.paralelo + 0.8, T.flota - 0.2, T.flota], [1, 0, 0, 0, 0, 0], clamp);
  const timer = interpolate(s, [T.optC + 0.6, T.eligen], [1, 0], clamp);
  const showTimer = s > T.optC && s < T.eligen + 0.3;
  const aState = s >= T.aMal ? 'bad' : 'neutral';
  const bState = s >= T.bBien ? 'good' : 'neutral';
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 270, opacity: hide, background: `rgba(0,0,0,${0.35 * hide})`}}>
      <div style={{fontFamily: ANTON, fontSize: 150, color: 'white', transform: `scale(${inP})`, textShadow: '0 10px 0 #000', marginBottom: 24}}>
        ¿QUÉ <span style={{color: RED}}>HACES</span>?
      </div>
      <div style={{display: 'flex', flexDirection: 'column', gap: 22}}>
        <Option letter="A" title="NADAR HACIA LA ORILLA" sub="con todas tus fuerzas" at={T.optA} state={aState} />
        <Option letter="B" title="NADAR EN PARALELO" sub="a la playa" at={T.optB} state={bState} />
        <Option letter="C" title="HUNDIRTE Y ESPERAR" sub="a que pase" at={T.optC} state="neutral" />
      </div>
      {showTimer && (
        <div style={{marginTop: 30, width: 880, height: 22, borderRadius: 11, background: '#ffffff33', overflow: 'hidden'}}>
          <div style={{width: `${timer * 100}%`, height: '100%', background: timer < 0.3 ? RED : YEL}} />
        </div>
      )}
    </AbsoluteFill>
  );
};

const Energy: React.FC = () => {
  const s = useSec();
  const show = interpolate(s, [T.eligen + 1.5, T.eligen + 1.8, T.explica, T.explica + 0.3], [0, 1, 1, 0], clamp);
  const lvl = interpolate(s, [T.eligen + 1.6, T.explica - 0.1], [1, 0.06], clamp);
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1300, opacity: show}}>
      <div style={{fontFamily: ANTON, fontSize: 48, color: 'white', marginBottom: 10, textShadow: '0 4px 0 #000'}}>ENERGÍA</div>
      <div style={{height: 50, border: '6px solid white', borderRadius: 14, overflow: 'hidden', background: '#0008'}}>
        <div style={{width: `${lvl * 100}%`, height: '100%', background: lvl < 0.3 ? RED : GREEN}} />
      </div>
    </div>
  );
};

const Olympic: React.FC = () => {
  const s = useSec();
  const op = interpolate(s, [T.olimpico, T.olimpico + 0.3, T.estrecho, T.estrecho + 0.3], [0, 1, 1, 0], clamp);
  const sc = interpolate(s, [T.olimpico, T.olimpico + 0.3], [0.6, 1], clamp);
  return (
    <div style={{position: 'absolute', top: 1270, width: '100%', display: 'flex', justifyContent: 'center', opacity: op, transform: `scale(${sc})`}}>
      <div style={{background: '#000c', border: `6px solid ${YEL}`, borderRadius: 24, padding: '24px 40px', textAlign: 'center'}}>
        <div style={{fontFamily: ANTON, fontSize: 76, color: YEL, lineHeight: 1}}>HASTA 2,4 m/s</div>
        <div style={{fontFamily: ANTON, fontSize: 52, color: 'white', marginTop: 8}}>MÁS RÁPIDO QUE UN NADADOR OLÍMPICO</div>
      </div>
    </div>
  );
};

const Answer: React.FC = () => {
  const s = useSec();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - Math.round(T.bBien * fps), fps, config: {damping: 11}});
  const op = interpolate(s, [T.flota - 0.2, T.flota], [1, 0], clamp);
  if (s < T.bBien) return null;
  return (
    <div style={{position: 'absolute', top: 270, width: '100%', display: 'flex', justifyContent: 'center', opacity: op, transform: `scale(${p})`}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 22, background: '#0b4d2bee', border: `6px solid ${GREEN}`, borderRadius: 22, padding: '18px 34px', boxShadow: `0 0 40px ${GREEN}`}}>
        <div style={{width: 84, height: 84, borderRadius: 14, background: GREEN, color: 'white', fontFamily: ANTON, fontSize: 62, display: 'grid', placeItems: 'center'}}>B</div>
        <div style={{fontFamily: ANTON, fontSize: 60, color: 'white'}}>NADAR EN PARALELO ✓</div>
      </div>
    </div>
  );
};

const FloatTips: React.FC = () => {
  const s = useSec();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const op = interpolate(s, [T.flota, T.flota + 0.2, T.remate - 0.3, T.remate], [0, 1, 1, 0], clamp);
  const items: [string, string, number][] = [
    ['FLOTA', '🛟', 35.56],
    ['LEVANTA UN BRAZO', '✋', 36.24],
    ['PIDE AYUDA', '📣', 37.2],
  ];
  return (
    <AbsoluteFill style={{background: `rgba(0,0,0,${0.55 * op})`, opacity: op, alignItems: 'center', justifyContent: 'center', gap: 34}}>
      <div style={{fontFamily: ANTON, fontSize: 84, color: 'white', marginBottom: 10}}>¿Y SI NO PUEDES?</div>
      {items.map(([t, icon, at]) => {
        const p = spring({frame: f - Math.round(at * fps), fps, config: {damping: 12}});
        return (
          <div key={t} style={{transform: `scale(${p})`, display: 'flex', alignItems: 'center', gap: 24, background: YEL, borderRadius: 24, padding: '18px 40px', width: 760}}>
            <span style={{fontSize: 80}}>{icon}</span>
            <span style={{fontFamily: ANTON, fontSize: 70, color: '#111'}}>{t}</span>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const Ending: React.FC = () => {
  const s = useSec();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const op = interpolate(s, [T.remate - 0.15, T.remate + 0.1], [0, 1], clamp);
  const p1 = spring({frame: f - Math.round(38.4 * fps), fps, config: {damping: 14}});
  const p2 = spring({frame: f - Math.round(T.cansa * fps), fps, config: {damping: 9}});
  return (
    <AbsoluteFill style={{background: '#000', opacity: op, alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: ANTON, fontSize: 120, color: 'white', opacity: p1, textAlign: 'center', lineHeight: 1.05}}>EL MAR<br />NO TE HUNDE.</div>
      <div style={{fontFamily: ANTON, fontSize: 190, color: RED, marginTop: 30, transform: `scale(${p2})`}}>TE CANSA.</div>
    </AbsoluteFill>
  );
};

const Captions: React.FC = () => {
  const s = useSec();
  // grupos de 3 palabras
  const groups: (typeof WORDS)[] = [];
  for (let i = 0; i < WORDS.length; i += 3) groups.push(WORDS.slice(i, i + 3));
  const g = groups.find((gr, i) => {
    const start = gr[0][1] - 0.05;
    const next = groups[i + 1];
    const end = Math.min(gr[gr.length - 1][2] + 0.35, next ? next[0][1] - 0.05 : 99);
    return s >= start && s < end;
  });
  // No mostrar subtítulos encima del gancho, el quiz o los textos grandes
  const hidden = s < 4.0 || (s > T.quiz && s < T.eligen - 0.05) || s > T.flota - 0.05;
  if (!g || hidden) return null;
  return (
    <div style={{position: 'absolute', top: 1480, width: '100%', display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: 22, padding: '0 50px'}}>
      {g.map(([w, a]) => {
        const active = s >= a - 0.03;
        const key = KEY.has(w);
        return (
          <span key={w + a} style={{fontFamily: ANTON, fontSize: 96, color: key ? YEL : 'white', opacity: active ? 1 : 0.55, transform: `scale(${active ? 1 : 0.92})`, WebkitTextStroke: '6px black', paintOrder: 'stroke fill', textShadow: '0 8px 0 #000'}}>
            {w.replace(/[.,:…]$/, '').toUpperCase()}
          </span>
        );
      })}
    </div>
  );
};

const Vignette: React.FC = () => {
  const s = useSec();
  const pulse = s > T.tira && s < T.explica ? 0.35 + 0.25 * Math.sin(s * 6) : 0.15;
  return <AbsoluteFill style={{background: `radial-gradient(ellipse at center, transparent 45%, rgba(160,0,0,${pulse}) 100%)`}} />;
};

const Camera: React.FC<{children: React.ReactNode}> = ({children}) => {
  const s = useSec();
  const zoom = interpolate(s, [0, 3.9, 4.1, 8.8, 10, 23, 25, 29.5, 34.5], [1.35, 1.15, 1.25, 1.3, 1.08, 1.05, 1.0, 1.0, 1.02], clamp);
  const shake = (s > T.tira && s < T.tira + 0.6) || (s > T.aMal && s < T.aMal + 0.4) ? Math.sin(s * 70) * 10 : 0;
  return <AbsoluteFill style={{transform: `scale(${zoom}) translate(${shake}px, ${shake * 0.6}px)`, transformOrigin: '50% 55%'}}>{children}</AbsoluteFill>;
};

export const Corriente: React.FC = () => {
  const {fps} = useVideoConfig();
  const at = (sec: number) => Math.round(sec * fps);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Camera>
        <Beach />
      </Camera>
      <Vignette />
      <Hook />
      <Quiz />
      <Energy />
      <Olympic />
      <Answer />
      <Captions />
      <FloatTips />
      <Hearts />
      <div style={{position: 'absolute', top: 1000, width: '100%', textAlign: 'center', fontFamily: INTER, fontWeight: 900, fontSize: 40, color: '#ffffff30'}}>@3vidas</div>
      <Ending />

      <Audio src={staticFile('voz.mp3')} />
      <Audio src={staticFile('mar.wav')} volume={0.35} />
      <Audio src={staticFile('tension.wav')} volume={(f) => interpolate(f / fps, [0, 8, 9, 37, 38.3, 39], [0.15, 0.15, 0.4, 0.4, 0, 0], clamp)} />
      <Sequence from={0}><Audio src={staticFile('golpe.wav')} volume={0.8} /></Sequence>
      <Sequence from={at(2.7)}><Audio src={staticFile('golpe.wav')} volume={0.9} /></Sequence>
      <Sequence from={at(T.tira)}><Audio src={staticFile('whoosh.wav')} volume={0.8} /></Sequence>
      <Sequence from={at(T.quiz)}><Audio src={staticFile('golpe.wav')} volume={0.6} /></Sequence>
      <Sequence from={at(T.optA)}><Audio src={staticFile('pop.wav')} /></Sequence>
      <Sequence from={at(T.optB)}><Audio src={staticFile('pop.wav')} /></Sequence>
      <Sequence from={at(T.optC)}><Audio src={staticFile('pop.wav')} /></Sequence>
      <Sequence from={at(T.aMal)}><Audio src={staticFile('error.wav')} volume={0.8} /></Sequence>
      <Sequence from={at(T.bBien)}><Audio src={staticFile('correcto.wav')} volume={0.7} /></Sequence>
      <Sequence from={at(T.remate)}><Audio src={staticFile('golpe.wav')} volume={0.9} /></Sequence>
      <Sequence from={at(T.cansa)}><Audio src={staticFile('golpe.wav')} volume={1} /></Sequence>
    </AbsoluteFill>
  );
};
