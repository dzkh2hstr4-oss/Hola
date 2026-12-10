import React from 'react';
import { AbsoluteFill, Audio, Easing, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { BODY, C, GRAD, HEAD } from './theme';
import { Background, GradText, Glass, Headline, NLogo, clamp, ease } from './Promo';
import videos from '../content/videos.json';
import manifest from '../public/gen/manifest.json';

/* eslint-disable @typescript-eslint/no-explicit-any */
type Scene = { type: string; say: string; [k: string]: any };
type Meta = { audio: string; voiceFrames: number; lead: number; frames: number };

const rise = (f: number, d: number, len = 14) => interpolate(f, [d, d + len], [0, 1], { ...clamp, easing: ease });
const pop = (f: number, d: number, len = 12) => interpolate(f, [d, d + len], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.7)) });

// ---------- shared pieces ----------
const Pill: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color = C.cyan }) => (
  <div style={{ display: 'inline-block', padding: '12px 26px', borderRadius: 999, border: `2px solid ${color}66`, background: `${color}1f`, color, fontFamily: BODY, fontWeight: 700, fontSize: 32, letterSpacing: 2, textTransform: 'uppercase' }}>{children}</div>
);

const Example: React.FC = () => (
  <div style={{ fontFamily: BODY, fontSize: 24, color: C.muted, textAlign: 'center', marginTop: 18 }}>* Datos de ejemplo ficticios</div>
);

// Word-by-word captions, timed across the voice-over (weighted by word length).
const Captions: React.FC<{ text: string; start: number; frames: number }> = ({ text, start, frames }) => {
  const f = useCurrentFrame() - start;
  const words = text.replace(/[«»]/g, '').split(/\s+/).filter(Boolean);
  const weights = words.map((w) => w.length + 2);
  const total = weights.reduce((a, b) => a + b, 0);
  let acc = 0;
  const starts = weights.map((w) => { const s = (acc / total) * frames; acc += w; return s; });
  let cur = starts.findIndex((s, i) => f >= s && (i === starts.length - 1 || f < starts[i + 1]));
  if (f < 0) cur = 0;
  if (f >= frames) cur = words.length - 1;
  const CH = 4;
  const chunk = Math.floor(cur / CH);
  const shown = words.slice(chunk * CH, chunk * CH + CH);
  const chunkStart = starts[chunk * CH] ?? 0;
  const p = interpolate(f - chunkStart, [0, 5], [0.85, 1], clamp);
  return (
    <div style={{ position: 'absolute', left: 60, right: 60, top: 1290, display: 'flex', justifyContent: 'center' }}>
      <div style={{ transform: `scale(${p})`, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 64, lineHeight: 1.15, color: C.white, textShadow: '0 4px 24px rgba(0,0,0,.8)', padding: '18px 30px', borderRadius: 28, background: 'rgba(11,16,32,.55)' }}>
        {shown.map((w, i) => {
          const active = chunk * CH + i === cur;
          return (
            <span key={i} style={{ marginRight: '0.28em', color: active ? C.cyan : C.white, display: 'inline-block', transform: `translateY(${active ? -3 : 0}px)` }}>{w}</span>
          );
        })}
      </div>
    </div>
  );
};

const Stage: React.FC<{ children: React.ReactNode; top?: number }> = ({ children, top = 260 }) => (
  <div style={{ position: 'absolute', left: 60, right: 60, top, height: 980, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>{children}</div>
);

// ---------- scene types ----------
const Hook: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame: f - 2, fps, config: { damping: 9, mass: 0.6 } });
  const wob = Math.sin(f / 6) * 4;
  return (
    <Stage>
      <div style={{ fontSize: 230, transform: `scale(${sp}) rotate(${wob}deg)`, filter: `drop-shadow(0 0 60px ${C.violet}aa)` }}>{s.emoji}</div>
      <div style={{ marginTop: 40 }}>
        <Headline text={s.big} size={110} delay={6} grad />
      </div>
    </Stage>
  );
};

