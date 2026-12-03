// Low-poly building blocks for the "¿Qué haces?" horror stories.
import React from "react";
import * as THREE from "three";

export type V3 = [number, number, number];

export const rng = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
};

type BoxProps = {
  p: V3;
  s: V3;
  c: string;
  e?: string;
  ei?: number;
  r?: V3;
  o?: number;
  basic?: boolean;
};

// Flat-shaded box: the whole look is built from these.
export const Box: React.FC<BoxProps> = ({ p, s, c, e, ei = 1, r, o, basic }) => (
  <mesh position={p} rotation={r ?? [0, 0, 0]} castShadow={!basic && o === undefined} receiveShadow={!basic}>
    <boxGeometry args={s} />
    {basic ? (
      <meshBasicMaterial color={c} transparent={o !== undefined} opacity={o ?? 1} toneMapped={false} />
    ) : (
      <meshLambertMaterial
        color={c}
        flatShading
        emissive={e ?? "#000000"}
        emissiveIntensity={e ? ei : 0}
        transparent={o !== undefined}
        opacity={o ?? 1}
      />
    )}
  </mesh>
);

export const Glow: React.FC<{ p: V3; s: [number, number]; c: string; o: number; r?: V3 }> = ({ p, s, c, o, r }) => (
  <mesh position={p} rotation={r ?? [-Math.PI / 2, 0, 0]}>
    <planeGeometry args={s} />
    <meshBasicMaterial
      color={c}
      transparent
      opacity={o}
      blending={THREE.AdditiveBlending}
      depthWrite={false}
      toneMapped={false}
    />
  </mesh>
);

// Faceless dark silhouette, ~1.85 m.
export const Figure: React.FC<{ p: V3; ry?: number; phone?: boolean; scale?: number; pyjama?: boolean; barefoot?: boolean; step?: number }> = ({
  p,
  ry = 0,
  phone,
  scale = 1,
  pyjama,
  barefoot,
  step = 0,
}) => {
  const c = pyjama ? "#3c4a7a" : "#0b0b12";
  return (
    <group position={p} rotation={[0, ry, 0]} scale={scale}>
      {barefoot ? (
        <>
          <mesh position={[-0.08, 0.04, 0.06 + step * 0.12]}>
            <boxGeometry args={[0.09, 0.06, 0.24]} />
            <meshLambertMaterial color="#9c8476" flatShading />
          </mesh>
          <mesh position={[0.08, 0.04, 0.06 - step * 0.12]}>
            <boxGeometry args={[0.09, 0.06, 0.24]} />
            <meshLambertMaterial color="#9c8476" flatShading />
          </mesh>
        </>
      ) : null}
      <mesh position={[0, 0.48, 0]}>
        <cylinderGeometry args={[0.16, 0.12, 0.95, 6]} />
        <meshLambertMaterial color={pyjama ? "#2c3760" : "#08080d"} flatShading />
      </mesh>
      <mesh position={[0, 1.22, 0]}>
        <cylinderGeometry args={[0.15, 0.2, 0.62, 6]} />
        <meshLambertMaterial color={c} flatShading />
      </mesh>
      <mesh position={[0, 1.7, 0]}>
        <icosahedronGeometry args={[0.15, 0]} />
        <meshLambertMaterial color={pyjama ? "#c99a7c" : "#0b0b12"} flatShading />
      </mesh>
      <mesh position={[-0.25, 1.15, 0]} rotation={[0, 0, 0.12]}>
        <cylinderGeometry args={[0.045, 0.04, 0.68, 5]} />
        <meshLambertMaterial color={c} flatShading />
      </mesh>
      {phone ? (
        <>
          <mesh position={[0.18, 1.5, 0.08]} rotation={[0, 0, -0.9]}>
            <cylinderGeometry args={[0.045, 0.04, 0.5, 5]} />
            <meshLambertMaterial color={c} flatShading />
          </mesh>
          <Box p={[0.16, 1.7, 0.1]} s={[0.04, 0.15, 0.08]} c="#9fd3ff" basic />
          <pointLight position={[0.2, 1.7, 0.4]} color="#9fd3ff" intensity={1.2} distance={2} />
        </>
      ) : (
        <mesh position={[0.25, 1.15, 0]} rotation={[0, 0, -0.12]}>
          <cylinderGeometry args={[0.045, 0.04, 0.68, 5]} />
          <meshLambertMaterial color={c} flatShading />
        </mesh>
      )}
    </group>
  );
};

