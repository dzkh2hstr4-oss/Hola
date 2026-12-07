// Snowy mountain camp: four numbered tents, pines, falling snow, people and "the thing".
// Smooth-shaded (standard materials) to read like a clean 3D animation.
import React, { useMemo } from "react";
import * as THREE from "three";
import { rng, V3 } from "./kit";
import type { SceneProps } from "./scenes";

/* eslint-disable @typescript-eslint/no-explicit-any */
const M: React.FC<{ c: string; e?: string; ei?: number; r?: number; o?: number; side?: boolean }> = ({ c, e, ei = 1, r = 0.85, o, side }) => (
  <meshStandardMaterial
    color={c}
    roughness={r}
    metalness={0}
    emissive={e ?? "#000"}
    emissiveIntensity={e ? ei : 0}
    transparent={o !== undefined}
    opacity={o ?? 1}
    side={side ? THREE.DoubleSide : THREE.FrontSide}
  />
);

const Sph: React.FC<{ p: V3; s: V3; c: string; e?: string; ei?: number }> = ({ p, s, c, e, ei }) => (
  <mesh position={p} scale={s} castShadow receiveShadow>
    <sphereGeometry args={[1, 24, 16]} />
    <M c={c} e={e} ei={ei} />
  </mesh>
);
const Cap: React.FC<{ p: V3; r: number; l: number; c: string; rot?: V3 }> = ({ p, r, l, c, rot }) => (
  <mesh position={p} rotation={rot ?? [0, 0, 0]} castShadow receiveShadow>
    <capsuleGeometry args={[r, l, 8, 16]} />
    <M c={c} />
  </mesh>
);

export const TENTS: { p: V3; ry: number; c: string; n: number }[] = [
  { p: [-4.2, 0, -1.2], ry: 0.5, c: "#d8541e", n: 1 },
  { p: [-1.6, 0, -5.2], ry: 0.15, c: "#e0b52a", n: 2 },
  { p: [2.1, 0, -0.8], ry: -0.35, c: "#2f6fc0", n: 3 },
  { p: [4.8, 0, -4.6], ry: -0.6, c: "#c0303a", n: 4 },
];

const numTex = (n: number) => {
  const c = document.createElement("canvas");
  c.width = 128;
  c.height = 128;
  const g = c.getContext("2d")!;
  g.fillStyle = "#3a2a1e";
  g.fillRect(0, 0, 128, 128);
  g.strokeStyle = "#f2ead8";
  g.lineWidth = 6;
  g.strokeRect(8, 8, 112, 112);
  g.fillStyle = "#f2ead8";
  g.font = "bold 96px sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(String(n), 64, 70);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
};

