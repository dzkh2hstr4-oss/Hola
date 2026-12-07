// The places the stories happen in. Each scene is a pure function of its params
// and of the shot time, so every frame renders deterministically.
import React, { useMemo } from "react";
import * as THREE from "three";
import { Camp, SNOW_CAMS, TentIn } from "./snow";
import { Arm, Ball, Box, Car, Cyl, Figure, Glow, Plant, rng, Shoe, Sleeper, StreetLamp, Tree, V3 } from "./kit";

/* eslint-disable @typescript-eslint/no-explicit-any */
export type SceneProps = { params: Record<string, any>; t: number; f: number; fps: number };

const SCREEN: Record<string, string> = {
  red: "#ff2b3b",
  blue: "#7fb6ff",
  green: "#5dff8a",
  white: "#e8eeff",
  off: "#0a0c12",
};

const pulse = (f: number, period = 18) => 0.55 + 0.45 * Math.sin((f / period) * Math.PI * 2);

// ---------------------------------------------------------------- dormitorio
const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const ease = (x: number) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);

const City: React.FC<{ z: number }> = ({ z }) => {
  const r = rng(11);
  const out: React.ReactNode[] = [];
  for (let i = 0; i < 7; i++) {
    const x = -4 + i * 1.6 + r();
    const h = 2 + r() * 4;
    out.push(<Box key={`c${i}`} p={[x, h / 2 - 1, z - r() * 2]} s={[1.4, h, 1]} c="#10142a" basic />);
    for (let j = 0; j < 6; j++)
      if (r() < 0.25) out.push(<Box key={`l${i}${j}`} p={[x - 0.4 + r() * 0.8, -0.5 + r() * h, z + 0.55]} s={[0.12, 0.16, 0.01]} c="#ffcf8a" basic />);
  }
  out.push(<Ball key="moon" p={[3.5, 4.5, z - 4]} s={[0.5, 0.5, 0.5]} c="#dfe6ff" e="#dfe6ff" />);
  return <>{out}</>;
};