const BigText: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  const strike = s.bad ? rise(f, 22, 10) : 0;
  return (
    <Stage>
      <div style={{ position: 'relative' }}>
        <Headline text={s.big} size={104} delay={2} grad={!s.bad} />
        {s.bad && <div style={{ position: 'absolute', left: -20, right: -20, top: '50%', height: 12, borderRadius: 8, background: C.red, transformOrigin: 'left', transform: `scaleX(${strike}) rotate(-3deg)`, boxShadow: `0 0 30px ${C.red}` }} />}
      </div>
      {s.sub && (
        <div style={{ marginTop: 50, opacity: rise(f, 14) }}>
          <Pill color={s.bad ? C.red : C.cyan}>{s.sub}</Pill>
        </div>
      )}
    </Stage>
  );
};

const Chat: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  return (
    <Stage>
      <div style={{ marginBottom: 40, opacity: rise(f, 0) }}><Pill>{s.label}</Pill></div>
      <Glass style={{ width: 920, padding: '40px 36px', display: 'flex', flexDirection: 'column', gap: 26 }}>
        {s.msgs.map(([who, txt]: [string, string], i: number) => {
          const p = pop(f, 6 + i * 16);
          const me = who === 'me';
          const typing = f < 6 + i * 16 && f > i * 16 - 4;
          return (
            <div key={i} style={{ alignSelf: me ? 'flex-end' : 'flex-start', maxWidth: '86%' }}>
              {typing ? (
                <div style={{ display: 'flex', gap: 10, padding: '24px 30px', borderRadius: 30, background: me ? `${C.violet}55` : '#1F2937' }}>
                  {[0, 1, 2].map((d) => <div key={d} style={{ width: 16, height: 16, borderRadius: 99, background: C.white, opacity: 0.3 + 0.7 * Math.abs(Math.sin((f + d * 4) / 5)) }} />)}
                </div>
              ) : (
                <div style={{ opacity: p, transform: `scale(${0.8 + 0.2 * p})`, transformOrigin: me ? 'right bottom' : 'left bottom', fontFamily: BODY, fontSize: 40, lineHeight: 1.35, color: C.white, padding: '26px 32px', borderRadius: me ? '34px 34px 8px 34px' : '34px 34px 34px 8px', background: me ? GRAD : '#1F2937', boxShadow: me ? `0 16px 50px ${C.violet}55` : '0 16px 40px rgba(0,0,0,.4)' }}>{txt}</div>
              )}
            </div>
          );
        })}
      </Glass>
    </Stage>
  );
};

const List: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  return (
    <Stage>
      <div style={{ marginBottom: 40, opacity: rise(f, 0) }}><Pill color={s.bad ? C.red : C.cyan}>{s.title}</Pill></div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 24, width: 920 }}>
        {s.items.map((it: string, i: number) => {
          const p = rise(f, 6 + i * 9);
          return (
            <Glass key={i} style={{ display: 'flex', alignItems: 'center', gap: 28, padding: '30px 34px', borderRadius: 30, opacity: p, transform: `translateX(${(1 - p) * (i % 2 ? 140 : -140)}px)` }}>
              <div style={{ minWidth: 70, height: 70, borderRadius: 20, background: s.bad ? `${C.red}33` : GRAD, color: s.bad ? C.red : C.white, display: 'grid', placeItems: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 36 }}>{s.bad ? '!' : i + 1}</div>
              <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 42, color: C.white }}>{it}</div>
            </Glass>
          );
        })}
      </div>
    </Stage>
  );
};

const Prompt: React.FC<{ s: Scene; frames: number }> = ({ s, frames }) => {
  const f = useCurrentFrame();
  const n = Math.floor(interpolate(f, [6, Math.max(20, frames - 20)], [0, s.text.length], clamp));
  return (
    <Stage>
      <Glass style={{ width: 940, padding: 44 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 28 }}>
          <div style={{ fontFamily: HEAD, fontSize: 30, color: C.white, background: GRAD, padding: '8px 20px', borderRadius: 14 }}>PROMPT</div>
          <div style={{ fontFamily: BODY, fontSize: 28, color: C.muted }}>ChatGPT · Claude · Gemini</div>
        </div>
        <div style={{ fontFamily: BODY, fontSize: 44, lineHeight: 1.45, color: C.white, minHeight: 420 }}>
          {s.text.slice(0, n)}
          <span style={{ display: 'inline-block', width: 5, height: 48, background: C.cyan, marginLeft: 4, verticalAlign: 'middle', opacity: Math.floor(f / 8) % 2 ? 0 : 1 }} />
        </div>
      </Glass>
    </Stage>
  );
};

