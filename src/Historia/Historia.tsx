// "¿Qué haces?" second-person horror story: low-poly 3D night scenes, narrator,
// word-by-word captions and an A/B choice at the end.
// Timing (shots, words, sfx) comes from scripts/historia.py, which also mixes the audio.
import React, { useLayoutEffect } from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { loadFont } from "@remotion/fonts";
import { CAMS, SCENES } from "./scenes";
import { V3 } from "./kit";

/* eslint-disable @typescript-eslint/no-explicit-any */
const FONT = "Montserrat";
for (const weight of ["600", "800"]) {
  loadFont({ family: FONT, url: staticFile(`fonts/montserrat-${weight}.woff2`), weight });
}
loadFont({ family: "Caveat", url: staticFile("fonts/caveat.woff2") });

export type Word = { w: string; s: number; e: number; k?: boolean; line: number; m?: boolean };
export type Shot = {
  start: number;
  dur: number;
  scene: string;
  cam: string;
  params?: Record<string, any>;
  overlay?: Record<string, any>;
  rings?: { color: string; x: number; y: number; l?: number; until?: number };
  lineStarts: number[];
  images?: { src: string; m: string; start: number }[] | null;
  shake?: number;
  flash?: boolean;
  tags?: { text: string; x: number; y: number; color?: string }[];
};
export type HistoriaProps = { audio?: string; shots: Shot[]; words: Word[]; lines: { s: number; e: number }[]; total: number };

export const defaultHistoriaProps: HistoriaProps = {
  shots: [{ start: 0, dur: 90, scene: "bedroom", cam: "bedroom.top", params: { phone: "red", ringing: true }, lineStarts: [0] }],
  words: [],
  lines: [],
  total: 90,
};

const lerp3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

const CamRig: React.FC<{ cam: string; t: number; shake: number; f: number }> = ({ cam, t, shake, f }) => {
  const { camera } = useThree();
  const c = CAMS[cam];
  const k = Easing.inOut(Easing.quad)(Math.min(1, Math.max(0, t)));
  const p = lerp3(c.p0, c.p1, k);
  const tg = lerp3(c.t0, c.t1 ?? c.t0, k);
  const sh = shake ? shake * 0.02 : 0;
  useLayoutEffect(() => {
    camera.position.set(p[0] + Math.sin(f * 2.1) * sh, p[1] + Math.sin(f * 2.9 + 1) * sh, p[2]);
    camera.lookAt(tg[0], tg[1], tg[2]);
    (camera as any).fov = c.fov;
    camera.updateProjectionMatrix();
  });
  return null;
};

const Stage: React.FC<{ scene: string; cam: string; params: Record<string, any>; t: number; f: number; w: number; h: number; shake?: number; boost?: number }> = ({
  scene,
  cam,
  params,
  t,
  f,
  w,
  h,
  shake = 0,
  boost = 0,
}) => {
  const S = SCENES[scene];
  const { fps } = useVideoConfig();
  return (
    <ThreeCanvas width={w} height={h} linear={false} shadows gl={{ antialias: true }}>
      <CamRig cam={cam} t={t} shake={shake} f={f} />
      <S params={params} t={t} f={f} fps={fps} />
      {boost ? <ambientLight color="#ffffff" intensity={boost} /> : null}
      {boost ? <pointLight position={[0, 2, 0]} color="#ffffff" intensity={boost * 4} distance={12} /> : null}
    </ThreeCanvas>
  );
};