export const Bedroom: React.FC<SceneProps> = ({ params, f, t }) => {
  const scr = params.phone ?? "off";
  const scrCol = SCREEN[scr] ?? scr;
  const ringing = params.ringing ? pulse(f, 14) : 1;
  const mon = params.monitor;
  const room = params.roomLight ?? 0;
  const breath = Math.sin((f / 30) * Math.PI * 0.5);
  const duvet = "#4a5aa0";
  // a hand reaching for the phone and picking it up
  const g = params.grab as [number, number] | undefined;
  const gk = g ? clamp01((t - g[0]) / (g[1] - g[0])) : 0;
  const reach = ease(clamp01(gk / 0.6));
  const lift = ease(clamp01((gk - 0.6) / 0.4));
  const phonePos: V3 = [0.6 + 0.12 * lift, 0.575 + 0.12 * lift, -1.75 + 0.1 * lift];
  return (
    <>
      <color attach="background" args={["#05060c"]} />
      <fog attach="fog" args={["#070912", 7, 18]} />
      <ambientLight color="#5a6aa8" intensity={0.9 + room * 0.8} />
      <hemisphereLight args={["#7d8fd0", "#2a1e30", 0.8]} />
      <directionalLight
        position={[2.6, 3.4, -5]}
        color="#9fb4ff"
        intensity={1.6}
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
        shadow-camera-left={-4}
        shadow-camera-right={4}
        shadow-camera-top={4}
        shadow-camera-bottom={-4}
        shadow-bias={-0.002}
      />
      {params.ceiling ? <pointLight position={[-0.6, 1.6, -0.8]} color="#6d80c8" intensity={6} distance={5} /> : null}
      {room > 0 ? <pointLight position={[0.62, 1.0, -1.8]} color="#ffcf8a" intensity={10 * room} distance={8} /> : null}
      <City z={-6} />
      {/* floor, walls, skirting */}
      {Array.from({ length: 10 }).map((_, i) => (
        <Box key={i} p={[-2.25 + i * 0.5, -0.05, 0]} s={[0.49, 0.1, 5]} c={i % 2 ? "#6a4636" : "#74503c"} />
      ))}
      <Box p={[-1.6, 1.4, -2.55]} s={[1.9, 2.8, 0.1]} c="#4f4d7c" />
      <Box p={[2.25, 1.4, -2.55]} s={[0.7, 2.8, 0.1]} c="#4f4d7c" />
      <Box p={[1.3, 0.47, -2.55]} s={[1.2, 0.94, 0.1]} c="#4f4d7c" />
      <Box p={[1.3, 2.6, -2.55]} s={[1.2, 0.4, 0.1]} c="#4f4d7c" />
      <Box p={[-2.55, 1.4, 0]} s={[0.1, 2.8, 5.2]} c="#45436e" />
      <Box p={[2.55, 1.4, 0]} s={[0.1, 2.8, 5.2]} c="#45436e" />
      <Box p={[0, 0.06, -2.48]} s={[5, 0.12, 0.04]} c="#2e2c48" />
      <Box p={[-2.48, 0.06, 0]} s={[0.04, 0.12, 5]} c="#2e2c48" />
      <Box p={[2.48, 0.06, 0]} s={[0.04, 0.12, 5]} c="#2e2c48" />
      {params.ceiling ? (
        <>
          <Box p={[0, 2.85, 0]} s={[5.2, 0.1, 5.2]} c="#5a5888" />
          <Cyl p={[-0.2, 2.72, -0.4]} r1={0.25} r2={0.1} h={0.18} c="#d8d4e8" />
          <Box p={[-0.9, 2.79, -1.2]} s={[0.9, 0.02, 0.03]} c="#2a2840" r={[0, 0.6, 0]} />
          <Box p={[-0.4, 2.79, -1.5]} s={[0.6, 0.02, 0.03]} c="#2a2840" r={[0, -0.4, 0]} />
          <Box p={[0.6, 2.79, -1.0]} s={[0.15, 0.02, 0.15]} c="#3a3858" />
        </>
      ) : null}
      {/* window: frame, glass, sill, folded curtains */}
      <Box p={[1.3, 1.65, -2.52]} s={[1.2, 1.3, 0.02]} c="#24346e" o={0.35} />
      <Box p={[1.3, 1.65, -2.5]} s={[0.05, 1.3, 0.06]} c="#d8d8e8" />
      <Box p={[1.3, 1.65, -2.5]} s={[1.2, 0.05, 0.06]} c="#d8d8e8" />
      <Box p={[1.3, 2.32, -2.5]} s={[1.3, 0.06, 0.08]} c="#d8d8e8" />
      <Box p={[1.3, 0.97, -2.44]} s={[1.45, 0.06, 0.2]} c="#d8d8e8" />
      <Box p={[1.3, 2.55, -2.4]} s={[2.2, 0.04, 0.04]} c="#222" />
      {[0, 1, 2, 3].map((i) => (
        <Box key={`cl${i}`} p={[0.35 + i * 0.12, 1.5, -2.38 + (i % 2) * 0.05]} s={[0.13, 2.1, 0.05]} c={i % 2 ? "#33285e" : "#3c2f6a"} />
      ))}
      {[0, 1, 2, 3].map((i) => (
        <Box key={`cr${i}`} p={[1.9 + i * 0.12, 1.5, -2.38 + (i % 2) * 0.05]} s={[0.13, 2.1, 0.05]} c={i % 2 ? "#33285e" : "#3c2f6a"} />
      ))}
      <Glow p={[1.2, 0.012, -1.2]} s={[1.3, 1.8]} c="#5f78d8" o={0.12} r={[-Math.PI / 2, 0, 0.25]} />
      {/* bed */}
      <Box p={[-0.6, 0.18, -0.9]} s={[1.7, 0.22, 2.3]} c="#5a3b2c" />
      {[-1.4, 0.2].map((x) => [-2.0, 0.2].map((z) => <Box key={`lg${x}${z}`} p={[x, 0.05, z]} s={[0.08, 0.1, 0.08]} c="#3d281e" />))}
      <Box p={[-0.6, 0.38, -0.9]} s={[1.6, 0.2, 2.2]} c="#e7e3ef" />
      <Box p={[-0.6, 0.85, -2.06]} s={[1.75, 0.95, 0.08]} c="#4a3024" />
      {[0, 1, 2, 3, 4].map((i) => (
        <Box key={`hb${i}`} p={[-1.3 + i * 0.35, 0.95, -2.0]} s={[0.22, 0.6, 0.03]} c="#563a2b" />
      ))}
      <Ball p={[-0.95, 0.56, -1.78]} s={[0.36, 0.09, 0.2]} c="#f2f2f8" />
      <Ball p={[-0.22, 0.56, -1.78]} s={[0.36, 0.09, 0.2]} c="#eceaf4" />
      <Box p={[-0.6, 0.5, -0.32]} s={[1.66, 0.06, 1.6]} c={duvet} r={[0.0, 0, 0]} />
      <Box p={[-0.6, 0.3, 0.42]} s={[1.66, 0.36, 0.06]} c={duvet} />
      <Box p={[-1.42, 0.3, -0.35]} s={[0.06, 0.36, 1.55]} c={duvet} />
      <Box p={[0.22, 0.3, -0.35]} s={[0.06, 0.36, 1.55]} c={duvet} />
      <Box p={[-0.6, 0.54, -1.08]} s={[1.66, 0.05, 0.18]} c="#f0eef8" />
      {params.empty ? (
        <>
          <Ball p={[-0.4, 0.6, -0.7]} s={[0.35, 0.1, 0.3]} c={duvet} detail={0} />
          <Ball p={[-0.9, 0.58, -0.2]} s={[0.3, 0.08, 0.35]} c={duvet} detail={0} />
        </>
      ) : (
        <group position={[-0.65, 0.48, -0.9]}>
          <Sleeper duvet={duvet} breath={breath} awake={params.awake} />
        </group>
      )}
      {params.sink ? <Ball p={[0.05, 0.53, -0.4]} s={[0.25, 0.06, 0.3]} c="#3a4888" /> : null}
      {/* slippers + rug */}
      <Box p={[0.55, 0.01, 0.9]} s={[1.6, 0.02, 1.1]} c="#6d3a4c" />
      <Shoe p={[0.45, 0.0, -0.3]} ry={0.4} c="#9a4a5a" />
      <Shoe p={[0.62, 0.0, -0.25]} ry={0.2} c="#9a4a5a" />
      {/* nightstand: drawer, lamp, books, glass, phone */}
      <Box p={[0.65, 0.28, -1.8]} s={[0.55, 0.56, 0.45]} c="#5d3e2d" />
      <Box p={[0.65, 0.36, -1.57]} s={[0.46, 0.18, 0.02]} c="#4b3224" />
      <Box p={[0.65, 0.36, -1.555]} s={[0.08, 0.025, 0.02]} c="#c9a24a" />
      <Cyl p={[0.45, 0.62, -2.0]} r1={0.06} h={0.08} c="#cfc6b0" />
      <Cyl p={[0.45, 0.72, -2.0]} r1={0.012} h={0.14} c="#888" />
      <Cyl p={[0.45, 0.83, -2.0]} r1={0.12} r2={0.07} h={0.12} c={room ? "#ffe2a8" : "#d8cbb0"} basic={!!room} />
      <Box p={[0.82, 0.585, -1.96]} s={[0.18, 0.03, 0.2]} c="#7a2f3a" />
      <Box p={[0.82, 0.615, -1.96]} s={[0.16, 0.03, 0.22]} c="#2f4a7a" r={[0, 0.2, 0]} />
      <Cyl p={[0.86, 0.62, -1.66]} r1={0.03} h={0.1} c="#bcd6ff" />
      <group position={phonePos} rotation={[lift * 0.5, 0, 0]}>
        <Box p={[0, 0, 0]} s={[0.09, 0.012, 0.17]} c="#111" />
        <Box p={[0, 0.007, 0]} s={[0.08, 0.004, 0.15]} c={scrCol} basic />
      </group>
      {g ? <Arm from={[1.05, 0.64, -1.2]} to={[phonePos[0] + 0.02, phonePos[1] + 0.03, phonePos[2] + 0.1]} k={Math.max(reach, lift)} /> : null}
      {scr !== "off" ? (
        <>
          <pointLight position={[phonePos[0], phonePos[1] + 0.3, phonePos[2] + 0.15]} color={scrCol} intensity={2.5 * ringing} distance={4} />
          <Glow p={[phonePos[0], phonePos[1] - 0.002, phonePos[2]]} s={[0.7, 0.7]} c={scrCol} o={0.25 * ringing} />
        </>
      ) : null}
      {mon ? (
        <group position={[0.82, 0.56, -1.7]} rotation={[0, -0.5, 0]} scale={0.7}>
          <Box p={[0, 0.12, 0]} s={[0.16, 0.24, 0.05]} c="#e9e6dd" />
          <Box p={[0, 0.14, 0.027]} s={[0.12, 0.1, 0.005]} c={mon === "on" ? "#5dff8a" : "#111"} basic />
          <Box p={[0.06, 0.3, 0]} s={[0.015, 0.12, 0.015]} c="#ccc" />
          {mon === "on" ? <pointLight position={[0, 0.25, 0.3]} color="#5dff8a" intensity={1.8} distance={3} /> : null}
        </group>
      ) : null}
      {/* left nightstand */}
      <Box p={[-1.9, 0.26, -1.85]} s={[0.45, 0.52, 0.4]} c="#5d3e2d" />
      <Box p={[-1.9, 0.56, -1.9]} s={[0.2, 0.08, 0.14]} c="#2a2a32" />
      {/* wardrobe */}
      <Box p={[-2.2, 1.1, 1.4]} s={[0.6, 2.2, 1.6]} c="#4d3426" />
      <Box p={[-1.895, 1.1, 1.4]} s={[0.01, 2.1, 0.02]} c="#2e1f17" />
      <Box p={[-1.88, 1.1, 1.3]} s={[0.03, 0.2, 0.03]} c="#c9a24a" />
      <Box p={[-1.88, 1.1, 1.5]} s={[0.03, 0.2, 0.03]} c="#c9a24a" />
      {/* chair with clothes */}
      <group position={[1.6, 0, 0.3]} rotation={[0, -0.6, 0]}>
        <Box p={[0, 0.45, 0]} s={[0.45, 0.05, 0.45]} c="#5a3b2a" />
        <Box p={[0, 0.75, -0.2]} s={[0.45, 0.55, 0.05]} c="#5a3b2a" />
        {[-0.18, 0.18].map((x) => [-0.18, 0.18].map((z) => <Box key={`ch${x}${z}`} p={[x, 0.22, z]} s={[0.04, 0.44, 0.04]} c="#4a2f20" />))}
        <Ball p={[0, 0.55, 0.0]} s={[0.24, 0.07, 0.2]} c="#7a3a3a" detail={0} />
        <Ball p={[0.05, 0.95, -0.2]} s={[0.25, 0.12, 0.06]} c="#2e5a4a" detail={0} />
      </group>
      {/* frames, plant, switch */}
      <Box p={[-2.49, 1.7, -0.6]} s={[0.03, 0.6, 0.8]} c="#c8b48a" />
      <Box p={[-2.47, 1.7, -0.6]} s={[0.02, 0.5, 0.7]} c="#2b3d5e" />
      <Box p={[-2.49, 1.6, 0.4]} s={[0.03, 0.4, 0.3]} c="#c8b48a" />
      <Box p={[-2.47, 1.6, 0.4]} s={[0.02, 0.32, 0.22]} c="#5e2b3d" />
      <Plant p={[2.15, 0, -2.1]} />
      <Box p={[2.48, 1.2, 1.55]} s={[0.03, 0.12, 0.08]} c="#e8e4dc" />
      {/* door */}
      <Box p={[2.48, 1.05, 0.9]} s={[0.06, 2.1, 0.95]} c="#4c3426" />
      <Box p={[2.5, 1.07, 0.9]} s={[0.05, 2.2, 1.08]} c="#2a1c14" />
      <Box p={[2.44, 1.0, 0.55]} s={[0.05, 0.05, 0.12]} c="#c9a24a" />
      {params.led ? (
        <>
          <Box p={[2.44, 2.3, 0.9]} s={[0.05, 0.08, 0.12]} c="#222" />
          <Box p={[2.41, 2.3, 0.9]} s={[0.02, 0.03, 0.03]} c="#ff2020" basic />
          <pointLight position={[2.2, 2.3, 0.9]} color="#ff2020" intensity={0.6 * pulse(f, 30)} distance={1.2} />
        </>
      ) : null}
      {params.figure ? <Figure p={params.figure as V3} ry={params.figureRy ?? -1.2} /> : null}
    </>
  );
};

