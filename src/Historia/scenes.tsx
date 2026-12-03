// The places the stories happen in. Each scene is a pure function of its params
// and of the shot time, so every frame renders deterministically.
import React from "react";
import { Box, Car, Figure, Glow, rng, StreetLamp, V3 } from "./kit";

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
export const Bedroom: React.FC<SceneProps> = ({ params, f }) => {
  const scr = params.phone ?? "off";
  const scrCol = SCREEN[scr] ?? scr;
  const ringing = params.ringing ? pulse(f, 14) : 1;
  const mon = params.monitor;
  const room = params.roomLight ?? 0;
  return (
    <>
      <color attach="background" args={["#05060c"]} />
      <fog attach="fog" args={["#070912", 6, 16]} />
      <ambientLight color="#5a6aa8" intensity={1.1 + room * 0.8} />
      <hemisphereLight args={["#7d8fd0", "#2a1e30", 0.9]} />
      {params.ceiling ? <pointLight position={[-0.6, 1.6, -0.8]} color="#6d80c8" intensity={6} distance={5} /> : null}
      <directionalLight position={[1.5, 3, -4]} color="#8fa8ff" intensity={0.9} />
      {room > 0 ? <pointLight position={[0, 2.5, 0]} color="#ffcf8a" intensity={18 * room} distance={9} /> : null}
      {/* floor + walls */}
      {Array.from({ length: 10 }).map((_, i) => (
        <Box key={i} p={[-2.25 + i * 0.5, -0.05, 0]} s={[0.49, 0.1, 5]} c={i % 2 ? "#6a4636" : "#74503c"} />
      ))}
      <Box p={[0, 1.4, -2.55]} s={[5.2, 2.8, 0.1]} c="#4f4d7c" />
      <Box p={[-2.55, 1.4, 0]} s={[0.1, 2.8, 5.2]} c="#45436e" />
      <Box p={[2.55, 1.4, 0]} s={[0.1, 2.8, 5.2]} c="#45436e" />
      {params.ceiling ? (
        <>
          <Box p={[0, 2.85, 0]} s={[5.2, 0.1, 5.2]} c="#5a5888" />
          <Box p={[0, 2.77, 0]} s={[0.5, 0.08, 0.5]} c="#d8d4e8" />
          <Box p={[-0.9, 2.79, -1.2]} s={[0.9, 0.02, 0.03]} c="#2a2840" r={[0, 0.6, 0]} />
          <Box p={[-0.4, 2.79, -1.5]} s={[0.6, 0.02, 0.03]} c="#2a2840" r={[0, -0.4, 0]} />
        </>
      ) : null}
      {/* window */}
      <Box p={[1.3, 1.65, -2.49]} s={[1.3, 1.4, 0.04]} c="#1b2650" e="#22336e" ei={0.9} />
      <Box p={[1.3, 1.65, -2.46]} s={[0.06, 1.4, 0.04]} c="#d8d8e8" />
      <Box p={[1.3, 1.65, -2.46]} s={[1.3, 0.06, 0.04]} c="#d8d8e8" />
      <Box p={[1.3, 0.93, -2.42]} s={[1.5, 0.06, 0.18]} c="#d8d8e8" />
      <Box p={[0.5, 1.6, -2.4]} s={[0.3, 2.2, 0.08]} c="#3c2f6a" />
      <Box p={[2.1, 1.6, -2.4]} s={[0.3, 2.2, 0.08]} c="#3c2f6a" />
      {/* bed */}
      <Box p={[-0.6, 0.2, -0.9]} s={[1.7, 0.4, 2.3]} c="#5a3b2c" />
      <Box p={[-0.6, 0.47, -0.9]} s={[1.6, 0.16, 2.2]} c="#e7e3ef" />
      <Box p={[-0.6, 0.62, -0.55]} s={[1.62, 0.16, 1.55]} c="#4a5aa0" />
      <Box p={[-0.6, 0.73, -0.5]} s={[0.5, 0.1, 0.9]} c="#4f60a8" />
      <Box p={[-0.6, 0.64, -1.72]} s={[1.2, 0.18, 0.42]} c="#f2f2f8" />
      <Box p={[-0.6, 0.85, -2.08]} s={[1.75, 0.9, 0.1]} c="#4a3024" />
      {params.empty ? null : (
        <mesh position={[-0.6, 0.83, -1.62]}>
          <icosahedronGeometry args={[0.15, 0]} />
          <meshLambertMaterial color="#5a3a2a" flatShading />
        </mesh>
      )}
      {params.sink ? <Box p={[0.05, 0.5, -0.4]} s={[0.4, 0.1, 0.5]} c="#3c4a8a" /> : null}
      {/* nightstand + phone */}
      <Box p={[0.65, 0.28, -1.8]} s={[0.55, 0.56, 0.45]} c="#5d3e2d" />
      <Box p={[0.65, 0.28, -1.57]} s={[0.4, 0.15, 0.02]} c="#4b3224" />
      <Box p={[0.6, 0.57, -1.75]} s={[0.09, 0.012, 0.17]} c="#111" />
      <Box p={[0.6, 0.578, -1.75]} s={[0.08, 0.004, 0.15]} c={scrCol} basic />
      {scr !== "off" ? (
        <>
          <pointLight position={[0.6, 0.9, -1.6]} color={scrCol} intensity={2.5 * ringing} distance={4} />
          <Glow p={[0.6, 0.575, -1.75]} s={[0.7, 0.7]} c={scrCol} o={0.25 * ringing} />
        </>
      ) : null}
      {mon ? (
        <group position={[0.82, 0.56, -1.92]} rotation={[0, -0.5, 0]} scale={0.7}>
          <Box p={[0, 0.12, 0]} s={[0.16, 0.24, 0.05]} c="#e9e6dd" />
          <Box p={[0, 0.14, 0.027]} s={[0.12, 0.1, 0.005]} c={mon === "on" ? "#5dff8a" : "#111"} basic />
          <Box p={[0.06, 0.3, 0]} s={[0.015, 0.12, 0.015]} c="#ccc" />
          {mon === "on" ? <pointLight position={[0, 0.25, 0.3]} color="#5dff8a" intensity={1.8} distance={3} /> : null}
        </group>
      ) : null}
      {/* wardrobe, rug, door */}
      <Box p={[-2.2, 1.1, 1.4]} s={[0.6, 2.2, 1.6]} c="#4d3426" />
      <Box p={[0.5, 0.01, 0.8]} s={[1.6, 0.02, 1.1]} c="#6d3a4c" />
      <Box p={[2.48, 1.05, 0.9]} s={[0.06, 2.1, 0.95]} c="#4c3426" />
      <Box p={[2.44, 1.0, 0.55]} s={[0.05, 0.05, 0.12]} c="#c9a24a" />
      {params.led ? (
        <>
          <Box p={[2.44, 2.25, 0.9]} s={[0.05, 0.08, 0.12]} c="#222" />
          <Box p={[2.41, 2.25, 0.9]} s={[0.02, 0.03, 0.03]} c="#ff2020" basic />
          <pointLight position={[2.2, 2.25, 0.9]} color="#ff2020" intensity={0.6 * pulse(f, 30)} distance={1.2} />
        </>
      ) : null}
      {params.figure ? <Figure p={params.figure as V3} ry={params.figureRy ?? -1.2} /> : null}
    </>
  );
};