const Tent: React.FC<{ p: V3; ry: number; c: string; n: number; lit: number; open?: boolean; shadow?: number; you?: boolean }> = ({
  p,
  ry,
  c,
  n,
  lit,
  open,
  shadow = 0,
}) => {
  const tex = useMemo(() => numTex(n), [n]);
  const r = 0.85;
  const len = 2.3;
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <mesh position={[0, r / 2, 0]} rotation={[-Math.PI / 2, 0, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[r, r, len, 3]} />
        <M c={c} e={lit > 0 ? "#ffb060" : undefined} ei={0.22 * lit} r={0.7} />
      </mesh>
      {/* ridge pole tips + guy lines */}
      <mesh position={[0, r * 1.5 + 0.06, len / 2 + 0.02]}>
        <cylinderGeometry args={[0.02, 0.02, 0.18, 6]} />
        <M c="#222" />
      </mesh>
      {/* door: zip line, or the open dark flap */}
      {open ? (
        <mesh position={[0, 0.02, len / 2 + 0.01]}>
          <shapeGeometry
            args={[
              new THREE.Shape([new THREE.Vector2(-0.55, 0), new THREE.Vector2(0.55, 0), new THREE.Vector2(0, r * 1.3)]),
            ]}
          />
          <meshBasicMaterial color="#050608" />
        </mesh>
      ) : (
        <mesh position={[0, r * 0.62, len / 2 + 0.01]}>
          <planeGeometry args={[0.03, r * 1.2]} />
          <meshBasicMaterial color="#1a1a1a" />
        </mesh>
      )}
      {lit > 0 ? <pointLight position={[0, 0.7, 0]} color="#ffb060" intensity={6 * lit} distance={5} decay={1.6} /> : null}
      {lit > 0 ? (
        <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[2.2, 32]} />
          <meshBasicMaterial color="#ff9a40" transparent opacity={0.12 * lit} blending={THREE.AdditiveBlending} depthWrite={false} />
        </mesh>
      ) : null}
      {/* person-shaped shadow sitting inside */}
      {shadow > 0 ? (
        <group position={[0, 0, -0.2]}>
          <Sph p={[0, 0.95, 0]} s={[0.17, 0.2, 0.17]} c="#000" />
          <Sph p={[0, 0.55, 0]} s={[0.25, 0.35, 0.2]} c="#000" />
        </group>
      ) : null}
      {/* number sign */}
      <group position={[0.85, 0, len / 2 + 0.5]}>
        <mesh position={[0, 0.45, 0]} castShadow>
          <cylinderGeometry args={[0.03, 0.03, 0.9, 6]} />
          <M c="#3a2a1e" />
        </mesh>
        <mesh position={[0, 0.85, 0.035]}>
          <planeGeometry args={[0.42, 0.42]} />
          <meshStandardMaterial map={tex} roughness={0.9} emissive="#ffffff" emissiveMap={tex} emissiveIntensity={0.25} />
        </mesh>
      </group>
    </group>
  );
};

// A person in winter clothes. pose: stand | sit | lie (inside sleeping bag)
export const Person: React.FC<{ p: V3; ry?: number; jacket: string; pants?: string; hat?: string; skin?: string; pose?: string; wave?: number; scale?: number }> = ({
  p,
  ry = 0,
  jacket,
  pants = "#2b3550",
  hat,
  skin = "#e0b08e",
  pose = "stand",
  wave = 0,
  scale = 1,
}) => {
  if (pose === "lie") {
    return (
      <group position={p} rotation={[0, ry, 0]} scale={scale}>
        <Cap p={[0, 0.22, 0.15]} r={0.26} l={1.35} c={jacket} rot={[Math.PI / 2, 0, 0]} />
        <Sph p={[0, 0.32, -0.75]} s={[0.17, 0.17, 0.19]} c={skin} />
        <Sph p={[0, 0.4, -0.82]} s={[0.18, 0.13, 0.17]} c={hat ?? "#3a2a20"} />
      </group>
    );
  }
  const sit = pose === "sit";
  return (
    <group position={p} rotation={[0, ry, 0]} scale={scale}>
      {sit ? (
        <>
          <Cap p={[-0.12, 0.18, 0.2]} r={0.09} l={0.35} c={pants} rot={[Math.PI / 2, 0, 0]} />
          <Cap p={[0.12, 0.18, 0.2]} r={0.09} l={0.35} c={pants} rot={[Math.PI / 2, 0, 0]} />
        </>
      ) : (
        <>
          <Cap p={[-0.12, 0.45, 0]} r={0.095} l={0.7} c={pants} />
          <Cap p={[0.12, 0.45, 0]} r={0.095} l={0.7} c={pants} />
          <Sph p={[-0.12, 0.06, 0.05]} s={[0.11, 0.07, 0.16]} c="#2a2220" />
          <Sph p={[0.12, 0.06, 0.05]} s={[0.11, 0.07, 0.16]} c="#2a2220" />
        </>
      )}
      <group position={[0, sit ? -0.55 : 0, 0]}>
        <Cap p={[0, 1.22, 0]} r={0.23} l={0.45} c={jacket} />
        <Cap p={[-0.3, 1.16, 0]} r={0.075} l={0.5} c={jacket} rot={[0, 0, 0.12]} />
        {wave ? (
          <Cap p={[0.36, 1.55, 0]} r={0.075} l={0.5} c={jacket} rot={[0, 0, -2.6 + Math.sin(wave) * 0.3]} />
        ) : (
          <Cap p={[0.3, 1.16, 0]} r={0.075} l={0.5} c={jacket} rot={[0, 0, -0.12]} />
        )}
        <Sph p={[0, 1.72, 0]} s={[0.15, 0.18, 0.16]} c={skin} />
        <Sph p={[-0.055, 1.74, 0.14]} s={[0.018, 0.022, 0.01]} c="#1a1410" />
        <Sph p={[0.055, 1.74, 0.14]} s={[0.018, 0.022, 0.01]} c="#1a1410" />
        {hat ? <Sph p={[0, 1.83, -0.01]} s={[0.165, 0.12, 0.17]} c={hat} /> : <Sph p={[0, 1.8, -0.03]} s={[0.16, 0.12, 0.165]} c="#3a2a20" />}
      </group>
    </group>
  );
};

