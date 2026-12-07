// "¿Por qué duele ver a tu ex con otro?" — short explainer, 1080x1920.
// Every visual is drawn here in SVG; voice lines, word timings and music live
// in public/corazon and timing.json (scripts/corazon-timing.py).
import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/fonts";
import timing from "./timing.json";

loadFont({ family: "Montserrat", url: staticFile("fonts/montserrat-900.woff2"), weight: "900" });
loadFont({ family: "Montserrat", url: staticFile("fonts/montserrat-800.woff2"), weight: "800" });
loadFont({ family: "Caveat", url: staticFile("fonts/caveat.woff2"), weight: "400" });

const FPS = 30;
const f = (s: number) => Math.round(s * FPS);
type Word = { w: string; s: number; e: number };
type Line = { file: string; start: number; dur: number; words: Word[] };
const LINES = timing.lines as Line[];
export const CORAZON_DURATION = f(timing.total);

const norm = (w: string) => w.toLowerCase().replace(/[.,!?¿¡]/g, "");
/** absolute start (s) of the n-th occurrence of `word` in line `li` */
const wt = (li: number, word: string, nth = 0) => {
  const hits = LINES[li].words.filter((w) => norm(w.w) === word);
  if (!hits[nth]) throw new Error(`palabra no encontrada: ${word} (línea ${li + 1})`);
  return hits[nth].s;
};
const lineEnd = (li: number) => LINES[li].start + LINES[li].dur;

// scene boundaries (seconds)
const B = [0, lineEnd(0) + 0.09, lineEnd(2) + 0.09, lineEnd(4) + 0.09, lineEnd(5) + 0.09, lineEnd(7) + 0.09, timing.total];

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.33, 0, 0.2, 1);
const lerp = (fr: number, a: number, b: number, from: number, to: number, e = ease) =>
  interpolate(fr, [a, b], [from, to], { ...clamp, easing: e });

const YELLOW = "#FFD23F";
const RED = "#FF3B5C";
const FONT = "Montserrat, sans-serif";

// ---------------------------------------------------------------- shapes

export const HEART =
  "M0 95 C -55 50 -105 10 -105 -35 C -105 -80 -70 -105 -38 -105 C -15 -105 0 -90 0 -72 C 0 -90 15 -105 38 -105 C 70 -105 105 -80 105 -35 C 105 10 55 50 0 95 Z";
const CRACK = "M0 -72 L-16 -42 L12 -14 L-12 16 L14 44 L-5 70 L0 95";
const CRACK_PTS = "0,-72 -16,-42 12,-14 -12,16 14,44 -5,70 0,95";

const Defs: React.FC = () => (
  <defs>
    <radialGradient id="heartG" cx="35%" cy="30%" r="75%">
      <stop offset="0%" stopColor="#FF9AAA" />
      <stop offset="45%" stopColor="#E8243F" />
      <stop offset="100%" stopColor="#7A0A1C" />
    </radialGradient>
    <radialGradient id="skinG" cx="40%" cy="35%" r="70%">
      <stop offset="0%" stopColor="#FFDCC0" />
      <stop offset="100%" stopColor="#D9956B" />
    </radialGradient>
    <radialGradient id="brainG" cx="40%" cy="35%" r="75%">
      <stop offset="0%" stopColor="#FFC4D2" />
      <stop offset="60%" stopColor="#F08FA8" />
      <stop offset="100%" stopColor="#B4506E" />
    </radialGradient>
    <radialGradient id="hotG">
      <stop offset="0%" stopColor="#FFF2A8" stopOpacity="1" />
      <stop offset="35%" stopColor="#FF4A2A" stopOpacity="0.9" />
      <stop offset="100%" stopColor="#FF0000" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="goldG">
      <stop offset="0%" stopColor="#FFF6C8" stopOpacity="1" />
      <stop offset="40%" stopColor="#FFC93A" stopOpacity="0.9" />
      <stop offset="100%" stopColor="#FF9F1A" stopOpacity="0" />
    </radialGradient>
    <linearGradient id="flameG" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stopColor="#FF3D00" />
      <stop offset="55%" stopColor="#FF9A00" />
      <stop offset="100%" stopColor="#FFE873" />
    </linearGradient>
    <linearGradient id="metalG" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stopColor="#F4F7FB" />
      <stop offset="100%" stopColor="#9AA6B8" />
    </linearGradient>
    <clipPath id="leftHalf">
      <polygon points={`-300,-300 0,-300 ${CRACK_PTS} 0,300 -300,300`} />
    </clipPath>
    <clipPath id="rightHalf">
      <polygon points={`300,-300 0,-300 ${CRACK_PTS} 0,300 300,300`} />
    </clipPath>
  </defs>
);

