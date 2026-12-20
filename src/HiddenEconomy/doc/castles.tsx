import React from "react";
import { C, PAL, Tod, DustBurst, Fire, Smoke, clamp, rnd, PI } from "./lib";
import { Banner } from "./actors";

// ------------------------------------------------------------------ castillos (alzados en 3/4)
// Base en (x,y), escala s. Altura típica de un torreón ≈ 420 px a s = 1.
export type CastleKind = "rochester" | "orford" | "dover" | "gaillard" | "conwy" | "kenilworth" | "fram" | "keep";

const merlons = (x: number, y: number, w: number, m = 16) => {
  let d = "";
  const n = Math.max(2, Math.floor(w / (m * 1.6)));
  const step = w / n;
  for (let i = 0; i < n; i++) d += `M${x + i * step + step * 0.2},${y} h${step * 0.6} v${-m * 0.9} h${-step * 0.6}Z`;
  return d;
};

type Shade = { L: string; D: string; win: string; lit: boolean; t: number; outline: string };

const Block: React.FC<{ x: number; y: number; w: number; h: number; side?: number; sh: Shade; wins?: number; rows?: number; m?: number; stones?: boolean; seed?: string }> = ({ x, y, w, h, side = 0.3, sh, wins = 2, rows = 3, m = 16, stones = true, seed = "b" }) => {
  const sw = w * side;
  return (
    <g>
      <path d={`M${x + w},${y} L${x + w + sw},${y - sw * 0.35} L${x + w + sw},${y - h - sw * 0.35} L${x + w},${y - h}Z`} fill={sh.D} />
      <rect x={x} y={y - h} width={w} height={h} fill={sh.L} />
      {stones && <rect x={x} y={y - h} width={w} height={h} fill="url(#stones)" />}
      <path d={`M${x + w},${y} L${x + w + sw},${y - sw * 0.35} L${x + w + sw},${y - h - sw * 0.35} L${x + w},${y - h}Z`} fill="url(#hatch)" opacity={0.25} />
      <path d={merlons(x, y - h, w, m)} fill={sh.L} />
      <path d={merlons(x + w, y - h - sw * 0.35, sw, m)} fill={sh.D} />
      {Array.from({ length: rows }).map((_, r) =>
        Array.from({ length: wins }).map((__, c) => {
          const wx = x + (w * (c + 1)) / (wins + 1) - 5;
          const wy = y - h + 40 + (r * (h - 80)) / Math.max(1, rows);
          const on = sh.lit && rnd(`${seed}w${r}${c}`) > 0.35;
          const fl = on ? 0.75 + 0.25 * Math.sin(sh.t * 7 + r * 3 + c) : 1;
          return <path key={`${r}-${c}`} d={`M${wx},${wy + 22} v-16 a5,5 0 0 1 10,0 v16Z`} fill={on ? sh.win : "#000"} opacity={on ? fl : 0.55} />;
        })
      )}
    </g>
  );
};

const Drum: React.FC<{ x: number; y: number; r: number; h: number; sh: Shade; cap?: boolean }> = ({ x, y, r, h, sh, cap }) => {
  const id = `drum${Math.round(x)}${Math.round(h)}${sh.L.slice(1)}`;
  return (
    <g>
      <defs>
        <linearGradient id={id} x1="0" x2="1">
          <stop offset="0" stopColor={sh.D} />
          <stop offset="0.35" stopColor={sh.L} />
          <stop offset="1" stopColor={sh.D} />
        </linearGradient>
      </defs>
      <path d={`M${x - r},${y} V${y - h} H${x + r} V${y}Z`} fill={`url(#${id})`} />
      <rect x={x - r} y={y - h} width={2 * r} height={h} fill="url(#stones)" opacity={0.7} />
      <path d={merlons(x - r, y - h, 2 * r, 14)} fill={sh.L} />
      {cap && <path d={`M${x - r * 0.45},${y - h - 12} V${y - h - 46} H${x + r * 0.45} V${y - h - 12}Z`} fill={sh.L} />}
      <path d={`M${x - 3},${y - h * 0.55} v-18 h6 v18Z`} fill="#000" opacity={0.6} />
    </g>
  );
};