// The thing: very tall and thin, grey skin, long arms, two faint eyes.
export const Creature: React.FC<{ p: V3; ry?: number; lean?: number; eyes?: number }> = ({ p, ry = 0, lean = 0, eyes = 1 }) => {
  const sk = "#9a9ea6";
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <Cap p={[-0.13, 0.7, 0]} r={0.06} l={1.3} c={sk} />
      <Cap p={[0.13, 0.7, 0]} r={0.06} l={1.3} c={sk} />
      <group rotation={[lean, 0, 0]} position={[0, 1.45, 0]}>
        <Cap p={[0, 0.5, 0]} r={0.17} l={0.85} c={sk} />
        {[0, 1, 2, 3].map((i) => (
          <mesh key={i} position={[0, 0.35 + i * 0.13, 0.15]} rotation={[0, 0, Math.PI / 2]}>
            <capsuleGeometry args={[0.015, 0.2, 4, 8]} />
            <M c="#6f7277" />
          </mesh>
        ))}
        <Cap p={[-0.3, 0.2, 0.05]} r={0.045} l={1.35} c={sk} rot={[0.15, 0, 0.12]} />
        <Cap p={[0.3, 0.2, 0.05]} r={0.045} l={1.35} c={sk} rot={[0.15, 0, -0.12]} />
        <Sph p={[0, 1.25, 0.03]} s={[0.15, 0.22, 0.16]} c={sk} />
        <Sph p={[-0.055, 1.27, 0.15]} s={[0.03, 0.02, 0.01]} c="#fff6d0" e="#fff2b0" ei={2 * eyes} />
        <Sph p={[0.055, 1.27, 0.15]} s={[0.03, 0.02, 0.01]} c="#fff6d0" e="#fff2b0" ei={2 * eyes} />
      </group>
    </group>
  );
};

const Pine: React.FC<{ p: V3; s: number }> = ({ p, s }) => (
  <group position={p} scale={s}>
    <mesh position={[0, 0.5, 0]} castShadow>
      <cylinderGeometry args={[0.12, 0.16, 1, 8]} />
      <M c="#3a2a20" />
    </mesh>
    {[0, 1, 2, 3].map((i) => (
      <group key={i}>
        <mesh position={[0, 1.3 + i * 0.75, 0]} castShadow receiveShadow>
          <coneGeometry args={[1.25 - i * 0.25, 1.3, 14]} />
          <M c="#1e3a2c" />
        </mesh>
        <mesh position={[0, 1.42 + i * 0.75, 0]}>
          <coneGeometry args={[1.1 - i * 0.23, 0.75, 14]} />
          <M c="#e8eef8" />
        </mesh>
      </group>
    ))}
  </group>
);