// ---------------------------------------------------------------- pasillo
// Light leaking under a door, as a floor texture: a fan of light, with the shadows of two feet.
const useFanTexture = (feet: boolean) =>
  useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 512;
    const g = c.getContext("2d")!;
    const grd = g.createLinearGradient(0, 0, 0, 512);
    grd.addColorStop(0, "rgba(255,190,110,1)");
    grd.addColorStop(0.25, "rgba(255,165,85,0.8)");
    grd.addColorStop(0.7, "rgba(255,130,60,0.25)");
    grd.addColorStop(1, "rgba(255,120,50,0)");
    g.fillStyle = grd;
    g.beginPath();
    g.moveTo(70, 0);
    g.lineTo(186, 0);
    g.lineTo(256, 512);
    g.lineTo(0, 512);
    g.closePath();
    g.fill();
    if (feet) {
      g.fillStyle = "rgba(0,0,0,0.92)";
      for (const x of [100, 156]) {
        g.beginPath();
        g.moveTo(x - 14, 0);
        g.lineTo(x + 14, 0);
        g.lineTo(x + (x - 128) * 2.2 + 48, 512);
        g.lineTo(x + (x - 128) * 2.2 - 48, 512);
        g.closePath();
        g.fill();
      }
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }, [feet]);

const SideDoor: React.FC<{ x: number; z: number; open?: boolean }> = ({ x, z, open }) => {
  const s = Math.sign(x);
  return (
    <group>
      <Box p={[x, 1.05, z]} s={[0.06, 2.2, 1.0]} c="#2a1c14" />
      <Box p={[x - s * 0.02, 1.02, z]} s={[0.05, 2.04, 0.86]} c={open ? "#090b16" : "#5b3a27"} basic={!!open} />
      {open ? null : <Box p={[x - s * 0.05, 1.0, z - 0.33]} s={[0.04, 0.04, 0.12]} c="#d4ad55" />}
    </group>
  );
};

