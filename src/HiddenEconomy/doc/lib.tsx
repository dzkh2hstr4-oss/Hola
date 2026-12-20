import React, { createContext, useContext } from "react";
import { AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/fonts";

// THE HIDDEN ECONOMY — librería común del documental animado por código.
// Todo se dibuja en un lienzo SVG de 1920×1080 en estilo "grabado vivo":
// siluetas de tinta, cielos de pergamino, oro como acento.

export const FPS = 24;
export const W = 1920;
export const H = 1080;
export const PI = Math.PI;

export const A = (f: string) => staticFile(`the-hidden-economy/${f}`);

export const C = {
  ink: "#0E0D0B",
  ink2: "#1B1813",
  vellum: "#E8DCC0",
  vellum2: "#D9C9A3",
  gold: "#C9A24A",
  gold2: "#E3C26E",
  red: "#8E2A1F",
  amber: "#E39B3B",
  iron: "#4A4D50",
  inkText: "#2B2118",
  silver: "#C8CCD0",
  sea: "#30414A",
};

loadFont({ family: "Cinzel", url: A("pilot/Cinzel.ttf"), weight: "400 900" });
loadFont({ family: "Cormorant", url: A("pilot/CormorantGaramond.ttf"), weight: "300 700" });
loadFont({ family: "Cormorant", url: A("pilot/CormorantGaramond-Italic.ttf"), weight: "300 700", style: "italic" });
loadFont({ family: "Inter", url: A("pilot/Inter.ttf"), weight: "100 900" });

export const ease = Easing.bezier(0.42, 0, 0.58, 1);
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const ramp = (t: number, a: number, b: number, e = ease) =>
  interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
export const fade = (t: number, a: number, b: number, c: number, d: number) =>
  interpolate(t, [a, b, c, d], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
export const rnd = (k: string | number) => random(`the-${k}`);
export const deg = (d: number) => (d * PI) / 180;

// ------------------------------------------------------------------ tiempo de plano
// Cada plano recibe su duración total T (s). useT devuelve t (s desde el inicio
// visible del plano) y p (progreso 0..1).
export const ShotCtx = createContext<{ T: number; seed: number }>({ T: 5, seed: 1 });
export const useT = () => {
  const f = useCurrentFrame();
  const { T, seed } = useContext(ShotCtx);
  const t = f / FPS;
  return { t, T, p: clamp(t / T), f, seed };
};

// ------------------------------------------------------------------ cámara
// cam = [x0,y0,z0,x1,y1,z1] o nombre de preset. Las capas (<L d>) se desplazan
// según su profundidad d (0 = infinito, 1 = plano de foco, >1 = primer término).
export type Cam = number[] | string | undefined;
export const CAMS: Record<string, number[]> = {
  push: [0, 0, 1.0, 0, -12, 1.13],
  pull: [0, -12, 1.15, 0, 0, 1.0],
  panR: [-130, 0, 1.08, 130, -6, 1.1],
  panL: [130, 0, 1.08, -130, -6, 1.1],
  rise: [0, 90, 1.1, 0, -50, 1.1],
  sink: [0, -60, 1.1, 0, 80, 1.12],
  drift: [-50, 0, 1.05, 50, -10, 1.09],
  driftL: [50, 0, 1.05, -50, -10, 1.09],
  hold: [0, 0, 1.04, 8, -4, 1.07],
  close: [0, 0, 1.35, 20, -10, 1.48],
  wide: [0, 0, 1.0, 30, -6, 1.04],
};
export const camAt = (cam: Cam, p: number) => {
  const c = typeof cam === "string" ? CAMS[cam] ?? CAMS.drift : cam ?? CAMS.drift;
  const q = ease(clamp(p));
  return { x: lerp(c[0], c[3], q), y: lerp(c[1], c[4], q), z: lerp(c[2], c[5], q) };
};
const CamCtx = createContext({ x: 0, y: 0, z: 1 });
export const Cam: React.FC<{ cam: Cam; children: React.ReactNode; fx?: number; fy?: number }> = ({ cam, children, fx = 0, fy = 0 }) => {
  const { p } = useT();
  const c = camAt(cam, p);
  return <CamCtx.Provider value={{ x: c.x + fx, y: c.y + fy, z: c.z }}>{children}</CamCtx.Provider>;
};
export const L: React.FC<{ d?: number; children: React.ReactNode }> = ({ d = 1, children }) => {
  const c = useContext(CamCtx);
  const s = 1 + (c.z - 1) * d;
  const fx = c.x * d;
  const fy = c.y * d;
  return <g transform={`translate(960 540) scale(${s}) translate(${-960 - fx} ${-540 - fy})`}>{children}</g>;
};

export const Stage: React.FC<{ children: React.ReactNode; bg?: string }> = ({ children, bg = C.ink }) => (
  <AbsoluteFill style={{ background: bg }}>
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute" }}>
      <Defs />
      {children}
    </svg>
  </AbsoluteFill>
);

// Patrones de grabado (rayado) y degradados compartidos
export const Defs: React.FC = () => (
  <defs>
    <pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
      <line x1="0" y1="0" x2="0" y2="7" stroke="#000" strokeWidth="1.3" />
    </pattern>
    <pattern id="hatch2" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-40)">
      <line x1="0" y1="0" x2="0" y2="5" stroke="#000" strokeWidth="1" />
    </pattern>
    <pattern id="stones" width="34" height="18" patternUnits="userSpaceOnUse">
      <path d="M0 0H34M0 9H34M0 18H34M10 0V9M27 9V18" stroke="#000" strokeOpacity=".22" strokeWidth="1.2" fill="none" />
    </pattern>
    <pattern id="cheq" width="80" height="80" patternUnits="userSpaceOnUse">
      <rect width="80" height="80" fill="#1F3A2A" />
      <rect width="40" height="40" fill="#284A35" />
      <rect x="40" y="40" width="40" height="40" fill="#284A35" />
    </pattern>
    <radialGradient id="glow">
      <stop offset="0" stopColor="#FFC56B" stopOpacity="0.9" />
      <stop offset="0.4" stopColor="#E3822B" stopOpacity="0.35" />
      <stop offset="1" stopColor="#E3822B" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="softw">
      <stop offset="0" stopColor="#fff" stopOpacity="0.8" />
      <stop offset="1" stopColor="#fff" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="softk">
      <stop offset="0" stopColor="#000" stopOpacity="0.7" />
      <stop offset="1" stopColor="#000" stopOpacity="0" />
    </radialGradient>
    <linearGradient id="silverG" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stopColor="#F2F4F5" />
      <stop offset="0.45" stopColor="#B9BEC2" />
      <stop offset="1" stopColor="#6F767B" />
    </linearGradient>
    <linearGradient id="goldG" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stopColor="#F6DC8C" />
      <stop offset="0.5" stopColor="#C9A24A" />
      <stop offset="1" stopColor="#7A5B1F" />
    </linearGradient>
  </defs>
);

// ------------------------------------------------------------------ paletas de hora del día
export type Tod = "night" | "dusk" | "dawn" | "day" | "grey" | "fire";
export const PAL: Record<Tod, { sky: string[]; hills: string[]; stoneL: string; stoneD: string; fig: string; fog: string; win: string }> = {
  night: { sky: ["#070A14", "#141B30", "#2B3350"], hills: ["#1E2436", "#151A28", "#0D1019", "#07080C"], stoneL: "#313749", stoneD: "#1B1F2B", fig: "#06070A", fog: "#3A4560", win: "#FFB24A" },
  dusk: { sky: ["#1E1A33", "#6B3E4E", "#D98A4A"], hills: ["#5A3E4A", "#3B2A35", "#241A22", "#110C10"], stoneL: "#4D3A40", stoneD: "#2A1F26", fig: "#0C0809", fog: "#C77F59", win: "#FFC060" },
  dawn: { sky: ["#3E4F72", "#9A8FA0", "#F1C891"], hills: ["#8C8790", "#615E6C", "#3E3D48", "#1D1C22"], stoneL: "#8E8478", stoneD: "#4E4A4C", fig: "#15141A", fog: "#E7C7A0", win: "#FFD27A" },
  day: { sky: ["#7FA2BC", "#B8C7C8", "#E9DFC6"], hills: ["#A7AC93", "#7E8865", "#596243", "#2E331F"], stoneL: "#CDBF9F", stoneD: "#8A7F68", fig: "#1A1812", fog: "#EDE4CC", win: "#2B2118" },
  grey: { sky: ["#3D434B", "#6D7277", "#A3A39C"], hills: ["#7A7D78", "#5A5E5A", "#3C403D", "#1E2120"], stoneL: "#8C8B84", stoneD: "#55564F", fig: "#121413", fog: "#A9ABA4", win: "#FFC060" },
  fire: { sky: ["#120707", "#4A1A10", "#C2501E"], hills: ["#3F1D16", "#2A130F", "#190B09", "#0A0505"], stoneL: "#4A2A22", stoneD: "#24130F", fig: "#060303", fog: "#B5532A", win: "#FFB24A" },
};

export const Sky: React.FC<{ tod: Tod; t: number; stars?: boolean; moon?: boolean; sun?: boolean }> = ({ tod, t, stars, moon, sun }) => {
  const P = PAL[tod];
  const id = `sky-${tod}`;
  const st = stars ?? tod === "night";
  const mo = moon ?? tod === "night";
  const su = sun ?? (tod === "dusk" || tod === "dawn");
  return (
    <g>
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={P.sky[0]} />
          <stop offset="0.55" stopColor={P.sky[1]} />
          <stop offset="1" stopColor={P.sky[2]} />
        </linearGradient>
      </defs>
      <rect x={-1200} y={-900} width={4320} height={2900} fill={`url(#${id})`} />
      {st &&
        Array.from({ length: 90 }).map((_, i) => {
          const x = rnd(`sx${i}`) * 3000 - 540;
          const y = rnd(`sy${i}`) * 620 - 300;
          const tw = 0.45 + 0.55 * Math.abs(Math.sin(t * (0.8 + rnd(`st${i}`) * 2) + i));
          return <circle key={i} cx={x} cy={y} r={0.8 + rnd(`sr${i}`) * 1.4} fill="#fff" opacity={0.25 + 0.5 * tw} />;
        })}
      {mo && (
        <g>
          <circle cx={1450} cy={170} r={140} fill="url(#softw)" opacity={0.25} />
          <circle cx={1450} cy={170} r={38} fill="#EDE7D3" />
          <circle cx={1438} cy={160} r={9} fill="#CFC7B0" opacity={0.6} />
          <circle cx={1462} cy={185} r={6} fill="#CFC7B0" opacity={0.5} />
        </g>
      )}
      {su && (
        <g>
          <circle cx={1300} cy={590} r={420} fill="url(#glow)" opacity={0.55} />
          <circle cx={1300} cy={600} r={60} fill="#FFD9A0" opacity={0.9} />
        </g>
      )}
    </g>
  );
};

// Nubes: grupos de elipses suaves que derivan lentamente
export const Clouds: React.FC<{ t: number; tod: Tod; n?: number; y?: number; speed?: number; op?: number }> = ({ t, tod, n = 7, y = 120, speed = 8, op = 0.5 }) => {
  const col = tod === "day" ? "#F4EFE2" : tod === "night" ? "#2A3146" : tod === "dusk" ? "#C9876A" : tod === "fire" ? "#5A2A1E" : tod === "grey" ? "#8A8D8E" : "#E8C9A6";
  return (
    <g opacity={op}>
      {Array.from({ length: n }).map((_, i) => {
        const w = 260 + rnd(`cw${i}`) * 380;
        const x0 = rnd(`cx${i}`) * 3400 - 700;
        const x = ((x0 + t * speed * (0.6 + rnd(`cs${i}`))) % 3400) - 700;
        const yy = y + rnd(`cy${i}`) * 260 - 80;
        return (
          <g key={i} transform={`translate(${x} ${yy})`}>
            <ellipse cx={0} cy={0} rx={w * 0.5} ry={w * 0.09} fill={col} opacity={0.6} />
            <ellipse cx={-w * 0.15} cy={-w * 0.05} rx={w * 0.25} ry={w * 0.08} fill={col} opacity={0.6} />
            <ellipse cx={w * 0.12} cy={-w * 0.07} rx={w * 0.2} ry={w * 0.09} fill={col} opacity={0.55} />
          </g>
        );
      })}
    </g>
  );
};

// Línea de colinas procedimental (suma de senos con fases deterministas)
export const ridgePath = (seed: string, base: number, amp: number, x0 = -900, x1 = 2820, bottom = 1800) => {
  const pts: string[] = [];
  const ph = [rnd(seed + "a") * 6, rnd(seed + "b") * 6, rnd(seed + "c") * 6];
  for (let x = x0; x <= x1; x += 24) {
    const y =
      base -
      amp * (0.55 * Math.sin(x / 520 + ph[0]) + 0.3 * Math.sin(x / 210 + ph[1]) + 0.15 * Math.sin(x / 77 + ph[2]));
    pts.push(`${x},${y.toFixed(1)}`);
  }
  return `M${x0},${bottom}L${pts.join("L")}L${x1},${bottom}Z`;
};
export const ridgeY = (seed: string, base: number, amp: number, x: number) => {
  const ph = [rnd(seed + "a") * 6, rnd(seed + "b") * 6, rnd(seed + "c") * 6];
  return base - amp * (0.55 * Math.sin(x / 520 + ph[0]) + 0.3 * Math.sin(x / 210 + ph[1]) + 0.15 * Math.sin(x / 77 + ph[2]));
};

export const Hill: React.FC<{ seed: string; base: number; amp: number; fill: string; hatch?: boolean; op?: number }> = ({ seed, base, amp, fill, hatch, op = 1 }) => {
  const d = ridgePath(seed, base, amp);
  return (
    <g opacity={op}>
      <path d={d} fill={fill} />
      {hatch && <path d={d} fill="url(#hatch)" opacity={0.12} />}
    </g>
  );
};

// Niebla: bandas horizontales que derivan
export const Fog: React.FC<{ t: number; y: number; col: string; op?: number; h?: number }> = ({ t, y, col, op = 0.35, h = 160 }) => (
  <g opacity={op}>
    {[0, 1, 2].map((i) => (
      <ellipse key={i} cx={((i * 900 + t * (14 + i * 6)) % 3200) - 500} cy={y + i * 30} rx={900} ry={h * (0.5 + i * 0.2)} fill={col} opacity={0.5} />
    ))}
  </g>
);

// Pájaros (cuervos) que cruzan aleteando
export const Birds: React.FC<{ t: number; n?: number; y?: number; col?: string; dir?: number; s?: number }> = ({ t, n = 6, y = 260, col = "#0b0b0b", dir = 1, s = 1 }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const sp = 60 + rnd(`bs${i}`) * 50;
      const x = dir > 0 ? -200 + ((rnd(`bx${i}`) * 900 + t * sp) % 2600) : 2120 - ((rnd(`bx${i}`) * 900 + t * sp) % 2600);
      const yy = y + rnd(`by${i}`) * 160 + Math.sin(t * 0.8 + i) * 12;
      const flap = Math.sin(t * (9 + rnd(`bf${i}`) * 4) + i * 2);
      const w = (10 + rnd(`bw${i}`) * 7) * s;
      return <path key={i} d={`M${x - w},${yy - flap * w * 0.6} Q${x - w * 0.4},${yy - 2} ${x},${yy} Q${x + w * 0.4},${yy - 2} ${x + w},${yy - flap * w * 0.6}`} stroke={col} strokeWidth={2.4 * s} fill="none" strokeLinecap="round" />;
    })}
  </g>
);