const Footprints: React.FC<{ k: number; around?: V3; rad?: number; full?: boolean }> = ({ k, around = [0, 0, -2.6], rad = 5.4 }) => {
  const N = 70;
  const out: React.ReactNode[] = [];
  const shown = Math.floor(N * k);
  for (let i = 0; i < shown; i++) {
    const a = (i / N) * Math.PI * 2;
    const side = i % 2 ? 0.13 : -0.13;
    const x = around[0] + Math.cos(a) * (rad + side);
    const z = around[2] + Math.sin(a) * (rad + side) * 0.85;
    out.push(
      <mesh key={i} position={[x, 0.015, z]} rotation={[-Math.PI / 2, 0, -a]}>
        <circleGeometry args={[0.12, 12]} />
        <meshStandardMaterial color="#8a9cb8" roughness={1} />
      </mesh>,
    );
  }
  return <>{out}</>;
};

const Snowfall: React.FC<{ f: number; center: V3 }> = ({ f, center }) => {
  const geo = useMemo(() => {
    const r = rng(7);
    const g = new THREE.BufferGeometry();
    const n = 1400;
    const a = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      a[i * 3] = (r() - 0.5) * 30;
      a[i * 3 + 1] = r() * 12;
      a[i * 3 + 2] = (r() - 0.5) * 30;
    }
    g.setAttribute("position", new THREE.BufferAttribute(a, 3));
    return g;
  }, []);
  const fall = (f * 0.03) % 12;
  return (
    <group position={[center[0], -fall, center[2]]}>
      <points geometry={geo}>
        <pointsMaterial color="#ffffff" size={0.05} transparent opacity={0.8} depthWrite={false} />
      </points>
      <points geometry={geo} position={[0, 12, 0]}>
        <pointsMaterial color="#ffffff" size={0.05} transparent opacity={0.8} depthWrite={false} />
      </points>
    </group>
  );
};

const Ground: React.FC = () => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(90, 90, 90, 90);
    const pos = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const y = pos.getY(i);
      const d = Math.sqrt(x * x + (y + 3) * (y + 3));
      const bump = Math.sin(x * 0.7) * Math.cos(y * 0.5) * 0.06 + (d > 12 ? (d - 12) * 0.25 : 0);
      pos.setZ(i, bump);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <mesh geometry={geo} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <M c="#b4c2da" r={0.95} />
    </mesh>
  );
};

const FOREST = (() => {
  const r = rng(3);
  const out: { p: V3; s: number }[] = [];
  for (let i = 0; i < 60; i++) {
    const a = r() * Math.PI * 2;
    const d = 9 + r() * 12;
    const x = Math.cos(a) * d;
    const z = -3 + Math.sin(a) * d;
    out.push({ p: [x, Math.max(0, d - 12) * 0.25, z], s: 0.9 + r() * 0.9 });
  }
  return out;
})();