export const Hallway: React.FC<SceneProps> = ({ params, t, f }) => {
  const under = params.under ?? 0;
  const icom = params.intercom;
  const fan = useFanTexture(!!params.feet);
  const noteZ = params.note !== undefined ? -7.95 + 0.7 * Math.min(1, Math.max(0, (t - params.note) * 2.5)) : null;
  return (
    <>
      <color attach="background" args={["#04050a"]} />
      <fog attach="fog" args={["#06070d", 5, 13]} />
      <ambientLight color="#4a5a98" intensity={1.25} />
      <hemisphereLight args={["#6d7fc0", "#2a1a12", 0.9]} />
      <pointLight position={[-1.3, 1.4, -3]} color="#7e95e8" intensity={3} distance={4} castShadow shadow-mapSize-width={512} shadow-mapSize-height={512} />
      {params.roomLight ? <pointLight position={[0, 2.4, -3]} color="#ffcf8a" intensity={10} distance={10} /> : null}
      {Array.from({ length: 6 }).map((_, i) => (
        <Box key={i} p={[-0.75 + i * 0.3, -0.05, -4]} s={[0.29, 0.1, 8.2]} c={i % 2 ? "#6e4a32" : "#7a553a"} />
      ))}
      <Box p={[-0.95, 1.3, -1.2]} s={[0.1, 2.6, 3.4]} c="#3c4774" />
      <Box p={[-0.95, 1.3, -6.1]} s={[0.1, 2.6, 4.2]} c="#3c4774" />
      <Box p={[-0.95, 2.3, -3.5]} s={[0.1, 0.6, 1.6]} c="#3c4774" />
      <Box p={[0.95, 1.3, -4]} s={[0.1, 2.6, 8.2]} c="#38426d" />
      <Box p={[0, 2.65, -4]} s={[2, 0.1, 8.2]} c="#2d3458" />
      <Box p={[0, 1.3, -8.15]} s={[2, 2.6, 0.1]} c="#38426d" />
      <Box p={[-0.89, 0.06, -4]} s={[0.03, 0.12, 8.2]} c="#262c4a" />
      <Box p={[0.89, 0.06, -4]} s={[0.03, 0.12, 8.2]} c="#262c4a" />
      {[-2, -5.5].map((z) => (
        <Cyl key={z} p={[0, 2.58, z]} r1={0.16} r2={0.12} h={0.08} c="#cfcbe0" />
      ))}
      {/* living room doorway, moonlight spilling in */}
      <Box p={[-1.6, 1.0, -3.5]} s={[1.2, 2.0, 1.6]} c="#0a0d1c" basic />
      <Glow p={[-0.45, 0.008, -3.5]} s={[0.9, 1.5]} c="#5b74d8" o={0.08} />
      <SideDoor x={0.92} z={-1.4} />
      <SideDoor x={-0.92} z={-6.0} />
      {/* radiator, frames, mirror */}
      <group position={[0.86, 0.45, -3.4]}>
        {Array.from({ length: 8 }).map((_, i) => (
          <Box key={i} p={[0, 0, -0.35 + i * 0.1]} s={[0.08, 0.6, 0.07]} c="#d7d4cc" />
        ))}
      </group>
      <Box p={[0.9, 1.6, -2.6]} s={[0.03, 0.5, 0.7]} c="#c8b48a" />
      <Box p={[0.89, 1.6, -2.6]} s={[0.03, 0.4, 0.6]} c="#2b3d5e" />
      <Box p={[0.9, 1.55, -4.7]} s={[0.03, 0.9, 0.55]} c="#b9b4a6" />
      <Box p={[0.885, 1.55, -4.7]} s={[0.02, 0.82, 0.47]} c="#7d8fc0" e="#1c2448" />
      {/* console table with keys bowl */}
      <Box p={[0.72, 0.8, -6.6]} s={[0.32, 0.05, 0.9]} c="#5a3b2a" />
      <Box p={[0.72, 0.4, -6.2]} s={[0.04, 0.8, 0.04]} c="#5a3b2a" />
      <Box p={[0.72, 0.4, -7.0]} s={[0.04, 0.8, 0.04]} c="#5a3b2a" />
      <Cyl p={[0.72, 0.86, -6.5]} r1={0.06} r2={0.11} h={0.07} c="#c25a3a" />
      <Box p={[0.7, 0.9, -6.5]} s={[0.05, 0.01, 0.08]} c="#d4ad55" r={[0, 0.5, 0]} />
      <Plant p={[0.7, 0.82, -6.85]} scale={0.6} />
      {/* coat rack + coats, mat + shoes */}
      <Box p={[-0.9, 1.75, -4.75]} s={[0.04, 0.05, 0.9]} c="#3a2a20" />
      <Ball p={[-0.8, 1.35, -5.0]} s={[0.12, 0.42, 0.18]} c="#5a2e2e" detail={0} />
      <Ball p={[-0.8, 1.4, -4.55]} s={[0.12, 0.36, 0.17]} c="#2e3e5a" detail={0} />
      <Shoe p={[-0.55, 0, -7.0]} ry={0.2} />
      <Shoe p={[-0.42, 0, -7.05]} ry={0.1} />
      <Shoe p={[-0.6, 0, -6.6]} ry={-0.3} c="#7a6a5a" />
      {/* front door, with a gap at the bottom */}
      <Box p={[0, 1.1, -8.08]} s={[1.0, 2.1, 0.08]} c="#5b3a27" />
      <Box p={[0, 1.1, -8.06]} s={[0.8, 0.8, 0.02]} c="#53351f" />
      <Box p={[0, 1.1, -8.1]} s={[1.2, 2.3, 0.06]} c="#2a1c14" />
      <Box p={[0.36, 1.0, -8.02]} s={[0.07, 0.07, 0.06]} c="#d4ad55" />
      <Box p={[0.36, 0.86, -8.03]} s={[0.04, 0.1, 0.03]} c="#d4ad55" />
      <Cyl p={[0, 1.55, -8.03]} r1={0.022} h={0.03} c="#d4ad55" rot={[Math.PI / 2, 0, 0]} />
      {params.chain ? <Box p={[0.3, 1.25, -8.02]} s={[0.2, 0.02, 0.02]} c="#bbb" /> : null}
      <Box p={[-0.9, 1.3, -7.85]} s={[0.03, 0.12, 0.08]} c="#e8e4dc" />
      {/* light under the door */}
      {under > 0 ? (
        <>
          <Box p={[0, 0.022, -8.1]} s={[1.0, 0.04, 0.04]} c="#ffe0a8" basic />
          {params.feet ? (
            <>
              <Box p={[-0.17, 0.022, -8.07]} s={[0.17, 0.045, 0.03]} c="#000" basic />
              <Box p={[0.17, 0.022, -8.07]} s={[0.17, 0.045, 0.03]} c="#000" basic />
            </>
          ) : null}
          <mesh position={[0, 0.006, -6.75]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[1.8, 2.6]} />
            <meshBasicMaterial map={fan} transparent opacity={Math.min(1, under)} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
          </mesh>
          <pointLight position={[0, 0.04, -7.2]} color="#ffae5c" intensity={0.9 * under} distance={2.2} />
        </>
      ) : null}
      {noteZ !== null ? <Box p={[0.05, 0.012, noteZ]} s={[0.18, 0.005, 0.24]} c="#f0ece0" r={[0, 0.25, 0]} /> : null}
      {icom ? (
        <>
          <Box p={[-0.92, 1.45, -7.3]} s={[0.05, 0.3, 0.2]} c="#d9d6cf" />
          <Box p={[-0.89, 1.5, -7.3]} s={[0.01, 0.12, 0.15]} c={icom === "on" ? "#bfe0ff" : "#111"} basic />
          {icom === "on" ? <pointLight position={[-0.6, 1.5, -7.3]} color="#bfe0ff" intensity={1.5 * pulse(f, 10)} distance={2.5} /> : null}
        </>
      ) : null}
      {params.figure !== undefined ? <Figure p={[0.1, 0, params.figure as number]} /> : null}
    </>
  );
};

// ---------------------------------------------------------------- corte del edificio
// Dollhouse cut of two stacked flats: yours (3º) with you asleep, and the empty one above (4º).
const FLOOR2 = 3.1;
const Walker: React.FC<{ walk: any; t: number; f: number; y: number; prints: boolean }> = ({ walk, t, f, y, prints }) => {
  const [t0, t1, x0, x1] = walk as [number, number, number, number];
  const k = clamp01((t - t0) / Math.max(0.001, t1 - t0));
  const x = x0 + (x1 - x0) * k;
  const moving = k > 0 && k < 1;
  const bob = moving ? Math.abs(Math.sin(f * 0.35)) * 0.04 : 0;
  const steps: React.ReactNode[] = [];
  if (prints) {
    const dir = Math.sign(x1 - x0) || 1;
    for (let i = 0, sx = x0; dir > 0 ? sx <= x : sx >= x; i++, sx += dir * 0.32) {
      steps.push(<Box key={i} p={[sx, y + 0.012, -0.5 + (i % 2 ? 0.1 : -0.1)]} s={[0.2, 0.004, 0.09]} c="#3a3430" />);
    }
  }
  return (
    <>
      {steps}
      <Figure p={[x, y + bob, -0.5]} ry={Math.sign(x1 - x0) >= 0 ? Math.PI / 2 : -Math.PI / 2} barefoot step={moving ? Math.sin(f * 0.35) : 0} />
    </>
  );
};