// ------------------------------------------------------------------ overlays
const Rings: React.FC<{ color: string; x: number; y: number; f: number }> = ({ color, x, y, f }) => {
  const col = color === "red" ? "255,40,60" : "235,240,255";
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {[0, 1, 2].map((i) => {
        const k = ((f + i * 14) % 42) / 42;
        const size = 80 + k * 1100;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: `${x}%`,
              top: `${y}%`,
              width: size,
              height: size,
              marginLeft: -size / 2,
              marginTop: -size / 2,
              borderRadius: "50%",
              border: `${10 - k * 6}px solid rgba(${col},${(1 - k) * 0.75})`,
              boxShadow: `0 0 40px rgba(${col},${(1 - k) * 0.5})`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const Phone: React.FC<{ o: Record<string, any>; f: number; lineStarts: number[]; dur: number }> = ({ o, f, lineStarts }) => {
  const { fps } = useVideoConfig();
  const enter = interpolate(f, [0, 9], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.4)) });
  const shake = o.vibrate ? Math.sin(f * 2.6) * 7 * (Math.floor(f / 10) % 2) : 0;
  const at = (m: any) => (lineStarts[m.l ?? 0] ?? 0) + Math.round((m.o ?? 0) * fps);
  let screen: React.ReactNode = null;
  if (o.mode === "alert") {
    screen = (
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(#e8232f,#b3121c)", display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 170 }}>
        <div style={{ fontSize: 34, color: "#fff", opacity: 0.85, fontWeight: 600 }}>{o.time ?? "03:00"}</div>
        <div style={{ fontSize: 190, color: "#fff", lineHeight: 1, marginTop: 70 }}>⚠</div>
        <div style={{ fontSize: 46, color: "#fff", fontWeight: 800, textAlign: "center", marginTop: 20, padding: "0 40px" }}>{o.title}</div>
        <div style={{ fontSize: 62, color: "#fff", fontWeight: 800, textAlign: "center", marginTop: 60, padding: "0 50px", lineHeight: 1.1 }}>{o.text}</div>
      </div>
    );
  } else if (o.mode === "call") {
    const active = o.active;
    const secs = Math.floor(f / fps) + (o.from ?? 0);
    screen = (
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(#1e2a44,#0b0f1a)", display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 150 }}>
        <div style={{ fontSize: 34, color: "#cfd6e6", fontWeight: 600 }}>{active ? `00:${String(secs).padStart(2, "0")}` : "llamada entrante…"}</div>
        <div style={{ width: 230, height: 230, borderRadius: "50%", background: "#3a4a70", marginTop: 60, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 120 }}>
          {o.avatar ?? "👤"}
        </div>
        <div style={{ fontSize: 66, color: "#fff", fontWeight: 800, marginTop: 40 }}>{o.title}</div>
        <div style={{ fontSize: 38, color: "#9fb0d0", fontWeight: 600, marginTop: 14 }}>{o.sub}</div>
        <div style={{ position: "absolute", bottom: 150, display: "flex", gap: active ? 0 : 200 }}>
          <div style={{ width: 140, height: 140, borderRadius: "50%", background: "#e5383b", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 64 }}>📞</div>
          {active ? null : (
            <div style={{ width: 140, height: 140, borderRadius: "50%", background: "#2fbf5a", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 64, transform: `scale(${1 + 0.08 * Math.sin(f / 3)})` }}>
              📞
            </div>
          )}
        </div>
      </div>
    );
  } else {
    // chat
    const msgs = (o.msgs ?? []) as any[];
    screen = (
      <div style={{ position: "absolute", inset: 0, background: "#0e1420", display: "flex", flexDirection: "column" }}>
        <div style={{ background: "#1c2638", padding: "120px 40px 28px", display: "flex", alignItems: "center", gap: 24 }}>
          <div style={{ width: 90, height: 90, borderRadius: "50%", background: "#3f5a8a", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 50 }}>{o.avatar ?? "🏢"}</div>
          <div>
            <div style={{ color: "#fff", fontSize: 42, fontWeight: 800 }}>{o.title}</div>
            <div style={{ color: "#8fa0c0", fontSize: 28, fontWeight: 600 }}>{o.sub ?? ""}</div>
          </div>
        </div>
        <div style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "flex-end", gap: 22, padding: "30px 30px 90px" }}>
          {msgs
            .filter((m) => f >= at(m))
            .map((m, i) => {
              const k = interpolate(f - at(m), [0, 7], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.6)) });
              return (
                <div key={i} style={{ alignSelf: m.me ? "flex-end" : "flex-start", maxWidth: "84%", transform: `scale(${k})`, transformOrigin: m.me ? "right bottom" : "left bottom" }}>
                  <div style={{ background: m.me ? "#2b6b4a" : "#24314a", borderRadius: 28, padding: "20px 28px" }}>
                    {m.from ? <div style={{ color: m.color ?? "#ffb35c", fontSize: 28, fontWeight: 800, marginBottom: 6 }}>{m.from}</div> : null}
                    <div style={{ color: "#fff", fontSize: 40, fontWeight: 600, lineHeight: 1.2 }}>{m.text}</div>
                  </div>
                </div>
              );
            })}
        </div>
      </div>
    );
  }
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          width: 640,
          height: 1240,
          borderRadius: 80,
          background: "#0a0a0d",
          padding: 22,
          boxShadow: o.mode === "alert" ? "0 0 160px rgba(255,30,50,0.7)" : "0 30px 120px rgba(0,0,0,0.8), 0 0 90px rgba(120,170,255,0.25)",
          transform: `translateY(${(1 - enter) * 900 + 60}px) rotate(${-3 + shake * 0.3}deg) translateX(${shake}px)`,
        }}
      >
        <div style={{ position: "relative", width: "100%", height: "100%", borderRadius: 60, overflow: "hidden", fontFamily: FONT }}>{screen}</div>
      </div>
    </AbsoluteFill>
  );
};