export const Camp: React.FC<SceneProps> = ({ params, f, t }) => {
  const lit: number[] = params.lit ?? [1, 1, 1, 1];
  const open: number[] = params.open ?? [];
  return (
    <>
      <color attach="background" args={["#0a1326"]} />
      <fog attach="fog" args={["#0d1830", 14, 42]} />
      <hemisphereLight args={["#5a76b0", "#141a2c", 0.45]} />
      <directionalLight
        position={[-8, 14, 6]}
        color="#a9c2ff"
        intensity={0.85}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-14}
        shadow-camera-right={14}
        shadow-camera-top={14}
        shadow-camera-bottom={-14}
      />
      {/* moon + mountains */}
      <mesh position={[-14, 22, -48]}>
        <sphereGeometry args={[2.2, 24, 16]} />
        <meshBasicMaterial color="#eef2ff" toneMapped={false} />
      </mesh>
      {[
        [-26, -55, 22],
        [-6, -60, 30],
        [16, -54, 24],
        [34, -58, 20],
      ].map(([x, z, h], i) => (
        <group key={i} position={[x, -1, z]}>
          <mesh>
            <coneGeometry args={[h * 0.9, h, 6]} />
            <meshStandardMaterial color="#1a2742" roughness={1} flatShading />
          </mesh>
          <mesh position={[0, h * 0.3, 0]}>
            <coneGeometry args={[h * 0.36, h * 0.41, 6]} />
            <meshStandardMaterial color="#c9d6ee" roughness={1} flatShading />
          </mesh>
        </group>
      ))}
      <Ground />
      {FOREST.map((tr, i) => (
        <Pine key={i} p={tr.p} s={tr.s} />
      ))}
      {/* cold campfire */}
      <group position={[0.2, 0, -2.8]}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <mesh key={i} position={[Math.cos(i) * 0.45, 0.08, Math.sin(i) * 0.45]} castShadow>
            <sphereGeometry args={[0.13, 10, 8]} />
            <M c="#555b66" />
          </mesh>
        ))}
        <mesh position={[0, 0.08, 0]} rotation={[0, 0.6, Math.PI / 2]}>
          <cylinderGeometry args={[0.06, 0.06, 0.7, 8]} />
          <M c="#2a1d16" />
        </mesh>
      </group>
      {TENTS.map((tn, i) => (
        <Tent key={i} {...tn} lit={lit[i] ?? 0} open={!!open[i]} shadow={(params.shadows ?? [])[i] ?? 0} />
      ))}
      {params.prints ? <Footprints k={params.prints === "anim" ? Math.min(1, t * 1.3) : 1} /> : null}
      {params.hat ? (
        <group position={params.hat}>
          <Sph p={[0, 0.07, 0]} s={[0.17, 0.11, 0.17]} c="#d8541e" />
          <Sph p={[0, 0.17, 0]} s={[0.06, 0.06, 0.06]} c="#f2ead8" />
          <mesh position={[0.4, 0.04, 0.2]} rotation={[0, 0.4, Math.PI / 2]}>
            <cylinderGeometry args={[0.04, 0.04, 0.22, 10]} />
            <M c="#222" />
          </mesh>
        </group>
      ) : null}
      {(params.people ?? []).map((pp: any, i: number) => (
        <Person key={i} p={pp.p} ry={pp.ry} jacket={pp.jacket} hat={pp.hat} pose={pp.pose} wave={pp.wave ? f * 0.25 : 0} />
      ))}
      {params.creature ? (
        <Creature
          p={
            params.creatureTo
              ? ([0, 1, 2].map((j) => params.creature[j] + (params.creatureTo[j] - params.creature[j]) * Math.min(1, t * 1.2)) as V3)
              : params.creature
          }
          ry={params.creatureRy ?? 0}
          lean={params.lean ?? 0}
          eyes={params.eyes ?? 1}
        />
      ) : null}
      {params.torch ? <spotLight position={params.torch} target-position={[0, 0, -2.6]} angle={0.5} penumbra={0.6} intensity={30} color="#fff2d8" distance={14} /> : null}
      <Snowfall f={f} center={[0, 0, -2]} />
    </>
  );
};