/** glossy 3D-looking heart, centred on (0,0), ~210 px wide at s=1 */
const Heart: React.FC<{
  x?: number;
  y?: number;
  s?: number;
  crack?: number;
  split?: number;
  gold?: number;
  gray?: number;
  glow?: string;
}> = ({ x = 0, y = 0, s = 1, crack = 0, split = 0, gold = 0, gray = 0, glow = "rgba(255,60,90,0.8)" }) => {
  const body = (
    <>
      <path d={HEART} fill="url(#heartG)" />
      <ellipse cx={-48} cy={-62} rx={30} ry={18} fill="white" opacity={0.45} transform="rotate(-30 -48 -62)" />
      <ellipse cx={-62} cy={-30} rx={8} ry={6} fill="white" opacity={0.35} />
    </>
  );
  const crackLen = 210;
  return (
    <g
      transform={`translate(${x} ${y}) scale(${s})`}
      style={{ filter: `grayscale(${gray}) drop-shadow(0 0 ${30 * (1 - gray)}px ${glow})` }}
    >
      {split > 0 ? (
        <>
          <g transform={`translate(${-split * 40} ${split * 12}) rotate(${-split * 14} 0 95)`} clipPath="url(#leftHalf)">
            {body}
          </g>
          <g transform={`translate(${split * 40} ${split * 12}) rotate(${split * 14} 0 95)`} clipPath="url(#rightHalf)">
            {body}
          </g>
        </>
      ) : (
        body
      )}
      {crack > 0 && split === 0 && (
        <path
          d={CRACK}
          fill="none"
          stroke="#2A0008"
          strokeWidth={7}
          strokeLinejoin="round"
          strokeDasharray={crackLen}
          strokeDashoffset={crackLen * (1 - crack)}
        />
      )}
      {gold > 0 && (
        <path
          d={CRACK}
          fill="none"
          stroke="#FFD34D"
          strokeWidth={9}
          strokeLinejoin="round"
          strokeDasharray={crackLen}
          strokeDashoffset={crackLen * (1 - gold)}
          style={{ filter: "drop-shadow(0 0 10px #FFC400)" }}
        />
      )}
    </g>
  );
};

/** cartoon person, head centre at (x,y). */
const Person: React.FC<{
  x: number;
  y: number;
  s?: number;
  hoodie: string;
  hair: string;
  longHair?: boolean;
  mood?: "sad" | "happy";
  lookX?: number;
  tilt?: number;
}> = ({ x, y, s = 1, hoodie, hair, longHair, mood = "happy", lookX = 0, tilt = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${tilt}) scale(${s})`}>
    {longHair && <path d="M-92 -10 Q-105 140 -60 170 L60 170 Q105 140 92 -10 Z" fill={hair} />}
    <path d="M-130 330 Q-140 150 0 130 Q140 150 130 330 Z" fill={hoodie} />
    <path d="M-130 330 Q-140 150 0 130 Q40 134 70 146 Q-60 170 -90 330 Z" fill="white" opacity={0.12} />
    <path d="M-50 140 Q0 190 50 140" fill="none" stroke="rgba(0,0,0,0.25)" strokeWidth={10} />
    <rect x={-26} y={80} width={52} height={60} rx={20} fill="#D9956B" />
    <ellipse cx={0} cy={0} rx={88} ry={98} fill="url(#skinG)" />
    {!longHair && <path d="M-90 -10 Q-100 -110 0 -105 Q95 -112 92 -10 Q70 -60 0 -62 Q-60 -64 -90 -10 Z" fill={hair} />}
    {longHair && <path d="M-92 0 Q-100 -115 0 -108 Q100 -115 92 0 Q60 -70 -10 -60 Q-60 -55 -92 0 Z" fill={hair} />}
    <ellipse cx={-30 + lookX} cy={8} rx={11} ry={15} fill="#1B1230" />
    <ellipse cx={30 + lookX} cy={8} rx={11} ry={15} fill="#1B1230" />
    <circle cx={-27 + lookX} cy={3} r={4} fill="white" />
    <circle cx={33 + lookX} cy={3} r={4} fill="white" />
    {mood === "sad" ? (
      <>
        <path d="M-50 -30 L-14 -20" stroke="#3B2418" strokeWidth={7} strokeLinecap="round" />
        <path d="M50 -30 L14 -20" stroke="#3B2418" strokeWidth={7} strokeLinecap="round" />
        <path d="M-22 56 Q0 40 22 56" fill="none" stroke="#7A2E2E" strokeWidth={7} strokeLinecap="round" />
      </>
    ) : (
      <>
        <ellipse cx={-52} cy={38} rx={14} ry={8} fill="#FF7E8F" opacity={0.6} />
        <ellipse cx={52} cy={38} rx={14} ry={8} fill="#FF7E8F" opacity={0.6} />
        <path d="M-26 44 Q0 70 26 44" fill="none" stroke="#7A2E2E" strokeWidth={7} strokeLinecap="round" />
      </>
    )}
  </g>
);

const BRAIN =
  "M-230 20 C -250 -90 -150 -190 -30 -190 C 90 -200 220 -140 235 -30 C 250 60 190 110 120 115 C 90 160 30 160 10 130 C -60 150 -170 140 -210 90 C -235 70 -235 45 -230 20 Z";
const GYRI = [
  "M-190 -40 C -150 -90 -110 -30 -70 -80 C -40 -120 0 -60 30 -110",
  "M-200 40 C -160 0 -120 60 -80 10 C -50 -20 -20 40 20 0 C 60 -40 90 30 140 -20",
  "M-150 100 C -120 70 -80 110 -40 80 C 0 50 40 100 80 70",
  "M60 -150 C 80 -100 130 -130 160 -90 C 190 -50 160 0 200 10",
  "M-90 -150 C -70 -120 -30 -160 0 -130",
];

const Brain: React.FC<{ x?: number; y?: number; s?: number; children?: React.ReactNode }> = ({
  x = 0,
  y = 0,
  s = 1,
  children,
}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={60} y={110} width={46} height={120} rx={20} fill="#C76A86" />
    <ellipse cx={150} cy={120} rx={78} ry={50} fill="#D9758F" />
    <path d={BRAIN} fill="url(#brainG)" style={{ filter: "drop-shadow(0 20px 30px rgba(0,0,0,0.35))" }} />
    {GYRI.map((d, i) => (
      <path key={i} d={d} fill="none" stroke="#B4506E" strokeWidth={9} strokeLinecap="round" opacity={0.7} />
    ))}
    <ellipse cx={-90} cy={-110} rx={60} ry={22} fill="white" opacity={0.25} transform="rotate(-15 -90 -110)" />
    {children}
  </g>
);

const Glow: React.FC<{ x: number; y: number; r: number; o: number; id?: string }> = ({ x, y, r, o, id = "hotG" }) => (
  <circle cx={x} cy={y} r={r} fill={`url(#${id})`} opacity={o} style={{ mixBlendMode: "screen" }} />
);

const Flame: React.FC<{ x: number; y: number; s: number; fr: number }> = ({ x, y, s, fr }) => {
  const k = 1 + Math.sin(fr * 0.6) * 0.06 + Math.sin(fr * 1.3) * 0.04;
  return (
    <g transform={`translate(${x} ${y}) scale(${s} ${s * k})`} style={{ filter: "drop-shadow(0 0 25px #FF7A00)" }}>
      <path d="M0 -150 C 40 -90 90 -60 80 10 C 72 70 30 95 0 95 C -30 95 -75 70 -80 10 C -85 -40 -40 -60 -30 -110 C -10 -80 5 -90 0 -150 Z" fill="url(#flameG)" />
      <path d="M0 -40 C 20 -10 40 10 35 45 C 30 75 12 85 0 85 C -14 85 -34 72 -36 45 C -38 15 -12 0 0 -40 Z" fill="#FFF3A6" />
    </g>
  );
};

/** polaroid of "the ex" with the new partner */
const Polaroid: React.FC<{ x: number; y: number; s: number; rot: number }> = ({ x, y, s, rot }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} style={{ filter: "drop-shadow(0 18px 24px rgba(0,0,0,0.45))" }}>
    <rect x={-140} y={-170} width={280} height={330} rx={6} fill="#FAF7F0" />
    <rect x={-120} y={-150} width={240} height={230} fill="#FFB4A2" />
    <circle cx={-40} cy={-40} r={42} fill="#F2C29B" />
    <path d="M-84 -40 Q-90 -100 -40 -96 Q10 -100 4 -40 Q-10 -70 -40 -70 Q-70 -70 -84 -40 Z" fill="#FF5C8A" />
    <path d="M-84 -30 Q-90 40 -60 60 L-20 60 Q-10 20 -4 -30 Z" fill="#FF5C8A" />
    <circle cx={40} cy={-30} r={42} fill="#E8B08A" />
    <path d="M-2 -40 Q0 -90 40 -86 Q84 -88 82 -40 Q60 -64 30 -64 Q10 -62 -2 -40 Z" fill="#2B2340" />
    <path d="M-110 80 Q-60 10 -40 20 L40 20 Q90 10 110 80 Z" fill="#35A37A" />
    <path d="M-110 80 Q-90 30 -40 20 Q0 40 -30 80 Z" fill="#7C4DFF" />
    <path d="M0 -122 C -10 -132 -24 -128 -24 -116 C -24 -104 0 -94 0 -94 C 0 -94 24 -104 24 -116 C 24 -128 10 -132 0 -122 Z" fill="#FF3B5C" />
    <text x={0} y={135} textAnchor="middle" fontFamily="Caveat" fontSize={44} fill="#333">
      tu ex ♥
    </text>
  </g>
);