// ---------------------------------------------------------------- pasillo
export const Hallway: React.FC<SceneProps> = ({ params, t, f }) => {
  const under = params.under ?? 0;
  const icom = params.intercom;
  const noteZ = params.note !== undefined ? -7.95 + 0.7 * Math.min(1, Math.max(0, (t - params.note) * 2.5)) : null;
  return (
    <>
      <color attach="background" args={["#04050a"]} />
      <fog attach="fog" args={["#06070d", 5, 13]} />
      <ambientLight color="#4a5a98" intensity={1.0} />
      <hemisphereLight args={["#5d6fb0", "#24160e", 0.7]} />
      <pointLight position={[-0.6, 1.4, -3]} color="#7e95e8" intensity={2.2} distance={4} />
      {params.roomLight ? <pointLight position={[0, 2.4, -3]} color="#ffcf8a" intensity={10} distance={10} /> : null}
      {Array.from({ length: 6 }).map((_, i) => (
        <Box key={i} p={[-0.75 + i * 0.3, -0.05, -4]} s={[0.29, 0.1, 8.2]} c={i % 2 ? "#6e4a32" : "#7a553a"} />
      ))}
      <Box p={[-0.95, 1.3, -4]} s={[0.1, 2.6, 8.2]} c="#3c4774" />
      <Box p={[0.95, 1.3, -4]} s={[0.1, 2.6, 8.2]} c="#38426d" />
      <Box p={[0, 2.65, -4]} s={[2, 0.1, 8.2]} c="#2d3458" />
      <Box p={[0, 1.3, -8.15]} s={[2, 2.6, 0.1]} c="#38426d" />
      {/* doorway to the living room */}
      <Box p={[-0.93, 1.0, -3]} s={[0.06, 2.0, 0.9]} c="#0d1020" />
      {/* frames */}
      <Box p={[0.9, 1.6, -2.2]} s={[0.03, 0.5, 0.7]} c="#c8b48a" />
      <Box p={[0.89, 1.6, -2.2]} s={[0.03, 0.4, 0.6]} c="#2b3d5e" />
      <Box p={[0.9, 1.5, -4.8]} s={[0.03, 0.6, 0.45]} c="#c8b48a" />
      <Box p={[0.89, 1.5, -4.8]} s={[0.03, 0.5, 0.35]} c="#5e2b3d" />
      {/* console table */}
      <Box p={[0.75, 0.8, -6.4]} s={[0.3, 0.05, 0.9]} c="#5a3b2a" />
      <Box p={[0.75, 0.4, -6.0]} s={[0.04, 0.8, 0.04]} c="#5a3b2a" />
      <Box p={[0.75, 0.4, -6.8]} s={[0.04, 0.8, 0.04]} c="#5a3b2a" />
      {/* front door */}
      <Box p={[0, 1.07, -8.08]} s={[1.0, 2.1, 0.08]} c="#5b3a27" />
      <Box p={[0, 1.07, -8.1]} s={[1.15, 2.22, 0.06]} c="#2a1c14" />
      <Box p={[0.36, 1.0, -8.02]} s={[0.07, 0.07, 0.06]} c="#d4ad55" />
      <Box p={[0, 1.55, -8.03]} s={[0.04, 0.04, 0.03]} c="#d4ad55" />
      {params.chain ? <Box p={[0.3, 1.25, -8.02]} s={[0.2, 0.02, 0.02]} c="#bbb" /> : null}
      {/* light under the door */}
      {under > 0 ? (
        <>
          <Box p={[0, 0.012, -8.03]} s={[1.0, 0.02, 0.04]} c="#ffd08a" basic />
          <Glow p={[0, 0.006, -7.5]} s={[1.3, 1.0]} c="#ff9d45" o={0.55 * under} />
          <Glow p={[0, 0.007, -7.1]} s={[1.6, 1.8]} c="#ff9d45" o={0.22 * under} />
          <pointLight position={[0, 0.1, -7.7]} color="#ffae5c" intensity={4 * under} distance={4} />
          {params.feet ? (
            <>
              <Box p={[-0.18, 0.02, -8.02]} s={[0.16, 0.03, 0.06]} c="#000" basic />
              <Box p={[0.16, 0.02, -8.02]} s={[0.16, 0.03, 0.06]} c="#000" basic />
              <Glow p={[-0.18, 0.009, -7.6]} s={[0.18, 0.8]} c="#000" o={0} />
            </>
          ) : null}
        </>
      ) : null}
      {noteZ !== null ? <Box p={[0.05, 0.012, noteZ]} s={[0.18, 0.005, 0.24]} c="#f0ece0" r={[0, 0.25, 0]} /> : null}
      {/* intercom */}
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
};

// Camera presets: [pos start, pos end, target start, target end, fov]
type Cam = { p0: V3; p1: V3; t0: V3; t1?: V3; fov: number };
export const CAMS: Record<string, Cam> = {
  "bedroom.top": { p0: [3.2, 6.8, 4.6], p1: [2.7, 6.0, 3.8], t0: [-0.2, 0, -0.6], fov: 40 },
  "bedroom.phone": { p0: [1.5, 1.5, -0.5], p1: [1.2, 1.1, -1.0], t0: [0.6, 0.55, -1.8], fov: 40 },
  "bedroom.monitor": { p0: [1.5, 1.2, -0.9], p1: [1.25, 1.0, -1.25], t0: [0.8, 0.65, -1.9], fov: 38 },
  "bedroom.window": { p0: [-0.3, 1.5, 0.8], p1: [0.2, 1.55, 0.0], t0: [1.3, 1.6, -2.5], fov: 45 },
  "bedroom.ceiling": { p0: [-0.6, 1.0, -0.1], p1: [-0.6, 1.0, -0.5], t0: [-0.6, 2.85, -1.6], t1: [-0.6, 2.85, -1.9], fov: 62 },
  "bedroom.door": { p0: [-0.7, 0.95, -1.5], p1: [-0.5, 1.0, -1.1], t0: [2.5, 1.9, 0.9], fov: 42 },
  "bedroom.side": { p0: [2.2, 2.5, 1.9], p1: [1.9, 2.2, 1.4], t0: [-0.6, 0.5, -1.2], fov: 45 },
  "bedroom.nv": { p0: [2.3, 2.4, 0.9], p1: [2.3, 2.4, 0.9], t0: [-0.4, 0.4, -1.2], fov: 75 },
  "hallway.fromBed": { p0: [0, 1.55, 0.9], p1: [0, 1.5, 0.1], t0: [0, 1.0, -8], fov: 52 },
  "hallway.low": { p0: [0.25, 0.35, -4.2], p1: [0.15, 0.25, -5.3], t0: [0, 0.05, -8], fov: 50 },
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
