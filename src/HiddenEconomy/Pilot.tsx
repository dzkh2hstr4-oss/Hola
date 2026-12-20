import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  OffthreadVideo,
  random,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { loadFont } from "@remotion/fonts";

// THE HIDDEN ECONOMY — Piloto EP01 (cold open + ident + apertura del libro de cuentas)
// Tiempos en segundos sincronizados con la narración (timing.json del piloto).

export const PILOT_FPS = 24;
export const PILOT_SECONDS = 77.5;
export const PILOT_DURATION = Math.round(PILOT_SECONDS * PILOT_FPS);

const A = (f: string) => staticFile(`the-hidden-economy/pilot/${f}`);
const s2f = (s: number) => Math.round(s * PILOT_FPS);

const C = {
  ink: "#0E0D0B",
  vellum: "#E8DCC0",
  gold: "#C9A24A",
  red: "#8E2A1F",
  amber: "#E39B3B",
  iron: "#4A4D50",
  inkText: "#2B2118",
};

loadFont({ family: "Cinzel", url: A("Cinzel.ttf"), weight: "400 900" });
loadFont({ family: "Cormorant", url: A("CormorantGaramond.ttf"), weight: "300 700" });
loadFont({ family: "Cormorant", url: A("CormorantGaramond-Italic.ttf"), weight: "300 700", style: "italic" });
loadFont({ family: "Inter", url: A("Inter.ttf"), weight: "100 900" });

const ease = Easing.bezier(0.42, 0, 0.58, 1);
const fade = (f: number, a: number, b: number, c: number, d: number) =>
  interpolate(f, [a, b, c, d], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
const ramp = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

// ---------------------------------------------------------------- utilidades
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ mixBlendMode: "overlay", opacity: 0.22, pointerEvents: "none" }}>
      <svg width="1920" height="1080">
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 97} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="1920" height="1080" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};

const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.62 }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,${strength}) 100%)`,
      pointerEvents: "none",
    }}
  />
);

// Etalonaje común "THE": contraste suave, saturación -15 %, tono cálido en altas luces
const Graded: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ filter: "saturate(0.85) contrast(1.04) sepia(0.08) brightness(0.98)" }}>
    {children}
  </AbsoluteFill>
);

const Clip: React.FC<{ src: string; from: number; to: number; fadeIn?: number; fadeOut?: number }> = ({
  src,
  from,
  to,
  fadeIn = 0.35,
  fadeOut = 0.25,
}) => {
  const f = useCurrentFrame();
  const len = s2f(to - from);
  const o = interpolate(f, [0, s2f(fadeIn), len - s2f(fadeOut), len], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <OffthreadVideo src={A(src)} muted />
    </AbsoluteFill>
  );
};

const LowerThird: React.FC<{ text: string; inAt: number; outAt: number }> = ({ text, inAt, outAt }) => {
  const f = useCurrentFrame();
  const o = fade(f, s2f(inAt), s2f(inAt + 0.6), s2f(outAt - 0.5), s2f(outAt));
  const w = ramp(f, s2f(inAt), s2f(inAt + 0.9));
  return (
    <div style={{ position: "absolute", left: 120, bottom: 120, opacity: o }}>
      <div style={{ width: 380 * w, height: 2, background: C.gold, marginBottom: 14 }} />
      <div
        style={{
          fontFamily: "Inter",
          fontWeight: 600,
          fontSize: 30,
          letterSpacing: 8,
          color: C.vellum,
          textShadow: "0 2px 12px rgba(0,0,0,0.8)",
        }}
      >
        {text}
      </div>
    </div>
  );
};

const Parchment: React.FC<{ zoomFrom?: number; zoomTo?: number; len: number }> = ({ zoomFrom = 1.0, zoomTo = 1.04, len }) => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, len], [zoomFrom, zoomTo], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img src={A("parchment.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z})` }} />
    </AbsoluteFill>
  );
};