// Partículas genéricas (ascuas, polvo, nieve, lluvia)
export const Particles: React.FC<{ t: number; n: number; kind: "ember" | "dust" | "snow" | "rain" | "ash"; area?: number[]; col?: string }> = ({ t, n, kind, area = [-200, -100, 2320, 1180], col }) => {
  const [x0, y0, x1, y1] = area;
  const w = x1 - x0;
  const h = y1 - y0;
  return (
    <g>
      {Array.from({ length: n }).map((_, i) => {
        const r = (k: string) => rnd(`${kind}${k}${i}`);
        if (kind === "rain") {
          const sp = 900 + r("s") * 400;
          const x = x0 + ((r("x") * w + t * 160) % w);
          const y = y0 + ((r("y") * h + t * sp) % h);
          return <line key={i} x1={x} y1={y} x2={x - 6} y2={y + 26} stroke={col ?? "#C9D2DA"} strokeWidth={1.4} opacity={0.35} />;
        }
        if (kind === "snow") {
          const sp = 40 + r("s") * 50;
          const x = x0 + ((r("x") * w + Math.sin(t * 0.8 + i) * 30 + t * 10) % w);
          const y = y0 + ((r("y") * h + t * sp) % h);
          return <circle key={i} cx={x} cy={y} r={1.5 + r("r") * 3} fill="#F4F4F0" opacity={0.85} />;
        }
        if (kind === "ember") {
          const life = 3 + r("l") * 3;
          const ph = (t + r("p") * life) % life;
          const x = x0 + r("x") * w + Math.sin(ph * 2 + i) * 20;
          const y = y1 - (ph / life) * h;
          return <circle key={i} cx={x} cy={y} r={1.2 + r("r") * 2.2} fill={col ?? "#FFB347"} opacity={(1 - ph / life) * 0.9} />;
        }
        if (kind === "ash") {
          const x = x0 + ((r("x") * w + t * 15) % w);
          const y = y0 + ((r("y") * h + t * (12 + r("s") * 12)) % h);
          return <circle key={i} cx={x} cy={y} r={1 + r("r") * 2} fill={col ?? "#999"} opacity={0.5} />;
        }
        // dust motes
        const x = x0 + ((r("x") * w + Math.sin(t * 0.3 + i) * 40 + t * 6) % w);
        const y = y0 + ((r("y") * h - t * (4 + r("s") * 6) + h * 10) % h);
        return <circle key={i} cx={x} cy={y} r={1 + r("r") * 2.4} fill={col ?? "#F3E3B8"} opacity={0.18 + 0.3 * Math.abs(Math.sin(t + i))} />;
      })}
    </g>
  );
};