const Label: React.FC<{ x: number; y: number; text: string; fr: number; at: number; color?: string; size?: number; rot?: number }> = ({
  x,
  y,
  text,
  fr,
  at,
  color = YELLOW,
  size = 64,
  rot = 0,
}) => {
  const { fps } = useVideoConfig();
  const sp = spring({ frame: fr - at, fps, config: { damping: 11, stiffness: 160 } });
  if (fr < at) return null;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${sp})`}>
      <text
        textAnchor="middle"
        dominantBaseline="middle"
        fontFamily={FONT}
        fontWeight={900}
        fontSize={size}
        fill={color}
        stroke="#120818"
        strokeWidth={size * 0.2}
        paintOrder="stroke"
        style={{ letterSpacing: 1 }}
      >
        {text}
      </text>
    </g>
  );
};

// ---------------------------------------------------------------- scene frame

const Stage: React.FC<{ bg: string; children: React.ReactNode; push?: number; shake?: number }> = ({
  bg,
  children,
  push = 0.06,
  shake = 0,
}) => {
  const fr = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const enter = lerp(fr, 0, 9, 1.18, 1, Easing.out(Easing.cubic));
  const flash = lerp(fr, 0, 7, 0.55, 0);
  const s = enter * (1 + (push * fr) / durationInFrames);
  const sx = shake ? Math.sin(fr * 2.1) * shake : 0;
  const sy = shake ? Math.cos(fr * 2.7) * shake : 0;
  return (
    <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px) scale(${s})` }}>
        <svg viewBox="-540 -960 1080 1920" width={1080} height={1920}>
          <Defs />
          {children}
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />
      <AbsoluteFill style={{ background: "white", opacity: flash }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- scenes
// Each scene gets t0 = its absolute start (s); `at(abs)` converts an absolute
// time to the scene's local frame.

const useAt = (t0: number) => (abs: number) => f(abs - t0);

const Scene1: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame();
  const at = useAt(t0);
  const hit = at(wt(0, "golpe"));
  const zoom = lerp(fr, hit - 26, hit - 4, 0, 1, Easing.inOut(Easing.cubic));
  const crack = lerp(fr, hit, hit + 6, 0, 1);
  const split = lerp(fr, hit + 16, hit + 26, 0, 1, Easing.out(Easing.back(2)));
  const shake = fr >= hit && fr < hit + 12 ? 14 * (1 - (fr - hit) / 12) : 0;
  const chest = { x: -230, y: 330 };
  const camS = 1 + zoom * 1.9;
  const hearts = [0, 1, 2].map((i) => {
    const p = ((fr + i * 22) % 66) / 66;
    return { x: 250 + Math.sin(fr / 9 + i * 2) * 40, y: -330 - p * 220, o: Math.sin(p * Math.PI) };
  });
  return (
    <Stage bg="linear-gradient(180deg,#120B2E 0%,#2B1652 55%,#4A2165 100%)" push={0}>
      <g transform={`translate(${sx(shake, fr)} ${sy(shake, fr)}) scale(${camS}) translate(${-chest.x * zoom * 0.92} ${-chest.y * zoom * 0.92})`}>
        <circle cx={300} cy={-700} r={70} fill="#FFF4D6" opacity={0.9} style={{ filter: "drop-shadow(0 0 40px #FFE9A8)" }} />
        {[...Array(9)].map((_, i) => {
          const w = 110 + ((i * 37) % 60);
          const h = 260 + ((i * 83) % 300);
          const x = -560 + i * 125;
          return (
            <g key={i}>
              <rect x={x} y={-80 - h} width={w} height={h + 200} fill="#1A1036" />
              {[...Array(Math.floor(h / 70))].map((__, j) =>
                (i + j) % 3 === 0 ? <rect key={j} x={x + 22} y={-50 - h + j * 70} width={22} height={30} fill="#FFC85A" opacity={0.6} /> : null,
              )}
            </g>
          );
        })}
        <rect x={-600} y={100} width={1200} height={900} fill="#22143F" />
        {hearts.map((h, i) => (
          <path key={i} d={HEART} transform={`translate(${h.x} ${h.y}) scale(0.18)`} fill="#FF5C8A" opacity={h.o} />
        ))}
        <Person x={190} y={-160} s={0.75} hoodie="#7C4DFF" hair="#FF5C8A" longHair tilt={12} />
        <Person x={310} y={-170} s={0.78} hoodie="#35A37A" hair="#2B2340" tilt={-10} />
        <Person x={-230} y={60} s={1.45} hoodie="#2F6FE0" hair="#3A2618" mood="sad" lookX={14} />
        <g opacity={lerp(fr, hit - 18, hit - 8, 0, 1)}>
          <Heart x={chest.x} y={chest.y + 10} s={0.42} crack={crack} split={split} />
        </g>
      </g>
      <g opacity={1 - zoom}>
        <Label x={0} y={-760} text="TU EX + OTRA PERSONA" fr={fr} at={4} size={66} />
      </g>
    </Stage>
  );
};
const sx = (k: number, fr: number) => (k ? Math.sin(fr * 2.3) * k : 0);
const sy = (k: number, fr: number) => (k ? Math.cos(fr * 3.1) * k : 0);

