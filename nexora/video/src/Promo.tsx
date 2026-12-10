import React from 'react';
/* eslint-disable @typescript-eslint/no-explicit-any */
import { AbsoluteFill, Audio, Easing, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import manifest from '../public/gen/manifest.json';
import { BODY, C, GRAD, HEAD } from './theme';
import { COPY, Lang } from './copy';

// ---------- helpers ----------
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

const useSpring = (delay = 0, damping = 14, mass = 0.6) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping, mass, stiffness: 120 } });
};

export const GradText: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <span style={{ background: GRAD, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', ...style }}>{children}</span>
);

// Scene wrapper: soft zoom/blur in, quick lift/fade out.
const Scene: React.FC<{ dur: number; children: React.ReactNode }> = ({ dur, children }) => {
  const f = useCurrentFrame();
  const inP = interpolate(f, [0, 12], [0, 1], { ...clamp, easing: ease });
  const outP = interpolate(f, [dur - 10, dur], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  return (
    <AbsoluteFill
      style={{
        opacity: inP * (1 - outP),
        transform: `scale(${1.06 - 0.06 * inP + 0.04 * outP}) translateY(${-60 * outP}px)`,
        filter: `blur(${(1 - inP) * 12 + outP * 10}px)`,
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

// Big headline with word-by-word rise.
export const Headline: React.FC<{ text: string; delay?: number; size?: number; grad?: boolean; style?: React.CSSProperties }> = ({ text, delay = 0, size = 96, grad, style }) => {
  const f = useCurrentFrame();
  const words = text.split(' ');
  return (
    <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: size, lineHeight: 1.05, letterSpacing: -2, color: C.white, textAlign: 'center', ...style }}>
      {words.map((w, i) => {
        const p = interpolate(f, [delay + i * 3, delay + i * 3 + 14], [0, 1], { ...clamp, easing: ease });
        return (
          <span key={i} style={{ display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 50}px)`, marginRight: '0.25em' }}>
            {grad ? <GradText>{w}</GradText> : w}
          </span>
        );
      })}
    </div>
  );
};

export const Glass: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div
    style={{
      background: 'linear-gradient(160deg, rgba(30,41,82,.78), rgba(17,24,39,.86))',
      border: '2px solid rgba(165,180,252,.22)',
      borderRadius: 40,
      boxShadow: '0 40px 120px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,255,255,.06)',
      ...style,
    }}
  >
    {children}
  </div>
);

// ---------- background ----------
export const Background: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  return (
    <AbsoluteFill style={{ background: C.deep, overflow: 'hidden' }}>
      <div style={{ position: 'absolute', width: 1300, height: 1300, borderRadius: '50%', left: -420 + Math.sin(t * 0.6) * 120, top: -300 + Math.cos(t * 0.5) * 140, background: `radial-gradient(circle, ${C.violet}55, transparent 62%)`, filter: 'blur(40px)' }} />
      <div style={{ position: 'absolute', width: 1200, height: 1200, borderRadius: '50%', right: -460 + Math.cos(t * 0.7) * 120, bottom: -260 + Math.sin(t * 0.55) * 160, background: `radial-gradient(circle, ${C.cyan}40, transparent 62%)`, filter: 'blur(40px)' }} />
      {/* perspective grid */}
      <div
        style={{
          position: 'absolute', inset: -400,
          backgroundImage: 'linear-gradient(rgba(165,180,252,.07) 2px, transparent 2px), linear-gradient(90deg, rgba(165,180,252,.07) 2px, transparent 2px)',
          backgroundSize: '90px 90px',
          backgroundPosition: `0 ${(f * 1.2) % 90}px`,
          transform: 'perspective(900px) rotateX(58deg) translateY(520px)',
          maskImage: 'linear-gradient(to top, black, transparent 70%)',
          WebkitMaskImage: 'linear-gradient(to top, black, transparent 70%)',
        }}
      />
      {/* drifting particles */}
      {Array.from({ length: 26 }).map((_, i) => {
        const x = (i * 197) % 1080;
        const y = (1920 + ((i * 331) % 1920) - f * (0.8 + (i % 5) * 0.35)) % 1920;
        return <div key={i} style={{ position: 'absolute', left: x, top: y, width: 4 + (i % 3) * 3, height: 4 + (i % 3) * 3, borderRadius: 99, background: i % 2 ? C.cyan : C.lavender, opacity: 0.25 + (i % 4) * 0.1 }} />;
      })}
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.55))' }} />
    </AbsoluteFill>
  );
};

// ---------- logo ----------
export const NLogo: React.FC<{ size: number; draw: number; glow?: number }> = ({ size, draw, glow = 0 }) => {
  const len = 95;
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" style={{ filter: `drop-shadow(0 0 ${30 * glow}px ${C.cyan}aa)` }}>
      <defs>
        <linearGradient id="ng" x1="0" y1="1" x2="1" y2="0">
          <stop offset="0" stopColor={C.violet} />
          <stop offset="1" stopColor={C.cyan} />
        </linearGradient>
      </defs>
      <rect width="64" height="64" rx="16" fill={C.navy} />
      <rect x="1" y="1" width="62" height="62" rx="15" fill="none" stroke={C.lavender} strokeOpacity=".25" strokeWidth="2" />
      <path d="M19 46V18l26 28V18" fill="none" stroke="url(#ng)" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} />
      <circle cx="45" cy="18" r={5.5 * Math.min(1, Math.max(0, (draw - 0.85) * 6.6))} fill={C.cyan} />
      <circle cx="45" cy="18" r={2.2 * Math.min(1, Math.max(0, (draw - 0.85) * 6.6))} fill={C.white} />
    </svg>
  );
};

// ---------- scenes ----------
const S1Hook: React.FC<{ t: (typeof COPY)[Lang] }> = ({ t }) => {
  const f = useCurrentFrame();
  const positions = [
    [90, 330, -6], [560, 470, 5], [130, 1290, 4], [520, 1420, -5], [70, 1560, -3], [600, 1180, 6],
  ];
  const shake = f > 55 ? Math.sin(f * 2.2) * 6 : 0;
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      {t.chats.map((c, i) => {
        const p = interpolate(f, [6 + i * 6, 16 + i * 6], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
        const [x, y, r] = positions[i];
        return (
          <div key={i} style={{ position: 'absolute', left: x + shake * (i % 2 ? 1 : -1), top: y, transform: `scale(${p}) rotate(${r}deg)`, opacity: p }}>
            <div style={{ position: 'relative', background: '#1F2937', border: '2px solid rgba(255,255,255,.08)', color: C.white, fontFamily: BODY, fontSize: 36, padding: '22px 30px', borderRadius: 30, boxShadow: '0 20px 50px rgba(0,0,0,.45)' }}>
              {c}
              <div style={{ position: 'absolute', top: -16, right: -16, width: 44, height: 44, borderRadius: 99, background: C.red, color: 'white', fontSize: 24, fontWeight: 800, display: 'grid', placeItems: 'center', fontFamily: BODY }}>{i + 1}</div>
            </div>
          </div>
        );
      })}
      <div style={{ padding: '0 70px' }}>
        <Headline text={t.hook[0]} delay={4} size={78} style={{ color: C.lavender, fontWeight: 500, letterSpacing: -1 }} />
        <Headline text={t.hook[1]} delay={12} size={112} grad />
      </div>
    </AbsoluteFill>
  );
};

const S2Pains: React.FC<{ t: (typeof COPY)[Lang] }> = ({ t }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 40, alignItems: 'center' }}>
      {t.pains.map((p, i) => {
        const a = interpolate(f, [i * 10, i * 10 + 12], [0, 1], { ...clamp, easing: ease });
        const strike = interpolate(f, [i * 10 + 14, i * 10 + 24], [0, 1], { ...clamp, easing: ease });
        return (
          <div key={i} style={{ position: 'relative', opacity: a, transform: `translateX(${(1 - a) * (i % 2 ? 200 : -200)}px)`, fontFamily: HEAD, fontWeight: 700, fontSize: 104, color: interpolate(strike, [0, 1], [1, 0.4]) > 0.5 ? C.white : C.muted, letterSpacing: -2 }}>
            <span style={{ opacity: 1 - strike * 0.55 }}>{p}</span>
            <div style={{ position: 'absolute', left: -20, right: -20, top: '54%', height: 12, borderRadius: 8, background: C.red, transformOrigin: 'left', transform: `scaleX(${strike}) rotate(-2deg)`, boxShadow: `0 0 30px ${C.red}` }} />
          </div>
        );
      })}
    </div>
  );
};

const S3Reveal: React.FC<{ t: (typeof COPY)[Lang] }> = ({ t }) => {
  const f = useCurrentFrame();
  const draw = interpolate(f, [4, 34], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const pop = useSpring(0, 11);
  const ring = interpolate(f, [30, 60], [0, 1], clamp);
  const title = interpolate(f, [26, 42], [0, 1], { ...clamp, easing: ease });
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ position: 'relative', transform: `scale(${0.6 + 0.4 * pop})` }}>
        <div style={{ position: 'absolute', inset: -60, borderRadius: 120, border: `4px solid ${C.cyan}`, opacity: (1 - ring) * 0.8, transform: `scale(${0.8 + ring * 0.8})` }} />
        <NLogo size={330} draw={draw} glow={draw} />
      </div>
      <div style={{ marginTop: 70, opacity: title, transform: `translateY(${(1 - title) * 30}px)`, textAlign: 'center' }}>
        <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 120, letterSpacing: 8, color: C.white }}>
          NEXORA <GradText>AI</GradText>
        </div>
        <div style={{ fontFamily: HEAD, fontSize: 52, color: C.lavender, marginTop: 20, letterSpacing: 2 }}>{t.reveal}</div>
      </div>
    </div>
  );
};

const ICONS = ['✦', '◎', '◆', '✉', '♢', '▮'];
const S4Modules: React.FC<{ t: (typeof COPY)[Lang] }> = ({ t }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 60 }}>
      <Headline text={t.modulesTitle} size={92} />
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 30, width: 920 }}>
        {t.modules.map((m, i) => {
          const p = interpolate(f, [10 + i * 5, 24 + i * 5], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
          const hl = interpolate(f, [60 + i * 4, 66 + i * 4, 76 + i * 4], [0, 1, 0], clamp);
          return (
            <Glass key={i} style={{ padding: '36px 34px', opacity: p, transform: `translateY(${(1 - p) * 80}px) scale(${0.85 + 0.15 * p})`, borderColor: hl > 0.05 ? `rgba(34,211,238,${0.3 + hl * 0.7})` : undefined, boxShadow: `0 30px 80px rgba(0,0,0,.5), 0 0 ${60 * hl}px ${C.cyan}66` }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ width: 76, height: 76, borderRadius: 22, background: GRAD, display: 'grid', placeItems: 'center', fontSize: 38, color: C.white }}>{ICONS[i]}</div>
                <div style={{ fontFamily: HEAD, fontSize: 40, color: C.lavender, opacity: 0.7 }}>0{i + 1}</div>
              </div>
              <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 44, color: C.white, marginTop: 26, lineHeight: 1.1 }}>{m}</div>
            </Glass>
          );
        })}
      </div>
    </div>
  );
};

const S5Leads: React.FC<{ t: (typeof COPY)[Lang] }> = ({ t }) => {
  const f = useCurrentFrame();
  const won = interpolate(f, [78, 88], [0, 1], { ...clamp, easing: ease });
  const cx = interpolate(f, [40, 72], [980, 610], { ...clamp, easing: ease });
  const cy = interpolate(f, [40, 72], [1500, 1004], { ...clamp, easing: ease });
  const click = interpolate(f, [72, 76, 82], [1, 0.8, 1], clamp);
  const statusColor = [C.amber, C.cyan, C.lavender];
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <Headline text={t.leadsTitle} size={84} style={{ position: 'absolute', top: 420, padding: '0 80px' }} />
      <Glass style={{ width: 960, padding: 34, marginTop: 160 }}>
        <div style={{ display: 'flex', gap: 14, marginBottom: 24 }}>
          {[C.red, C.amber, C.green].map((c) => <div key={c} style={{ width: 20, height: 20, borderRadius: 99, background: c, opacity: 0.8 }} />)}
          <div style={{ marginLeft: 16, fontFamily: BODY, fontSize: 26, color: C.muted }}>03 · Lead Tracker</div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1.3fr 1fr 1fr', fontFamily: BODY, fontSize: 26, color: C.muted, padding: '0 20px 16px', textTransform: 'uppercase', letterSpacing: 2 }}>
          {t.leadCols.map((c) => <div key={c}>{c}</div>)}
        </div>
        {t.leads.map((row, i) => {
          const p = interpolate(f, [8 + i * 7, 20 + i * 7], [0, 1], { ...clamp, easing: ease });
          const overdue = i === 0;
          const pulse = overdue ? 0.5 + 0.5 * Math.sin(f / 4) : 0;
          const isWon = overdue && won > 0.5;
          return (
            <div key={i} style={{ display: 'grid', gridTemplateColumns: '1.3fr 1fr 1fr', alignItems: 'center', fontFamily: BODY, fontSize: 36, color: C.white, padding: '28px 20px', borderRadius: 22, marginTop: 10, opacity: p, transform: `translateX(${(1 - p) * -120}px)`, background: overdue ? (isWon ? `rgba(52,211,153,${0.18 * won})` : `rgba(248,113,113,${0.1 + 0.12 * pulse})`) : 'rgba(255,255,255,.03)', border: `2px solid ${overdue ? (isWon ? C.green : `rgba(248,113,113,${0.4 + 0.4 * pulse})`) : 'transparent'}` }}>
              <div style={{ fontWeight: 600 }}>{row[0]}</div>
              <div>
                <span style={{ padding: '8px 18px', borderRadius: 99, fontSize: 28, fontWeight: 600, background: isWon ? `${C.green}33` : `${statusColor[i]}26`, color: isWon ? C.green : statusColor[i] }}>{isWon ? t.won : row[1]}</span>
              </div>
              <div style={{ color: overdue ? (isWon ? C.green : C.red) : C.lavender, fontWeight: overdue ? 700 : 400 }}>{isWon ? '—' : row[2]}</div>
            </div>
          );
        })}
      </Glass>
      {/* cursor */}
      <svg width="64" height="64" viewBox="0 0 24 24" style={{ position: 'absolute', left: cx, top: cy, transform: `scale(${click})`, opacity: interpolate(f, [36, 44], [0, 1], clamp), filter: 'drop-shadow(0 6px 10px rgba(0,0,0,.5))' }}>
        <path d="M4 2l16 9-7 2-3 7z" fill={C.white} stroke={C.navy} strokeWidth="1.2" />
      </svg>
      {won > 0 && (
        <div style={{ position: 'absolute', left: 560, top: 960, width: 160, height: 160, borderRadius: 99, border: `4px solid ${C.green}`, opacity: 1 - won, transform: `scale(${0.3 + won})` }} />
      )}
    </AbsoluteFill>
  );
};

const S6Dash: React.FC<{ t: (typeof COPY)[Lang] }> = ({ t }) => {
  const f = useCurrentFrame();
  const count = (to: number, d: number) => Math.round(to * interpolate(f, [d, d + 30], [0, 1], { ...clamp, easing: ease }));
  const vals = [count(18, 10), count(4, 14), count(22, 18)];
  const bars = [35, 55, 48, 92];
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <Headline text={t.dashTitle} size={84} style={{ position: 'absolute', top: 360, padding: '0 80px' }} />
      <div style={{ display: 'flex', flexDirection: 'column', gap: 30, width: 960, marginTop: 200 }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 24 }}>
          {t.kpis.map((k, i) => {
            const p = interpolate(f, [4 + i * 5, 16 + i * 5], [0, 1], { ...clamp, easing: ease });
            return (
              <Glass key={k} style={{ padding: '30px 26px', opacity: p, transform: `translateY(${(1 - p) * 50}px)`, borderRadius: 30 }}>
                <div style={{ fontFamily: BODY, fontSize: 24, color: C.muted, textTransform: 'uppercase', letterSpacing: 1.5 }}>{k}</div>
                <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 86, marginTop: 6 }}>
                  <GradText>{vals[i]}{i === 2 ? '%' : ''}</GradText>
                </div>
              </Glass>
            );
          })}
        </div>
        <Glass style={{ padding: '40px 46px 30px' }}>
          <div style={{ display: 'flex', alignItems: 'flex-end', gap: 50, height: 420, borderBottom: '2px solid rgba(165,180,252,.2)' }}>
            {bars.map((b, i) => {
              const g = interpolate(f, [18 + i * 6, 44 + i * 6], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.3)) });
              return <div key={i} style={{ flex: 1, height: `${b * g}%`, borderRadius: '20px 20px 6px 6px', background: i === 3 ? GRAD : 'linear-gradient(180deg, rgba(165,180,252,.55), rgba(99,102,241,.35))', boxShadow: i === 3 ? `0 0 50px ${C.cyan}77` : 'none' }} />;
            })}
          </div>
          <div style={{ display: 'flex', gap: 50, marginTop: 16 }}>
            {t.weeks.map((w) => <div key={w} style={{ flex: 1, textAlign: 'center', fontFamily: BODY, fontSize: 28, color: C.muted }}>{w}</div>)}
          </div>
        </Glass>
        <div style={{ fontFamily: BODY, fontSize: 26, color: C.muted, textAlign: 'center', opacity: interpolate(f, [30, 40], [0, 0.9], clamp) }}>* {t.example}</div>
      </div>
    </AbsoluteFill>
  );
};

const S7Prompts: React.FC<{ t: (typeof COPY)[Lang] }> = ({ t }) => {
  const f = useCurrentFrame();
  const chars = Math.floor(interpolate(f, [12, 58], [0, t.prompt.length], clamp));
  const caret = Math.floor(f / 8) % 2 === 0;
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 60, width: 960 }}>
      <Headline text={t.promptsTitle} size={104} grad />
      <Glass style={{ width: '100%', padding: 44 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 26 }}>
          <div style={{ fontFamily: HEAD, fontSize: 30, color: C.white, background: GRAD, padding: '8px 20px', borderRadius: 14 }}>P02</div>
          <div style={{ fontFamily: BODY, fontSize: 28, color: C.muted }}>AI Content Studio</div>
        </div>
        <div style={{ fontFamily: BODY, fontSize: 42, lineHeight: 1.45, color: C.white, minHeight: 250 }}>
          {t.prompt.slice(0, chars)}
          <span style={{ display: 'inline-block', width: 4, height: 46, background: C.cyan, marginLeft: 4, verticalAlign: 'middle', opacity: caret ? 1 : 0 }} />
        </div>
      </Glass>
    </div>
  );
};

const S8Cta: React.FC<{ t: (typeof COPY)[Lang] }> = ({ t }) => {
  const f = useCurrentFrame();
  const pop = useSpring(18, 10);
  const pulse = 1 + 0.035 * Math.sin(f / 5);
  const logo = useSpring(0, 13);
  const shine = interpolate(f, [30, 70], [-120, 220], clamp);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center' }}>
      <div style={{ transform: `scale(${logo})` }}>
        <NLogo size={200} draw={1} glow={0.6} />
      </div>
      <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 66, letterSpacing: 6, color: C.white, marginTop: 30, opacity: logo }}>
        NEXORA <GradText>AI</GradText>
      </div>
      <Headline text="Work smarter." delay={6} size={116} style={{ marginTop: 70 }} />
      <Headline text="Grow faster." delay={12} size={116} grad />
      <div style={{ marginTop: 90, transform: `scale(${pop * pulse})`, position: 'relative', overflow: 'hidden', borderRadius: 999, background: GRAD, padding: '40px 90px', boxShadow: `0 30px 90px ${C.violet}88, 0 0 60px ${C.cyan}55` }}>
        <div style={{ fontFamily: HEAD, fontWeight: 700, fontSize: 64, color: C.white }}>{t.cta1} 👇</div>
        <div style={{ fontFamily: BODY, fontWeight: 600, fontSize: 36, color: C.white, opacity: 0.9, marginTop: 6 }}>{t.cta2}</div>
        <div style={{ position: 'absolute', top: 0, bottom: 0, width: 120, left: `${shine}%`, background: 'linear-gradient(100deg, transparent, rgba(255,255,255,.45), transparent)', transform: 'skewX(-20deg)' }} />
      </div>
      <div style={{ marginTop: 60, fontFamily: BODY, fontSize: 38, color: C.lavender, opacity: interpolate(f, [30, 42], [0, 1], clamp) }}>
        {t.price} · {t.langs}
      </div>
    </div>
  );
};

// ---------- timeline ----------
export const SCENES = [
  { C: S1Hook, d: 90 },
  { C: S2Pains, d: 72 },
  { C: S3Reveal, d: 75 },
  { C: S4Modules, d: 105 },
  { C: S5Leads, d: 120 },
  { C: S6Dash, d: 105 },
  { C: S7Prompts, d: 78 },
  { C: S8Cta, d: 105 },
];
export const TOTAL = SCENES.reduce((a, s) => a + s.d, 0);
type PM = { scenes: { audio: string; lead: number; frames: number }[]; total: number; music: string };
export const promoMeta = (lang: Lang): PM => (manifest as any)[lang === 'es' ? 'NexoraPromoES' : 'NexoraPromoEN'];

// Extra sound effects inside each promo scene (frame offsets match the animations above).
const PROMO_SFX: [number, string, number][][] = [
  [[0, 'impact', 0.7], ...[0, 1, 2, 3, 4, 5].map((i) => [10 + i * 6, 'pop', 0.4] as [number, string, number])],
  [[14, 'click', 0.5], [24, 'click', 0.5], [34, 'click', 0.5]],
  [[20, 'impact', 0.6], [34, 'ding', 0.35]],
  [0, 1, 2, 3, 4, 5].map((i) => [12 + i * 5, 'pop', 0.4] as [number, string, number]),
  [[8, 'pop', 0.35], [15, 'pop', 0.35], [22, 'pop', 0.35], [72, 'click', 0.7], [78, 'ding', 0.35]],
  [[4, 'pop', 0.4], [9, 'pop', 0.4], [14, 'pop', 0.4], [20, 'whoosh', 0.25]],
  [[12, 'typing', 0.35], [40, 'typing', 0.35]],
  [[18, 'ding', 0.45]],
];

export const Promo: React.FC<{ lang: Lang }> = ({ lang }) => {
  const t = COPY[lang];
  const f = useCurrentFrame();
  const pm = promoMeta(lang);
  let from = 0;
  return (
    <AbsoluteFill style={{ fontFamily: BODY }}>
      <Background />
      <Audio src={staticFile(pm.music)} volume={(fr) => interpolate(fr, [pm.total - 60, pm.total - 30], [0.16, 0.3], clamp)} />
      {SCENES.map(({ C: Comp }, i) => {
        const meta = pm.scenes[i];
        const d = meta.frames;
        const start = from;
        from += d;
        return (
          <Sequence key={i} from={start} durationInFrames={d}>
            <Scene dur={d}>
              <Comp t={t} />
            </Scene>
            <Sequence from={meta.lead}>
              <Audio src={staticFile(meta.audio)} />
            </Sequence>
            {i > 0 && (
              <Sequence durationInFrames={30}><Audio src={staticFile('sfx/whoosh.wav')} volume={0.35} /></Sequence>
            )}
            {PROMO_SFX[i].map(([at, name, vol], k) => (
              <Sequence key={k} from={at} durationInFrames={45}><Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} /></Sequence>
            ))}
          </Sequence>
        );
      })}
      {/* progress bar */}
      <div style={{ position: 'absolute', left: 0, bottom: 0, height: 8, width: `${(f / pm.total) * 100}%`, background: GRAD }} />
    </AbsoluteFill>
  );
};
