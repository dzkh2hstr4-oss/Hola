import React from "react";
import { C, PI, deg, clamp, rnd } from "./lib";

// ------------------------------------------------------------------ personajes articulados
// Figura de silueta con cinemática directa. Ángulos en grados: 0 = hacia abajo,
// positivo = hacia delante (sentido en el que mira el personaje).
type Pose = { lh: number; lk: number; rh: number; rk: number; ls: number; le: number; rs: number; re: number; bob: number; lean: number; sit?: boolean };

export type Act =
  | "idle" | "walk" | "hammer" | "dig" | "carry" | "carryF" | "saw" | "write" | "sit" | "point" | "guard" | "reap"
  | "pull" | "cheer" | "ride" | "plough" | "pay" | "chisel" | "lay" | "kneel" | "talk" | "crank" | "push" | "fall";

const sn = Math.sin;
const strike = (ph: number) => {
  // ciclo de golpe: sube despacio (0-0.65) y cae rápido (0.65-0.78)
  const c = ((ph / (2 * PI)) % 1 + 1) % 1;
  if (c < 0.65) return Math.sin((c / 0.65) * PI * 0.5);
  if (c < 0.78) return 1 - (c - 0.65) / 0.13;
  return 0;
};

export const pose = (act: Act, ph: number): Pose => {
  const P: Pose = { lh: 3, lk: 2, rh: -3, rk: 2, ls: 8 + sn(ph * 0.5) * 2, le: 12, rs: -5, re: 14, bob: sn(ph * 0.5) * 0.8, lean: 0 };
  const walkLegs = (amp = 26) => {
    P.lh = amp * sn(ph);
    P.rh = -amp * sn(ph);
    P.lk = 6 + 34 * Math.max(0, -Math.cos(ph));
    P.rk = 6 + 34 * Math.max(0, Math.cos(ph));
    P.bob = -2.5 * Math.abs(Math.cos(ph));
  };
  switch (act) {
    case "walk":
      walkLegs();
      P.ls = -22 * sn(ph);
      P.rs = 22 * sn(ph);
      P.le = P.re = 20;
      P.lean = 3;
      break;
    case "carry":
      walkLegs(20);
      P.rs = 160;
      P.re = -150;
      P.ls = -18 * sn(ph);
      P.le = 20;
      P.lean = 6;
      break;
    case "carryF":
      walkLegs(18);
      P.rs = P.ls = 55;
      P.re = P.le = 55;
      P.lean = -4;
      break;
    case "plough":
      walkLegs(16);
      P.rs = P.ls = 62;
      P.re = P.le = 10;
      P.lean = 16;
      break;
    case "push":
      walkLegs(18);
      P.rs = P.ls = 78;
      P.re = P.le = 8;
      P.lean = 22;
      break;
    case "hammer": {
      const r = strike(ph);
      P.lh = 14; P.rh = -10; P.lk = 6; P.rk = 4;
      P.rs = 35 + 135 * r;
      P.re = 40 - 25 * r;
      P.ls = 45; P.le = 45;
      P.lean = 12 + 6 * (1 - r);
      break;
    }
    case "chisel": {
      const r = strike(ph * 1.6);
      P.lh = 20; P.rh = -6;
      P.rs = 50 + 40 * r; P.re = 40 - 10 * r;
      P.ls = 62; P.le = 30;
      P.lean = 22;
      break;
    }
    case "dig": {
      const r = strike(ph);
      P.lh = 16; P.rh = -14; P.lk = 10; P.rk = 6;
      P.rs = P.ls = 30 + 140 * r;
      P.re = P.le = 30 - 20 * r;
      P.lean = 28 - 16 * r;
      break;
    }
    case "saw":
      P.lh = 16; P.rh = -12;
      P.rs = 70 + 18 * sn(ph * 1.5); P.re = 18 - 14 * sn(ph * 1.5);
      P.ls = 55; P.le = 40;
      P.lean = 18;
      break;
    case "lay":
      P.lh = 30; P.rh = 10; P.lk = 40; P.rk = 50;
      P.rs = 70 + 10 * sn(ph); P.re = 20;
      P.ls = 60 + 10 * sn(ph + 1); P.le = 20;
      P.lean = 35;
      break;
    case "write":
      P.sit = true;
      P.rs = 58 + 4 * sn(ph * 3); P.re = 55 + 6 * sn(ph * 6);
      P.ls = 48; P.le = 62;
      P.lean = 16;
      break;
    case "sit":
      P.sit = true;
      P.rs = 30; P.re = 50; P.ls = 25; P.le = 50;
      P.lean = 4 + sn(ph * 0.5);
      break;
    case "talk":
      P.rs = 40 + 18 * sn(ph * 1.3); P.re = 40 + 10 * sn(ph * 2);
      P.ls = 10; P.le = 14;
      P.lean = 2;
      break;
    case "point":
      P.rs = 95; P.re = 2; P.ls = 6; P.le = 10; P.lean = 4;
      break;
    case "pay":
      P.rs = 72 + 4 * sn(ph); P.re = 8; P.ls = 6; P.le = 14; P.lean = 6;
      break;
    case "guard":
      P.rs = 22; P.re = 62; P.ls = 6 + sn(ph * 0.4) * 2; P.le = 10;
      break;
    case "reap":
      P.lh = 22; P.rh = -16; P.lk = 12;
      P.rs = P.ls = 55 + 45 * sn(ph);
      P.re = P.le = 10;
      P.lean = 26;
      break;
    case "pull":
      P.lh = 28; P.rh = -22; P.lk = 18; P.rk = 2;
      P.rs = 82 + 10 * sn(ph); P.ls = 78 + 10 * sn(ph);
      P.re = P.le = 4;
      P.lean = -18 + 6 * sn(ph);
      break;
    case "crank":
      P.lh = 14; P.rh = -10;
      P.rs = 75 + 35 * sn(ph); P.re = 30 + 25 * Math.cos(ph);
      P.ls = 75 + 35 * sn(ph + PI); P.le = 30 + 25 * Math.cos(ph + PI);
      P.lean = 14;
      break;
    case "cheer":
      P.rs = 160 + 10 * sn(ph * 2); P.re = 10; P.ls = 150 + 10 * sn(ph * 2 + 1); P.le = 10;
      break;
    case "ride":
      P.sit = true;
      P.lh = 50; P.rh = 50; P.lk = 75; P.rk = 75;
      P.rs = 45; P.re = 50; P.ls = 40; P.le = 50;
      P.bob = sn(ph * 2) * 2;
      break;
    case "kneel":
      P.lh = 85; P.lk = 85; P.rh = 0; P.rk = 95;
      P.rs = 40; P.re = 60; P.ls = 35; P.le = 60;
      P.lean = 12;
      P.bob = 22;
      break;
    case "fall":
      P.lh = 40; P.rh = -30; P.rs = 150; P.ls = 120; P.lean = -40;
      break;
  }
  return P;
};