const Scene2: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame();
  const at = useAt(t0);
  const photo = at(wt(1, "enseñaron"));
  const lit = at(LINES[2].start);
  const burn = at(wt(2, "quema"));
  // phase A: scanner
  const slide = lerp(fr, 6, 60, 0, 1, Easing.inOut(Easing.cubic));
  const intoScanner = lerp(fr, photo - 14, photo + 4, 0, 1, Easing.in(Easing.cubic));
  const brainIn = lerp(fr, photo - 2, photo + 14, 0, 1, Easing.out(Easing.back(1.4)));
  const pol = spring({ frame: fr - photo - 8, fps: FPS, config: { damping: 12 } });
  const pulse = 0.75 + 0.25 * Math.sin(fr * 0.35);
  const glow = lerp(fr, lit, lit + 18, 0, 1) * pulse;
  const flame = spring({ frame: fr - burn, fps: FPS, config: { damping: 10 } });
  return (
    <Stage bg="linear-gradient(180deg,#0B1B2E 0%,#123552 100%)">
      {/* scanner room */}
      <g opacity={1 - intoScanner} transform={`scale(${1 + intoScanner * 2.2})`}>
        <Label x={0} y={-700} text="AÑO 2011" fr={fr} at={3} size={90} />
        <rect x={-500} y={160} width={1000} height={40} rx={20} fill="#9AA6B8" opacity={0.4} />
        <rect x={-460 + slide * 160} y={90} width={560} height={50} rx={22} fill="#E8EEF6" />
        <circle cx={-360 + slide * 160} cy={60} r={52} fill="url(#skinG)" />
        <path d={`M${-310 + slide * 160} 40 Q${-60 + slide * 160} 20 ${90 + slide * 160} 60 L${90 + slide * 160} 95 L${-310 + slide * 160} 95 Z`} fill="#2F6FE0" />
        <circle cx={150} cy={-10} r={360} fill="url(#metalG)" style={{ filter: "drop-shadow(0 30px 40px rgba(0,0,0,0.5))" }} />
        <circle cx={150} cy={-10} r={205} fill="#0A1626" />
        <circle cx={150} cy={-10} r={205} fill="none" stroke="#5EE6FF" strokeWidth={6} opacity={0.5 + 0.5 * Math.sin(fr * 0.3)} />
        <rect x={60} y={-350} width={180} height={34} rx={10} fill="#5EE6FF" opacity={0.7} />
        <text x={150} y={-325} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={26} fill="#0A1626">
          ESCÁNER
        </text>
      </g>
      {/* brain + photo = burn */}
      <g opacity={brainIn}>
        <Brain y={-60} s={1.45 * (0.6 + 0.4 * brainIn)}>
          <Glow x={-40} y={-40} r={120} o={glow} />
          <Glow x={60} y={30} r={90} o={glow * 0.9} />
          <Glow x={-120} y={20} r={70} o={glow * 0.8} />
        </Brain>
        <g transform={`translate(0 ${(1 - pol) * -400})`} opacity={pol}>
          <Polaroid x={-250} y={-620} s={0.72} rot={-8} />
        </g>
        {fr >= burn && (
          <>
            <Label x={0} y={-610} text="=" fr={fr} at={burn} size={120} color="white" />
            <g opacity={flame}>
              <Flame x={250} y={-610} s={0.95 * flame} fr={fr} />
            </g>
          </>
        )}
        <Label x={0} y={300} text="ZONAS DEL DOLOR FÍSICO" fr={fr} at={lit + 8} size={60} color={RED} />
      </g>
    </Stage>
  );
};