const Monitor: React.FC<{ o: Record<string, any>; f: number; t: number }> = ({ o, f, t }) => {
  const enter = interpolate(f, [0, 8], [0.85, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.5)) });
  const gray = o.tint === "gray";
  const W = 860;
  const H = 1000;
  const noise = (f * 7919) % 100;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{ transform: `scale(${enter}) translateY(80px)`, background: gray ? "#c9c6bd" : "#e9e6dd", borderRadius: 60, padding: 34, boxShadow: "0 30px 120px rgba(0,0,0,0.8)" }}>
        <div style={{ position: "relative", width: W, height: H, borderRadius: 24, overflow: "hidden", background: "#000" }}>
          <div style={{ position: "absolute", inset: 0, filter: gray ? "grayscale(1) contrast(1.3) brightness(1.5)" : "grayscale(1) sepia(1) hue-rotate(70deg) saturate(3.5) contrast(1.25) brightness(1.7)" }}>
            <Stage scene={o.scene} cam={o.cam} params={o.params ?? {}} t={t} f={f} w={W} h={H} boost={gray ? 0.6 : 2.2} />
          </div>
          <div
            style={{
              position: "absolute",
              inset: 0,
              opacity: 0.25,
              backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.6) 0 2px, transparent 2px 5px)",
              backgroundPosition: `0 ${noise}px`,
            }}
          />
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle, transparent 50%, rgba(0,0,0,0.75) 100%)" }} />
          <div style={{ position: "absolute", top: 26, left: 30, fontFamily: FONT, fontWeight: 800, fontSize: 34, color: "#fff", display: "flex", alignItems: "center", gap: 12 }}>
            {gray ? null : <div style={{ width: 22, height: 22, borderRadius: "50%", background: "#ff2a2a", opacity: Math.floor(f / 15) % 2 ? 1 : 0.2 }} />}
            {o.label ?? "CAM 1"}
          </div>
          <div style={{ position: "absolute", bottom: 24, right: 30, fontFamily: FONT, fontWeight: 600, fontSize: 30, color: "#fff", opacity: 0.85 }}>{o.time ?? "03:33"}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Note: React.FC<{ o: Record<string, any>; f: number }> = ({ o, f }) => {
  const k = interpolate(f, [0, 10], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          width: 760,
          minHeight: 560,
          background: "#efe9da",
          transform: `translateY(${(1 - k) * 300 + 80}px) rotate(${-4 + k * 2}deg)`,
          opacity: k,
          boxShadow: "0 30px 90px rgba(0,0,0,0.8)",
          padding: 70,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: "Caveat",
          fontSize: 110,
          lineHeight: 1.05,
          color: "#1a1a22",
          textAlign: "center",
        }}
      >
        {o.text}
      </div>
    </AbsoluteFill>
  );
};