const CAR_COLORS = ["#d9d6cf", "#3e5f4a", "#8a2c2c", "#3a4c78", "#c9c2a8", "#5b5f66"];
export const Car: React.FC<{ p: V3; ry?: number; color?: number }> = ({ p, ry = 0, color = 0 }) => {
  const c = CAR_COLORS[color % CAR_COLORS.length];
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <Box p={[0, 0.45, 0]} s={[1.7, 0.55, 4.0]} c={c} />
      <Box p={[0, 0.95, -0.2]} s={[1.5, 0.5, 2.0]} c="#1f2533" />
      <Box p={[0, 1.22, -0.2]} s={[1.5, 0.06, 2.0]} c={c} />
      {[-1.3, 1.3].map((z) =>
        [-0.85, 0.85].map((x) => (
          <mesh key={`${x}${z}`} position={[x, 0.3, z]} rotation={[0, 0, Math.PI / 2]}>
            <cylinderGeometry args={[0.3, 0.3, 0.22, 8]} />
            <meshLambertMaterial color="#111" flatShading />
          </mesh>
        )),
      )}
    </group>
  );
};

export const StreetLamp: React.FC<{ p: V3; on: number; side: 1 | -1 }> = ({ p, on, side }) => (
  <group position={p}>
    <Box p={[0, 2.5, 0]} s={[0.12, 5, 0.12]} c="#222630" />
    <Box p={[-side * 0.6, 5, 0]} s={[1.3, 0.08, 0.08]} c="#222630" />
    <Box p={[-side * 1.2, 4.9, 0]} s={[0.5, 0.12, 0.3]} c={on > 0.05 ? "#ffd18a" : "#30323a"} basic={on > 0.05} />
    {on > 0.02 ? (
      <>
        <pointLight position={[-side * 1.2, 4.4, 0]} color="#ffb860" intensity={60 * on} distance={14} decay={1.6} />
        <Glow p={[-side * 1.2, 0.03, 0]} s={[5, 5]} c="#ff9a40" o={0.18 * on} />
      </>
    ) : null}
  </group>
);

// Organic lump: a scaled low-poly sphere (heads, bodies under a duvet, bushes...)
export const Ball: React.FC<{ p: V3; s: V3; c: string; r?: V3; detail?: number; e?: string }> = ({ p, s, c, r, detail = 1, e }) => (
  <mesh position={p} scale={s} rotation={r ?? [0, 0, 0]} castShadow receiveShadow>
    <icosahedronGeometry args={[1, detail]} />
    <meshLambertMaterial color={c} flatShading emissive={e ?? "#000"} emissiveIntensity={e ? 1 : 0} />
  </mesh>
);

export const Cyl: React.FC<{ p: V3; r1: number; r2?: number; h: number; c: string; seg?: number; rot?: V3; e?: string; basic?: boolean }> = ({
  p,
  r1,
  r2,
  h,
  c,
  seg = 8,
  rot,
  e,
  basic,
}) => (
  <mesh position={p} rotation={rot ?? [0, 0, 0]} castShadow={!basic} receiveShadow={!basic}>
    <cylinderGeometry args={[r2 ?? r1, r1, h, seg]} />
    {basic ? (
      <meshBasicMaterial color={c} toneMapped={false} />
    ) : (
      <meshLambertMaterial color={c} flatShading emissive={e ?? "#000"} emissiveIntensity={e ? 1 : 0} />
    )}
  </mesh>
);

const SKIN = "#c99272";
const HAIR = "#2b1d16";