const Sheeted: React.FC<{ p: V3; s: V3 }> = ({ p, s }) => (
  <Ball p={[p[0], p[1] + s[1] * 0.5, p[2]]} s={[s[0] / 2, s[1] / 2 + 0.05, s[2] / 2]} c="#cfcac0" detail={1} />
);

export const Section: React.FC<SceneProps> = ({ params, t, f }) => {
  const breath = Math.sin((f / 30) * Math.PI * 0.5);
  const scr = params.phone ?? "off";
  const scrCol = SCREEN[scr] ?? scr;
  const up = FLOOR2;
  return (
    <>
      <color attach="background" args={["#05060c"]} />
      <fog attach="fog" args={["#070912", 14, 30]} />
      <ambientLight color="#5a6aa8" intensity={1.0} />
      <hemisphereLight args={["#7d8fd0", "#2a1e30", 0.8]} />
      <directionalLight position={[3, 8, 6]} color="#9fb4ff" intensity={0.9} castShadow shadow-mapSize-width={1024} shadow-mapSize-height={1024} shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={8} shadow-camera-bottom={-2} />
      <pointLight position={[2.6, 1.8, -1.2]} color="#7e95e8" intensity={3} distance={5} />
      <pointLight position={[2.6, up + 1.8, -1.2]} color="#7e95e8" intensity={2.5} distance={5} />
      {/* building shell: slabs, back wall, side walls, neighbouring floors */}
      {[-0.15, up - 0.15, up * 2 - 0.15].map((y, i) => (
        <Box key={`sl${i}`} p={[0, y, -0.5]} s={[6.4, 0.3, 3.6]} c="#6d6a7a" />
      ))}
      <Box p={[0, 1.4, -2.3]} s={[6.4, 2.8, 0.1]} c="#4f4d7c" />
      <Box p={[0, up + 1.4, -2.3]} s={[6.4, 2.8, 0.1]} c="#5a5560" />
      <Box p={[-3.2, up, -0.5]} s={[0.15, up * 2, 3.6]} c="#3d3b5c" />
      <Box p={[3.2, up, -0.5]} s={[0.15, up * 2, 3.6]} c="#3d3b5c" />
      <Box p={[0, -1.6, -0.5]} s={[6.8, 2.8, 3.6]} c="#25243a" />
      <Box p={[0, up * 2 + 1.4, -0.5]} s={[6.8, 2.8, 3.6]} c="#25243a" />
      <Box p={[-5.5, up, -0.5]} s={[4.4, up * 3, 3.6]} c="#1c1b2e" />
      <Box p={[5.5, up, -0.5]} s={[4.4, up * 3, 3.6]} c="#1c1b2e" />
      {/* windows on the back walls */}
      {[0, up].map((y) => (
        <group key={`w${y}`}>
          <Box p={[2.2, y + 1.6, -2.24]} s={[1.0, 1.2, 0.02]} c="#1b2650" e="#22336e" ei={0.9} />
          <Box p={[2.2, y + 1.6, -2.22]} s={[0.05, 1.2, 0.04]} c="#d8d8e8" />
          <Box p={[2.2, y + 1.6, -2.22]} s={[1.0, 0.05, 0.04]} c="#d8d8e8" />
        </group>
      ))}
      {/* 3º: your bedroom */}
      {Array.from({ length: 12 }).map((_, i) => (
        <Box key={`pl${i}`} p={[-2.9 + i * 0.53, 0.02, -0.5]} s={[0.52, 0.04, 3.5]} c={i % 2 ? "#6a4636" : "#74503c"} />
      ))}
      <group position={[0.4, 0, -0.9]} rotation={[0, Math.PI / 2, 0]}>
        <Box p={[0, 0.18, 0]} s={[1.6, 0.3, 2.2]} c="#5a3b2c" />
        <Box p={[0, 0.38, 0]} s={[1.5, 0.16, 2.1]} c="#e7e3ef" />
        <Box p={[0, 0.85, -1.12]} s={[1.65, 0.95, 0.08]} c="#4a3024" />
        <Ball p={[-0.35, 0.53, -0.88]} s={[0.32, 0.08, 0.18]} c="#f2f2f8" />
        <Ball p={[0.35, 0.53, -0.88]} s={[0.32, 0.08, 0.18]} c="#eceaf4" />
        <Box p={[0, 0.48, 0.12]} s={[1.56, 0.06, 1.5]} c="#4a5aa0" />
        <Box p={[0, 0.52, -0.6]} s={[1.56, 0.05, 0.16]} c="#f0eef8" />
        <group position={[0, 0.46, 0]}>
          <Sleeper duvet="#4a5aa0" breath={breath} awake={params.awake} />
        </group>
      </group>
      <Box p={[-1.3, 0.28, -1.8]} s={[0.5, 0.56, 0.45]} c="#5d3e2d" />
      <Box p={[-1.3, 0.57, -1.75]} s={[0.09, 0.012, 0.17]} c={scrCol} basic={scr !== "off"} />
      {scr !== "off" ? <pointLight position={[-1.3, 0.9, -1.5]} color={scrCol} intensity={2} distance={3} /> : null}
      <Box p={[-2.75, 1.1, -1.4]} s={[0.6, 2.2, 1.4]} c="#4d3426" />
      <Box p={[2.3, 0.01, 0.3]} s={[1.4, 0.02, 1.0]} c="#6d3a4c" />
      <Plant p={[2.8, 0, -1.8]} />
      {/* 4º: empty flat, dust, furniture under sheets, boxes */}
      <Box p={[0, up + 0.02, -0.5]} s={[6.2, 0.04, 3.5]} c="#7d756c" />
      <Sheeted p={[-2.2, up, -1.6]} s={[1.6, 0.9, 0.8]} />
      <Sheeted p={[2.3, up, -1.5]} s={[0.9, 1.1, 0.8]} />
      <Sheeted p={[1.0, up, -1.8]} s={[0.7, 1.6, 0.5]} />
      <Box p={[2.4, up + 0.22, 0.4]} s={[0.5, 0.4, 0.5]} c="#a07a50" />
      <Box p={[2.5, up + 0.6, 0.45]} s={[0.4, 0.36, 0.4]} c="#8e6c46" r={[0, 0.3, 0]} />
      <Box p={[-0.6, up + 2.5, -2.2]} s={[1.4, 0.02, 0.02]} c="#bdb8b0" r={[0, 0, 0.4]} />
      <Cyl p={[0, up + 2.45, -0.5]} r1={0.01} h={0.5} c="#222" />
      <Ball p={[0, up + 2.15, -0.5]} s={[0.06, 0.08, 0.06]} c="#ddd" />
      {params.walk ? <Walker walk={params.walk} t={t} f={f} y={up + 0.04} prints={params.prints !== false} /> : null}
      {params.walkDown ? <Walker walk={params.walkDown} t={t} f={f} y={0.04} prints={false} /> : null}
      {params.standUp !== undefined ? <Figure p={[params.standUp, up + 0.04, -0.5]} ry={Math.PI / 2} /> : null}
      {params.lineDown !== undefined ? (
        <Box p={[params.lineDown, up / 2 + 0.4, -0.5]} s={[0.03, up - 0.8, 0.03]} c="#ff3b4a" basic o={0.55 + 0.35 * pulse(f, 12)} />
      ) : null}
    </>
  );
};