// Humo: bocanadas que ascienden y se expanden
export const Smoke: React.FC<{ t: number; x: number; y: number; s?: number; col?: string; n?: number; op?: number; wind?: number }> = ({ t, x, y, s = 1, col = "#3a3530", n = 10, op = 0.5, wind = 30 }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const life = 5;
      const ph = ((t + (i * life) / n) % life) / life;
      const r = (14 + ph * 70) * s;
      return <circle key={i} cx={x + ph * wind * 4 * s + Math.sin(i * 1.7 + t) * 6} cy={y - ph * 260 * s} r={r} fill={col} opacity={op * (1 - ph) * Math.min(1, ph * 6)} />;
    })}
  </g>
);

// Fuego: lenguas de llama con alturas animadas y halo
export const Fire: React.FC<{ t: number; x: number; y: number; s?: number; glow?: boolean }> = ({ t, x, y, s = 1, glow = true }) => {
  const tongues = [-1, -0.5, 0, 0.5, 1];
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {glow && <circle cx={0} cy={-30} r={140 + 10 * Math.sin(t * 9)} fill="url(#glow)" opacity={0.75} />}
      {tongues.map((k, i) => {
        const hgt = 60 + 30 * Math.sin(t * (7 + i) + i * 2) + 20 * Math.sin(t * 13 + i);
        const w = 18 - Math.abs(k) * 4;
        const sway = Math.sin(t * 5 + i) * 8;
        return (
          <g key={i}>
            <path d={`M${k * 22 - w},0 Q${k * 22 - w * 0.6 + sway * 0.3},${-hgt * 0.5} ${k * 18 + sway},${-hgt} Q${k * 22 + w * 0.6 + sway * 0.3},${-hgt * 0.5} ${k * 22 + w},0Z`} fill="#E3822B" opacity={0.9} />
            <path d={`M${k * 22 - w * 0.5},0 Q${k * 22 + sway * 0.2},${-hgt * 0.35} ${k * 18 + sway * 0.6},${-hgt * 0.62} Q${k * 22 + w * 0.4},${-hgt * 0.3} ${k * 22 + w * 0.5},0Z`} fill="#FFD27A" opacity={0.95} />
          </g>
        );
      })}
    </g>
  );
};