// Texto que "se escribe": revelado con máscara de izquierda a derecha
const Written: React.FC<{
  text: string;
  at: number;
  dur: number;
  style: React.CSSProperties;
}> = ({ text, at, dur, style }) => {
  const f = useCurrentFrame();
  const p = ramp(f, s2f(at), s2f(at + dur));
  return (
    <div
      style={{
        ...style,
        WebkitMaskImage: `linear-gradient(90deg, #000 ${p * 104 - 4}%, transparent ${p * 104}%)`,
        maskImage: `linear-gradient(90deg, #000 ${p * 104 - 4}%, transparent ${p * 104}%)`,
      }}
    >
      {text}
    </div>
  );
};

// ---------------------------------------------------------------- escenas
// 20.9–28.6 · La orden escrita
const Writ: React.FC<{ len: number }> = ({ len }) => {
  const base = 20.9;
  const line: React.CSSProperties = {
    fontFamily: "Cormorant",
    fontStyle: "italic",
    fontWeight: 600,
    fontSize: 92,
    color: C.inkText,
    lineHeight: 1.25,
  };
  return (
    <AbsoluteFill>
      <Parchment len={len} zoomFrom={1.02} zoomTo={1.08} />
      <AbsoluteFill style={{ padding: "190px 240px", display: "flex", flexDirection: "column" }}>
        <Written
          text="25 NOVEMBER 1215 · ROCHESTER"
          at={0.2}
          dur={1.0}
          style={{ fontFamily: "Inter", fontWeight: 600, fontSize: 26, letterSpacing: 8, color: C.red, marginBottom: 46 }}
        />
        <Written text="Send me forty pigs." at={21.06 - base} dur={1.4} style={line} />
        <Written text="The fattest you can find." at={23.18 - base} dur={1.6} style={line} />
        <Written text="The kind least good for eating." at={25.62 - base} dur={1.9} style={line} />
        <Written
          text="Paraphrased from King John's writ to his officials, 25 November 1215"
          at={4.0}
          dur={1.2}
          style={{ fontFamily: "Inter", fontSize: 22, color: C.iron, marginTop: 60, letterSpacing: 1 }}
        />
      </AbsoluteFill>
      <Vignette strength={0.25} />
    </AbsoluteFill>
  );
};