const Compare: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  const focusBad = s.focus === 'bad';
  const card = (title: string, body: string, good: boolean, i: number) => {
    const p = rise(f, 2 + i * 6);
    const active = good !== focusBad;
    const col = good ? C.green : C.red;
    return (
      <Glass style={{ width: 920, padding: '34px 40px', opacity: p * (active ? 1 : 0.4), transform: `translateY(${(1 - p) * 60}px) scale(${active ? 1 : 0.94})`, borderColor: active ? `${col}aa` : undefined, boxShadow: active ? `0 0 60px ${col}44, 0 30px 80px rgba(0,0,0,.5)` : undefined }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 18, marginBottom: 18 }}>
          <div style={{ width: 56, height: 56, borderRadius: 99, background: `${col}33`, color: col, display: 'grid', placeItems: 'center', fontSize: 34, fontWeight: 800, fontFamily: BODY }}>{good ? '✓' : '✕'}</div>
          <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 30, color: col, textTransform: 'uppercase', letterSpacing: 2 }}>{title}</div>
        </div>
        <div style={{ fontFamily: BODY, fontSize: 42, lineHeight: 1.35, color: C.white }}>{body}</div>
      </Glass>
    );
  };
  return (
    <Stage>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 34 }}>
        {card(s.badTitle, s.bad, false, 0)}
        {card(s.goodTitle, s.good, true, 1)}
      </div>
    </Stage>
  );
};

const Calendar: React.FC<{ s: Scene; frames: number }> = ({ s, frames }) => {
  const f = useCurrentFrame();
  const filled = s.days.filter((d: string[]) => d[1]).length;
  let k = -1;
  return (
    <Stage>
      <div style={{ marginBottom: 40 }}><Pill>Esta semana</Pill></div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 18, width: 960 }}>
        {s.days.map(([d, txt]: string[], i: number) => {
          const p = rise(f, i * 3);
          if (txt) k++;
          const fillAt = 10 + (k * (frames - 40)) / Math.max(1, filled);
          const fp = txt ? pop(f, fillAt) : 0;
          return (
            <Glass key={i} style={{ height: 520, borderRadius: 30, padding: '24px 14px', opacity: p, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20 }}>
              <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 52, color: txt ? C.white : C.muted }}>{d}</div>
              {txt && (
                <div style={{ opacity: fp, transform: `scale(${fp})`, width: '100%', flex: 1, borderRadius: 22, background: GRAD, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 12, boxShadow: `0 0 40px ${C.cyan}55` }}>
                  <div style={{ fontFamily: BODY, fontWeight: 700, fontSize: 30, color: C.white, textAlign: 'center', writingMode: 'vertical-rl', transform: 'rotate(180deg)' }}>{txt}</div>
                </div>
              )}
            </Glass>
          );
        })}
      </div>
    </Stage>
  );
};

const Formula: React.FC<{ s: Scene; frames: number }> = ({ s, frames }) => {
  const f = useCurrentFrame();
  return (
    <Stage>
      <Glass style={{ width: 940, padding: '50px 46px' }}>
        <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 64, lineHeight: 1.6, color: C.white }}>
          {s.parts.map((p: string, i: number) => {
            const blank = i % 2 === 1;
            const appear = rise(f, (i * (frames - 20)) / s.parts.length);
            if (!blank) return <span key={i} style={{ opacity: appear, marginRight: 18 }}>{p} </span>;
            return (
              <span key={i} style={{ display: 'inline-block', marginRight: 18, padding: '0 22px', borderRadius: 18, background: s.fill ? GRAD : 'rgba(165,180,252,.12)', border: s.fill ? 'none' : `3px dashed ${C.lavender}88`, color: s.fill ? C.white : C.lavender, opacity: appear, transform: `scale(${0.8 + 0.2 * appear})`, minWidth: 180, textAlign: 'center' }}>
                {s.fill ? p : '…'}
              </span>
            );
          })}
        </div>
      </Glass>
      {s.fill && <div style={{ fontFamily: BODY, fontSize: 24, color: C.muted, marginTop: 18 }}>* Ejemplo ficticio</div>}
    </Stage>
  );
};