// Explosión de polvo/escombros (derrumbe)
export const DustBurst: React.FC<{ t: number; t0: number; x: number; y: number; s?: number; col?: string }> = ({ t, t0, x, y, s = 1, col = "#8d8170" }) => {
  const k = t - t0;
  if (k < 0) return null;
  return (
    <g>
      {Array.from({ length: 26 }).map((_, i) => {
        const a = -PI * (0.05 + 0.9 * rnd(`da${i}`));
        const sp = 120 + rnd(`ds${i}`) * 260;
        const r = (20 + k * 34 * (0.5 + rnd(`dr${i}`))) * s;
        const px = x + Math.cos(a) * sp * Math.min(k, 2.5) * s;
        const py = y + Math.sin(a) * sp * 0.5 * Math.min(k, 2.5) * s;
        return <circle key={i} cx={px} cy={py} r={r} fill={col} opacity={clamp(0.5 - k * 0.1)} />;
      })}
      {Array.from({ length: 22 }).map((_, i) => {
        const a = -PI * (0.1 + 0.8 * rnd(`ra${i}`));
        const v = 300 + rnd(`rv${i}`) * 400;
        const px = x + Math.cos(a) * v * k * s;
        const py = y + (Math.sin(a) * v * k + 0.5 * 900 * k * k) * s;
        if (py > y + 60 * s) return null;
        return <rect key={`r${i}`} x={px} y={py} width={8 * s} height={6 * s} fill="#3a342c" transform={`rotate(${k * 400 * rnd(`rr${i}`)} ${px} ${py})`} />;
      })}
    </g>
  );
};