// ---------------------------------------------------------------- rellano / escalera
export const Landing: React.FC<SceneProps> = ({ params, f }) => {
  const light = params.light ?? 1;
  const flick = params.flicker ? (Math.sin(f * 1.7) + Math.sin(f * 0.53) > 1.2 ? 0.15 : 1) : 1;
  const L = light * flick;
  return (
    <>
      <color attach="background" args={["#05060a"]} />
      <fog attach="fog" args={["#07080d", 3, 12]} />
      <ambientLight color="#4a5788" intensity={0.7 + 0.3 * L} />
      <pointLight position={[0, 2.6, -1.5]} color="#ffcf8a" intensity={14 * L} distance={8} />
      {Array.from({ length: 8 }).map((_, i) =>
        Array.from({ length: 6 }).map((__, j) => (
          <Box key={`${i}-${j}`} p={[-3.5 + i, -0.05, 0.5 - j]} s={[1, 0.1, 1]} c={(i + j) % 2 ? "#6b6a72" : "#8c8a90"} />
        )),
      )}
      <Box p={[0, 1.5, -3.6]} s={[8, 3, 0.1]} c="#7d6e5a" />
      <Box p={[0, 0.5, -3.54]} s={[8, 1, 0.02]} c="#5d4a3a" />
      <Box p={[3.6, 1.5, -1.5]} s={[0.1, 3, 4.5]} c="#76684f" />
      <Box p={[0, 3.05, -1.5]} s={[8, 0.1, 4.5]} c="#5b5246" />
      <Box p={[0, 2.95, -1.5]} s={[0.3, 0.06, 0.3]} c={L > 0.3 ? "#fff1cc" : "#55524a"} basic={L > 0.3} />
      {/* elevator */}
      <Box p={[1.4, 1.1, -3.52]} s={[1.3, 2.2, 0.06]} c="#9aa0a8" />
      <Box p={[1.4, 1.1, -3.48]} s={[0.02, 2.2, 0.04]} c="#555" />
      <Box p={[2.25, 1.2, -3.52]} s={[0.12, 0.25, 0.05]} c="#333" />
      <Box p={[2.25, 1.25, -3.49]} s={[0.05, 0.05, 0.02]} c={params.elevator ? "#ffb347" : "#444"} basic={!!params.elevator} />
      <Box p={[1.4, 2.4, -3.5]} s={[0.4, 0.15, 0.04]} c="#111" />
      {params.elevator ? <Box p={[1.4, 2.4, -3.47]} s={[0.15, 0.1, 0.01]} c="#ff4a2a" basic /> : null}
      {/* neighbour door */}
      <Box p={[-1.2, 1.05, -3.52]} s={[1.0, 2.1, 0.06]} c="#5b3a27" />
      <Box p={[-1.55, 1.0, -3.47]} s={[0.06, 0.06, 0.05]} c="#d4ad55" />
      {params.neighbourOpen ? <Box p={[-1.2, 1.05, -3.49]} s={[0.9, 2.0, 0.02]} c="#020203" basic /> : null}
      {/* stairs going up, to the left */}
      {Array.from({ length: 9 }).map((_, i) => (
        <Box key={i} p={[-2.2 - i * 0.3, 0.09 + i * 0.18, -1.2]} s={[0.3, 0.18 + i * 0.36, 1.4]} c={i % 2 ? "#8c8a90" : "#7a7880"} />
      ))}
      <Box p={[-3.3, 1.9, -0.5]} s={[2.8, 0.05, 0.05]} c="#2b2b30" r={[0, 0, -0.55]} />
      {/* mailboxes, doormats, door numbers, plant, wall lamp */}
      <group position={[3.53, 1.3, -1.0]}>
        {Array.from({ length: 3 }).map((_, i) =>
          Array.from({ length: 4 }).map((__, j) => (
            <group key={`${i}${j}`}>
              <Box p={[0, i * 0.3, -0.6 + j * 0.4]} s={[0.12, 0.26, 0.36]} c="#9a8a5a" />
              <Box p={[-0.065, i * 0.3 + 0.05, -0.6 + j * 0.4]} s={[0.01, 0.03, 0.22]} c="#2a2a2a" />
            </group>
          )),
        )}
      </group>
      <Box p={[-1.2, 0.01, -3.1]} s={[0.8, 0.02, 0.5]} c="#5a3a2a" />
      <Box p={[0, 0.01, -0.2]} s={[0.8, 0.02, 0.5]} c="#3a4a5a" />
      <Box p={[-1.2, 2.25, -3.5]} s={[0.15, 0.08, 0.02]} c="#d4ad55" />
      <Plant p={[3.0, 0, -3.1]} scale={1.2} />
      <Box p={[2.9, 1.3, -3.53]} s={[0.08, 0.12, 0.02]} c="#e8e4dc" />
      {params.figure ? <Figure p={params.figure as V3} ry={params.figureRy ?? 0.4} /> : null}
    </>
  );
};