const Scene3: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame();
  const at = useAt(t0);
  const addict = at(wt(3, "adicciones"));
  const iv = at(LINES[4].start);
  const lose = at(wt(4, "pierdes"));
  const abst = at(wt(4, "abstinencia"));
  const other = at(wt(4, "verle"));
  const toB = lerp(fr, iv - 10, iv + 6, 0, 1, Easing.inOut(Easing.cubic));
  // reward path dots
  const path = [
    [-30, 60],
    [-70, 10],
    [-110, -40],
    [-150, -70],
  ];
  const detach = lerp(fr, lose, lose + 10, 0, 1, Easing.in(Easing.quad));
  const swing = fr > lose ? Math.sin((fr - lose) * 0.3) * 20 * Math.exp(-(fr - lose) / 40) : 0;
  const gray = lerp(fr, lose + 4, lose + 30, 0, 0.85);
  const shake = fr > lose + 4 ? Math.sin(fr * 1.9) * 7 : 0;
  const move = lerp(fr, other, other + 22, 0, 1, Easing.inOut(Easing.cubic));
  const bagX = -230 + move * 460;
  const myHeart = { x: -150 - move * 120, y: 120 + move * 120, s: 1.25 - move * 0.45 };
  const drop = (fr % 24) / 24;
  const connectedToMe = fr < lose;
  const tubeEnd = connectedToMe
    ? { x: myHeart.x, y: myHeart.y - 140 }
    : move > 0.98
      ? { x: 240, y: -10 }
      : { x: bagX - 60 + detach * 20, y: -260 + detach * 260 + swing };
  return (
    <Stage bg="linear-gradient(180deg,#1E0E2E 0%,#3B1540 100%)">
      <g opacity={1 - toB}>
        <Label x={0} y={-720} text="SISTEMA DE RECOMPENSA" fr={fr} at={4} size={62} />
        <Brain y={-120} s={1.45}>
          {path.map(([x, y], i) => {
            const o = lerp(fr, 10 + i * 8, 22 + i * 8, 0, 1) * (0.7 + 0.3 * Math.sin(fr * 0.4 - i));
            return <Glow key={i} x={x} y={y} r={70} o={o} id="goldG" />;
          })}
          {[...Array(8)].map((_, i) => {
            const p = ((fr * 0.025 + i / 8) % 1) * 3;
            const k = Math.floor(p);
            const r = p - k;
            const a = path[k];
            const b = path[k + 1];
            return <circle key={i} cx={a[0] + (b[0] - a[0]) * r} cy={a[1] + (b[1] - a[1]) * r} r={9} fill="#FFF2A8" opacity={0.9} />;
          })}
        </Brain>
        <g transform="translate(0 330)">
          <Label x={0} y={0} text="= ADICCIONES" fr={fr} at={addict} size={84} color={RED} rot={-3} />
        </g>
      </g>
      <g opacity={toB}>
        {/* IV bag */}
        <g transform={`translate(${bagX} -560)`}>
          <rect x={-8} y={-150} width={16} height={60} fill="#9AA6B8" />
          <path d="M-110 -100 Q0 -120 110 -100 L120 140 Q0 180 -120 140 Z" fill="rgba(220,235,255,0.35)" stroke="rgba(255,255,255,0.7)" strokeWidth={5} />
          <path d="M-115 0 Q0 -14 115 0 L120 140 Q0 180 -120 140 Z" fill="#FF4F7B" opacity={0.85} />
          <text x={0} y={80} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={56} fill="white">
            AMOR
          </text>
          <rect x={-14} y={160} width={28} height={50} rx={6} fill="#D7DEE8" />
        </g>
        <path
          d={`M${bagX} -350 C ${bagX} -200 ${tubeEnd.x} ${tubeEnd.y - 160} ${tubeEnd.x} ${tubeEnd.y}`}
          fill="none"
          stroke="rgba(255,120,150,0.85)"
          strokeWidth={12}
          strokeLinecap="round"
        />
        {(connectedToMe || move > 0.98) && (
          <circle cx={bagX + (tubeEnd.x - bagX) * drop} cy={-350 + (tubeEnd.y + 350) * drop} r={11} fill="#FF4F7B" />
        )}
        <g transform={`translate(${shake} 0)`}>
          <Heart x={myHeart.x} y={myHeart.y} s={myHeart.s} gray={gray} />
        </g>
        {move > 0 && (
          <g opacity={move}>
            <Heart x={240} y={130} s={1.0 + 0.05 * Math.sin(fr * 0.5)} glow="rgba(255,90,140,1)" />
          </g>
        )}
        <Label x={myHeart.x + 40} y={myHeart.y - 190} text="ABSTINENCIA" fr={fr} at={abst} size={70} color={RED} rot={-6} />
        <Label x={0} y={-790} text="EL AMOR ES UNA DOSIS" fr={fr} at={iv + 4} size={58} />
      </g>
    </Stage>
  );
};