// ------------------------------------------------------------------ texto en pantalla
export const LowerThird: React.FC<{ text: string; sub?: string; t: number; a?: number; b?: number }> = ({ text, sub, t, a = 0.3, b = 99 }) => {
  const o = fade(t, a, a + 0.6, b - 0.5, b);
  const w = ramp(t, a, a + 0.9);
  return (
    <div style={{ position: "absolute", left: 130, bottom: 120, opacity: o }}>
      <div style={{ position: "absolute", left: -130, top: -60, width: 900, height: 240, background: "radial-gradient(ellipse at 30% 55%, rgba(0,0,0,0.55), rgba(0,0,0,0) 70%)" }} />
      <div style={{ position: "relative", width: 420 * w, height: 2, background: C.gold, marginBottom: 14 }} />
      <div style={{ position: "relative", fontFamily: "Inter", fontWeight: 600, fontSize: 30, letterSpacing: 8, color: C.vellum, textShadow: "0 2px 14px rgba(0,0,0,0.9)" }}>{text}</div>
      {sub && (
        <div style={{ position: "relative", fontFamily: "Cormorant", fontStyle: "italic", fontSize: 30, color: C.vellum2, marginTop: 6, textShadow: "0 2px 14px rgba(0,0,0,0.9)" }}>{sub}</div>
      )}
    </div>
  );
};