export const Castle: React.FC<{
  kind: CastleKind;
  x: number;
  y: number;
  s?: number;
  tod: Tod;
  t: number;
  built?: number;
  collapseAt?: number;
  fallen?: boolean;
  fire?: boolean;
  flags?: "england" | "bigod" | "rebel" | "none";
  ruin?: number;
  lit?: boolean;
}> = ({ kind, x, y, s = 1, tod, t, built = 1, collapseAt, fallen, fire, flags = "england", ruin = 0, lit }) => {
  const P = PAL[tod];
  const sh: Shade = { L: P.stoneL, D: P.stoneD, win: P.win, lit: lit ?? (tod === "night" || tod === "dusk" || tod === "fire"), t, outline: C.ink };
  if (kind === "kenilworth") {
    sh.L = tod === "day" ? "#B07A62" : tod === "dawn" ? "#8E6A5C" : "#4A2E28";
    sh.D = tod === "day" ? "#7A4E3E" : "#2A1A16";
  }
  const clipH = 700 * clamp(built);
  const id = `cl-${kind}-${Math.round(x)}-${Math.round(clipH)}`;
  const k = collapseAt !== undefined ? t - collapseAt : fallen ? 99 : -1;
  const fallK = clamp(k / 1.4);
  const flag = (fx: number, fy: number, sc = 0.55) =>
    flags !== "none" && built > 0.98 && ruin < 0.3 ? <Banner x={fx} y={fy} s={sc} t={t} arms={flags === "bigod" ? "bigod" : flags === "england" ? "england" : "plain"} col={flags === "rebel" ? "#3E4A6B" : C.red} pole={sh.D} /> : null;

  let body: React.ReactNode = null;
  switch (kind) {
    case "rochester":
    case "keep": {
      const broken = k >= 0;
      body = (
        <g>
          {/* muralla exterior */}
          <Block x={-460} y={0} w={920} h={110} side={0.05} sh={sh} wins={0} rows={0} m={14} />
          <Drum x={-470} y={6} r={46} h={150} sh={sh} />
          <Drum x={470} y={6} r={46} h={150} sh={sh} />
          {/* antecuerpo */}
          <Block x={-210} y={-60} w={90} h={200} side={0.2} sh={sh} wins={1} rows={2} seed="fb" />
          {/* torre del homenaje */}
          <Block x={-130} y={-60} w={260} h={400} side={0.32} sh={sh} wins={2} rows={4} seed="kp" />
          <Block x={-150} y={-60} w={44} h={440} side={0.3} sh={sh} wins={0} rows={0} />
          <Block x={-22} y={-60} w={44} h={420} side={0.0} sh={sh} wins={0} rows={0} stones={false} />
          {!broken && <Block x={110} y={-60} w={44} h={440} side={0.3} sh={sh} wins={0} rows={0} />}
          {broken && (
            <g>
              <path d={`M100,-60 L100,-300 L118,-330 L140,-280 L152,-240 L178,-200 L178,-60Z`} fill={sh.D} />
              <g transform={`translate(${fallK * 70} ${fallK * fallK * 420}) rotate(${fallK * 38} 140 -300)`} opacity={1 - clamp((k - 1.2) / 0.4)}>
                <Block x={110} y={-300} w={44} h={200} side={0.3} sh={sh} wins={0} rows={0} />
                <rect x={100} y={-330} width={60} height={60} fill={sh.L} />
              </g>
              <path d="M90,-60 Q160,-110 260,-40 L260,-60Z" fill={sh.D} opacity={clamp(k / 1.2)} />
            </g>
          )}
          {kind === "rochester" && flag(-20, -490)}
          {broken && <DustBurst t={t} t0={collapseAt ?? -99} x={150} y={-120} s={1.1} col={tod === "night" ? "#4a4850" : "#9a8e7a"} />}
        </g>
      );
      break;
    }
    case "orford": {
      body = (
        <g>
          <path d="M-520,20 Q-300,-80 0,-80 Q300,-80 520,20Z" fill={P.hills[2]} />
          <Block x={-430} y={-10} w={860} h={90} side={0.04} sh={sh} wins={0} rows={0} m={12} />
          <Drum x={-420} y={-4} r={34} h={130} sh={sh} />
          <Drum x={420} y={-4} r={34} h={130} sh={sh} />
          {/* torre poligonal: caras verticales con sombreado */}
          {Array.from({ length: 7 }).map((_, i) => {
            const a0 = -PI / 2 + (i - 3) * (PI / 7);
            const xL = Math.sin(a0 - PI / 14) * 130;
            const xR = Math.sin(a0 + PI / 14) * 130;
            const lum = 0.55 + 0.45 * Math.cos(a0 + PI / 2 - 0.5);
            return <path key={i} d={`M${xL},-80 V-400 H${xR} V-80Z`} fill={lum > 0.75 ? sh.L : sh.D} opacity={1} />;
          })}
          <rect x={-130} y={-400} width={260} height={320} fill="url(#stones)" opacity={0.6} />
          <path d={merlons(-130, -400, 260, 14)} fill={sh.L} />
          {/* tres torretas que sobresalen */}
          <Block x={-178} y={-80} w={64} h={380} side={0.25} sh={sh} wins={1} rows={3} seed="o1" />
          <Block x={-30} y={-70} w={64} h={400} side={0.25} sh={sh} wins={1} rows={4} seed="o2" />
          <Block x={118} y={-80} w={60} h={380} side={0.3} sh={sh} wins={1} rows={3} seed="o3" />
          {flag(4, -470)}
        </g>
      );
      break;
    }
    case "dover": {
      body = (
        <g>
          <Block x={-620} y={0} w={1240} h={120} side={0.03} sh={sh} wins={0} rows={0} m={12} />
          {[-600, -400, -200, 200, 400, 600].map((xx) => (
            <Block key={xx} x={xx - 30} y={8} w={60} h={170} side={0.2} sh={sh} wins={0} rows={0} />
          ))}
          <Block x={-340} y={-60} w={680} h={110} side={0.03} sh={sh} wins={0} rows={0} m={12} />
          <Block x={-180} y={-80} w={360} h={360} side={0.3} sh={sh} wins={3} rows={3} seed="dv" />
          {[-200, -10, 170].map((xx) => <Block key={xx} x={xx} y={-80} w={40} h={400} side={0.2} sh={sh} wins={0} rows={0} />)}
          {flag(0, -480)}
        </g>
      );
      break;
    }
    case "gaillard": {
      body = (
        <g>
          {/* muralla festoneada del recinto interior */}
          <path d={`M-260,-40 ${Array.from({ length: 12 }).map((_, i) => `A22,22 0 0 1 ${-260 + (i + 1) * 43},-40`).join(" ")} V-170 H-260Z`} fill={sh.L} />
          <rect x={-260} y={-170} width={516} height={130} fill="url(#stones)" opacity={0.6} />
          <path d={merlons(-260, -170, 516, 12)} fill={sh.L} />
          <Drum x={70} y={-160} r={72} h={300} sh={sh} />
          <path d="M70,-160 L150,-180 L142,-420 L70,-460Z" fill={sh.D} />
          <Drum x={-420} y={40} r={46} h={200} sh={sh} />
          <Block x={-420} y={20} w={200} h={110} side={0.05} sh={sh} wins={0} rows={0} />
          <Drum x={-560} y={60} r={52} h={220} sh={sh} />
          {flag(70, -470)}
        </g>
      );
      break;
    }
    case "conwy": {
      body = (
        <g>
          {/* murallas de la ciudad que se alejan */}
          <path d="M-1100,40 L-700,10 L-640,10" stroke={sh.L} strokeWidth={34} fill="none" />
          {[-1060, -880].map((xx) => <Drum key={xx} x={xx} y={40} r={26} h={90} sh={sh} />)}
          <Block x={-560} y={0} w={1120} h={180} side={0.03} sh={sh} wins={0} rows={0} m={12} />
          {[-540, -360, -180, 0, 180, 360, 540].map((xx, i) => (
            <Drum key={xx} x={xx} y={10} r={56} h={300} sh={sh} cap={i % 2 === 0} />
          ))}
          <Block x={-460} y={-170} w={900} h={70} side={0.02} sh={sh} wins={8} rows={1} m={10} seed="cw" />
          {flag(-540, -350, 0.45)}
          {flag(540, -350, 0.45)}
        </g>
      );
      break;
    }
    case "kenilworth": {
      body = (
        <g>
          <Block x={-500} y={0} w={1000} h={110} side={0.03} sh={sh} wins={0} rows={0} m={12} />
          <Block x={-200} y={-50} w={380} h={330} side={0.3} sh={sh} wins={3} rows={3} seed="kw" />
          {[-220, 160].map((xx) => <Block key={xx} x={xx} y={-50} w={62} h={380} side={0.25} sh={sh} wins={0} rows={0} />)}
          <Block x={240} y={-30} w={220} h={160} side={0.1} sh={sh} wins={3} rows={1} seed="kh" />
          {flag(-10, -440)}
        </g>
      );
      break;
    }
    case "fram": {
      body = (
        <g>
          <path d="M-560,30 Q-300,-90 0,-90 Q300,-90 560,30Z" fill={P.hills[2]} />
          {/* empalizada y muros */}
          {Array.from({ length: 40 }).map((_, i) => {
            const xx = -480 + i * 24;
            const gone = ruin > 0 && rnd(`fr${i}`) < ruin;
            return gone ? null : <path key={i} d={`M${xx},-60 v-110 l10,-14 l10,14 v110Z`} fill={sh.D} />;
          })}
          <g opacity={1 - clamp(ruin * 1.3)}>
            <Block x={-140} y={-80} w={280} h={180} side={0.25} sh={sh} wins={3} rows={1} seed="fh" />
            <path d="M-160,-260 L0,-360 L160,-260Z" fill={sh.D} />
            <Block x={160} y={-80} w={90} h={300} side={0.3} sh={sh} wins={1} rows={2} seed="ft" />
          </g>
          {ruin > 0 && (
            <g>
              <path d={`M-160,-80 L-120,${-80 - 140 * (1 - ruin)} L-60,${-80 - 60 * (1 - ruin)} L20,${-80 - 120 * (1 - ruin)} L90,${-80 - 50 * (1 - ruin)} L180,${-80 - 200 * (1 - ruin)} L240,-80Z`} fill={sh.D} opacity={0.9} />
              {Array.from({ length: 14 }).map((_, i) => (
                <rect key={i} x={-300 + rnd(`rb${i}`) * 600} y={-70 + rnd(`rby${i}`) * 50} width={24} height={16} fill={sh.L} transform={`rotate(${rnd(`rbr${i}`) * 60})`} />
              ))}
            </g>
          )}
          {flag(205, -400)}
        </g>
      );
      break;
    }
  }
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <defs>
        <clipPath id={id}>
          <rect x={-1400} y={-clipH + 40} width={2800} height={clipH + 200} />
        </clipPath>
      </defs>
      <g clipPath={built < 1 ? `url(#${id})` : undefined}>{body}</g>
      {built < 1 && built > 0.02 && (
        <g stroke={C.ink} strokeWidth={4} opacity={0.9}>
          {Array.from({ length: 9 }).map((_, i) => {
            const xx = -200 + i * 50;
            return <line key={i} x1={xx} y1={40} x2={xx} y2={-clipH + 10} />;
          })}
          {Array.from({ length: Math.max(1, Math.floor(clipH / 60)) }).map((_, i) => (
            <line key={`h${i}`} x1={-210} y1={30 - i * 60} x2={210} y2={30 - i * 60} />
          ))}
        </g>
      )}
      {fire && (
        <g>
          <Fire t={t} x={-60} y={-380} s={1.2} />
          <Fire t={t + 1.3} x={90} y={-300} s={0.9} />
          <Smoke t={t} x={0} y={-450} s={1.6} col="#1a1512" op={0.6} />
        </g>
      )}
    </g>
  );
};