// Inside your tent: blue fabric walls, sleeping bag, lantern; outside shapes show through.
export const TentIn: React.FC<SceneProps> = ({ params, f, t }) => {
  const r = 1.25;
  const len = 3;
  const lamp = params.lamp ?? 1;
  const sil = params.sil; // "creature" | "friend" | undefined
  const sx = params.silX ?? 0.2;
  const press = params.press ? Math.sin(Math.min(1, t * 2) * Math.PI) * 0.12 : 0;
  return (
    <>
      <color attach="background" args={["#05070c"]} />
      <ambientLight intensity={0.15} color="#8fa8ff" />
      {/* the tent shell, seen from inside */}
      <mesh position={[0, r / 2, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[r, r, len, 3, 1, true]} />
        <meshStandardMaterial color="#2f6fc0" roughness={0.8} side={THREE.BackSide} transparent opacity={1} emissive="#3d78c8" emissiveIntensity={0.55} />
      </mesh>
      <mesh position={[0, 0, -len / 2]}>
        <shapeGeometry args={[new THREE.Shape([new THREE.Vector2(-r * 0.87, 0), new THREE.Vector2(r * 0.87, 0), new THREE.Vector2(0, r * 1.5)])]} />
        <meshStandardMaterial color="#2f6fc0" roughness={0.8} emissive="#4a88d8" emissiveIntensity={0.6} />
      </mesh>
      {/* floor */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 0]} receiveShadow>
        <planeGeometry args={[2.3, len]} />
        <M c="#22324f" />
      </mesh>
      {/* back door with zip */}
      <mesh position={[0, 0.62, -len / 2 + 0.01]}>
        <planeGeometry args={[0.012, 1.5]} />
        <meshBasicMaterial color="#0d1a30" />
      </mesh>
      {params.zipOpen ? (
        <mesh position={[0, 0.02, -len / 2 + 0.015]}>
          <shapeGeometry args={[new THREE.Shape([new THREE.Vector2(-0.35, 0), new THREE.Vector2(0.35, 0), new THREE.Vector2(0, 1.4)])]} />
          <meshBasicMaterial color="#020306" />
        </mesh>
      ) : null}
      <mesh position={[0.02, 0.55 + (params.zipPull ? Math.min(1, t * 1.5) * 0.6 : 0), -len / 2 + 0.03]}>
        <boxGeometry args={[0.05, 0.08, 0.02]} />
        <meshStandardMaterial color="#d0d0d0" metalness={0.6} roughness={0.3} />
      </mesh>
      {/* lantern */}
      <group position={[-0.65, 0, 0.6]}>
        <mesh position={[0, 0.15, 0]}>
          <cylinderGeometry args={[0.07, 0.08, 0.3, 12]} />
          <meshStandardMaterial color="#fff1c8" emissive="#ffcf80" emissiveIntensity={2 * lamp} />
        </mesh>
        <pointLight position={[0, 0.4, 0]} color="#ffc070" intensity={3.5 * lamp} distance={5} decay={1.5} castShadow />
      </group>
      {/* you, in the sleeping bag */}
      {params.you !== false ? <Person p={[0.45, 0.02, 0.2]} ry={Math.PI} jacket="#3d5a3a" pose="lie" hat="#6b2a2a" /> : null}
      {/* phone glow */}
      {params.phone ? (
        <group position={[0.15, 0.45, 0.0]}>
          <mesh rotation={[-1.0, 0, 0]}>
            <boxGeometry args={[0.09, 0.17, 0.01]} />
            <meshBasicMaterial color="#cfe4ff" toneMapped={false} />
          </mesh>
          <pointLight color="#9fc8ff" intensity={1.5} distance={2} />
        </group>
      ) : null}
      {/* what stands outside, lit by the moon: a dark shape on the fabric */}
      {sil ? (
        <group position={[sx, 0, -len / 2 + 0.06 - press]}>
          {sil === "creature" ? (
            <>
              <mesh position={[0, 1.0, 0]}><capsuleGeometry args={[0.16, 0.75, 6, 12]} /><meshBasicMaterial color="#06080e" transparent opacity={0.85} /></mesh>
              <mesh position={[0, 1.62, 0]} scale={[1, 1.35, 1]}><sphereGeometry args={[0.17, 16, 12]} /><meshBasicMaterial color="#06080e" transparent opacity={0.85} /></mesh>
              <mesh position={[-0.3, 0.8, 0]} rotation={[0, 0, 0.12]}><capsuleGeometry args={[0.04, 1.1, 4, 8]} /><meshBasicMaterial color="#06080e" transparent opacity={0.85} /></mesh>
              <mesh position={[0.3, 0.8, 0]} rotation={[0, 0, -0.12]}><capsuleGeometry args={[0.04, 1.1, 4, 8]} /><meshBasicMaterial color="#06080e" transparent opacity={0.85} /></mesh>
            </>
          ) : (
            <>
              <mesh position={[0, 1.0, 0]}><capsuleGeometry args={[0.24, 0.55, 6, 12]} /><meshBasicMaterial color="#06080e" transparent opacity={0.8} /></mesh>
              <mesh position={[0, 1.62, 0]}><sphereGeometry args={[0.17, 16, 12]} /><meshBasicMaterial color="#06080e" transparent opacity={0.8} /></mesh>
            </>
          )}
        </group>
      ) : null}
      {params.hand ? (
        <group position={[0.25, 0.9 + Math.sin(f * 0.2) * 0.01, -len / 2 + 0.09 - press]}>
          <mesh>
            <sphereGeometry args={[0.07, 12, 10]} />
            <M c="#2a2c30" />
          </mesh>
          {[-0.05, -0.017, 0.017, 0.05].map((x, i) => (
            <mesh key={i} position={[x, 0.11, 0]}>
              <capsuleGeometry args={[0.014, 0.18, 4, 8]} />
              <M c="#2a2c30" />
            </mesh>
          ))}
        </group>
      ) : null}
    </>
  );
};