// ---------------------------------------------------------------- calle
export const Street: React.FC<SceneProps> = ({ params, t }) => {
  const r = rng(7);
  const lamps: { z: number; side: 1 | -1 }[] = [];
  for (let i = 0; i < 8; i++) lamps.push({ z: -2 - i * 8, side: i % 2 ? 1 : -1 });
  // optional: lamps switch off one after another, from the far end
  const offSeq = params.lampsOff as [number, number] | undefined;
  const keep = params.keepLamp as number | undefined;
  const lampOn = (i: number) => {
    if (params.allOff && i !== keep) return 0;
    if (!offSeq) return 1;
    const order = lamps.length - 1 - i;
    const when = offSeq[0] + ((offSeq[1] - offSeq[0]) * order) / (lamps.length - 1);
    return t < when ? 1 : 0;
  };
  const buildings: React.ReactNode[] = [];
  for (const side of [-1, 1]) {
    let z = 4;
    let k = 0;
    while (z > -75) {
      const len = 7 + Math.floor(r() * 6);
      const h = 10 + Math.floor(r() * 5) * 3;
      const x = side * (6 + 4);
      const col = ["#3b3f5e", "#4a3f52", "#3f4a5c", "#504656"][k % 4];
      buildings.push(<Box key={`b${side}${k}`} p={[x, h / 2, z - len / 2]} s={[8, h, len - 0.2]} c={col} />);
      for (let wy = 3; wy < h - 1; wy += 3) {
        for (let wz = z - 1.5; wz > z - len + 1; wz -= 2.2) {
          const lit = r();
          const glow = params.phones ? lit < 0.55 : lit < 0.06;
          buildings.push(
            <Box
              key={`w${side}${k}${wy}${wz}`}
              p={[side * 5.98, wy, wz]}
              s={[0.05, 1.3, 1.0]}
              c={glow ? (params.phones ? "#2c4c8c" : "#e8b060") : "#141a2c"}
              basic={glow}
            />,
          );
        }
      }
      z -= len;
      k++;
    }
  }
  const cars: React.ReactNode[] = [];
  for (const side of [-1, 1]) {
    for (let z = 0; z > -64; z -= 5.2) {
      if (r() < 0.3) continue;
      cars.push(<Car key={`c${side}${z}`} p={[side * 3.1, 0, z - r() * 1.2]} color={Math.floor(r() * 6)} />);
    }
  }
  return (
    <>
      <color attach="background" args={["#0a0d1a"]} />
      <fog attach="fog" args={["#0b0e1c", 25, 70]} />
      <ambientLight color="#4b5a92" intensity={1.1} />
      <hemisphereLight args={["#6d7fc0", "#151018", 0.8]} />
      <Box p={[0, -0.05, -30]} s={[8, 0.1, 80]} c="#2a2d36" />
      <Box p={[5, 0.08, -30]} s={[2, 0.16, 80]} c="#4a4a52" />
      <Box p={[-5, 0.08, -30]} s={[2, 0.16, 80]} c="#4a4a52" />
      {Array.from({ length: 16 }).map((_, i) => (
        <Box key={i} p={[0, 0.01, 2 - i * 5]} s={[0.15, 0.02, 2]} c="#b8b8b0" />
      ))}
      {buildings}
      {cars}
      {lamps.map((l, i) => (
        <Tree key={`t${i}`} p={[-l.side * 5.0, 0.16, l.z - 4]} s={0.9} />
      ))}
      {[-7, -23, -39].map((z, i) => (
        <group key={`bin${z}`} position={[i % 2 ? -4.6 : 4.6, 0.16, z]}>
          <Box p={[0, 0.65, 0]} s={[0.9, 1.3, 1.4]} c={i % 2 ? "#2f5a3a" : "#4a4f58"} />
          <Box p={[0, 1.33, 0]} s={[0.95, 0.08, 1.45]} c="#22262c" />
        </group>
      ))}
      {Array.from({ length: 7 }).map((_, i) => (
        <Box key={`zb${i}`} p={[-3 + i, 0.012, -27]} s={[0.55, 0.02, 2.4]} c="#d8d8d0" />
      ))}
      {[-1, 1].map((side) =>
        Array.from({ length: 9 }).map((_, i) => (
          <group key={`sh${side}${i}`}>
            <Box p={[side * 5.96, 1.3, 2 - i * 8]} s={[0.06, 2.4, 3.2]} c="#5a5d66" />
            {Array.from({ length: 6 }).map((__, j) => (
              <Box key={j} p={[side * 5.93, 0.4 + j * 0.38, 2 - i * 8]} s={[0.02, 0.03, 3.1]} c="#3c3f48" />
            ))}
            <Box p={[side * 5.85, 4.2, -2 - i * 8]} s={[0.25, 0.4, 0.6]} c="#c9c6bd" />
          </group>
        )),
      )}
      <directionalLight position={[-10, 30, 10]} color="#8fa3e8" intensity={0.8} castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-camera-left={-30} shadow-camera-right={30} shadow-camera-top={40} shadow-camera-bottom={-40} shadow-camera-far={120} />
      {lamps.map((l, i) => (
        <StreetLamp key={i} p={[l.side * 4.6, 0, l.z]} on={lampOn(i)} side={l.side as 1 | -1} />
      ))}
      {params.figure ? <Figure p={params.figure as V3} ry={params.figureRy ?? -0.9} phone={!!params.figurePhone} pyjama={!!params.pyjama} /> : null}
    </>
  );
};

// ---------------------------------------------------------------- fachada
export const Facade: React.FC<SceneProps> = ({ params, t, f }) => {
  const mine = params.mine as [number, number] | undefined; // [col,row]
  const mineOn = mine && (params.mineOffAt === undefined || t < params.mineOffAt);
  const r = rng(3);
  const wins: React.ReactNode[] = [];
  for (let c = 0; c < 6; c++) {
    for (let row = 0; row < 7; row++) {
      const x = -7.5 + c * 3;
      const y = 4 + row * 3;
      const isMine = mine && mine[0] === c && mine[1] === row;
      const phone = params.phones && r() < 0.7;
      const open = params.open && params.open[0] === c && params.open[1] === row;
      wins.push(
        <group key={`${c}-${row}`}>
          <Box p={[x, y, 0.05]} s={[1.5, 1.9, 0.1]} c="#d6d2c8" />
          <Box
            p={[x, y, 0.12]}
            s={[1.3, 1.7, 0.04]}
            c={isMine && mineOn ? "#ffd690" : open ? "#020204" : "#141b33"}
            basic={!!(isMine && mineOn) || !!open}
          />
          {phone && !isMine ? (
            <Box p={[x + (r() - 0.5) * 0.6, y - 0.3, 0.15]} s={[0.12, 0.2, 0.01]} c="#a8d0ff" basic o={0.6 + 0.4 * pulse(f + c * 7 + row * 3, 40)} />
          ) : null}
          {row % 2 === 0 ? <Box p={[x, y - 1.1, 0.5]} s={[1.8, 0.1, 0.9]} c="#5b5a66" /> : null}
          {row % 2 === 0 ? <Box p={[x, y - 0.75, 0.92]} s={[1.8, 0.6, 0.04]} c="#22232b" o={0.85} /> : null}
          {isMine && mineOn ? <pointLight position={[x, y, 1.5]} color="#ffc070" intensity={8} distance={6} /> : null}
          {open && params.openFigure ? <Figure p={[x, y - 0.95, -0.2]} scale={0.9} ry={0} /> : null}
        </group>,
      );
    }
  }
  return (
    <>
      <color attach="background" args={["#0a0d1a"]} />
      <fog attach="fog" args={["#0b0e1c", 20, 60]} />
      <ambientLight color="#4b5a92" intensity={1.1} />
      <hemisphereLight args={["#6d7fc0", "#151018", 0.5]} />
      <Box p={[0, 12, -0.5]} s={[19, 24, 1]} c="#4a4258" />
      <Box p={[0, 24.2, -0.5]} s={[19.4, 0.4, 1.4]} c="#3a3446" />
      {wins}
      <Cyl p={[-9.2, 12, 0.2]} r1={0.1} h={24} c="#3a3644" seg={6} />
      <Cyl p={[9.2, 12, 0.2]} r1={0.1} h={24} c="#3a3644" seg={6} />
      {[[-6, 7], [3, 13], [6, 19], [-3, 16], [0, 10]].map(([x, y], i) => (
        <Box key={`ac${i}`} p={[x + 1.2, y - 0.6, 0.3]} s={[0.7, 0.5, 0.4]} c="#cfcac0" />
      ))}
      {[-6, 6].map((x) => (
        <group key={`sh${x}`}>
          <Box p={[x, 1.3, 0.1]} s={[4, 2.4, 0.1]} c="#5a5d66" />
          {Array.from({ length: 6 }).map((_, j) => (
            <Box key={j} p={[x, 0.4 + j * 0.38, 0.17]} s={[3.9, 0.03, 0.02]} c="#3c3f48" />
          ))}
        </group>
      ))}
      <Tree p={[-3.5, 0.16, 2.6]} s={0.9} />
      <Box p={[0, 1.3, 0.05]} s={[2, 2.6, 0.1]} c="#2a1c14" />
      <Box p={[0, 1.2, 0.12]} s={[1.6, 2.3, 0.04]} c={params.portal ? "#ffcf8a" : "#1a1410"} basic={!!params.portal} />
      <Box p={[0, -0.05, 6]} s={[30, 0.1, 14]} c="#2a2d36" />
      <Box p={[0, 0.08, 2]} s={[30, 0.16, 4]} c="#4a4a52" />
      <StreetLamp p={[-6, 0, 3.6]} on={1} side={-1} />
      <StreetLamp p={[7, 0, 3.6]} on={params.lampOff ? 0 : 1} side={1} />
      {params.figure ? <Figure p={params.figure as V3} ry={params.figureRy ?? Math.PI} phone={!!params.figurePhone} /> : null}
    </>
  );
};