const Table: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  const colors = [C.amber, C.cyan, C.lavender];
  return (
    <Stage>
      <Glass style={{ width: 960, padding: 34 }}>
        <div style={{ display: 'flex', gap: 14, marginBottom: 22, alignItems: 'center' }}>
          {[C.red, C.amber, C.green].map((c) => <div key={c} style={{ width: 20, height: 20, borderRadius: 99, background: c, opacity: 0.8 }} />)}
          <div style={{ marginLeft: 16, fontFamily: BODY, fontSize: 26, color: C.muted }}>Lead Tracker</div>
        </div>
        {s.rows.map((r: string[], i: number) => {
          const p = rise(f, 4 + i * 7);
          const od = r[2] === 'Vencido';
          const pulse = od ? 0.5 + 0.5 * Math.sin(f / 4) : 0;
          return (
            <div key={i} style={{ display: 'grid', gridTemplateColumns: '1.3fr 1fr 0.9fr', alignItems: 'center', fontFamily: BODY, fontSize: 36, color: C.white, padding: '28px 20px', borderRadius: 22, marginTop: 10, opacity: p, transform: `translateX(${(1 - p) * -120}px)`, background: od ? `rgba(248,113,113,${0.1 + 0.12 * pulse})` : 'rgba(255,255,255,.03)', border: `2px solid ${od ? `rgba(248,113,113,${0.4 + 0.4 * pulse})` : 'transparent'}` }}>
              <div style={{ fontWeight: 600 }}>{r[0]}</div>
              <div><span style={{ padding: '8px 18px', borderRadius: 99, fontSize: 28, fontWeight: 600, background: `${colors[i % 3]}26`, color: colors[i % 3] }}>{r[1]}</span></div>
              <div style={{ color: od ? C.red : C.lavender, fontWeight: od ? 700 : 400 }}>{r[2]}</div>
            </div>
          );
        })}
      </Glass>
      <Example />
    </Stage>
  );
};

const Kpis: React.FC<{ s: Scene; frames: number }> = ({ s, frames }) => {
  const f = useCurrentFrame();
  return (
    <Stage>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 26, width: 940 }}>
        {s.items.map(([k, v]: [string, number], i: number) => {
          const d = (i * (frames - 30)) / s.items.length;
          const p = pop(f, d);
          const val = Math.round(v * interpolate(f, [d, d + 24], [0, 1], { ...clamp, easing: ease }));
          return (
            <Glass key={i} style={{ padding: '40px 36px', opacity: p, transform: `scale(${0.85 + 0.15 * p})` }}>
              <div style={{ fontFamily: BODY, fontSize: 28, color: C.muted, textTransform: 'uppercase', letterSpacing: 2 }}>{k}</div>
              <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 120, marginTop: 8 }}><GradText>{val}</GradText></div>
            </Glass>
          );
        })}
      </div>
      <Example />
    </Stage>
  );
};

const Chart: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  return (
    <Stage>
      <Glass style={{ width: 940, padding: '44px 46px' }}>
        {s.steps.map(([k, v]: [string, number], i: number) => {
          const g = interpolate(f, [6 + i * 10, 30 + i * 10], [0, 1], { ...clamp, easing: ease });
          return (
            <div key={i} style={{ marginBottom: i < s.steps.length - 1 ? 34 : 0 }}>
              <div style={{ fontFamily: BODY, fontSize: 34, color: C.white, marginBottom: 12, fontWeight: 600 }}>{k}</div>
              <div style={{ height: 70, borderRadius: 20, background: 'rgba(165,180,252,.1)', overflow: 'hidden' }}>
                <div style={{ width: `${v * g}%`, height: '100%', borderRadius: 20, background: GRAD, boxShadow: `0 0 40px ${C.cyan}55` }} />
              </div>
            </div>
          );
        })}
      </Glass>
      <Example />
    </Stage>
  );
};