const Scene4: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame();
  const at = useAt(t0);
  const nerve = at(wt(5, "estrés"));
  const stomach = at(wt(5, "estómago"));
  const squeeze = 1 - 0.18 * (0.5 + 0.5 * Math.sin(fr * 0.35)) * lerp(fr, 6, 30, 0, 1);
  const draw = lerp(fr, nerve, nerve + 40, 0, 1, Easing.inOut(Easing.quad));
  const NERVE = "M10 -520 C 30 -440 -10 -400 0 -330 C 10 -260 -40 -220 -50 -170 C -60 -120 20 -60 10 0 C 0 40 40 60 30 110";
  const len = 720;
  const tummy = lerp(fr, stomach, stomach + 8, 1, 1.12) * (fr > stomach + 8 ? 1 + 0.05 * Math.sin(fr * 0.6) : 1);
  return (
    <Stage bg="linear-gradient(180deg,#081424 0%,#10263F 100%)">
      <g transform="translate(0 -40)">
        {/* body silhouette */}
        <ellipse cx={0} cy={-540} rx={150} ry={170} fill="#1D3B63" />
        <rect x={-55} y={-390} width={110} height={90} fill="#1D3B63" />
        <path d="M-300 400 Q-320 -260 0 -300 Q320 -260 300 400 Z" fill="#1D3B63" />
        <path d="M-300 400 Q-320 -260 0 -300 Q-200 -200 -240 400 Z" fill="white" opacity={0.06} />
        <Brain x={10} y={-560} s={0.5} />
        {/* stomach */}
        <ellipse cx={30} cy={130} rx={95 * tummy} ry={60 * tummy} fill="#E58A6B" opacity={0.9} />
        {/* knot around heart */}
        <Heart x={-50} y={-170} s={0.75 * squeeze} />
        <ellipse
          cx={-50}
          cy={-178}
          rx={98 * squeeze}
          ry={92 * squeeze}
          fill="none"
          stroke="#C9A36A"
          strokeWidth={14}
          strokeDasharray="30 12"
          opacity={lerp(fr, 4, 14, 0, 1)}
        />
        {/* vagus nerve */}
        <path d={NERVE} fill="none" stroke={YELLOW} strokeWidth={12} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} style={{ filter: "drop-shadow(0 0 14px #FFC400)" }} />
        {draw >= 1 && (
          <path d={NERVE} fill="none" stroke="white" strokeWidth={14} strokeLinecap="round" strokeDasharray={`50 ${len}`} strokeDashoffset={-((fr * 14) % len)} style={{ filter: "drop-shadow(0 0 16px white)" }} />
        )}
        <Label x={240} y={-380} text="NERVIO VAGO" fr={fr} at={nerve + 20} size={64} rot={-4} />
        <Label x={0} y={-790} text="UN NUDO EN EL PECHO" fr={fr} at={4} size={62} />
      </g>
    </Stage>
  );
};

const ecg = (u: number, wild: number) => {
  const p = ((u % 1) + 1) % 1;
  let y = 0;
  if (p > 0.1 && p < 0.2) y -= Math.sin(((p - 0.1) / 0.1) * Math.PI) * 14;
  if (p > 0.38 && p < 0.41) y += ((p - 0.38) / 0.03) * 25;
  else if (p >= 0.41 && p < 0.45) y = 25 - ((p - 0.41) / 0.04) * 165;
  else if (p >= 0.45 && p < 0.49) y = -140 + ((p - 0.45) / 0.04) * 170;
  else if (p >= 0.49 && p < 0.52) y = 30 - ((p - 0.49) / 0.03) * 30;
  if (p > 0.62 && p < 0.78) y -= Math.sin(((p - 0.62) / 0.16) * Math.PI) * 30;
  const noise = Math.sin(u * 37) * 60 + Math.sin(u * 91 + 1) * 45 + Math.sin(u * 13) * 70;
  return y * (1 - wild * 0.4) + noise * wild;
};

const Monitor: React.FC<{ fr: number; wild: number; x: number; y: number; s: number; bpm: number }> = ({ fr, wild, x, y, s, bpm }) => {
  const pts: string[] = [];
  for (let px = -380; px <= 380; px += 6) {
    const u = (px + 380) / 260 + fr * 0.045 * (1 + wild * 1.5);
    pts.push(`${px},${ecg(u, wild).toFixed(1)}`);
  }
  const color = wild > 0.5 ? RED : "#3DFF8F";
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-440} y={-240} width={880} height={480} rx={40} fill="url(#metalG)" style={{ filter: "drop-shadow(0 30px 40px rgba(0,0,0,0.5))" }} />
      <rect x={-405} y={-205} width={810} height={410} rx={22} fill={wild > 0.5 && fr % 10 < 5 ? "#2A0610" : "#04140C"} />
      <polyline points={pts.join(" ")} fill="none" stroke={color} strokeWidth={8} strokeLinejoin="round" style={{ filter: `drop-shadow(0 0 10px ${color})` }} />
      <text x={370} y={-150} textAnchor="end" fontFamily={FONT} fontWeight={900} fontSize={60} fill={color}>
        {Math.round(bpm)}
      </text>
      <text x={370} y={-110} textAnchor="end" fontFamily={FONT} fontWeight={800} fontSize={26} fill={color}>
        BPM
      </text>
    </g>
  );
};