const Choice: React.FC<{ o: Record<string, any>; f: number; lineStarts: number[]; t: number }> = ({ o, f, lineStarts, t }) => {
  const card = (c: any, letter: string, col: string, idx: number) => {
    const at = lineStarts[c.l ?? idx] ?? 0;
    if (f < at) return null;
    const k = interpolate(f - at, [0, 9], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.5)) });
    return (
      <div style={{ transform: `scale(${k})`, opacity: k, width: 900, height: 470, borderRadius: 34, border: `6px solid ${col}`, overflow: "hidden", position: "relative", background: "#000", boxShadow: `0 0 50px ${col}66` }}>
        {c.src ? (
          <Img src={staticFile(c.src)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.05 + 0.05 * t})` }} />
        ) : (
          <Stage scene={c.scene} cam={c.cam} params={c.params ?? {}} t={t} f={f} w={888} h={458} boost={0.5} />
        )}
        <div style={{ position: "absolute", top: 22, left: 22, display: "flex", alignItems: "center", gap: 16, background: "rgba(0,0,0,0.65)", borderRadius: 40, padding: "8px 26px 8px 8px" }}>
          <div style={{ width: 64, height: 64, borderRadius: "50%", background: col, color: "#111", fontWeight: 800, fontSize: 40, display: "flex", alignItems: "center", justifyContent: "center" }}>{letter}</div>
          <div style={{ color: "#fff", fontWeight: 800, fontSize: 36 }}>{c.text}</div>
        </div>
      </div>
    );
  };
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 40, paddingTop: 220, fontFamily: FONT }}>
      {card(o.a, "A", "#7fb6ff", 1)}
      {card(o.b, "B", "#ffc94a", 2)}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ captions
const Captions: React.FC<{ words: Word[]; lines: { s: number; e: number }[] }> = ({ words, lines }) => {
  const f = useCurrentFrame();
  let li = -1;
  for (let i = 0; i < lines.length; i++) if (f >= lines[i].s - 2 || i === 0) li = i;
  if (li < 0) return null;
  const nextStart = lines[li + 1]?.s ?? Infinity;
  if (f > lines[li].e + 30 && f < nextStart) return null;
  const ws = words.filter((w, i) => w.line === li && (f >= w.s - 1 || (li === 0 && i === 0)));
  const cur = ws.length - 1;
  return (
    <AbsoluteFill style={{ alignItems: "center", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 330, width: 900, textAlign: "center", fontFamily: FONT, fontSize: 58, lineHeight: 1.35, color: "#fff" }}>
        {ws.map((w, i) => {
          const isCur = i === cur;
          const pop = interpolate(f - w.s, [-1, 4], [0.7, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
          return (
            <span key={i} style={{ display: "inline-block", marginRight: 16, transform: `scale(${pop})` }}>
              <span
                style={{
                  fontWeight: isCur || w.k ? 800 : 600,
                  opacity: isCur || w.k ? 1 : 0.72,
                  background: w.k ? "#050505" : "transparent",
                  padding: w.k ? "2px 14px" : 0,
                  borderRadius: 10,
                  textShadow: "0 3px 14px rgba(0,0,0,0.9), 0 0 3px rgba(0,0,0,0.9)",
                  color: w.m ? "#ff5a5a" : undefined,
                  fontStyle: w.m ? "italic" : undefined,
                }}
              >
                {w.w}
              </span>
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// A generated still brought to life: slow camera move + handheld drift (+ shake).
const ImageStage: React.FC<{ images: { src: string; m: string; start: number }[]; f: number; dur: number; shake?: number }> = ({ images, f, dur, shake = 0 }) => {
  let i = 0;
  for (let k = 0; k < images.length; k++) if (f >= images[k].start) i = k;
  const im = images[i];
  const end = images[i + 1]?.start ?? dur;
  const p = Easing.inOut(Easing.quad)(Math.min(1, Math.max(0, (f - im.start) / Math.max(1, end - im.start))));
  let sc = 1.12;
  let tx = 0;
  let ty = 0;
  if (im.m === "in") sc = 1.04 + 0.16 * p;
  else if (im.m === "out") sc = 1.2 - 0.16 * p;
  else if (im.m === "up") ty = 4 - 8 * p;
  else if (im.m === "down") ty = -4 + 8 * p;
  else if (im.m === "left") tx = 4 - 8 * p;
  else if (im.m === "right") tx = -4 + 8 * p;
  const jitter = im.m === "shake" || shake ? 1 : 0;
  tx += Math.sin(f * 0.05) * 0.4 + jitter * Math.sin(f * 2.3) * 0.5;
  ty += Math.sin(f * 0.037 + 1) * 0.3 + jitter * Math.sin(f * 3.1) * 0.5;
  const pop = interpolate(f - im.start, [0, 5], [1.04, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <Img src={staticFile(im.src)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${sc * pop}) translate(${tx}%, ${ty}%)` }} />
    </AbsoluteFill>
  );
};