const Timeline: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  const n = s.items.length;
  return (
    <Stage>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 26, width: 940 }}>
        {s.items.map(([day, mins, what]: string[], i: number) => {
          const isNew = i === n - 1;
          const p = isNew ? rise(f, 4) : 1;
          return (
            <Glass key={i} style={{ display: 'flex', alignItems: 'center', gap: 30, padding: '32px 36px', opacity: isNew ? p : 0.55, transform: `translateY(${(1 - p) * 60}px)`, borderColor: isNew ? `${C.cyan}aa` : undefined, boxShadow: isNew ? `0 0 60px ${C.cyan}44` : undefined }}>
              <div style={{ minWidth: 170, padding: '14px 0', borderRadius: 22, background: GRAD, textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 40, color: C.white }}>{mins}</div>
              <div>
                <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 48, color: C.white }}>{day}</div>
                <div style={{ fontFamily: BODY, fontSize: 34, color: C.lavender }}>{what}</div>
              </div>
            </Glass>
          );
        })}
      </div>
    </Stage>
  );
};

const Cta: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const logo = spring({ frame: f, fps, config: { damping: 12 } });
  const btn = spring({ frame: f - 10, fps, config: { damping: 9 } });
  const pulse = 1 + 0.035 * Math.sin(f / 5);
  const shine = interpolate(f % 60, [0, 40], [-120, 220], clamp);
  return (
    <Stage>
      <div style={{ transform: `scale(${logo})` }}><NLogo size={210} draw={interpolate(f, [0, 20], [0, 1], clamp)} glow={0.7} /></div>
      <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 70, letterSpacing: 6, color: C.white, marginTop: 30 }}>NEXORA <GradText>AI</GradText></div>
      <div style={{ fontFamily: BODY, fontSize: 40, color: C.lavender, marginTop: 14, opacity: rise(f, 8) }}>Growth Kit · {s.line}</div>
      <div style={{ marginTop: 70, transform: `scale(${btn * pulse})`, position: 'relative', overflow: 'hidden', borderRadius: 999, background: GRAD, padding: '38px 90px', boxShadow: `0 30px 90px ${C.violet}88, 0 0 60px ${C.cyan}55`, textAlign: 'center' }}>
        <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 64, color: C.white }}>Demo gratis 👇</div>
        <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 34, color: C.white, opacity: 0.9, marginTop: 6 }}>Link en la bio</div>
        <div style={{ position: 'absolute', top: 0, bottom: 0, width: 120, left: `${shine}%`, background: 'linear-gradient(100deg, transparent, rgba(255,255,255,.45), transparent)', transform: 'skewX(-20deg)' }} />
      </div>
    </Stage>
  );
};

// Sound effects per scene type: [frame, file, volume]
export const Sfx: React.FC<{ at: number; name: string; vol?: number }> = ({ at, name, vol = 0.5 }) => (
  <Sequence from={Math.max(0, Math.round(at))} durationInFrames={45}>
    <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
  </Sequence>
);