const Scene5: React.FC<{ t0: number }> = ({ t0 }) => {
  const fr = useCurrentFrame();
  const at = useAt(t0);
  const breaks = at(wt(6, "rompe"));
  const l8 = at(LINES[7].start);
  const horm = at(wt(7, "hormonas"));
  const weak = at(wt(7, "debilita"));
  const infarto = at(wt(7, "infarto"));
  const wild = lerp(fr, breaks, breaks + 8, 0, 1);
  const up = lerp(fr, l8 - 6, l8 + 12, 0, 1, Easing.inOut(Easing.cubic));
  const balloon = lerp(fr, weak, weak + 24, 0, 1, Easing.out(Easing.cubic));
  const beat = 1 + 0.06 * Math.max(0, Math.sin(fr * 0.5)) * (1 - balloon * 0.7);
  const wild2 = fr >= infarto ? 1 : 0;
  return (
    <Stage bg={wild > 0.5 && fr < l8 && fr % 12 < 4 ? "#4A0A18" : "linear-gradient(180deg,#0A1A1F 0%,#142E36 100%)"}>
      <Monitor fr={fr} wild={up < 1 ? wild : wild2} x={0} y={-200 - up * 520} s={1 - up * 0.55} bpm={72 + wild * 90 + Math.sin(fr) * 4 * wild} />
      {up > 0 && (
        <g opacity={up}>
          <Label x={0} y={-430} text="SÍNDROME DEL" fr={fr} at={l8 + 2} size={74} color="white" />
          <Label x={0} y={-340} text="CORAZÓN ROTO" fr={fr} at={l8 + 6} size={92} color={RED} />
          <g transform={`translate(0 60) scale(${beat})`}>
            {/* apex ballooning: lower part swells, top shrinks */}
            <ellipse cx={0} cy={60 + balloon * 30} rx={balloon * 105} ry={balloon * 85} fill="url(#heartG)" />
            <g transform={`scale(${1 - balloon * 0.1} ${1 - balloon * 0.04})`}>
              <Heart s={1.6} gray={balloon * 0.25} />
            </g>
            {balloon > 0 && <Label x={215} y={-60} text="DEBILITADO" fr={fr} at={weak + 6} size={44} color={YELLOW} rot={8} />}
          </g>
          {/* stress hormones */}
          {fr > horm &&
            [...Array(14)].map((_, i) => {
              const p = ((fr - horm) * 0.03 + i / 14) % 1;
              const ang = (i / 14) * Math.PI * 2;
              const r = 520 * (1 - p);
              return <circle key={i} cx={Math.cos(ang) * r} cy={60 + Math.sin(ang) * r * 0.9} r={16} fill="#FF9A1F" opacity={Math.min(1, p * 4)} style={{ filter: "drop-shadow(0 0 10px #FF7A00)" }} />;
            })}
          <Label x={0} y={285} text="HORMONAS DEL ESTRÉS" fr={fr} at={horm + 4} size={46} color="#FF9A1F" />
          <Label x={0} y={-230} text="(TAKOTSUBO)" fr={fr} at={l8 + 30} size={44} color="#9FE6FF" />
        </g>
      )}
    </Stage>
  );
};

const Scene6: React.FC<{ t0: number; dur: number }> = ({ t0, dur }) => {
  const fr = useCurrentFrame();
  const at = useAt(t0);
  const day = at(wt(8, "cada"));
  const foto = at(wt(8, "foto"));
  const heal = lerp(fr, 4, day + 40, 1, 0, Easing.inOut(Easing.cubic));
  const gold = lerp(fr, 10, day + 30, 0, 1);
  const warm = lerp(fr, 0, day + 30, 0, 1);
  const days = Math.floor(lerp(fr, day, day + 60, 1, 30, Easing.out(Easing.quad)));
  const pol = spring({ frame: fr - foto, fps: FPS, config: { damping: 13 } });
  const thump = fr > foto + 6 && fr < foto + 16 ? 1 - Math.sin(((fr - foto - 6) / 10) * Math.PI) * 0.12 : 1;
  const beat = 1 + 0.04 * Math.max(0, Math.sin(fr * 0.42));
  const end = dur - 1;
  return (
    <Stage bg={`linear-gradient(180deg, rgba(${Math.round(30 + warm * 120)},${Math.round(14 + warm * 70)},${Math.round(46 + warm * 10)},1) 0%, rgba(${Math.round(60 + warm * 160)},${Math.round(20 + warm * 100)},${Math.round(60 - warm * 20)},1) 100%)`}>
      {/* calendar */}
      {fr >= day - 4 && (
        <g transform={`translate(0 -620) scale(${spring({ frame: fr - day + 4, fps: FPS, config: { damping: 12 } })})`}>
          <rect x={-150} y={-150} width={300} height={290} rx={26} fill="#FFFDF7" style={{ filter: "drop-shadow(0 20px 30px rgba(0,0,0,0.35))" }} />
          <rect x={-150} y={-150} width={300} height={80} rx={26} fill={RED} />
          <rect x={-150} y={-100} width={300} height={30} fill={RED} />
          <text x={0} y={-95} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={36} fill="white">
            DÍA
          </text>
          <text x={0} y={85} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={140} fill="#222">
            {days}
          </text>
        </g>
      )}
      <Glow x={0} y={20} r={420 * gold} o={0.5 * gold} id="goldG" />
      <g transform={`translate(0 20) scale(${beat * thump})`}>
        <Heart s={2.1} split={heal} gold={gold} glow="rgba(255,190,60,0.9)" />
      </g>
      <g transform={`translate(${300} ${-200 + (1 - pol) * -700}) rotate(${12 - pol * 4})`} opacity={fr >= foto ? 1 : 0}>
        <Polaroid x={0} y={0} s={0.55} rot={0} />
      </g>
      <Label x={0} y={-330} text="EL CEREBRO SE RECUPERA" fr={fr} at={6} size={56} />
      {fr > end - 40 && <Label x={0} y={380} text="SÍGUEME PARA MÁS" fr={fr} at={end - 40} size={54} color="white" />}
    </Stage>
  );
};