// 28.6–33.0 · "Not to feed his army. To burn." (fuego del campamento)
const FireShot: React.FC = () => {
  const f = useCurrentFrame();
  const burnAt = s2f(30.85 - 28.6);
  const glow = interpolate(f, [burnAt - 4, burnAt + 6, burnAt + 40], [0, 0.55, 0.3], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const flick = 0.85 + 0.15 * random(`fl${Math.floor(f / 2)}`);
  return (
    <AbsoluteFill>
      <Clip src="c4.mp4" from={28.6} to={33.0} />
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at 52% 70%, rgba(227,155,59,${glow * flick}) 0%, rgba(142,42,31,${glow * 0.5}) 35%, rgba(0,0,0,0) 70%)`,
          mixBlendMode: "screen",
        }}
      />
    </AbsoluteFill>
  );
};

// 33.0–48.0 · Corte transversal: torre, mina, puntales, fuego, derrumbe
const MineDiagram: React.FC<{ len: number }> = ({ len }) => {
  const f = useCurrentFrame();
  const t0 = 33.0;
  const T = (s: number) => s2f(s - t0);
  const impact = T(44.1);
  const tunnel = ramp(f, T(33.4), T(37.2));
  const props = [0, 1, 2, 3, 4];
  const fire = ramp(f, T(38.6), T(41.0));
  const fallen = ramp(f, impact, impact + s2f(1.6));
  const shake = f >= impact && f < impact + s2f(1.0) ? (random(`sh${f}`) - 0.5) * 26 * (1 - (f - impact) / s2f(1.0)) : 0;
  const shakeY = f >= impact && f < impact + s2f(1.0) ? (random(`sy${f}`) - 0.5) * 18 * (1 - (f - impact) / s2f(1.0)) : 0;
  const camZ = interpolate(f, [0, len], [1.0, 1.07]);
  const label = (txt: string, x: number, y: number, at: number, color = C.inkText) => (
    <g opacity={ramp(f, T(at), T(at + 0.5)) * (1 - fallen * 0.6)}>
      <text x={x} y={y} fontFamily="Inter" fontWeight={700} fontSize={24} letterSpacing={6} fill={color}>
        {txt}
      </text>
    </g>
  );
  // geometría
  const ground = 690;
  const tx = 760; // torre: x
  const tw = 520;
  const th = 420;
  const dustN = 60;
  return (
    <AbsoluteFill style={{ transform: `translate(${shake}px, ${shakeY}px) scale(${camZ})` }}>
      <Parchment len={len} zoomFrom={1.0} zoomTo={1.0} />
      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0 }}>
        <defs>
          <pattern id="soil" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
            <line x1="0" y1="0" x2="0" y2="22" stroke="#7A5A3A" strokeWidth="2" opacity="0.45" />
          </pattern>
          <pattern id="stone" width="64" height="36" patternUnits="userSpaceOnUse">
            <rect width="64" height="36" fill="none" stroke="#5A4A38" strokeWidth="1.5" opacity="0.5" />
            <line x1="32" y1="18" x2="32" y2="36" stroke="#5A4A38" strokeWidth="1.5" opacity="0.5" />
            <line x1="0" y1="18" x2="64" y2="18" stroke="#5A4A38" strokeWidth="1.5" opacity="0.5" />
          </pattern>
          <filter id="dustblur" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="14" />
          </filter>
          <radialGradient id="flame">
            <stop offset="0" stopColor="#FFE3A0" />
            <stop offset="0.4" stopColor={C.amber} />
            <stop offset="1" stopColor={C.red} stopOpacity="0" />
          </radialGradient>
        </defs>
        {/* suelo */}
        <rect x="0" y={ground} width="1920" height={1080 - ground} fill="#C9B48E" opacity="0.55" />
        <rect x="0" y={ground} width="1920" height={1080 - ground} fill="url(#soil)" />
        <line x1="0" y1={ground} x2="1920" y2={ground} stroke={C.inkText} strokeWidth="4" />
        {/* torre: cuerpo izquierdo fijo */}
        <g>
          <rect x={tx} y={ground - th} width={tw * 0.62} height={th} fill="#D9CBAE" stroke={C.inkText} strokeWidth="4" />
          <rect x={tx} y={ground - th} width={tw * 0.62} height={th} fill="url(#stone)" />
          {[0, 1, 2, 3].map((i) => (
            <rect key={i} x={tx + i * 84} y={ground - th - 40} width="52" height="40" fill="#D9CBAE" stroke={C.inkText} strokeWidth="4" />
          ))}
        </g>
        {/* esquina derecha: cae tras el impacto */}
        <g
          style={{
            transformBox: "fill-box",
            transformOrigin: "0% 100%",
            transform: `translate(${fallen * 70}px, ${fallen * 230}px) rotate(${fallen * 24}deg)`,
          }}
          opacity={1 - ramp(f, impact + s2f(0.6), impact + s2f(1.4))}
        >
          <rect x={tx + tw * 0.62} y={ground - th} width={tw * 0.38} height={th} fill="#D9CBAE" stroke={C.inkText} strokeWidth="4" />
          <rect x={tx + tw * 0.62} y={ground - th} width={tw * 0.38} height={th} fill="url(#stone)" />
          {[0, 1].map((i) => (
            <rect key={i} x={tx + tw * 0.62 + 30 + i * 84} y={ground - th - 40} width="52" height="40" fill="#D9CBAE" stroke={C.inkText} strokeWidth="4" />
          ))}
        </g>
        {/* escombros */}
        <g opacity={ramp(f, impact + s2f(0.5), impact + s2f(1.5))}>
          {Array.from({ length: 26 }).map((_, i) => {
            const rx = tx + tw * 0.6 + random(`rx${i}`) * 300;
            const hgt = 140 * (1 - Math.abs(rx - (tx + tw * 0.8)) / 220);
            const ry = ground - Math.max(10, hgt * random(`ry${i}`));
            const w = 30 + random(`rw${i}`) * 40;
            return <rect key={i} x={rx} y={ry} width={w} height={w * 0.6} fill="#D9CBAE" stroke={C.inkText} strokeWidth="3" transform={`rotate(${(random(`rr${i}`) - 0.5) * 50} ${rx} ${ry})`} />;
          })}
        </g>
        {/* túnel de mina */}
        <path
          d={`M 120 ${ground + 40} C 400 ${ground + 120}, 700 ${ground + 150}, ${tx + tw * 0.62} ${ground + 120} L ${tx + tw + 40} ${ground + 110}`}
          fill="none"
          stroke="#3A2A1C"
          strokeWidth="78"
          strokeLinecap="round"
          strokeDasharray="1600"
          strokeDashoffset={1600 * (1 - tunnel)}
          opacity="0.85"
        />
        {/* puntales */}
        {props.map((i) => {
          const x = tx + tw * 0.55 + i * 52;
          const on = ramp(f, T(36.2 + i * 0.35), T(36.6 + i * 0.35));
          return (
            <g key={i} opacity={on * (1 - fallen)}>
              <rect x={x} y={ground + 78} width="14" height="68" fill="#8B5A2B" stroke={C.inkText} strokeWidth="2" />
              <rect x={x - 12} y={ground + 74} width="38" height="8" fill="#8B5A2B" stroke={C.inkText} strokeWidth="2" />
            </g>
          );
        })}
        {/* fuego */}
        {props.map((i) => {
          const x = tx + tw * 0.55 + i * 52 + 7;
          const fl = 0.75 + 0.25 * random(`fire${i}-${Math.floor(f / 2)}`);
          const r = 46 * fire * fl * (1 - fallen);
          return <ellipse key={i} cx={x} cy={ground + 118} rx={r * 0.7} ry={r} fill="url(#flame)" />;
        })}
        {/* polvo del derrumbe */}
        <g filter="url(#dustblur)">
        {f >= impact &&
          Array.from({ length: dustN }).map((_, i) => {
            const k = (f - impact) / s2f(3.5);
            const ang = random(`a${i}`) * Math.PI - Math.PI;
            const sp = 120 + random(`s${i}`) * 380;
            const cx = tx + tw * 0.8 + Math.cos(ang) * sp * Math.min(1, k * 1.4);
            const cy = ground - 80 + Math.sin(ang) * sp * 0.6 * Math.min(1, k * 1.4) - k * 60;
            const rr = 20 + random(`r${i}`) * 60 + k * 80;
            return <circle key={i} cx={cx} cy={cy} r={rr} fill="#8C7A60" opacity={Math.max(0, 0.32 * (1 - k))} />;
          })}
        </g>
        {label("THE TOWER", tx + 20, ground - th - 70, 33.2)}
        {label("MINE", 170, ground + 160, 34.5)}
        {label("TIMBER PROPS", tx + tw * 0.4, ground + 210, 36.6)}
        {label("PIG FAT", tx + tw * 0.62, ground + 250, 39.0, C.red)}
      </svg>
      <Vignette strength={0.25} />
    </AbsoluteFill>
  );
};

// 52.7–63.2 · Libro de cuentas: tomar vs tener, y la gran pregunta
const LedgerQuestion: React.FC<{ len: number }> = ({ len }) => {
  const f = useCurrentFrame();
  const b = 52.7;
  const hand: React.CSSProperties = { fontFamily: "Cormorant", fontStyle: "italic", fontWeight: 600, fontSize: 64, color: C.inkText };
  const q = ramp(f, s2f(59.3 - b), s2f(60.3 - b));
  return (
    <AbsoluteFill>
      <Parchment len={len} zoomFrom={1.0} zoomTo={1.05} />
      <svg width="1920" height="1080" style={{ position: "absolute" }}>
        <line x1="960" y1="80" x2="960" y2="1000" stroke="#8C6A2A" strokeWidth="3" opacity="0.5" />
        {Array.from({ length: 14 }).map((_, i) => (
          <line key={i} x1="140" y1={260 + i * 56} x2="1780" y2={260 + i * 56} stroke="#8C6A2A" strokeWidth="1" opacity="0.28" />
        ))}
        <line x1="760" y1="120" x2="760" y2="1000" stroke={C.red} strokeWidth="2" opacity="0.4" />
      </svg>
      <div style={{ position: "absolute", left: 160, top: 120, fontFamily: "Cinzel", fontWeight: 700, fontSize: 40, letterSpacing: 8, color: C.red }}>
        EXPENDITURE
      </div>
      <div style={{ position: "absolute", left: 1010, top: 120, fontFamily: "Cinzel", fontWeight: 700, fontSize: 40, letterSpacing: 8, color: "#8C6A2A" }}>
        INCOME
      </div>
      <div style={{ position: "absolute", left: 160, top: 300, opacity: 1 - q * 0.75 }}>
        <Written text="To take a castle ........ ?" at={52.85 - b} dur={2.0} style={hand} />
        <div style={{ height: 40 }} />
        <Written text="To own a castle .......... ?" at={56.45 - b} dur={1.8} style={hand} />
      </div>
      <div style={{ position: "absolute", left: 1010, top: 300, opacity: 1 - q * 0.75 }}>
        <Written text="? ? ?" at={57.6 - b} dur={1.0} style={{ ...hand, color: "#8C6A2A" }} />
      </div>
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          background: `rgba(14,13,11,${q * 0.72})`,
        }}
      >
        <div
          style={{
            opacity: q,
            transform: `scale(${0.96 + 0.04 * q})`,
            textAlign: "center",
            fontFamily: "Cinzel",
            fontWeight: 800,
            fontSize: 92,
            lineHeight: 1.15,
            letterSpacing: 4,
            color: C.vellum,
            textShadow: "0 4px 30px rgba(0,0,0,0.8)",
          }}
        >
          COULD A CASTLE
          <br />
          MAKE YOU <span style={{ color: C.gold }}>RICH?</span>
        </div>
      </AbsoluteFill>
      <Vignette strength={0.25} />
    </AbsoluteFill>
  );
};

// 63.2–66.9 · Ident de marca
const Ident: React.FC = () => {
  const f = useCurrentFrame();
  const drop = interpolate(f, [0, 8], [-420, 0], { extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  const bounce = f > 8 ? Math.abs(Math.sin((f - 8) / 3)) * 30 * Math.exp(-(f - 8) / 6) : 0;
  const spin = Math.cos(interpolate(f, [0, 30], [0, Math.PI * 4], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
  const gold = ramp(f, 14, 30);
  const txt = ramp(f, 24, 40);
  const out = interpolate(f, [s2f(3.3), s2f(3.7)], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: C.ink, opacity: out, justifyContent: "center", alignItems: "center" }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 42%, rgba(227,155,59,${0.16 * gold}) 0%, rgba(0,0,0,0) 45%)` }} />
      <div style={{ position: "absolute", top: 160, transform: `translateY(${drop - bounce}px) scaleX(${Math.max(0.08, Math.abs(spin))})` }}>
        <Img
          src={A("coin.svg")}
          style={{ width: 380, height: 380, filter: `grayscale(${1 - gold}) brightness(${0.85 + 0.25 * gold})` }}
        />
      </div>
      <div style={{ position: "absolute", top: 600, textAlign: "center", opacity: txt, transform: `translateY(${(1 - txt) * 20}px)` }}>
        <div style={{ fontFamily: "Cinzel", fontWeight: 700, fontSize: 84, letterSpacing: 14, color: C.vellum }}>
          THE HIDDEN <span style={{ color: C.gold }}>ECONOMY</span>
        </div>
        <div style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: 40, color: C.vellum, opacity: 0.85, marginTop: 10 }}>
          Every era had a price.
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 66.9–77.5 · Se abre el libro: primera línea real + título del episodio
const LedgerOpen: React.FC<{ len: number }> = ({ len }) => {
  const f = useCurrentFrame();
  const b = 66.9;
  const turn = ramp(f, 0, s2f(0.8));
  const title = ramp(f, s2f(74.3 - b), s2f(75.3 - b));
  const endFade = interpolate(f, [len - s2f(0.7), len], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const hand: React.CSSProperties = { fontFamily: "Cormorant", fontStyle: "italic", fontWeight: 600, fontSize: 60, color: C.inkText };
  return (
    <AbsoluteFill style={{ background: C.ink, opacity: endFade }}>
      <AbsoluteFill style={{ perspective: 1800 }}>
        <AbsoluteFill style={{ transformOrigin: "0% 50%", transform: `rotateY(${(1 - turn) * -70}deg)`, opacity: turn }}>
          <Parchment len={len} zoomFrom={1.0} zoomTo={1.06} />
          <svg width="1920" height="1080" style={{ position: "absolute" }}>
            {Array.from({ length: 12 }).map((_, i) => (
              <line key={i} x1="140" y1={330 + i * 56} x2="1780" y2={330 + i * 56} stroke="#8C6A2A" strokeWidth="1" opacity="0.28" />
            ))}
          </svg>
          <div style={{ position: "absolute", left: 160, top: 150, fontFamily: "Cinzel", fontWeight: 700, fontSize: 40, letterSpacing: 8, color: C.red }}>
            EXPENDITURE · ROYAL CASTLES
          </div>
          <div style={{ position: "absolute", left: 160, top: 330 }}>
            <Written text="Orford Castle, Suffolk, 1165–73 .................. £1,413" at={72.5 - b} dur={2.2} style={hand} />
            <Written
              text="Source: the Pipe Rolls (royal Exchequer accounts)"
              at={73.6 - b}
              dur={1.0}
              style={{ fontFamily: "Inter", fontSize: 24, color: C.iron, marginTop: 18, letterSpacing: 1 }}
            />
          </div>
          <Vignette strength={0.25} />
        </AbsoluteFill>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `rgba(14,13,11,${title * 0.85})`, justifyContent: "center", alignItems: "center" }}>
        <div style={{ opacity: title, textAlign: "center" }}>
          <div style={{ fontFamily: "Inter", fontWeight: 600, fontSize: 26, letterSpacing: 10, color: C.gold, marginBottom: 26 }}>
            THE HIDDEN ECONOMY · EPISODE 1
          </div>
          <div style={{ fontFamily: "Cinzel", fontWeight: 800, fontSize: 76, lineHeight: 1.15, letterSpacing: 3, color: C.vellum }}>
            COULD YOU GET RICH
            <br />
            OWNING A MEDIEVAL CASTLE?
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- montaje
const Seq: React.FC<{ from: number; to: number; children: React.ReactNode }> = ({ from, to, children }) => (
  <Sequence from={s2f(from)} durationInFrames={s2f(to) - s2f(from)}>
    {children}
  </Sequence>
);

export const HiddenEconomyPilot: React.FC = () => {
  const f = useCurrentFrame();
  const open = interpolate(f, [0, s2f(1.0)], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Graded>
        <Seq from={0} to={6.8}>
          <Clip src="c1.mp4" from={0} to={6.8} fadeIn={0.1} />
          <LowerThird text="ROCHESTER · NOVEMBER 1215" inAt={1.0} outAt={6.2} />
        </Seq>
        <Seq from={6.7} to={14.75}>
          <Clip src="c2.mp4" from={6.7} to={14.75} />
        </Seq>
        <Seq from={14.65} to={21.0}>
          <Clip src="c3.mp4" from={14.65} to={21.0} />
          <LowerThird text="KING JOHN" inAt={15.2} outAt={19.8} />
        </Seq>
      </Graded>
      <Seq from={20.9} to={28.7}>
        <Writ len={s2f(28.7 - 20.9)} />
      </Seq>
      <Graded>
        <Seq from={28.6} to={33.1}>
          <FireShot />
        </Seq>
      </Graded>
      <Seq from={33.0} to={48.0}>
        <MineDiagram len={s2f(48.0 - 33.0)} />
      </Seq>
      <Graded>
        <Seq from={47.9} to={52.8}>
          <Clip src="c6.mp4" from={47.9} to={52.8} />
        </Seq>
      </Graded>
      <Seq from={52.7} to={63.25}>
        <LedgerQuestion len={s2f(63.25 - 52.7)} />
      </Seq>
      <Seq from={63.2} to={66.95}>
        <Ident />
      </Seq>
      <Seq from={66.9} to={PILOT_SECONDS}>
        <LedgerOpen len={s2f(PILOT_SECONDS - 66.9)} />
      </Seq>
      <Grain />
      <Vignette strength={0.35} />
      <AbsoluteFill style={{ background: C.ink, opacity: 1 - open, pointerEvents: "none" }} />
    </AbsoluteFill>
  );
};