const sfxFor = (s: Scene, frames: number, i: number): [number, string, number][] => {
  const out: [number, string, number][] = i === 0 ? [[0, 'impact', 0.7]] : [[0, 'whoosh', 0.35]];
  switch (s.type) {
    case 'hook': out.push([8, 'pop', 0.5]); break;
    case 'bigtext': out.push([4, 'pop', 0.4]); if (s.bad) out.push([22, 'click', 0.6]); break;
    case 'chat': s.msgs.forEach((_: unknown, k: number) => out.push([6 + k * 16, 'pop', 0.5])); break;
    case 'list': s.items.forEach((_: unknown, k: number) => out.push([6 + k * 9, 'pop', 0.4])); break;
    case 'prompt': out.push([6, 'typing', 0.35]); if (frames > 70) out.push([36, 'typing', 0.35]); break;
    case 'compare': out.push([2, 'pop', 0.4], [8, 'pop', 0.4]); break;
    case 'calendar': { const n = s.days.filter((d: string[]) => d[1]).length; for (let k = 0; k < n; k++) out.push([10 + (k * (frames - 40)) / Math.max(1, n), 'pop', 0.5]); break; }
    case 'formula': s.parts.forEach((_: unknown, k: number) => out.push([(k * (frames - 20)) / s.parts.length, 'click', 0.5])); break;
    case 'table': s.rows.forEach((_: unknown, k: number) => out.push([4 + k * 7, 'pop', 0.35])); break;
    case 'kpis': s.items.forEach((_: unknown, k: number) => out.push([(k * (frames - 30)) / s.items.length, 'pop', 0.45])); break;
    case 'chart': s.steps.forEach((_: unknown, k: number) => out.push([6 + k * 10, 'click', 0.5])); break;
    case 'timeline': out.push([4, 'pop', 0.5]); break;
    case 'cta': out.push([10, 'ding', 0.45]); break;
  }
  return out;
};

const TYPES: Record<string, React.FC<{ s: Scene; frames: number }>> = {
  hook: Hook, bigtext: BigText, chat: Chat, list: List, prompt: Prompt, compare: Compare, calendar: Calendar,
  formula: Formula, table: Table, kpis: Kpis, chart: Chart, timeline: Timeline, cta: Cta,
};

const SceneWrap: React.FC<{ dur: number; children: React.ReactNode; first: boolean }> = ({ dur, children, first }) => {
  const f = useCurrentFrame();
  const inP = first ? 1 : interpolate(f, [0, 9], [0, 1], { ...clamp, easing: ease });
  const outP = interpolate(f, [dur - 7, dur], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  return (
    <AbsoluteFill style={{ opacity: inP * (1 - outP), transform: `scale(${1.05 - 0.05 * inP}) translateY(${-50 * outP}px)`, filter: `blur(${(1 - inP) * 10 + outP * 8}px)` }}>{children}</AbsoluteFill>
  );
};

const Brand: React.FC = () => (
  <div style={{ position: 'absolute', top: 190, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '10px 22px 10px 12px', borderRadius: 999, background: 'rgba(17,24,39,.6)', border: '2px solid rgba(165,180,252,.18)' }}>
      <NLogo size={46} draw={1} />
      <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 28, letterSpacing: 4, color: C.white }}>NEXORA <GradText>AI</GradText></div>
    </div>
  </div>
);

export const Short: React.FC<{ id: string }> = ({ id }) => {
  const v = (videos as any).videos.find((x: any) => x.id === id);
  const m = (manifest as any)[id];
  const f = useCurrentFrame();
  let from = 0;
  return (
    <AbsoluteFill style={{ fontFamily: BODY }}>
      <Background />
      <Audio src={staticFile(m.music)} volume={(fr) => interpolate(fr, [m.total - 60, m.total - 30], [0.16, 0.3], clamp)} />
      <Brand />
      {v.scenes.map((s: Scene, i: number) => {
        const meta: Meta = m.scenes[i];
        const start = from;
        from += meta.frames;
        const Comp = TYPES[s.type];
        return (
          <Sequence key={i} from={start} durationInFrames={meta.frames}>
            <SceneWrap dur={meta.frames} first={i === 0}>
              <Comp s={s} frames={meta.frames} />
              <Captions text={s.say} start={meta.lead} frames={meta.voiceFrames} />
            </SceneWrap>
            <Sequence from={meta.lead}>
              <Audio src={staticFile(meta.audio)} volume={1} />
            </Sequence>
            {sfxFor(s, meta.frames, i).map(([at, name, vol], k) => <Sfx key={k} at={at} name={name} vol={vol} />)}
          </Sequence>
        );
      })}
      <div style={{ position: 'absolute', left: 0, bottom: 0, height: 8, width: `${(f / m.total) * 100}%`, background: GRAD }} />
    </AbsoluteFill>
  );
};

export const SHORTS = (videos as any).videos.map((v: any) => ({ id: v.id, total: (manifest as any)[v.id].total as number }));