// ---------------------------------------------------------------- captions

type Chunk = { words: Word[]; s: number; e: number };
const CHUNKS: Chunk[] = (() => {
  const out: Chunk[] = [];
  for (const line of LINES) {
    let cur: Word[] = [];
    line.words.forEach((w, i) => {
      cur.push(w);
      const last = i === line.words.length - 1;
      const punct = /[.,]$/.test(w.w);
      const len = cur.map((c) => c.w).join(" ").length;
      if (last || punct || cur.length >= 3 || len > 15) {
        out.push({ words: cur, s: cur[0].s, e: cur[cur.length - 1].e });
        cur = [];
      }
    });
  }
  return out.map((c, i) => ({ ...c, e: Math.min(i + 1 < out.length ? out[i + 1].s : c.e + 0.4, c.e + 0.5) }));
})();

const Captions: React.FC = () => {
  const fr = useCurrentFrame();
  const t = fr / FPS;
  const c = CHUNKS.find((k) => t >= k.s && t < k.e);
  if (!c) return null;
  const pop = spring({ frame: fr - f(c.s), fps: FPS, config: { damping: 12, stiffness: 220 } });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1330 }}>
      <div
        style={{
          transform: `scale(${0.7 + 0.3 * pop})`,
          fontFamily: FONT,
          fontWeight: 900,
          fontSize: 86,
          lineHeight: 1.1,
          textAlign: "center",
          maxWidth: 940,
          textTransform: "uppercase",
          WebkitTextStroke: "16px #0B0614",
          paintOrder: "stroke fill",
          textShadow: "0 8px 0 rgba(0,0,0,0.5)",
        }}
      >
        {c.words.map((w, i) => (
          <span key={i} style={{ color: t >= w.s && t < (c.words[i + 1]?.s ?? c.e) ? YELLOW : "white" }}>
            {w.w.replace(/[,.]$/, "")}
            {i < c.words.length - 1 ? " " : ""}
          </span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- sound

type Sfx = { t: number; file: string; v?: number };
const SFX: Sfx[] = (() => {
  const s: Sfx[] = [];
  B.slice(1, -1).forEach((t) => s.push({ t: t - 0.12, file: "whoosh", v: 0.5 }));
  s.push({ t: wt(0, "golpe"), file: "boom", v: 0.7 });
  s.push({ t: wt(0, "golpe") + 0.55, file: "zap", v: 0.4 });
  s.push({ t: wt(2, "quema"), file: "zap", v: 0.35 });
  s.push({ t: wt(3, "adicciones"), file: "pop", v: 0.6 });
  s.push({ t: wt(4, "pierdes"), file: "pop", v: 0.6 });
  s.push({ t: wt(4, "abstinencia"), file: "boom", v: 0.35 });
  for (let k = 0; k < 6; k++) s.push({ t: B[3] + 0.3 + k * 0.9, file: "heart", v: 0.35 });
  for (let t = B[4] + 0.2; t < wt(6, "rompe"); t += 0.8) s.push({ t, file: "beep", v: 0.35 });
  s.push({ t: wt(6, "rompe"), file: "beepfin", v: 0.45 });
  s.push({ t: wt(6, "rompe") - 1.4, file: "riser", v: 0.3 });
  s.push({ t: wt(7, "debilita"), file: "boom", v: 0.3 });
  s.push({ t: B[5] + 0.3, file: "sparkle", v: 0.5 });
  s.push({ t: wt(8, "foto"), file: "pop", v: 0.6 });
  s.push({ t: wt(8, "foto") + 0.25, file: "heart", v: 0.45 });
  return s;
})();

// ---------------------------------------------------------------- root

export const CorazonRoto: React.FC = () => {
  const scenes = [Scene1, Scene2, Scene3, Scene4, Scene5];
  return (
    <AbsoluteFill style={{ background: "black" }}>
      {scenes.map((S, i) => (
        <Sequence key={i} from={f(B[i])} durationInFrames={f(B[i + 1]) - f(B[i])}>
          <S t0={f(B[i]) / FPS} />
        </Sequence>
      ))}
      <Sequence from={f(B[5])} durationInFrames={f(B[6]) - f(B[5])}>
        <Scene6 t0={f(B[5]) / FPS} dur={f(B[6]) - f(B[5])} />
      </Sequence>
      <Captions />
      {LINES.map((l, i) => (
        <Sequence key={i} from={f(l.start)}>
          <Audio src={staticFile(l.file)} volume={1} />
        </Sequence>
      ))}
      <Audio src={staticFile("corazon/musica.wav")} volume={0.16} />
      {SFX.map((s, i) => (
        <Sequence key={`s${i}`} from={Math.max(0, f(s.t))}>
          <Audio src={staticFile(`corazon/sfx/${s.file}.wav`)} volume={s.v ?? 0.5} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