// Someone asleep in bed, under the duvet: head on the pillow, shoulders, body, legs, one arm out.
// Local origin = centre of the mattress top; the head points to -z.
export const Sleeper: React.FC<{ duvet: string; breath: number; awake?: boolean }> = ({ duvet, breath, awake }) => (
  <group>
    <Ball p={[0.05, 0.2, -0.78]} s={[0.12, 0.13, 0.14]} c={SKIN} detail={1} />
    <Ball p={[0.05, 0.25, -0.86]} s={[0.135, 0.12, 0.12]} c={HAIR} detail={1} />
    <Ball p={[0.03, 0.18, -0.7]} s={[0.04, 0.03, 0.03]} c="#b07a5c" />
    {/* body under the duvet */}
    <Ball p={[0.0, 0.17 + breath * 0.012, -0.42]} s={[0.36, 0.14 + breath * 0.01, 0.26]} c={duvet} />
    <Ball p={[0.0, 0.15 + breath * 0.01, 0.0]} s={[0.3, 0.13, 0.42]} c={duvet} />
    <Ball p={[-0.09, 0.12, 0.5]} s={[0.13, 0.1, 0.32]} c={duvet} />
    <Ball p={[0.12, 0.12, 0.52]} s={[0.13, 0.1, 0.3]} c={duvet} />
    {/* arm over the duvet */}
    <Cyl p={[0.33, 0.25, -0.3]} r1={0.05} h={0.42} c="#7d8fd0" rot={[Math.PI / 2 - 0.25, 0, 0.1]} seg={6} />
    <Cyl p={[0.3, 0.24, 0.0]} r1={0.04} r2={0.045} h={0.28} c={SKIN} rot={[Math.PI / 2, 0, 0]} seg={6} />
    <Ball p={[0.3, 0.24, 0.17]} s={[0.05, 0.03, 0.07]} c={SKIN} />
    {awake ? <Ball p={[0.06, 0.24, -0.7]} s={[0.02, 0.012, 0.01]} c="#fff" /> : null}
  </group>
);

// A forearm + hand reaching from the camera side (pyjama sleeve).
export const Arm: React.FC<{ from: V3; to: V3; k: number }> = ({ from, to, k }) => {
  const p: V3 = [from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k, from[2] + (to[2] - from[2]) * k];
  const dx = from[0] - to[0];
  const dz = from[2] - to[2];
  const ry = Math.atan2(dx, dz);
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <Cyl p={[0, 0.02, 0.55]} r1={0.075} r2={0.07} h={0.7} c="#3b4c8c" rot={[Math.PI / 2, 0, 0]} seg={7} />
      <Cyl p={[0, 0.02, 0.15]} r1={0.05} r2={0.055} h={0.2} c={SKIN} rot={[Math.PI / 2, 0, 0]} seg={7} />
      <Ball p={[0, 0.0, 0.0]} s={[0.07, 0.035, 0.09]} c={SKIN} />
      <Ball p={[0.06, 0.0, 0.02]} s={[0.02, 0.02, 0.05]} c={SKIN} r={[0, 0.5, 0]} />
    </group>
  );
};

export const Plant: React.FC<{ p: V3; scale?: number }> = ({ p, scale = 1 }) => (
  <group position={p} scale={scale}>
    <Cyl p={[0, 0.18, 0]} r1={0.14} r2={0.18} h={0.36} c="#9a5a3c" />
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <Ball key={i} p={[Math.sin(i * 2.1) * 0.12, 0.5 + (i % 3) * 0.12, Math.cos(i * 2.1) * 0.12]} s={[0.12, 0.2, 0.06]} c={i % 2 ? "#2f5a3a" : "#3b6b44"} r={[0.3 * Math.sin(i), i, 0.4]} detail={0} />
    ))}
  </group>
);

export const Tree: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}>
    <Cyl p={[0, 1.2, 0]} r1={0.16} r2={0.12} h={2.4} c="#3a2a22" seg={6} />
    <Ball p={[0, 3.0, 0]} s={[1.3, 1.2, 1.3]} c="#26402e" detail={0} />
    <Ball p={[0.5, 3.5, 0.3]} s={[0.8, 0.8, 0.8]} c="#2d4a34" detail={0} />
    <Ball p={[-0.4, 3.4, -0.3]} s={[0.8, 0.7, 0.8]} c="#233b2a" detail={0} />
  </group>
);

export const Shoe: React.FC<{ p: V3; ry?: number; c?: string }> = ({ p, ry = 0, c = "#16161c" }) => (
  <group position={p} rotation={[0, ry, 0]}>
    <Box p={[0, 0.035, 0]} s={[0.1, 0.07, 0.27]} c={c} />
    <Box p={[0, 0.08, 0.07]} s={[0.09, 0.06, 0.12]} c={c} />
    <Box p={[0, 0.006, 0]} s={[0.105, 0.012, 0.28]} c="#d8d4cc" />
  </group>
);