const ShotView: React.FC<{ shot: Shot }> = ({ shot }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / shot.dur;
  const ov = shot.overlay;
  const covered = ov && ["phone", "monitor", "note", "choice"].includes(ov.type);
  const rings = shot.rings;
  const ringsOn = rings && f >= (shot.lineStarts[rings.l ?? 0] ?? 0) && (rings.until === undefined || f < (shot.lineStarts[rings.until] ?? Infinity));
  const flash = shot.flash ? interpolate(f, [0, 6], [0.8, 0], { extrapolateRight: "clamp" }) : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ filter: covered ? "blur(7px) brightness(0.55)" : undefined, transform: covered ? "scale(1.05)" : undefined }}>
        {shot.images && shot.images.length ? (
          <ImageStage images={shot.images} f={f} dur={shot.dur} shake={shot.shake} />
        ) : (
          <Stage scene={shot.scene} cam={shot.cam} params={shot.params ?? {}} t={t} f={f} w={width} h={height} shake={shot.shake} />
        )}
      </AbsoluteFill>
      {ov?.type === "peephole" ? (
        <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 52%, transparent 0 34%, rgba(0,0,0,0.6) 40%, #000 46%)" }} />
      ) : null}
      {ringsOn ? <Rings color={rings!.color} x={rings!.x} y={rings!.y} f={f} /> : null}
      {ov?.type === "phone" ? <Phone o={ov} f={f} lineStarts={shot.lineStarts} dur={shot.dur} /> : null}
      {ov?.type === "monitor" ? <Monitor o={ov} f={f} t={t} /> : null}
      {ov?.type === "note" ? <Note o={ov} f={f} /> : null}
      {ov?.type === "choice" ? <Choice o={ov} f={f} lineStarts={shot.lineStarts} t={t} /> : null}
      {shot.tags
        ? shot.tags.map((tg, i) => {
            const k = interpolate(f, [3 + i * 4, 12 + i * 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.6)) });
            return (
              <div
                key={i}
                style={{
                  position: "absolute",
                  left: `${tg.x}%`,
                  top: `${tg.y}%`,
                  transform: `translate(-50%,-50%) scale(${k})`,
                  background: tg.color ?? "rgba(0,0,0,0.75)",
                  border: "3px solid rgba(255,255,255,0.85)",
                  borderRadius: 18,
                  padding: "10px 26px",
                  fontFamily: FONT,
                  fontWeight: 800,
                  fontSize: 40,
                  color: "#fff",
                  whiteSpace: "nowrap",
                }}
              >
                {tg.text}
              </div>
            );
          })
        : null}
      {flash ? <AbsoluteFill style={{ background: "#fff", opacity: flash }} /> : null}
    </AbsoluteFill>
  );
};

export const Historia: React.FC<HistoriaProps> = ({ audio, shots, words, lines }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {shots.map((s, i) => (
        <Sequence key={i} from={s.start} durationInFrames={s.dur}>
          <ShotView shot={s} />
        </Sequence>
      ))}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)", pointerEvents: "none" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.45), transparent 32%)", pointerEvents: "none" }} />
      <AbsoluteFill
        style={{
          opacity: 0.07,
          backgroundImage: "radial-gradient(rgba(255,255,255,0.9) 1px, transparent 1px)",
          backgroundSize: "5px 5px",
          backgroundPosition: `${(f * 13) % 5}px ${(f * 7) % 5}px`,
          pointerEvents: "none",
        }}
      />
      <Captions words={words} lines={lines} />
      {audio ? <Audio src={staticFile(audio)} /> : null}
    </AbsoluteFill>
  );
};