export const SNOW_CAMS: Record<string, { p0: V3; p1: V3; t0: V3; t1?: V3; fov: number }> = {
  "camp.aerial": { p0: [0, 16, 9], p1: [-2, 13, 7], t0: [0, 0, -2.8], fov: 50 },
  "camp.wide": { p0: [-1, 3.2, 9], p1: [0, 2.8, 7.4], t0: [0.3, 0.8, -2.6], fov: 50 },
  "camp.low": { p0: [6, 0.7, 4], p1: [5, 0.8, 3.2], t0: [-1, 0.9, -3], fov: 48 },
  "camp.guide": { p0: [1.6, 1.6, 4.4], p1: [1.4, 1.6, 3.7], t0: [0.5, 1.25, 0.4], fov: 45 },
  "camp.t1": { p0: [-1.0, 1.9, 3.8], p1: [-1.6, 1.7, 2.9], t0: [-4.1, 1.0, -1.2], fov: 45 },
  "camp.t2": { p0: [0.8, 1.9, -1.3], p1: [0.4, 1.7, -2.0], t0: [-1.6, 0.9, -5.2], fov: 45 },
  "camp.t3": { p0: [3.6, 1.8, 3.4], p1: [3.3, 1.6, 2.6], t0: [2.0, 1.1, -0.7], fov: 45 },
  "camp.t4": { p0: [3.0, 1.9, 0.3], p1: [3.3, 1.7, -0.7], t0: [4.8, 0.8, -4.6], fov: 45 },
  "camp.you": { p0: [5.2, 1.1, 4.4], p1: [4.5, 1.05, 3.5], t0: [1.7, 1.1, 0.2], fov: 45 },
  "camp.hat": { p0: [-2.2, 1.6, 2.6], p1: [-2.5, 1.3, 2.1], t0: [-3.6, 0.3, -0.3], fov: 45 },
  "camp.prints": { p0: [0.2, 11, 6], p1: [0.2, 12, 3], t0: [0.2, 0, -2.6], fov: 55 },
  "camp.creature": { p0: [0.6, 1.2, 5.0], p1: [0.2, 1.3, 4.2], t0: [-3.4, 1.6, -0.2], fov: 50 },
  "camp.c3": { p0: [4.6, 0.6, 2.5], p1: [4.4, 0.8, 2.0], t0: [2.3, 2.2, 0.2], fov: 52 },
  "tent.in": { p0: [0.3, 1.0, 1.35], p1: [0.25, 0.95, 1.1], t0: [0.1, 0.85, -1.5], fov: 62 },
  "tent.door": { p0: [0.15, 1.0, 1.0], p1: [0.12, 0.95, 0.6], t0: [0.1, 0.8, -1.5], fov: 55 },
  "tent.phone": { p0: [0.35, 1.1, 0.5], p1: [0.3, 0.95, 0.35], t0: [0.15, 0.4, -0.05], fov: 45 },
};