const J = (x: number, y: number, a: number, l: number): [number, number] => [x + l * Math.sin(deg(a)), y + l * Math.cos(deg(a))];

export type Kit = {
  hat?: "hood" | "crown" | "helm" | "coif" | "cap" | "veil" | "mitre" | "none" | "kettle";
  tool?: "hammer" | "pick" | "spear" | "torch" | "quill" | "sack" | "stone" | "banner" | "scythe" | "staff" | "crossbow" | "saw" | "coin" | "shovel" | "chisel" | "basket" | "rope" | "timber" | "scroll" | "sword" | "tongs";
  robe?: boolean;
  cloak?: boolean;
  col?: string;
  bannerCol?: string;
  belly?: number;
};

export const Figure: React.FC<{ x: number; y: number; s?: number; face?: number; act?: Act; ph?: number; kit?: Kit; t?: number; op?: number }> = ({ x, y, s = 1, face = 1, act = "idle", ph = 0, kit = {}, t = 0, op = 1 }) => {
  const P = pose(act, ph);
  const col = kit.col ?? C.ink;
  const sitOff = P.sit ? 40 : 0;
  const hip: [number, number] = [0, -80 + sitOff + P.bob];
  const lk = J(hip[0] - 2, hip[1], P.lh, 42);
  const la = J(lk[0], lk[1], P.lh - P.lk, 40);
  const rk = J(hip[0] + 2, hip[1], P.rh, 42);
  const ra = J(rk[0], rk[1], P.rh - P.rk, 40);
  const sh: [number, number] = [0, hip[1] - 54];
  const le = J(sh[0], sh[1], P.ls, 31);
  const lw = J(le[0], le[1], P.ls + P.le, 29);
  const re = J(sh[0], sh[1], P.rs, 31);
  const rw = J(re[0], re[1], P.rs + P.re, 29);
  const head: [number, number] = [2, sh[1] - 20];
  const belly = kit.belly ?? 0;
  const robe = kit.robe;
  const leg = (k: [number, number], a: [number, number], hx: number) => (
    <g>
      <path d={`M${hx},${hip[1]}L${k[0]},${k[1]}L${a[0]},${a[1]}`} stroke={col} strokeWidth={11} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d={`M${a[0] - 3},${a[1] + 1}L${a[0] + 12},${a[1] + 2}`} stroke={col} strokeWidth={8} strokeLinecap="round" />
    </g>
  );
  const fa = P.rs + P.re; // ángulo del antebrazo derecho
  const tool = () => {
    const [hx, hy] = rw;
    const dir = (a: number, l: number) => J(hx, hy, a, l);
    switch (kit.tool) {
      case "hammer": {
        const e = dir(fa, 30);
        const n = deg(fa + 90);
        return <g><line x1={hx} y1={hy} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={4} /><line x1={e[0] - 9 * Math.sin(n)} y1={e[1] - 9 * Math.cos(n)} x2={e[0] + 9 * Math.sin(n)} y2={e[1] + 9 * Math.cos(n)} stroke={col} strokeWidth={9} /></g>;
      }
      case "pick":
      case "shovel": {
        const e = dir(fa, 48);
        const n = deg(fa + 90);
        return kit.tool === "pick" ? (
          <g><line x1={hx} y1={hy} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={4} /><path d={`M${e[0] - 20 * Math.sin(n)},${e[1] - 20 * Math.cos(n)} Q${e[0]},${e[1] + 6} ${e[0] + 20 * Math.sin(n)},${e[1] + 20 * Math.cos(n)}`} stroke={col} strokeWidth={5} fill="none" /></g>
        ) : (
          <g><line x1={hx} y1={hy} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={4} /><ellipse cx={e[0]} cy={e[1]} rx={8} ry={13} fill={col} transform={`rotate(${-fa} ${e[0]} ${e[1]})`} /></g>
        );
      }
      case "chisel": {
        const e = dir(fa, 16);
        return <line x1={hx} y1={hy} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={5} />;
      }
      case "tongs": {
        const e = dir(fa, 40);
        return <line x1={hx} y1={hy} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={3} />;
      }
      case "spear":
        return <g><line x1={hx} y1={hy + 60} x2={hx + 4} y2={hy - 120} stroke={col} strokeWidth={4} /><path d={`M${hx + 4},${hy - 138}L${hx},${hy - 118}L${hx + 9},${hy - 118}Z`} fill={col} /></g>;
      case "staff":
        return <line x1={hx} y1={hy + 50} x2={hx + 10} y2={hy - 70} stroke={col} strokeWidth={4} />;
      case "banner": {
        const w = sn(t * 4) * 6;
        return (
          <g>
            <line x1={hx} y1={hy + 50} x2={hx} y2={hy - 170} stroke={col} strokeWidth={4} />
            <path d={`M${hx},${hy - 168} Q${hx + 30},${hy - 175 + w} ${hx + 62},${hy - 166 - w} L${hx + 60},${hy - 120 - w} Q${hx + 30},${hy - 128 + w} ${hx},${hy - 120}Z`} fill={kit.bannerCol ?? C.red} />
          </g>
        );
      }
      case "torch":
        return (
          <g>
            <line x1={hx} y1={hy + 6} x2={hx + 6} y2={hy - 36} stroke={col} strokeWidth={4} />
            <circle cx={hx + 6} cy={hy - 46} r={40} fill="url(#glow)" opacity={0.7} />
            <path d={`M${hx + 1},${hy - 38} Q${hx + 4 + sn(t * 12) * 3},${hy - 62 - sn(t * 9) * 6} ${hx + 8},${hy - 66} Q${hx + 12},${hy - 50} ${hx + 11},${hy - 38}Z`} fill="#FFC060" />
          </g>
        );
      case "quill": {
        const e = dir(fa - 160, 22);
        return <line x1={hx} y1={hy} x2={e[0]} y2={e[1]} stroke={C.vellum} strokeWidth={2} />;
      }
      case "sack":
        return <ellipse cx={sh[0] + 6} cy={sh[1] - 8} rx={22} ry={16} fill={kit.col ? kit.col : "#3A3127"} />;
      case "basket":
        return <path d={`M${sh[0] - 4},${sh[1] - 8} l26,-10 l8,26 l-26,10Z`} fill="#3A3127" />;
      case "stone":
        return <rect x={(lw[0] + rw[0]) / 2 - 18} y={(lw[1] + rw[1]) / 2 - 20} width={36} height={24} fill="#8A8170" stroke={col} strokeWidth={2} />;
      case "timber":
        return <rect x={sh[0] - 70} y={sh[1] - 14} width={150} height={10} fill="#4A3826" transform={`rotate(-6 ${sh[0]} ${sh[1]})`} />;
      case "scythe": {
        const e = dir(fa, 70);
        return <g><line x1={hx} y1={hy} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={4} /><path d={`M${e[0]},${e[1]} q30,6 52,-10`} stroke={col} strokeWidth={4} fill="none" /></g>;
      }
      case "crossbow":
        return <g><line x1={hx - 10} y1={hy} x2={hx + 40} y2={hy - 6} stroke={col} strokeWidth={5} /><path d={`M${hx + 30},${hy - 24} q10,18 0,34`} stroke={col} strokeWidth={3} fill="none" /></g>;
      case "saw": {
        const e = dir(fa, 50);
        return <line x1={hx} y1={hy} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={8} />;
      }
      case "coin":
        return <circle cx={hx + 6} cy={hy} r={6} fill="url(#silverG)" />;
      case "scroll":
        return <rect x={hx - 4} y={hy - 18} width={10} height={26} rx={3} fill={C.vellum2} />;
      case "rope":
        return <line x1={hx} y1={hy} x2={hx + 400} y2={hy - 60} stroke={col} strokeWidth={2} />;
      case "sword":
        return <line x1={hx} y1={hy} x2={hx + 8} y2={hy + 70} stroke={col} strokeWidth={5} />;
      default:
        return null;
    }
  };
  const hat = () => {
    const [hx, hy] = head;
    switch (kit.hat) {
      case "hood":
        return <path d={`M${hx - 16},${hy + 14} Q${hx - 18},${hy - 18} ${hx - 2},${hy - 17} Q${hx + 14},${hy - 16} ${hx + 14},${hy - 2} L${hx + 10},${hy + 16}Z`} fill={col} />;
      case "crown":
        return <path d={`M${hx - 12},${hy - 9} l0,-14 l6,7 l6,-10 l6,10 l6,-7 l0,14Z`} fill={C.gold} />;
      case "helm":
        return <g><path d={`M${hx - 13},${hy - 2} Q${hx - 13},${hy - 20} ${hx},${hy - 22} Q${hx + 13},${hy - 20} ${hx + 13},${hy - 2}Z`} fill={col} /><rect x={hx + 1} y={hy - 4} width={3} height={14} fill={col} /></g>;
      case "kettle":
        return <path d={`M${hx - 21},${hy - 4} L${hx + 21},${hy - 4} L${hx + 12},${hy - 10} Q${hx},${hy - 26} ${hx - 12},${hy - 10}Z`} fill={col} />;
      case "coif":
        return <path d={`M${hx - 14},${hy + 10} Q${hx - 15},${hy - 16} ${hx},${hy - 16} Q${hx + 15},${hy - 16} ${hx + 14},${hy + 10}Z`} fill={col} />;
      case "cap":
        return <path d={`M${hx - 13},${hy - 4} Q${hx},${hy - 24} ${hx + 15},${hy - 6}Z`} fill={col} />;
      case "veil":
        return <path d={`M${hx - 15},${hy + 22} Q${hx - 18},${hy - 18} ${hx},${hy - 16} Q${hx + 16},${hy - 14} ${hx + 6},${hy + 4}`} fill={col} />;
      default:
        return null;
    }
  };
  return (
    <g transform={`translate(${x} ${y}) scale(${s * face} ${s})`} opacity={op}>
      {!robe && leg(rk, ra, 2)}
      {!robe && leg(lk, la, -2)}
      {robe && <path d={`M-15,${sh[1] + 4} L15,${sh[1] + 4} L${26},${P.sit ? hip[1] + 10 : -2} L${-26},${P.sit ? hip[1] + 10 : -2}Z`} fill={col} />}
      {robe && P.sit && <path d={`M-20,${hip[1]} L40,${hip[1]} L44,${hip[1] + 40} L30,${hip[1] + 40}Z`} fill={col} />}
      <g transform={`rotate(${-P.lean} ${hip[0]} ${hip[1]})`}>
        {/* brazo trasero */}
        <path d={`M${sh[0]},${sh[1]}L${le[0]},${le[1]}L${lw[0]},${lw[1]}`} stroke={col} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        {/* túnica */}
        <path d={`M-13,${sh[1] - 2} L13,${sh[1] - 2} Q${16 + belly},${hip[1] - 20} ${22 + belly * 0.6},${hip[1] + 18} L-22,${hip[1] + 18}Z`} fill={col} />
        {kit.cloak && <path d={`M-12,${sh[1]} Q-34,${hip[1]} -30,${hip[1] + 30} L-8,${hip[1] + 20}Z`} fill={col} />}
        <rect x={-4} y={sh[1] - 12} width={9} height={12} fill={col} />
        <circle cx={head[0]} cy={head[1]} r={12.5} fill={col} />
        {/* nariz */}
        <path d={`M${head[0] + 11},${head[1] - 3} l5,5 l-5,1Z`} fill={col} />
        {hat()}
        {/* brazo delantero */}
        <path d={`M${sh[0]},${sh[1]}L${re[0]},${re[1]}L${rw[0]},${rw[1]}`} stroke={col} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        {tool()}
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ animales
export const Horse: React.FC<{ x: number; y: number; s?: number; face?: number; ph?: number; col?: string; rider?: boolean; riderKit?: Kit; t?: number; gallop?: boolean }> = ({ x, y, s = 1, face = 1, ph = 0, col = C.ink, rider, riderKit, t = 0, gallop }) => {
  const a = gallop ? 34 : 22;
  const legs = [
    { hx: 44, a: a * sn(ph), k: 30 * Math.max(0, Math.cos(ph)) },
    { hx: 36, a: a * sn(ph + PI), k: 30 * Math.max(0, Math.cos(ph + PI)) },
    { hx: -40, a: a * sn(ph + PI * 0.5), k: -30 * Math.max(0, Math.cos(ph + PI * 0.5)) },
    { hx: -48, a: a * sn(ph + PI * 1.5), k: -30 * Math.max(0, Math.cos(ph + PI * 1.5)) },
  ];
  const bob = (gallop ? 5 : 2) * sn(ph * 2);
  const by = -112 + bob;
  return (
    <g transform={`translate(${x} ${y}) scale(${s * face} ${s})`}>
      {legs.map((l, i) => {
        const k = J(l.hx, by + 10, l.a, 46);
        const f = J(k[0], k[1], l.a - l.k, 46);
        return <path key={i} d={`M${l.hx},${by + 10}L${k[0]},${k[1]}L${f[0]},${f[1]}`} stroke={col} strokeWidth={10} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
      })}
      <ellipse cx={0} cy={by} rx={62} ry={27} fill={col} />
      <path d={`M40,${by - 14} L72,${by - 64} L84,${by - 70} L106,${by - 46} L98,${by - 38} L76,${by - 44} L58,${by + 4}Z`} fill={col} />
      <path d={`M76,${by - 70} l4,-12 l6,10Z`} fill={col} />
      <path d={`M-58,${by - 8} Q-${84 + sn(t * 3) * 4},${by + 10} -${76 + sn(t * 3) * 6},${by + 52}`} stroke={col} strokeWidth={9} fill="none" strokeLinecap="round" />
      {rider && <Figure x={-4} y={by + 54} act="ride" ph={ph} kit={riderKit} t={t} />}
    </g>
  );
};

export const Ox: React.FC<{ x: number; y: number; s?: number; face?: number; ph?: number; col?: string }> = ({ x, y, s = 1, face = 1, ph = 0, col = C.ink }) => {
  const legs = [40, 28, -36, -48].map((hx, i) => {
    const a = 14 * sn(ph + (i % 2 ? PI : 0) + (i > 1 ? PI / 2 : 0));
    return { hx, a };
  });
  return (
    <g transform={`translate(${x} ${y}) scale(${s * face} ${s})`}>
      {legs.map((l, i) => {
        const e = J(l.hx, -60, l.a, 58);
        return <line key={i} x1={l.hx} y1={-60} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={13} strokeLinecap="round" />;
      })}
      <path d="M-66,-62 Q-70,-112 -20,-116 L44,-112 Q72,-108 70,-70 L60,-48 L-60,-46Z" fill={col} />
      <path d="M58,-104 L96,-92 L100,-66 L80,-60 L62,-70Z" fill={col} />
      <path d="M82,-98 q8,-20 22,-18 M78,-100 q-6,-18 -18,-20" stroke={col} strokeWidth={4} fill="none" />
    </g>
  );
};

export const Pig: React.FC<{ x: number; y: number; s?: number; face?: number; ph?: number; col?: string; fat?: number }> = ({ x, y, s = 1, face = 1, ph = 0, col = "#2A1F1C", fat = 1 }) => {
  const by = -30 - Math.abs(sn(ph)) * 2;
  return (
    <g transform={`translate(${x} ${y}) scale(${s * face} ${s})`}>
      {[22, 14, -18, -26].map((hx, i) => {
        const a = 24 * sn(ph + (i % 2 ? PI : 0));
        const e = J(hx, by + 8, a, 20);
        return <line key={i} x1={hx} y1={by + 8} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={7} strokeLinecap="round" />;
      })}
      <ellipse cx={0} cy={by} rx={36 * fat} ry={21 * fat} fill={col} />
      <ellipse cx={34 * fat} cy={by - 4} rx={15} ry={13} fill={col} />
      <rect x={44 * fat} y={by - 6} width={9} height={10} rx={3} fill={col} />
      <path d={`M${26 * fat},${by - 14} l8,-12 l4,12Z`} fill={col} />
      <path d={`M${-36 * fat},${by - 6} q-10,-8 -6,-14 q6,-2 4,6`} stroke={col} strokeWidth={2.5} fill="none" />
    </g>
  );
};

// ------------------------------------------------------------------ objetos
export const Wheel: React.FC<{ x: number; y: number; r: number; a: number; col?: string; w?: number }> = ({ x, y, r, a, col = C.ink, w = 5 }) => (
  <g transform={`translate(${x} ${y}) rotate(${a})`}>
    <circle r={r} fill="none" stroke={col} strokeWidth={w} />
    {[0, 45, 90, 135].map((k) => (
      <line key={k} x1={-r * Math.cos(deg(k))} y1={-r * Math.sin(deg(k))} x2={r * Math.cos(deg(k))} y2={r * Math.sin(deg(k))} stroke={col} strokeWidth={w * 0.6} />
    ))}
    <circle r={r * 0.15} fill={col} />
  </g>
);

export const Cart: React.FC<{ x: number; y: number; s?: number; face?: number; t: number; speed?: number; load?: "stone" | "timber" | "sacks" | "none"; col?: string; oxen?: boolean }> = ({ x, y, s = 1, face = 1, t, speed = 20, load = "stone", col = C.ink, oxen = true }) => {
  const a = ((t * speed) / (2 * PI * 34)) * 360;
  const ph = t * 3.2;
  return (
    <g transform={`translate(${x} ${y}) scale(${s * face} ${s})`}>
      {oxen && <Ox x={200} y={0} ph={ph} col={col} />}
      {oxen && <line x1={60} y1={-60} x2={150} y2={-80} stroke={col} strokeWidth={5} />}
      <rect x={-90} y={-92} width={160} height={36} fill={col} />
      <Wheel x={-30} y={-34} r={34} a={a} col={col} />
      {load === "stone" && [0, 1, 2, 3, 4].map((i) => <rect key={i} x={-84 + (i % 3) * 50} y={-130 - Math.floor(i / 3) * 34} width={46} height={32} fill="#8A8170" stroke={col} strokeWidth={3} />)}
      {load === "timber" && [0, 1, 2].map((i) => <rect key={i} x={-120} y={-104 - i * 13} width={230} height={12} rx={5} fill="#5A4430" stroke={col} strokeWidth={2} />)}
      {load === "sacks" && [0, 1, 2].map((i) => <ellipse key={i} cx={-60 + i * 50} cy={-106} rx={26} ry={18} fill="#6E5E45" stroke={col} strokeWidth={2} />)}
    </g>
  );
};

export const Boat: React.FC<{ x: number; y: number; s?: number; face?: number; t: number; load?: boolean; col?: string; sail?: string }> = ({ x, y, s = 1, face = 1, t, load = true, col = C.ink, sail = "#D9C9A3" }) => {
  const bob = sn(t * 1.6) * 4;
  const roll = sn(t * 1.2) * 2;
  return (
    <g transform={`translate(${x} ${y + bob}) rotate(${roll}) scale(${s * face} ${s})`}>
      <path d="M-160,-40 Q-150,20 -100,26 L110,26 Q160,20 175,-48 L140,-36 L-130,-36Z" fill={col} />
      <line x1={0} y1={-36} x2={0} y2={-270} stroke={col} strokeWidth={6} />
      <path d={`M-90,-250 Q${0 + sn(t) * 8},-${240 - 12} 90,-250 L${96 + sn(t * 1.3) * 6},-80 Q0,-${62 + sn(t) * 6} -${96 + sn(t * 1.3) * 6},-80Z`} fill={sail} stroke={col} strokeWidth={3} />
      <path d="M-30,-210 h60 M0,-240 v130" stroke={C.red} strokeWidth={10} opacity={0.6} />
      {load && [0, 1, 2].map((i) => <rect key={i} x={-120 + i * 60} y={-64} width={50} height={28} fill="#8A8170" stroke={col} strokeWidth={3} />)}
    </g>
  );
};

export const Water: React.FC<{ t: number; y: number; col?: string; hi?: string; h?: number; x0?: number; x1?: number }> = ({ t, y, col = C.sea, hi = "#9DB0B6", h = 900, x0 = -900, x1 = 2820 }) => (
  <g>
    <rect x={x0} y={y} width={x1 - x0} height={h} fill={col} />
    {Array.from({ length: 34 }).map((_, i) => {
      const yy = y + 8 + (i % 17) * 18 + Math.floor(i / 17) * 6;
      const xx = x0 + ((rnd(`w${i}`) * (x1 - x0) + t * (12 + (i % 5) * 4)) % (x1 - x0));
      const w = 60 + rnd(`ww${i}`) * 140;
      return <line key={i} x1={xx} y1={yy} x2={xx + w} y2={yy} stroke={hi} strokeWidth={2} opacity={0.25 + 0.2 * sn(t * 2 + i)} />;
    })}
  </g>
);

export const Tree: React.FC<{ x: number; y: number; s?: number; t: number; col?: string; kind?: "oak" | "pine" | "bare" }> = ({ x, y, s = 1, t, col = C.ink, kind = "oak" }) => {
  const sway = sn(t * 0.9 + x) * 2;
  if (kind === "pine")
    return (
      <g transform={`translate(${x} ${y}) scale(${s}) rotate(${sway * 0.5})`}>
        <rect x={-4} y={-30} width={8} height={30} fill={col} />
        <path d="M0,-150 L34,-30 L-34,-30Z" fill={col} />
      </g>
    );
  if (kind === "bare")
    return (
      <g transform={`translate(${x} ${y}) scale(${s}) rotate(${sway * 0.4})`} stroke={col} fill="none" strokeLinecap="round">
        <path d="M0,0 L0,-90 M0,-60 L-30,-100 M0,-75 L26,-118 M-30,-100 L-44,-120 M26,-118 L40,-130 M0,-90 L4,-130" strokeWidth={6} />
      </g>
    );
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d="M-5,0 L-3,-60 L3,-60 L6,0Z" fill={col} />
      <g transform={`rotate(${sway} 0 -60)`}>
        <circle cx={0} cy={-90} r={38} fill={col} />
        <circle cx={-30} cy={-70} r={26} fill={col} />
        <circle cx={30} cy={-72} r={28} fill={col} />
        <circle cx={10} cy={-118} r={24} fill={col} />
      </g>
    </g>
  );
};

export const Tent: React.FC<{ x: number; y: number; s?: number; t: number; col?: string; flag?: string }> = ({ x, y, s = 1, t, col = "#3B2E26", flag = C.red }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M-80,0 L0,-110 L80,0Z" fill={col} />
    <path d="M-10,0 L0,-60 L10,0Z" fill="#000" opacity={0.6} />
    <line x1={0} y1={-110} x2={0} y2={-150} stroke={col} strokeWidth={3} />
    <path d={`M0,-150 l${30 + sn(t * 5) * 4},${6 + sn(t * 4) * 3} l-30,8Z`} fill={flag} />
  </g>
);

// Trebuchet con ciclo de disparo (period s). Devuelve también el proyectil.
export const Trebuchet: React.FC<{ x: number; y: number; s?: number; t: number; period?: number; col?: string; face?: number; target?: [number, number] }> = ({ x, y, s = 1, t, period = 5, col = C.ink, face = 1, target }) => {
  const c = (t % period) / period;
  let arm = -35;
  if (c > 0.3 && c < 0.42) arm = -35 + ((c - 0.3) / 0.12) * 125;
  else if (c >= 0.42 && c < 0.75) arm = 90 - ((c - 0.42) / 0.33) * 125;
  else if (c >= 0.75) arm = -35;
  const a = deg(arm);
  const L1 = 170;
  const tip: [number, number] = [-Math.cos(a) * L1, -60 - 140 - Math.sin(a) * L1];
  return (
    <g>
      <g transform={`translate(${x} ${y}) scale(${s * face} ${s})`}>
        <path d="M-70,0 L0,-200 L70,0 M-50,-60 L50,-60" stroke={col} strokeWidth={9} fill="none" />
        <rect x={-80} y={-12} width={160} height={12} fill={col} />
        <g transform={`translate(0 -200) rotate(${-arm})`}>
          <line x1={-L1} y1={0} x2={60} y2={0} stroke={col} strokeWidth={8} />
          <rect x={50} y={0} width={40} height={50} fill={col} />
        </g>
        {c < 0.42 && <line x1={tip[0] + 0} y1={tip[1] + 60} x2={tip[0] + 10} y2={-10} stroke={col} strokeWidth={2} />}
      </g>
      {target && c > 0.4 && c < 0.75 && (() => {
        const k = (c - 0.4) / 0.35;
        const sx = x - 120 * s * face;
        const sy = y - 360 * s;
        const px = sx + (target[0] - sx) * k;
        const py = sy + (target[1] - sy) * k - Math.sin(k * PI) * 260;
        return <circle cx={px} cy={py} r={9 * s} fill={col} />;
      })()}
    </g>
  );
};

// Grúa de rueda de andar (treadwheel) con piedra izada
export const Crane: React.FC<{ x: number; y: number; s?: number; t: number; col?: string; lift?: number }> = ({ x, y, s = 1, t, col = C.ink, lift }) => {
  const k = lift ?? (Math.sin(t * 0.6) * 0.5 + 0.5);
  const a = t * 40;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <Wheel x={0} y={-90} r={86} a={a} col={col} w={7} />
      <rect x={-12} y={-90} width={24} height={90} fill={col} />
      <Figure x={-10} y={-14} s={0.62} act="walk" ph={t * 4} kit={{ col }} />
      <path d="M0,-90 L40,-330 L230,-380" stroke={col} strokeWidth={10} fill="none" />
      <line x1={40} y1={-330} x2={60} y2={0} stroke={col} strokeWidth={8} />
      <line x1={230} y1={-380} x2={230} y2={-300 + k * 220} stroke={col} strokeWidth={2} />
      <rect x={208} y={-300 + k * 220} width={44} height={30} fill="#8A8170" stroke={col} strokeWidth={3} />
    </g>
  );
};

