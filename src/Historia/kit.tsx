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
  <mesh position={p} rotation={r ?? [0, 0, 0]}>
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
export const Figure: React.FC<{ p: V3; ry?: number; phone?: boolean; scale?: number; pyjama?: boolean }> = ({
  p,
  ry = 0,
  phone,
  scale = 1,
  pyjama,
}) => {
  const c = pyjama ? "#3c4a7a" : "#0b0b12";
  return (
    <group position={p} rotation={[0, ry, 0]} scale={scale}>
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