export const SCENES: Record<string, React.FC<SceneProps>> = {
  bedroom: Bedroom,
  hallway: Hallway,
  landing: Landing,
  street: Street,
  facade: Facade,
  section: Section,
  camp: Camp,
  tentin: TentIn,
};

// Camera presets: [pos start, pos end, target start, target end, fov]
type Cam = { p0: V3; p1: V3; t0: V3; t1?: V3; fov: number };
export const CAMS: Record<string, Cam> = {
  ...SNOW_CAMS,
  "section.front": { p0: [0.3, 3.1, 10.5], p1: [0, 3.0, 9.0], t0: [0, 2.9, -0.5], fov: 45 },
  "section.up": { p0: [-1.0, 4.9, 4.6], p1: [-0.6, 4.6, 3.9], t0: [-0.6, 3.4, -0.6], fov: 48 },
  "section.feet": { p0: [-2.2, 4.3, 3.0], p1: [-1.7, 4.1, 2.6], t0: [-0.9, 3.3, -0.5], fov: 50 },
  "section.down": { p0: [0.6, 1.9, 4.6], p1: [0.3, 1.7, 3.8], t0: [-0.2, 0.6, -0.8], fov: 50 },
  "bedroom.top": { p0: [3.2, 6.8, 4.6], p1: [2.7, 6.0, 3.8], t0: [-0.2, 0, -0.6], fov: 40 },
  "bedroom.phone": { p0: [1.5, 1.5, -0.5], p1: [1.2, 1.1, -1.0], t0: [0.6, 0.55, -1.8], fov: 40 },
  "bedroom.monitor": { p0: [1.55, 1.15, -0.85], p1: [1.3, 0.98, -1.15], t0: [0.82, 0.66, -1.72], fov: 38 },
  "bedroom.window": { p0: [-0.3, 1.5, 0.8], p1: [0.2, 1.55, 0.0], t0: [1.3, 1.6, -2.5], fov: 45 },
  "bedroom.ceiling": { p0: [-0.6, 1.0, -0.1], p1: [-0.6, 1.0, -0.5], t0: [-0.6, 2.85, -1.6], t1: [-0.6, 2.85, -1.9], fov: 62 },
  "bedroom.door": { p0: [-0.7, 0.95, -1.5], p1: [-0.5, 1.0, -1.1], t0: [2.5, 1.9, 0.9], fov: 42 },
  "bedroom.side": { p0: [2.2, 2.5, 1.9], p1: [1.9, 2.2, 1.4], t0: [-0.6, 0.5, -1.2], fov: 45 },
  "bedroom.nv": { p0: [2.3, 2.4, 0.9], p1: [2.3, 2.4, 0.9], t0: [-0.4, 0.4, -1.2], fov: 75 },
  "hallway.fromBed": { p0: [0, 1.55, 0.9], p1: [0, 1.5, 0.1], t0: [0, 1.0, -8], fov: 52 },
  "hallway.low": { p0: [0.15, 0.62, -5.5], p1: [0.08, 0.48, -6.2], t0: [0, 0.0, -7.9], fov: 52 },
  "hallway.door": { p0: [0, 1.55, -5.0], p1: [0, 1.5, -6.0], t0: [0, 1.2, -8], fov: 50 },
  "hallway.intercom": { p0: [0.4, 1.5, -6.2], p1: [0.25, 1.5, -6.6], t0: [-0.9, 1.45, -7.3], fov: 42 },
  "hallway.nv": { p0: [0.6, 2.45, 0.2], p1: [0.6, 2.45, 0.2], t0: [-0.1, 0.7, -7], fov: 72 },
  "landing.peephole": { p0: [0, 1.6, 0.3], p1: [0, 1.6, 0.3], t0: [0, 1.3, -3], fov: 118 },
  "landing.stairs": { p0: [0.8, 0.7, 0.2], p1: [0.6, 0.9, -0.3], t0: [-3.2, 2.4, -1.2], fov: 55 },
  "landing.wide": { p0: [2.6, 2.6, 1.6], p1: [2.0, 2.4, 1.0], t0: [-0.4, 0.8, -1.8], fov: 55 },
  "street.top": { p0: [-5, 18, 6], p1: [-4, 16.5, 1], t0: [0, 0, -16], fov: 50 },
  "street.canyon": { p0: [0, 30, 6], p1: [0, 27, -4], t0: [0, 0, -34], fov: 55 },
  "street.down": { p0: [-5, 13, -4], p1: [-5, 12, -6], t0: [3.5, 0, -11], fov: 42 },
  "street.figure": { p0: [-1.5, 6.5, -5], p1: [-0.5, 5.5, -7], t0: [4.0, 1.2, -10.6], fov: 34 },
  "street.portal": { p0: [2.5, 3.2, -8.0], p1: [2.5, 3.2, -8.0], t0: [4.2, 0.9, -10.6], fov: 70 },
  "facade.front": { p0: [0, 7, 24], p1: [0, 8, 19], t0: [0, 11, 0], fov: 45 },
  "facade.up": { p0: [1, 1.6, 9], p1: [1, 1.6, 7.5], t0: [0, 14, 0], fov: 55 },
  "facade.window": { p0: [3.5, 12, 11], p1: [2.6, 13, 7], t0: [1.5, 13, 0], fov: 40 },
};