export const Caption: React.FC<{ text: string; t: number; a?: number; b?: number; y?: number; size?: number; color?: string; font?: string; italic?: boolean }> = ({ text, t, a = 0.2, b = 99, y = 820, size = 64, color = C.vellum, font = "Cinzel", italic }) => {
  const o = fade(t, a, a + 0.5, b - 0.4, b);
  const dy = (1 - ramp(t, a, a + 0.8, easeOut)) * 16;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y + dy, textAlign: "center", opacity: o, fontFamily: font, fontStyle: italic ? "italic" : "normal", fontSize: size, color, letterSpacing: font === "Cinzel" ? 4 : 0, textShadow: "0 3px 22px rgba(0,0,0,0.85)" }}>
      {text}
    </div>
  );
};

// Número que cuenta hasta un valor
export const countTo = (t: number, a: number, b: number, v: number) => Math.round(v * ramp(t, a, b, easeOut));
export const fmt = (n: number) => n.toLocaleString("en-GB");

// ------------------------------------------------------------------ acabado global
export const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const k = Math.floor(f / 2);
  const i = k % 4;
  const ox = Math.floor(rnd(`gx${k}`) * 512);
  const oy = Math.floor(rnd(`gy${k}`) * 512);
  return (
    <AbsoluteFill
      style={{
        backgroundImage: `url(${A(`doc/grain${i}.png`)})`,
        backgroundPosition: `${ox}px ${oy}px`,
        mixBlendMode: "overlay",
        opacity: 0.09,
        pointerEvents: "none",
      }}
    />
  );
};
export const Paper: React.FC<{ op?: number }> = ({ op = 0.14 }) => (
  <AbsoluteFill style={{ mixBlendMode: "multiply", opacity: op, pointerEvents: "none" }}>
    <Img src={A("pilot/parchment.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
  </AbsoluteFill>
);
export const Vignette: React.FC<{ s?: number }> = ({ s = 0.55 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(0,0,0,${s}) 100%)`, pointerEvents: "none" }} />
);