export const Banner: React.FC<{ x: number; y: number; s?: number; t: number; col?: string; arms?: "bigod" | "england" | "rebel" | "plain"; pole?: string }> = ({ x, y, s = 1, t, col = C.red, arms = "plain", pole = C.ink }) => {
  const w = (k: number) => sn(t * 3 + k) * 8;
  const d = `M0,-200 Q40,${-206 + w(0)} 80,${-198 - w(1)} L80,${-128 - w(2)} Q40,${-136 + w(3)} 0,-128Z`;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <line x1={0} y1={0} x2={0} y2={-210} stroke={pole} strokeWidth={5} />
      <path d={d} fill={arms === "bigod" ? C.gold : col} />
      {arms === "bigod" && <path d={`M32,-196 h16 v66 h-16Z M4,-172 h74 v16 h-74Z`} fill={C.red} />}
      {arms === "england" && (
        <g fill={C.gold}>
          <path d="M20,-186 l30,0 l-6,6 l-24,0Z M20,-166 l30,0 l-6,6 l-24,0Z M20,-146 l30,0 l-6,6 l-24,0Z" />
        </g>
      )}
    </g>
  );
};

// Penique de plata (cruz corta) visto en 3D: a = ángulo de giro en grados
export const Penny: React.FC<{ x: number; y: number; r?: number; a?: number; tilt?: number; op?: number }> = ({ x, y, r = 40, a = 0, tilt = 0, op = 1 }) => {
  const sx = Math.cos(deg(a));
  const edge = Math.abs(Math.sin(deg(a))) * r * 0.09;
  const front = sx >= 0;
  return (
    <g transform={`translate(${x} ${y}) rotate(${tilt})`} opacity={op}>
      <ellipse cx={edge * (front ? -1 : 1)} cy={0} rx={Math.max(1, Math.abs(sx) * r)} ry={r} fill="#5C6266" />
      <g transform={`scale(${Math.max(0.02, Math.abs(sx))} 1)`}>
        <circle r={r} fill="url(#silverG)" />
        <circle r={r * 0.9} fill="none" stroke="#7A8186" strokeWidth={r * 0.04} strokeDasharray={`${r * 0.05} ${r * 0.06}`} />
        {front ? (
          <g stroke="#6B7378" strokeWidth={r * 0.06} fill="none">
            <circle r={r * 0.62} />
            <path d={`M0,${-r * 0.55} V${r * 0.55} M${-r * 0.55},0 H${r * 0.55}`} strokeWidth={r * 0.1} />
            {[[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([i, j], k) => (
              <circle key={k} cx={i * r * 0.28} cy={j * r * 0.28} r={r * 0.07} fill="#6B7378" stroke="none" />
            ))}
          </g>
        ) : (
          <g fill="#6B7378">
            <circle r={r * 0.32} cy={-r * 0.05} />
            <path d={`M${-r * 0.3},${-r * 0.3} l${r * 0.1},${-r * 0.2} l${r * 0.1},${r * 0.12} l${r * 0.1},${-r * 0.16} l${r * 0.1},${r * 0.16} l${r * 0.1},${-r * 0.12} l${r * 0.1},${r * 0.2}Z`} />
            <rect x={-r * 0.36} y={r * 0.22} width={r * 0.72} height={r * 0.2} />
          </g>
        )}
        <ellipse cx={-r * 0.3} cy={-r * 0.35} rx={r * 0.25} ry={r * 0.12} fill="#fff" opacity={0.35} transform="rotate(-35)" />
      </g>
    </g>
  );
};

// Pila de peniques
export const CoinStack: React.FC<{ x: number; y: number; n: number; r?: number }> = ({ x, y, n, r = 30 }) => (
  <g transform={`translate(${x} ${y})`}>
    {Array.from({ length: n }).map((_, i) => (
      <g key={i} transform={`translate(${(rnd(`cst${i}`) - 0.5) * 3} ${-i * r * 0.12})`}>
        <ellipse cx={0} cy={r * 0.06} rx={r} ry={r * 0.32} fill="#5C6266" />
        <ellipse cx={0} cy={0} rx={r} ry={r * 0.32} fill="url(#silverG)" />
      </g>
    ))}
  </g>
);

export const Building: React.FC<{ x: number; y: number; w: number; h: number; col?: string; roof?: string; s?: number }> = ({ x, y, w, h, col = C.ink, roof, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-w / 2} y={-h} width={w} height={h} fill={col} />
    <path d={`M${-w / 2 - 10},${-h} L0,${-h - w * 0.45} L${w / 2 + 10},${-h}Z`} fill={roof ?? col} />
    <rect x={-8} y={-26} width={16} height={26} fill="#000" opacity={0.4} />
  </g>
);

export const clampN = clamp;
