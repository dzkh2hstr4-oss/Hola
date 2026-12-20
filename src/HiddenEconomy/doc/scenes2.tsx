import React from "react";
import { AbsoluteFill, Img } from "remotion";
import { C, A, Stage, Cam, L, useT, rnd, clamp, ramp, fade, lerp, PI, easeOut, Particles, Fire, LowerThird, Caption, fmt, countTo, Sky, Clouds, Hill, PAL } from "./lib";
import { Penny, CoinStack, Figure, Horse, Banner, Kit } from "./actors";
import { Castle } from "./castles";
import MAP from "./map.json";

type SP = { p: any };

// Texto que se escribe con máscara
const Ink: React.FC<{ text: string; t: number; a: number; d?: number; style?: React.CSSProperties }> = ({ text, t, a, d, style }) => {
  const dur = d ?? Math.max(0.5, text.length * 0.045);
  const k = ramp(t, a, a + dur, (x) => x);
  const m = `linear-gradient(90deg, #000 ${k * 104 - 4}%, transparent ${k * 104}%)`;
  return <div style={{ WebkitMaskImage: m, maskImage: m, whiteSpace: "pre", ...style }}>{text}</div>;
};

const ParchBg: React.FC<{ dark?: boolean; z?: number }> = ({ dark, z = 1 }) => (
  <AbsoluteFill style={{ overflow: "hidden" }}>
    <Img src={A("pilot/parchment.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z})`, filter: dark ? "brightness(0.55) sepia(0.2)" : "none" }} />
  </AbsoluteFill>
);

const camStyle = (t: number, T: number, c: number[] = [1, 1.08, 0, 0, 0, 0]) => {
  const k = ramp(t, 0, T);
  const z = lerp(c[0], c[1], k);
  return { transform: `scale(${z}) translate(${lerp(c[2], c[3], k)}px, ${lerp(c[4], c[5], k)}px)` };
};

// ================================================================== ORDEN ESCRITA (writ)
export const Writ: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const lines: [string, number][] = p.lines ?? [];
  const sealAt = p.seal;
  const sk = sealAt !== undefined ? ramp(t, sealAt, sealAt + 0.35, easeOut) : 0;
  return (
    <AbsoluteFill style={{ background: "#120C08", overflow: "hidden" }}>
      <AbsoluteFill style={camStyle(t, T, p.cam ?? [1.02, 1.12, 0, -20, 0, -30])}>
        <ParchBg />
        <div style={{ position: "absolute", left: 230, top: 170, right: 230 }}>
          {p.head && <Ink text={p.head} t={t} a={0.1} d={0.8} style={{ fontFamily: "Cinzel", fontSize: 40, color: C.red, letterSpacing: 6, marginBottom: 34 }} />}
          {lines.map(([txt, at], i) => (
            <Ink key={i} text={txt} t={t} a={at} style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: p.size ?? 66, color: C.inkText, lineHeight: 1.35 }} />
          ))}
        </div>
        {p.hl && (
          <div style={{ position: "absolute", left: p.hl[0], top: p.hl[1], width: p.hl[2] * ramp(t, p.hl[3], p.hl[3] + 0.5), height: 8, background: C.red, opacity: 0.7 }} />
        )}
        {sealAt !== undefined && (
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <g transform={`translate(1480 820) scale(${lerp(1.8, 1, sk)})`} opacity={sk}>
              <path d="M-30,60 L-10,150 L10,120 L20,160 L40,60Z" fill="#6B1E16" />
              <circle r={86} fill="#8E2A1F" />
              <circle r={68} fill="none" stroke="#6B1E16" strokeWidth={6} />
              <path d="M-30,-20 l12,-24 l18,16 l18,-16 l12,24 v30 h-60Z" fill="#6B1E16" />
            </g>
          </svg>
        )}
      </AbsoluteFill>
      <Particles t={t} n={30} kind="dust" col="#F3E3B8" />
      {p.label && <LowerThird text={p.label} t={t} a={0.3} />}
    </AbsoluteFill>
  );
};

// ================================================================== LIBRO DE CUENTAS
export const Ledger: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const entries: [string, string, number, string?][] = p.entries ?? [];
  const mode = p.mode ?? "write";
  const openK = mode === "open" ? ramp(t, 0.3, 1.6, easeOut) : mode === "close" ? 1 - ramp(t, 0.6, 1.8) : 1;
  const tot = p.total as [string, string, number] | undefined;
  return (
    <AbsoluteFill style={{ background: "#0C0805", overflow: "hidden" }}>
      <AbsoluteFill style={camStyle(t, T, p.cam ?? [1.0, 1.07, 0, 0, 0, -10])}>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <defs>
            <radialGradient id="lglow" cx="0.5" cy="0.4">
              <stop offset="0" stopColor="#5A3A1E" />
              <stop offset="1" stopColor="#0C0805" />
            </radialGradient>
            <linearGradient id="gut" x1="0" x2="1">
              <stop offset="0" stopColor="#000" stopOpacity="0" />
              <stop offset="0.5" stopColor="#000" stopOpacity="0.45" />
              <stop offset="1" stopColor="#000" stopOpacity="0" />
            </linearGradient>
          </defs>
          <rect width={1920} height={1080} fill="url(#lglow)" />
          <rect x={150} y={110} width={1620} height={880} rx={14} fill="#3A2416" />
          {/* página izquierda (gira al abrir) */}
          <g transform={`translate(960 0) scale(${lerp(-1, 1, openK) < 0 ? lerp(-1, 1, openK) : lerp(-1, 1, openK)} 1) translate(-960 0)`}>
            <rect x={180} y={130} width={780} height={840} fill={openK < 0.5 ? "#4A2E1C" : "#E4D5B0"} />
          </g>
          <rect x={960} y={130} width={780} height={840} fill="#E8DAB6" />
          {openK > 0.5 && (
            <g opacity={ramp(openK, 0.5, 1)}>
              {Array.from({ length: 22 }).map((_, i) => (
                <g key={i}>
                  <line x1={230} y1={250 + i * 32} x2={920} y2={250 + i * 32} stroke="#B9A57A" strokeWidth={1} />
                  <line x1={1000} y1={250 + i * 32} x2={1700} y2={250 + i * 32} stroke="#B9A57A" strokeWidth={1} />
                </g>
              ))}
              <line x1={300} y1={150} x2={300} y2={950} stroke="#B5523A" strokeWidth={1.5} opacity={0.6} />
              <line x1={1540} y1={150} x2={1540} y2={950} stroke="#B5523A" strokeWidth={1.5} opacity={0.6} />
            </g>
          )}
          <rect x={900} y={130} width={120} height={840} fill="url(#gut)" />
        </svg>
        {openK > 0.6 && (
          <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, opacity: ramp(openK, 0.6, 1) }}>
            {p.title && <Ink text={p.title} t={t} a={p.titleAt ?? 0.2} d={1} style={{ position: "absolute", left: 240, top: 160, fontFamily: "Cinzel", fontSize: 50, color: C.red, letterSpacing: 4 }} />}
            {p.left && <Ink text={p.left} t={t} a={p.leftAt ?? 0.4} d={1.4} style={{ position: "absolute", left: 240, top: 260, width: 640, fontFamily: "Cormorant", fontStyle: "italic", fontSize: 44, color: C.inkText, lineHeight: 1.3, whiteSpace: "pre-wrap" }} />}
            {entries.map(([lab, val, at, col], i) => (
              <div key={i} style={{ position: "absolute", left: p.full ? 240 : 1010, top: (p.top ?? 250) + i * (p.step ?? 74), width: p.full ? 1450 : 690, display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                <Ink text={lab} t={t} a={at} style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: p.fs ?? 48, color: col ?? C.inkText }} />
                <Ink text={val} t={t} a={at + 0.4} d={0.6} style={{ fontFamily: "Cormorant", fontWeight: 600, fontSize: p.fs ?? 48, color: col ?? C.inkText }} />
              </div>
            ))}
            {tot && (
              <div style={{ position: "absolute", left: p.full ? 240 : 1010, top: (p.top ?? 250) + entries.length * (p.step ?? 74) + 30, width: p.full ? 1450 : 690, borderTop: `3px solid ${C.inkText}`, paddingTop: 12, opacity: ramp(t, tot[2], tot[2] + 0.3), display: "flex", justifyContent: "space-between" }}>
                <span style={{ fontFamily: "Cinzel", fontSize: 46, color: C.red }}>{tot[0]}</span>
                <span style={{ fontFamily: "Cormorant", fontWeight: 700, fontSize: p.totalSize ?? 62, color: C.red }}>
                  {p.count ? `£${fmt(countTo(t, tot[2], tot[2] + 1.6, p.count))}` : tot[1]}
                </span>
              </div>
            )}
            {p.big && (
              <div style={{ position: "absolute", left: 1000, top: 380, width: 720, textAlign: "center", fontFamily: "Cormorant", fontWeight: 700, fontSize: p.bigSize ?? 150, color: C.inkText, opacity: ramp(t, p.bigAt ?? 0.3, (p.bigAt ?? 0.3) + 0.5) }}>
                {p.bigCount ? `£${fmt(countTo(t, p.bigAt ?? 0.3, (p.bigAt ?? 0.3) + 1.8, p.bigCount))}` : p.big}
                {p.bigSub && <div style={{ fontFamily: "Cormorant", fontStyle: "italic", fontWeight: 400, fontSize: 44, color: "#5A4632" }}>{p.bigSub}</div>}
              </div>
            )}
            {p.lens && (
              <div style={{ position: "absolute", left: p.lens[0] - 150, top: p.lens[1] - 150, width: 300, height: 300, borderRadius: 150, border: `10px solid ${C.ink}`, boxShadow: "0 10px 40px rgba(0,0,0,0.6), inset 0 0 40px rgba(255,255,255,0.25)", opacity: ramp(t, 0.3, 0.8) }} />
            )}
          </div>
        )}
        {mode === "open" && openK <= 0.6 && (
          <div style={{ position: "absolute", left: 180, top: 130, width: 780, height: 840, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <div style={{ fontFamily: "Cinzel", fontSize: 60, color: C.gold, letterSpacing: 8, opacity: 1 - openK * 1.6, textAlign: "center" }}>{p.cover ?? "LIBER\nRATIONUM"}</div>
          </div>
        )}
      </AbsoluteFill>
      <Particles t={t} n={25} kind="dust" col="#E3B46A" />
      {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={0.3} />}
      {p.source && <div style={{ position: "absolute", right: 120, bottom: 60, fontFamily: "Inter", fontSize: 22, letterSpacing: 2, color: C.vellum2, opacity: fade(t, 0.8, 1.2, 99, 100) }}>{p.source}</div>}
    </AbsoluteFill>
  );
};

// ================================================================== MONEDAS
export const Coins: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const mode = p.mode ?? "spin";
  return (
    <Stage bg="#07070A">
      <defs>
        <radialGradient id="spot" cx="0.5" cy="0.45">
          <stop offset="0" stopColor="#3A3A44" />
          <stop offset="1" stopColor="#07070A" />
        </radialGradient>
      </defs>
      <rect width={1920} height={1080} fill="url(#spot)" />
      <Cam cam={p.cam ?? "push"}>
        <L d={1}>
          {mode === "spin" && <Penny x={960} y={520} r={300} a={t * (p.speed ?? 60) + (p.a0 ?? 0)} tilt={-6} />}
          {mode === "edge" && <Penny x={960} y={520} r={300} a={lerp(0, 88, ramp(t, 0.2, 2.2))} tilt={-6} />}
          {mode === "hand" && (
            <g>
              <path d="M200,1200 C520,940 700,820 900,760 C1000,730 1180,740 1260,780 C1320,810 1300,850 1240,850 C1150,850 1080,830 1010,840 L1180,900 C1240,920 1240,980 1180,980 L920,950 C760,1000 600,1120 520,1200Z" fill="#1A1410" />
              <Penny x={1080} y={740 - Math.sin(t * 2) * 6} r={70} a={20 + Math.sin(t * 1.2) * 25} tilt={-10} />
            </g>
          )}
          {mode === "size" && (
            <g>
              <path d="M1300,1200 L1300,760 Q1300,640 1380,640 Q1460,640 1460,760 L1460,1200Z" fill="#2A211A" />
              <path d="M1320,700 Q1380,660 1440,700 L1440,760 Q1380,780 1320,760Z" fill="#3E3128" />
              <Penny x={960} y={700} r={78} a={Math.sin(t) * 30} />
              <line x1={882} y1={820} x2={1038} y2={820} stroke={C.vellum} strokeWidth={3} opacity={ramp(t, 0.8, 1.2)} />
              <line x1={882} y1={808} x2={882} y2={832} stroke={C.vellum} strokeWidth={3} opacity={ramp(t, 0.8, 1.2)} />
              <line x1={1038} y1={808} x2={1038} y2={832} stroke={C.vellum} strokeWidth={3} opacity={ramp(t, 0.8, 1.2)} />
            </g>
          )}
          {(mode === "pile" || mode === "rain") && (
            <g>
              {Array.from({ length: 60 }).map((_, i) => {
                const st = (i / 60) * (p.fill ?? 3);
                const k = clamp((t - st) / 0.7);
                if (k <= 0) return null;
                const tx = 960 + (rnd(`px${i}`) - 0.5) * 700 * (1 - Math.min(1, i / 80));
                const ty = 900 - Math.min(260, i * 4) + rnd(`py${i}`) * 40;
                return <Penny key={i} x={tx} y={lerp(-120, ty, k * k)} r={46} a={k < 1 ? k * 900 : 80 + rnd(`pa${i}`) * 20} tilt={rnd(`pt${i}`) * 40 - 20} />;
              })}
              {[0, 1, 2, 3, 4].map((i) => <CoinStack key={i} x={420 + i * 270} y={960} n={Math.floor(ramp(t, 0.5 + i * 0.3, 2.5 + i * 0.3) * (8 + i * 3))} r={56} />)}
            </g>
          )}
          {mode === "two" && [0, 1].map((i) => <Penny key={i} x={lerp(700 + i * 520, 860 + i * 200, ramp(t, 0.2 + i * 0.4, 1 + i * 0.4))} y={lerp(-200, 560, ramp(t, 0.2 + i * 0.4, 1 + i * 0.4, easeOut))} r={150} a={lerp(400, 0, ramp(t, 0.2 + i * 0.4, 1.2 + i * 0.4))} />)}
          {mode === "scatter" && Array.from({ length: 30 }).map((_, i) => {
            const a = rnd(`sa${i}`) * 2 * PI;
            const k = ramp(t, 0.1, T, easeOut);
            return <Penny key={i} x={960 + Math.cos(a) * 900 * k * (0.4 + rnd(`sr${i}`))} y={540 + Math.sin(a) * 600 * k * (0.4 + rnd(`sr${i}`))} r={40} a={t * 300 * rnd(`ss${i}`)} />;
          })}
          {mode === "flow" && Array.from({ length: 40 }).map((_, i) => {
            const k = ((t * 0.5 + i / 40) % 1);
            return <Penny key={i} x={lerp(-100, 2000, k)} y={540 + Math.sin(k * 6 + i) * 140} r={34} a={k * 800 + i * 40} />;
          })}
        </L>
      </Cam>
      {mode === "spin" && <circle cx={lerp(400, 1600, (t * 0.4) % 1)} cy={300} r={500} fill="url(#softw)" opacity={0.06} />}
      {p.counter && (
        <foreignObject x={0} y={60} width={1920} height={200}>
          <div style={{ textAlign: "center", fontFamily: "Cormorant", fontWeight: 600, fontSize: 120, color: C.vellum, textShadow: "0 4px 30px #000" }}>
            {p.approx ? "≈ " : ""}{fmt(countTo(t, 0.3, p.countT ?? 2.6, p.counter))}
            <span style={{ fontFamily: "Inter", fontSize: 30, letterSpacing: 6, marginLeft: 20 }}>{p.unit ?? "SILVER PENNIES"}</span>
          </div>
        </foreignObject>
      )}
      {p.text && (
        <foreignObject x={0} y={p.textY ?? 880} width={1920} height={160}>
          <div style={{ textAlign: "center", fontFamily: "Cormorant", fontStyle: "italic", fontSize: 54, color: C.vellum, opacity: fade(t, p.textAt ?? 0.4, (p.textAt ?? 0.4) + 0.5, 99, 100) }}>{p.text}</div>
        </foreignObject>
      )}
    </Stage>
  );
};

// ================================================================== £ s d
export const Units: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const step = p.step ?? "lsd";
  const tok = (x: number, y: number, label: string, col: string, r: number, op = 1) => (
    <g transform={`translate(${x} ${y})`} opacity={op}>
      <circle r={r} fill={col} stroke="#2B2118" strokeWidth={3} />
      <text textAnchor="middle" dy={r * 0.32} fontFamily="Cormorant" fontWeight={700} fontSize={r * 0.95} fill="#2B2118">{label}</text>
    </g>
  );
  return (
    <AbsoluteFill style={{ background: "#120C08" }}>
      <ParchBg z={1.05 + t * 0.006} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {step === "lsd" && (
          <g>
            {[["£", "librae", "POUNDS"], ["s", "solidi", "SHILLINGS"], ["d", "denarii", "PENCE"]].map(([sym, lat, en], i) => {
              const k = ramp(t, 0.3 + i * 1.3, 0.9 + i * 1.3, easeOut);
              return (
                <g key={i} transform={`translate(${480 + i * 480} ${500 - (1 - k) * 40})`} opacity={k}>
                  <text textAnchor="middle" fontFamily="Cormorant" fontWeight={700} fontSize={260} fill={C.inkText}>{sym}</text>
                  <text textAnchor="middle" y={110} fontFamily="Inter" fontWeight={600} letterSpacing={8} fontSize={34} fill={C.red}>{en}</text>
                  <text textAnchor="middle" y={170} fontFamily="Cormorant" fontStyle="italic" fontSize={46} fill="#5A4632">{lat}</text>
                </g>
              );
            })}
          </g>
        )}
        {step === "twenty" && (
          <g>
            {tok(lerp(960, 300, ramp(t, 0.2, 0.9)), 540, "£1", "#D9B45A", 120)}
            <text x={520} y={565} fontFamily="Cormorant" fontSize={90} fill={C.inkText} opacity={ramp(t, 0.6, 1)}>=</text>
            {Array.from({ length: 20 }).map((_, i) => tok(700 + (i % 10) * 110, 440 + Math.floor(i / 10) * 200, "s", "#C8CCD0", 48, ramp(t, 0.7 + i * 0.06, 0.9 + i * 0.06)))}
          </g>
        )}
        {step === "twelve" && (
          <g>
            {tok(lerp(960, 300, ramp(t, 0.2, 0.9)), 540, "1s", "#C8CCD0", 110)}
            <text x={520} y={565} fontFamily="Cormorant" fontSize={90} fill={C.inkText} opacity={ramp(t, 0.6, 1)}>=</text>
            {Array.from({ length: 12 }).map((_, i) => tok(700 + (i % 6) * 180, 440 + Math.floor(i / 6) * 200, "d", "#E2E5E8", 56, ramp(t, 0.7 + i * 0.08, 0.9 + i * 0.08)))}
          </g>
        )}
        {step === "240" && (
          <g>
            <text x={160} y={300} fontFamily="Cormorant" fontWeight={700} fontSize={140} fill={C.inkText}>£1</text>
            <text x={160} y={420} fontFamily="Cormorant" fontSize={70} fill={C.red}>= 240d</text>
            {Array.from({ length: 240 }).map((_, i) => {
              const k = ramp(t, 0.4 + i * 0.012, 0.6 + i * 0.012);
              return <circle key={i} cx={620 + (i % 20) * 60} cy={200 + Math.floor(i / 20) * 60} r={24 * k} fill="url(#silverG)" stroke="#5C6266" strokeWidth={1.5} />;
            })}
            <text x={1220} y={1000} textAnchor="middle" fontFamily="Inter" fontWeight={600} letterSpacing={6} fontSize={34} fill={C.inkText} opacity={ramp(t, 3.3, 3.8)}>{fmt(Math.min(240, Math.floor(ramp(t, 0.4, 3.3) * 240)))} PENCE</text>
          </g>
        )}
        {step === "ghost" && (
          <g>
            {[["£", 560], ["s", 960]].map(([sym, x], i) => (
              <g key={i} opacity={1 - ramp(t, 1 + i * 0.4, 2.2 + i * 0.4) * 0.75}>
                <circle cx={x as number} cy={500} r={170} fill="none" stroke={C.inkText} strokeWidth={5} strokeDasharray="14 14" />
                <text x={x as number} y={580} textAnchor="middle" fontFamily="Cormorant" fontWeight={700} fontSize={220} fill={C.inkText}>{sym}</text>
              </g>
            ))}
            <path d="M420,360 L1100,660" stroke={C.red} strokeWidth={10} strokeDasharray="900" strokeDashoffset={900 * (1 - ramp(t, 1.6, 2.4))} />
            <text x={1420} y={560} textAnchor="middle" fontFamily="Inter" fontWeight={600} letterSpacing={6} fontSize={36} fill={C.red} opacity={ramp(t, 2.4, 3)}>NO COIN</text>
            <text x={1420} y={620} textAnchor="middle" fontFamily="Cormorant" fontStyle="italic" fontSize={44} fill={C.inkText} opacity={ramp(t, 2.8, 3.4)}>units of account</text>
          </g>
        )}
      </svg>
    </AbsoluteFill>
  );
};

// ================================================================== NO A LAS CONVERSIONES
export const NoConv: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const step = p.step ?? "slot";
  const digits = Array.from({ length: 6 }).map((_, i) => Math.floor((t * (20 + i * 7) + i * 3) % 10));
  return (
    <AbsoluteFill style={{ background: "#0B0A0E", alignItems: "center", justifyContent: "center" }}>
      <div style={{ fontFamily: "Cormorant", fontSize: 150, color: C.vellum, display: "flex", gap: 40, alignItems: "baseline", filter: step === "fog" ? `blur(${ramp(t, 0.2, 2.2) * 14}px)` : undefined, opacity: step === "fog" ? 1 - ramp(t, 1.6, 3.4) * 0.7 : 1 }}>
        <span>£1</span>
        <span style={{ color: C.gold }}>=</span>
        <span style={{ fontFamily: "Inter", fontWeight: 300, fontSize: 130, letterSpacing: 4 }}>${step === "slot" ? digits.join("") : "??????"}</span>
      </div>
      <div style={{ position: "absolute", top: 260, fontFamily: "Inter", letterSpacing: 10, fontSize: 26, color: C.vellum2, opacity: fade(t, 0.3, 0.8, 99, 100) }}>1200 → TODAY</div>
      {step === "cross" && (
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <path d="M380,440 L1540,640" stroke={C.red} strokeWidth={16} strokeLinecap="round" strokeDasharray="1300" strokeDashoffset={1300 * (1 - ramp(t, 0.3, 0.9))} />
        </svg>
      )}
      {step === "fog" && <Caption text={p.text ?? ""} t={t} a={1.6} y={760} size={52} font="Cormorant" italic />}
    </AbsoluteFill>
  );
};

// ================================================================== RETRATO / MEDALLÓN
const WHO: Record<string, { name: string; title: string; hat: Kit["hat"]; arms: "england" | "bigod" | "rebel"; beard?: boolean }> = {
  john: { name: "KING JOHN", title: "King of England, 1199–1216", hat: "crown", arms: "england", beard: true },
  henry: { name: "HENRY II", title: "King of England, 1154–1189", hat: "crown", arms: "england", beard: true },
  richard: { name: "RICHARD I", title: "“the Lionheart” · 1189–1199", hat: "crown", arms: "england", beard: true },
  edward: { name: "EDWARD I", title: "King of England, 1272–1307", hat: "crown", arms: "england", beard: true },
  bigod: { name: "HUGH BIGOD", title: "Earl of Norfolk", hat: "none", arms: "bigod", beard: true },
  crown: { name: "THE CROWN", title: "", hat: "crown", arms: "england" },
};
export const Portrait: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const w = WHO[p.who ?? "henry"];
  const k = ramp(t, 0.1, 1.0, easeOut);
  return (
    <AbsoluteFill style={{ background: "#0D0A07" }}>
      <ParchBg dark z={1.1 + t * 0.008} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(${p.right ? 1260 : 700} 520) scale(${lerp(0.94, 1.04, ramp(t, 0, T))})`}>
          <circle r={330} fill="#1B140E" stroke="url(#goldG)" strokeWidth={14} />
          <circle r={300} fill="none" stroke={C.gold} strokeWidth={2} strokeDasharray="4 10" />
          {/* busto de perfil */}
          <g transform="translate(-10 40)">
            <path d="M-220,260 Q-200,120 -90,90 Q-60,40 -70,-10 Q-80,-60 -70,-110 Q-50,-190 20,-190 Q90,-186 110,-120 Q118,-90 140,-50 L120,-40 Q126,-20 118,0 Q120,30 96,40 Q60,52 40,70 Q60,100 120,110 Q220,140 240,260Z" fill="#0A0806" />
            {w.beard && <path d="M40,40 Q90,46 110,10 Q118,40 96,56 Q60,80 30,72Z" fill="#0A0806" />}
            {w.hat === "crown" && <path d="M-60,-176 l0,-60 l28,30 l30,-46 l30,46 l28,-30 l0,60Z" fill="url(#goldG)" />}
            {p.who === "bigod" && <path d="M-80,-120 Q-60,-220 40,-200 Q110,-180 110,-120 L80,-150 Q0,-170 -60,-110Z" fill="#0A0806" />}
          </g>
        </g>
        {/* escudo */}
        <g transform={`translate(${p.right ? 560 : 1280} 330)`} opacity={k}>
          <path d="M-70,-80 H70 V10 Q70,80 0,110 Q-70,80 -70,10Z" fill={w.arms === "bigod" ? C.gold : C.red} stroke="#2B2118" strokeWidth={4} />
          {w.arms === "bigod" && <path d="M-14,-80 h28 v190 h-28Z M-70,-20 h140 v28 h-140Z" fill={C.red} />}
          {w.arms === "england" && <g fill={C.gold}>{[0, 1, 2].map((i) => <path key={i} d={`M-40,${-50 + i * 45} h70 l-14,12 h-56Z`} />)}</g>}
        </g>
      </svg>
      <div style={{ position: "absolute", left: p.right ? 200 : 1120, top: 520, width: 700, opacity: k, transform: `translateX(${(1 - k) * 30}px)` }}>
        <div style={{ width: 380 * k, height: 2, background: C.gold, marginBottom: 20 }} />
        <div style={{ fontFamily: "Cinzel", fontSize: 72, color: C.vellum, letterSpacing: 4 }}>{p.name ?? w.name}</div>
        <div style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: 44, color: C.vellum2, marginTop: 6 }}>{p.title ?? w.title}</div>
        {p.note && <div style={{ fontFamily: "Inter", fontSize: 26, letterSpacing: 4, color: C.gold, marginTop: 26, opacity: ramp(t, p.noteAt ?? 1.5, (p.noteAt ?? 1.5) + 0.5) }}>{p.note}</div>}
      </div>
      <Particles t={t} n={30} kind="dust" col="#E3B46A" />
    </AbsoluteFill>
  );
};

// ================================================================== EXCHEQUER
export const Exchequer: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const mode = p.mode ?? "room";
  if (mode === "top" || mode === "counters" || mode === "word") {
    const cols = ["£1000", "£100", "£20", "£1", "s", "d"];
    return (
      <AbsoluteFill style={{ background: "#0A0806", overflow: "hidden" }}>
        <AbsoluteFill style={camStyle(t, T, p.cam ?? (mode === "counters" ? [1.25, 1.4, -80, -120, -40, -60] : [1.0, 1.1, 0, 0, 0, 0]))}>
          <svg width={1920} height={1080}>
            <Defs2 />
            <rect x={160} y={100} width={1600} height={880} fill="#3A2818" rx={10} />
            <rect x={200} y={140} width={1520} height={800} fill="url(#cheq)" />
            {cols.map((c, i) => (
              <g key={c}>
                <line x1={200 + (i + 1) * 253} y1={140} x2={200 + (i + 1) * 253} y2={940} stroke="#C9B98A" strokeWidth={2} opacity={0.5} />
                <text x={200 + i * 253 + 126} y={200} textAnchor="middle" fontFamily="Cormorant" fontWeight={700} fontSize={50} fill={C.vellum} opacity={mode === "counters" ? ramp(t, 0.3 + i * 0.15, 0.6 + i * 0.15) : 0.5}>{c}</text>
              </g>
            ))}
            {Array.from({ length: 22 }).map((_, i) => {
              const col = i % 6;
              const row = Math.floor(i / 6);
              const k = ramp(t, 0.3 + i * 0.12, 0.8 + i * 0.12, easeOut);
              const x = lerp(960, 200 + col * 253 + 90 + (row % 2) * 70, k);
              const y = lerp(1100, 330 + row * 120, k);
              return (
                <g key={i}>
                  <circle cx={x} cy={y + 6} r={30} fill="#000" opacity={0.4} />
                  <circle cx={x} cy={y} r={30} fill="url(#silverG)" stroke="#5C6266" strokeWidth={2} />
                </g>
              );
            })}
            {/* mano que empuja una ficha */}
            <path d={`M${lerp(1900, 1150, ramp(t, 0.6, 1.6))},${lerp(1100, 700, ramp(t, 0.6, 1.6))} l220,-60 q40,-10 50,20 l-30,40 l-220,80Z`} fill="#1A120C" />
          </svg>
        </AbsoluteFill>
        {mode === "word" && (
          <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", background: `rgba(0,0,0,${0.55 * ramp(t, 0.3, 1)})` }}>
            <div style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: 70, color: C.vellum2, opacity: fade(t, 0.5, 1, 2.2, 2.8) }}>scaccarium — “chessboard”</div>
            <div style={{ position: "absolute", fontFamily: "Cinzel", fontSize: 120, color: C.gold2, letterSpacing: 12, opacity: ramp(t, 2.6, 3.3) }}>EXCHEQUER</div>
          </AbsoluteFill>
        )}
        {p.label && <LowerThird text={p.label} t={t} a={0.3} />}
      </AbsoluteFill>
    );
  }
  // vista lateral de la sala
  return (
    <Stage bg="#0E0A07">
      <Cam cam={p.cam ?? "push"}>
        <L d={0.25}>
          <rect x={-600} y={-400} width={3200} height={1900} fill="#2A2018" />
          <rect x={-600} y={-400} width={3200} height={1900} fill="url(#stones)" opacity={0.45} />
          {[300, 960, 1620].map((x) => <path key={x} d={`M${x - 50},640 V340 A50,50 0 0 1 ${x + 50},340 V640Z`} fill="#E3B46A" opacity={0.3} />)}
          <circle cx={960} cy={420} r={700} fill="url(#glow)" opacity={0.25} />
        </L>
        <L d={1}>
          <rect x={-600} y={1000} width={3200} height={400} fill="#1A130E" />
          {/* mesa con paño a cuadros en perspectiva */}
          <path d="M420,720 L1500,720 L1680,860 L240,860Z" fill="url(#cheq)" />
          <path d="M240,860 L1680,860 L1680,900 L240,900Z" fill="#14281C" />
          {[320, 1600].map((x) => <rect key={x} x={x} y={900} width={30} height={100} fill="#2A1C12" />)}
          {Array.from({ length: 12 }).map((_, i) => <ellipse key={i} cx={560 + (i % 6) * 160 + Math.sin(t + i) * (i === 4 ? 30 : 0)} cy={760 + Math.floor(i / 6) * 60} rx={16} ry={7} fill="url(#silverG)" />)}
          {[0, 1, 2].map((i) => <Figure key={i} x={520 + i * 420} y={720} s={1.3} act={i === 1 ? "point" : "sit"} ph={t + i} t={t} kit={{ hat: "coif", robe: true, col: "#0A0806" }} />)}
          {[0, 1].map((i) => <Figure key={`f${i}`} x={300 + i * 1320} y={1000} s={1.9} face={i ? -1 : 1} act={i ? "talk" : "idle"} ph={t * 2 + i} t={t} kit={{ hat: i ? "none" : "hood", cloak: true, col: "#060504" }} />)}
          {p.sheriff && <Figure x={lerp(-200, 200, ramp(t, 0, 2))} y={1000} s={2} act={t < 2 ? "walk" : "idle"} ph={t * 4} t={t} kit={{ hat: "cap", cloak: true, tool: "scroll", col: "#060504" }} />}
        </L>
      </Cam>
      <Particles t={t} n={30} kind="dust" col="#E3B46A" />
      {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={0.3} />}
    </Stage>
  );
};
const Defs2 = () => (
  <defs>
    <pattern id="cheq" width="80" height="80" patternUnits="userSpaceOnUse">
      <rect width="80" height="80" fill="#1F3A2A" />
      <rect width="40" height="40" fill="#284A35" />
      <rect x="40" y="40" width="40" height="40" fill="#284A35" />
    </pattern>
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
    <radialGradient id="softw">
      <stop offset="0" stopColor="#fff" stopOpacity="0.8" />
      <stop offset="1" stopColor="#fff" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="glow">
      <stop offset="0" stopColor="#FFC56B" stopOpacity="0.9" />
      <stop offset="0.4" stopColor="#E3822B" stopOpacity="0.35" />
      <stop offset="1" stopColor="#E3822B" stopOpacity="0" />
    </radialGradient>
  </defs>
);

// ================================================================== TARJA (tally stick)
export const Tally: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const step = p.step ?? "whole";
  const notches = [[380, 60], [520, 60], [700, 34], [820, 34], [930, 18], [1010, 18], [1090, 18], [1200, 8], [1250, 8]];
  const nShown = step === "notch" ? Math.floor(ramp(t, 0.3, T - 0.5) * notches.length + 0.5) : step === "whole" ? 0 : notches.length;
  const split = step === "split" ? ramp(t, 1.2, 2.6, easeOut) : step === "halves" || step === "match" || step === "sheriff" ? 1 : 0;
  const away = step === "halves" ? ramp(t, 0.3, 1.6) : step === "sheriff" ? ramp(t, 0.2, 2) : 0;
  const join = step === "match" ? ramp(t, 0.4, 2.0, easeOut) : 0;
  const stick = (top: boolean) => (
    <g>
      <rect x={260} y={top ? 470 : 540} width={1300} height={70} rx={14} fill={top ? "#9A7A4E" : "#8A6A40"} />
      <rect x={260} y={top ? 470 : 540} width={1300} height={70} rx={14} fill="url(#hatch2)" opacity={0.12} />
      {notches.slice(0, nShown).map(([x, w], i) => (
        <path key={i} d={top ? `M${x - w / 2},540 L${x},${540 - Math.min(60, w)} L${x + w / 2},540Z` : `M${x - w / 2},540 L${x},${540 + Math.min(60, w)} L${x + w / 2},540Z`} fill="#3A2A18" />
      ))}
    </g>
  );
  return (
    <AbsoluteFill style={{ background: "#0F0B08" }}>
      <ParchBg dark z={1.08} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(0 ${-split * 70 - away * 120 + join * 190})`}>{stick(true)}</g>
        <g transform={`translate(${away * (step === "sheriff" ? 1400 : 0)} ${split * 70 + away * 120 - join * 190})`}>{stick(false)}</g>
        {step === "split" && t > 1.1 && t < 2.6 && <path d={`M${lerp(260, 1560, ramp(t, 1.1, 2.4))},505 l60,-80 l20,10 l-60,80Z`} fill="#2A2A2E" />}
        {step === "notch" && <path d={`M${lerp(300, 1300, ramp(t, 0.3, T - 0.5))},380 l30,-120 l24,6 l-30,120Z`} fill="#2A2A2E" />}
        {step === "match" && p.fake && (
          <g transform={`translate(0 ${lerp(300, 0, ramp(t, 2.6, 3.4))})`} opacity={ramp(t, 2.6, 3)}>
            <rect x={260} y={760} width={1300} height={50} rx={12} fill="#6A5A40" />
            <path d="M600,780 l120,0" stroke={C.red} strokeWidth={8} />
          </g>
        )}
      </svg>
      {(step === "halves" || step === "sheriff") && (
        <>
          <div style={{ position: "absolute", left: 260, top: 230, fontFamily: "Inter", letterSpacing: 6, fontSize: 30, color: C.vellum, opacity: ramp(t, 0.8, 1.2) }}>TREASURY · <span style={{ fontFamily: "Cormorant", fontStyle: "italic", letterSpacing: 0, fontSize: 40 }}>the stock</span></div>
          <div style={{ position: "absolute", left: 260 + away * (step === "sheriff" ? 900 : 0), top: 800, fontFamily: "Inter", letterSpacing: 6, fontSize: 30, color: C.vellum, opacity: ramp(t, step === "sheriff" ? 0.4 : 1.2, step === "sheriff" ? 0.8 : 1.6) }}>SHERIFF · <span style={{ fontFamily: "Cormorant", fontStyle: "italic", letterSpacing: 0, fontSize: 40 }}>the foil</span></div>
        </>
      )}
      {step === "notch" && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 820, display: "flex", justifyContent: "center", gap: 80, fontFamily: "Inter", fontSize: 26, letterSpacing: 4, color: C.vellum2, opacity: ramp(t, 1, 1.5) }}>
          <span>WIDE = £100s</span><span>MEDIUM = £20</span><span>NARROW = £1</span><span>SCRATCH = s, d</span>
        </div>
      )}
      {p.label && <LowerThird text={p.label} t={t} a={0.3} />}
    </AbsoluteFill>
  );
};

// ================================================================== PIPE ROLLS
export const Pipe: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const step = p.step ?? "unroll";
  const k = ramp(t, 0.2, Math.min(T, 3.5), easeOut);
  return (
    <AbsoluteFill style={{ background: "#0D0906", overflow: "hidden" }}>
      <AbsoluteFill style={camStyle(t, T, p.cam ?? [1, 1.08, 0, 0, 0, -10])}>
        <svg width={1920} height={1080}>
          <Defs2 />
          <defs>
            <linearGradient id="rollG" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0" stopColor="#8A7650" />
              <stop offset="0.5" stopColor="#E4D3A8" />
              <stop offset="1" stopColor="#7A6640" />
            </linearGradient>
          </defs>
          <rect width={1920} height={1080} fill="#1A120B" />
          <circle cx={960} cy={500} r={800} fill="url(#glow)" opacity={0.2} />
          {(step === "unroll" || step === "roll") && (
            <g>
              {(() => {
                const len = step === "unroll" ? lerp(40, 760, k) : lerp(760, 60, k);
                return (
                  <g>
                    <rect x={560} y={160} width={800} height={len} fill="#E6D7B0" />
                    {Array.from({ length: Math.floor(len / 34) }).map((_, i) => (
                      <rect key={i} x={620 + (i % 3) * 18} y={190 + i * 34} width={480 + rnd(`pl${i}`) * 180} height={7} rx={3} fill="#4A3826" opacity={0.65} />
                    ))}
                    {Array.from({ length: Math.floor(len / 34) }).map((_, i) => (
                      <rect key={`n${i}`} x={1220} y={190 + i * 34} width={80} height={7} rx={3} fill="#6B1E16" opacity={0.6} />
                    ))}
                    <rect x={540} y={150 + len} width={840} height={70} rx={35} fill="url(#rollG)" />
                  </g>
                );
              })()}
            </g>
          )}
          {step === "sheets" && (
            <g>
              {[0, 1, 2, 3].map((i) => {
                const kk = ramp(t, 0.2 + i * 0.6, 0.9 + i * 0.6, easeOut);
                return (
                  <g key={i} transform={`translate(${lerp(-800, 0, kk)} 0)`}>
                    <rect x={380 + i * 300} y={240} width={280} height={600} fill="#E6D7B0" stroke="#B9A57A" strokeWidth={2} />
                    {Array.from({ length: 14 }).map((_, j) => <rect key={j} x={400 + i * 300} y={270 + j * 38} width={200 + rnd(`sh${i}${j}`) * 40} height={6} rx={3} fill="#4A3826" opacity={0.55} />)}
                  </g>
                );
              })}
              {[0, 1, 2].map((i) => (
                <path key={i} d={`M${670 + i * 300},260 ${Array.from({ length: 12 }).map((_, j) => `l${j % 2 ? -10 : 10},48`).join(" ")}`} stroke="#3A2A18" strokeWidth={3} fill="none" strokeDasharray="700" strokeDashoffset={700 * (1 - ramp(t, 2.6 + i * 0.5, 3.3 + i * 0.5))} />
              ))}
            </g>
          )}
          {(step === "stack" || step === "archive") && (
            <g>
              {step === "archive" && [0, 1, 2].map((r) => <rect key={r} x={160} y={330 + r * 230} width={1600} height={20} fill="#2A1C12" />)}
              {Array.from({ length: step === "archive" ? 39 : 9 }).map((_, i) => {
                const row = step === "archive" ? Math.floor(i / 13) : Math.floor(i / 3);
                const col = step === "archive" ? i % 13 : i % 3;
                const kk = ramp(t, 0.2 + i * 0.04, 0.6 + i * 0.04, easeOut);
                const x = step === "archive" ? 220 + col * 120 : 640 + col * 220 + row * 20;
                const y = step === "archive" ? 260 + row * 230 : 760 - row * 120;
                const r = step === "archive" ? 48 : 90;
                return (
                  <g key={i} transform={`translate(0 ${(1 - kk) * -300})`} opacity={kk}>
                    <circle cx={x} cy={y} r={r} fill="url(#rollG)" stroke="#5A4630" strokeWidth={3} />
                    <circle cx={x} cy={y} r={r * 0.55} fill="none" stroke="#8A7650" strokeWidth={3} />
                    <circle cx={x} cy={y} r={r * 0.25} fill="#5A4630" />
                  </g>
                );
              })}
            </g>
          )}
        </svg>
      </AbsoluteFill>
      {p.title && <Caption text={p.title} t={t} a={p.titleAt ?? 0.5} y={p.titleY ?? 900} size={70} />}
      {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={0.3} />}
      <Particles t={t} n={25} kind="dust" col="#E3B46A" />
    </AbsoluteFill>
  );
};

// ================================================================== GRÁFICO DE BARRAS
export const Bars: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const items: [string, number, number, string?, string?][] = p.items ?? [];
  const max = p.max ?? Math.max(...items.map((i) => i[1]));
  const H = 600;
  const bw = p.bw ?? 220;
  const gap = p.gap ?? 120;
  const total = items.length * bw + (items.length - 1) * gap;
  const x0 = 960 - total / 2;
  const base = 860;
  return (
    <AbsoluteFill style={{ background: "#0E0A07", overflow: "hidden" }}>
      <ParchBg dark z={1.05 + t * 0.005} />
      <AbsoluteFill style={camStyle(t, T, p.cam ?? [1, 1.05, 0, 0, 0, -10])}>
        <svg width={1920} height={1080}>
          <Defs2 />
          <line x1={x0 - 60} y1={base} x2={x0 + total + 60} y2={base} stroke={C.vellum2} strokeWidth={2} />
          {items.map(([lab, v, at, col, sub], i) => {
            const k = ramp(t, at, at + 1.1, easeOut);
            const h = (v / max) * H * k;
            const x = x0 + i * (bw + gap);
            const fill = col === "ghost" ? "none" : col ?? "url(#goldG)";
            return (
              <g key={i} opacity={at > 90 ? 0 : 1}>
                <rect x={x} y={base - h} width={bw} height={h} fill={fill} stroke={col === "ghost" ? C.vellum2 : "none"} strokeWidth={3} strokeDasharray={col === "ghost" ? "10 10" : undefined} />
                {col !== "ghost" && Array.from({ length: Math.floor(h / 26) }).map((_, j) => <line key={j} x1={x} y1={base - j * 26} x2={x + bw} y2={base - j * 26} stroke="#7A5B1F" strokeWidth={1.5} opacity={0.5} />)}
                <text x={x + bw / 2} y={base + 60} textAnchor="middle" fontFamily="Cinzel" fontSize={34} fill={C.vellum} opacity={ramp(t, at, at + 0.4)}>{lab}</text>
                {sub && <text x={x + bw / 2} y={base + 104} textAnchor="middle" fontFamily="Cormorant" fontStyle="italic" fontSize={32} fill={C.vellum2} opacity={ramp(t, at, at + 0.4)}>{sub}</text>}
                <text x={x + bw / 2} y={base - h - 24} textAnchor="middle" fontFamily="Cormorant" fontWeight={700} fontSize={56} fill={C.vellum} opacity={ramp(t, at + 0.3, at + 0.7)}>
                  {col === "ghost" ? "?" : p.raw ? lab : `£${fmt(Math.round(v * k))}`}
                </text>
              </g>
            );
          })}
          {p.ext !== undefined && (() => {
            const x = x0;
            const h0 = (items[0][1] / max) * H;
            const kk = ramp(t, p.ext, p.ext + 1);
            return (
              <g opacity={kk}>
                <rect x={x} y={base - h0 - 160 * kk} width={bw} height={160 * kk} fill="none" stroke={C.gold2} strokeWidth={3} strokeDasharray="10 10" />
                <text x={x + bw + 30} y={base - h0 - 60} fontFamily="Cormorant" fontStyle="italic" fontSize={44} fill={C.gold2}>+ ?</text>
              </g>
            );
          })()}
          {p.trend && <path d={`M${x0},${base - 120} Q${960},${base - 220} ${x0 + total},${base - H - 40}`} stroke={C.red} strokeWidth={8} fill="none" strokeDasharray="1600" strokeDashoffset={1600 * (1 - ramp(t, p.trend, p.trend + 1.4))} markerEnd="" />}
          {p.trend && <path d={`M${x0 + total - 30},${base - H - 60} l40,20 l-46,22`} fill={C.red} opacity={ramp(t, p.trend + 1.2, p.trend + 1.5)} />}
        </svg>
      </AbsoluteFill>
      {p.title && <div style={{ position: "absolute", left: 0, right: 0, top: 70, textAlign: "center", fontFamily: "Inter", fontWeight: 600, letterSpacing: 10, fontSize: 30, color: C.vellum2 }}>{p.title}</div>}
      {p.notes && (p.notes as [string, number][]).map(([n, at], i) => (
        <div key={i} style={{ position: "absolute", left: 0, right: 0, top: 128 + i * 52, textAlign: "center", fontFamily: "Cormorant", fontStyle: "italic", fontSize: 42, color: C.gold2, opacity: ramp(t, at, at + 0.5) }}>{n}</div>
      ))}
    </AbsoluteFill>
  );
};

// ================================================================== CARTA MAGNA
export const Charter: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const close = p.close;
  return (
    <AbsoluteFill style={{ background: "#0F0B08", overflow: "hidden" }}>
      <AbsoluteFill style={camStyle(t, T, close ? [1.5, 1.6, -10, -10, -60, -70] : p.cam ?? [1.0, 1.08, 0, 0, 0, 0])}>
        <ParchBg />
        <div style={{ position: "absolute", left: 200, top: 110, right: 200, columnCount: 2, columnGap: 60, fontFamily: "Cormorant", fontStyle: "italic", fontSize: 21, color: "#5A4632", lineHeight: 1.45, opacity: 0.75, textAlign: "justify" }}>
          {Array.from({ length: 34 }).map((_, i) => (
            <span key={i}>{["Johannes Dei gracia rex Anglie, dominus Hibernie, dux Normannie et Aquitannie et comes Andegavie,", "archiepiscopis, episcopis, abbatibus, comitibus, baronibus, justiciariis, forestariis,", "vicecomitibus, prepositis, ministris et omnibus ballivis et fidelibus suis salutem.", "Nullus constabularius distringat aliquem militem ad dandum denarios pro custodia castri,"][i % 4]} </span>
          ))}
        </div>
        <div style={{ position: "absolute", left: 560, top: 470, width: 820, padding: "28px 36px", background: `rgba(232,220,192,${0.92 * ramp(t, 0.6, 1.2)})`, border: `3px solid ${C.red}`, boxShadow: "0 10px 40px rgba(0,0,0,0.5)" }}>
          <div style={{ fontFamily: "Inter", fontWeight: 600, letterSpacing: 6, fontSize: 22, color: C.red }}>MAGNA CARTA · 1215 · CLAUSE 29</div>
          <Ink text={"No constable is to compel any knight to give money\nfor castle-guard if he is willing to perform\nthat guard in person…"} t={t} a={1.0} d={3.4} style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: 40, color: C.inkText, lineHeight: 1.3, marginTop: 12 }} />
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", right: 120, bottom: 50, fontFamily: "Inter", fontSize: 20, letterSpacing: 2, color: C.vellum2, opacity: 0.8 }}>English translation · British Library</div>
    </AbsoluteFill>
  );
};

// ================================================================== CÁLCULO
export const Calc: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const lines: [string, number, string?][] = p.lines ?? [];
  return (
    <AbsoluteFill style={{ background: "#100B07" }}>
      <ParchBg z={1.04 + t * 0.006} />
      <div style={{ position: "absolute", left: 300, top: p.top ?? 200 }}>
        {lines.map(([txt, at, col], i) => (
          <Ink key={i} text={txt} t={t} a={at} d={0.9} style={{ fontFamily: "Cormorant", fontWeight: 600, fontSize: p.fs ?? 92, color: col ?? C.inkText, lineHeight: 1.25 }} />
        ))}
      </div>
      {p.figs && (
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {Array.from({ length: 6 }).map((_, i) => (
            <g key={i} opacity={ramp(t, p.figs + i * 0.15, p.figs + 0.3 + i * 0.15)}>
              <Figure x={1250 + (i % 3) * 170} y={520 + Math.floor(i / 3) * 300} s={1.1} act="guard" ph={t + i} t={t} kit={{ hat: "kettle", tool: "spear", col: C.inkText }} />
            </g>
          ))}
        </svg>
      )}
    </AbsoluteFill>
  );
};

// ================================================================== MÁQUINA: plata → seguridad
export const Machine: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const gear = (x: number, y: number, r: number, a: number, n = 12) => (
    <g transform={`translate(${x} ${y}) rotate(${a})`}>
      <circle r={r} fill="#3A2E22" stroke="#8A6A3A" strokeWidth={4} />
      {Array.from({ length: n }).map((_, i) => <rect key={i} x={-r * 0.12} y={-r - 16} width={r * 0.24} height={22} fill="#3A2E22" stroke="#8A6A3A" strokeWidth={3} transform={`rotate(${(i * 360) / n})`} />)}
      <circle r={r * 0.25} fill="#8A6A3A" />
    </g>
  );
  return (
    <Stage bg="#0C0906">
      <Cam cam={p.cam ?? "push"}>
        <L d={1}>
          <circle cx={960} cy={540} r={700} fill="url(#glow)" opacity={0.22} />
          {gear(820, 560, 160, t * 40)}
          {gear(1080, 420, 110, -t * 58 + 10, 10)}
          {gear(1100, 700, 90, -t * 71, 8)}
          <rect x={600} y={300} width={720} height={500} rx={20} fill="none" stroke="#8A6A3A" strokeWidth={6} />
          <Castle kind="keep" x={960} y={300} s={0.3} tod="dusk" t={t} flags="england" />
          {Array.from({ length: 12 }).map((_, i) => {
            const k = (t * 0.45 + i / 12) % 1;
            return <Penny key={i} x={lerp(80, 600, k)} y={560 + Math.sin(k * PI * 2 + i) * 30} r={32} a={k * 700} />;
          })}
          {Array.from({ length: 5 }).map((_, i) => {
            const k = (t * 0.3 + i / 5) % 1;
            const x = lerp(1320, 1850, k);
            return (
              <g key={i} transform={`translate(${x} ${560 + Math.sin(k * 6) * 10})`} opacity={Math.min(1, k * 5)}>
                <path d="M-40,-50 H40 V0 Q40,40 0,60 Q-40,40 -40,0Z" fill={C.red} stroke={C.gold} strokeWidth={4} />
                <path d="M-6,-50 h12 v110 h-12Z" fill={C.gold} />
              </g>
            );
          })}
          {p.counter && <text x={960} y={920} textAnchor="middle" fontFamily="Cormorant" fontWeight={700} fontSize={80} fill={C.vellum}>{`Day ${Math.floor(1 + t * 7)}`}</text>}
        </L>
      </Cam>
      <foreignObject x={0} y={880} width={1920} height={120}>
        <div style={{ display: "flex", justifyContent: "space-between", padding: "0 160px", fontFamily: "Inter", fontWeight: 600, letterSpacing: 8, fontSize: 28, color: C.vellum2, opacity: ramp(t, 0.6, 1.1) }}>
          <span>SILVER</span>
          <span>SECURITY</span>
        </div>
      </foreignObject>
    </Stage>
  );
};

// ================================================================== PLANTA DE ORFORD
export const Plan: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const step = p.step ?? "orford";
  const draw = (a: number, d: number) => ({ strokeDasharray: 3000, strokeDashoffset: 3000 * (1 - ramp(t, a, a + d)) });
  const poly = Array.from({ length: 21 }).map((_, i) => {
    const a = (i / 21) * 2 * PI;
    return `${960 + Math.cos(a) * 250},${540 + Math.sin(a) * 250}`;
  });
  return (
    <AbsoluteFill style={{ background: "#120C08" }}>
      <ParchBg z={1.04 + t * 0.008} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g stroke={C.inkText} strokeWidth={6} fill="none">
          {step === "square" && (
            <g>
              <rect x={760} y={340} width={400} height={400} style={draw(0.1, 0.8)} />
              <path d="M700,280 L1220,800 M1220,280 L700,800" stroke={C.red} strokeWidth={14} style={draw(0.8, 0.5)} />
            </g>
          )}
          {step === "orford" && (
            <g>
              <path d={`M${poly.join("L")}Z`} style={draw(0.2, 1.4)} fill="rgba(90,70,50,0.08)" />
              <circle cx={960} cy={540} r={150} style={draw(1.4, 1)} />
              {[-PI / 2, PI / 6, (5 * PI) / 6].map((a, i) => (
                <rect key={i} x={-55} y={-60} width={110} height={120} transform={`translate(${960 + Math.cos(a) * 280} ${540 + Math.sin(a) * 280}) rotate(${(a * 180) / PI + 90})`} style={draw(2.4 + i * 0.4, 0.6)} fill="rgba(142,42,31,0.15)" />
              ))}
            </g>
          )}
        </g>
        {step === "orford" &&
          [["POLYGONAL OUTSIDE", 1300, 380, 0.8], ["CIRCULAR INSIDE", 1300, 560, 1.8], ["3 TURRETS", 1300, 740, 2.8]].map(([txt, x, y, a]) => (
            <text key={txt as string} x={x as number} y={y as number} fontFamily="Inter" fontWeight={600} letterSpacing={6} fontSize={30} fill={C.red} opacity={ramp(t, a as number, (a as number) + 0.4)}>{txt}</text>
          ))}
      </svg>
      <div style={{ position: "absolute", left: 130, top: 90, fontFamily: "Cinzel", fontSize: 40, letterSpacing: 6, color: C.inkText }}>ORFORD · PLAN</div>
    </AbsoluteFill>
  );
};

// ================================================================== CORTE DE LA TORRE (estancias)
export const Cutaway: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const rooms: [string, number, number, number, number, number][] = [
    ["KITCHENS", 680, 640, 560, 150, 0.4],
    ["HALL", 680, 470, 560, 160, 1.2],
    ["CHAPEL", 1120, 330, 160, 130, 2.0],
    ["CHAMBER", 680, 330, 430, 130, 2.6],
  ];
  return (
    <Stage bg="#0F0B08">
      <Cam cam={p.cam ?? [0, 30, 1.02, 0, -30, 1.12]}>
        <L d={1}>
          <rect x={640} y={260} width={640} height={560} fill="#3A3128" />
          <rect x={640} y={260} width={640} height={560} fill="url(#stones)" />
          <rect x={600} y={240} width={60} height={600} fill="#2A231C" />
          <rect x={1260} y={240} width={60} height={600} fill="#2A231C" />
          {rooms.map(([n, x, y, w, h, a], i) => (
            <g key={i} opacity={ramp(t, a, a + 0.5)}>
              <rect x={x} y={y} width={w} height={h} fill="#1A130E" stroke={C.gold} strokeWidth={2} />
              {n === "KITCHENS" && <Fire t={t} x={x + 80} y={y + h - 6} s={0.4} />}
              {n === "HALL" && <Fire t={t + 1} x={x + w - 80} y={y + h - 6} s={0.45} />}
              {n === "CHAPEL" && <path d={`M${x + 80},${y + 20} v80 M${x + 60},${y + 45} h40`} stroke={C.gold} strokeWidth={6} />}
              {n === "HALL" && [0, 1, 2].map((j) => <Figure key={j} x={x + 120 + j * 110} y={y + h} s={0.6} act={j === 1 ? "talk" : "idle"} ph={t * 2 + j} t={t} kit={{ hat: j ? "hood" : "none", col: "#000" }} />)}
              {n === "KITCHENS" && <Figure x={x + 250} y={y + h} s={0.6} act="carryF" ph={t * 4} t={t} kit={{ hat: "veil", tool: "basket", col: "#000" }} />}
              <text x={x + w / 2} y={y - 12} textAnchor="middle" fontFamily="Inter" fontWeight={600} letterSpacing={5} fontSize={24} fill={C.vellum}>{n}</text>
            </g>
          ))}
        </L>
      </Cam>
      <foreignObject x={130} y={90} width={1200} height={80}>
        <div style={{ fontFamily: "Cinzel", fontSize: 40, letterSpacing: 6, color: C.vellum }}>INSIDE THE KEEP</div>
      </foreignObject>
    </Stage>
  );
};

// ================================================================== BALANZA
export const Scale: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const tip = p.tip ?? Math.sin(t * 1.3) * 8;
  const a = typeof tip === "number" ? tip : 0;
  return (
    <Stage bg="#0D0A07">
      <Cam cam={p.cam ?? "push"}>
        <L d={1}>
          <circle cx={960} cy={480} r={700} fill="url(#glow)" opacity={0.2} />
          <rect x={950} y={300} width={20} height={600} fill="#8A6A3A" />
          <rect x={820} y={890} width={280} height={30} fill="#8A6A3A" />
          <g transform={`rotate(${a} 960 300)`}>
            <rect x={460} y={292} width={1000} height={16} fill="#C9A24A" />
            {[[520, -1], [1400, 1]].map(([x, side]) => (
              <g key={x} transform={`rotate(${-a} ${x} 300)`}>
                <path d={`M${x},300 L${x - 120},560 M${x},300 L${x + 120},560`} stroke="#8A6A3A" strokeWidth={3} />
                <path d={`M${x - 150},560 Q${x},620 ${x + 150},560Z`} fill="#C9A24A" />
                {side < 0 ? (
                  p.left === "coins" ? <CoinStack x={x} y={556} n={10} r={60} /> : <Castle kind="keep" x={x} y={570} s={0.3} tod="dusk" t={t} flags="none" />
                ) : p.right === "castle" ? (
                  <Castle kind="keep" x={x} y={570} s={0.3} tod="dusk" t={t} flags="none" />
                ) : p.right === "coins2" ? (
                  <g>
                    <CoinStack x={x - 60} y={556} n={8} r={44} />
                    <CoinStack x={x + 60} y={556} n={8} r={44} />
                  </g>
                ) : (
                  <CoinStack x={x} y={556} n={Math.floor(4 + ramp(t, 0.4, 3) * 14)} r={60} />
                )}
              </g>
            ))}
          </g>
        </L>
      </Cam>
      {p.labels && (
        <foreignObject x={0} y={760} width={1920} height={200}>
          <div style={{ display: "flex", justifyContent: "space-between", padding: "0 330px", fontFamily: "Inter", fontWeight: 600, letterSpacing: 6, fontSize: 26, color: C.vellum2, opacity: ramp(t, 0.5, 1) }}>
            <span>{p.labels[0]}</span>
            <span>{p.labels[1]}</span>
          </div>
        </foreignObject>
      )}
      {p.q && (
        <foreignObject x={0} y={60} width={1920} height={200}>
          <div style={{ textAlign: "center", fontFamily: "Cormorant", fontSize: 160, color: C.gold2, opacity: ramp(t, 0.8, 1.4) }}>?</div>
        </foreignObject>
      )}
    </Stage>
  );
};

// ================================================================== TRES PARTIDAS
export const Three: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const items: [string, number][] = p.items ?? [["MATERIALS", 0.6], ["TRANSPORT", 1.6], ["PEOPLE", 2.7]];
  return (
    <AbsoluteFill style={{ background: "#100B07" }}>
      <ParchBg dark z={1.05} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {items.map(([lab, at], i) => {
          const k = ramp(t, at, at + 0.6, easeOut);
          const x = 420 + i * 540;
          return (
            <g key={i} opacity={k} transform={`translate(0 ${(1 - k) * 40})`}>
              <circle cx={x} cy={480} r={170} fill="#1B140E" stroke="url(#goldG)" strokeWidth={8} />
              {i === 0 && <g>{[0, 1, 2].map((j) => <rect key={j} x={x - 90 + (j % 2) * 50} y={470 - Math.floor(j / 2) * 60 + (j === 2 ? 0 : 0)} width={110} height={56} fill="#A99F86" stroke="#2B2118" strokeWidth={3} />)}</g>}
              {i === 1 && <g transform={`translate(${x - 30} 560) scale(0.6)`}><rect x={-90} y={-92} width={160} height={36} fill="#A99F86" /><circle cx={-30} cy={-34} r={34} fill="none" stroke="#A99F86" strokeWidth={8} /><rect x={-84} y={-130} width={46} height={32} fill="#A99F86" /><rect x={-34} y={-130} width={46} height={32} fill="#A99F86" /></g>}
              {i === 2 && <Figure x={x} y={590} s={1.05} act="hammer" ph={t * 4} t={t} kit={{ hat: "coif", tool: "hammer", col: "#A99F86" }} />}
              <text x={x} y={730} textAnchor="middle" fontFamily="Cinzel" fontSize={44} fill={C.vellum} letterSpacing={4}>{lab}</text>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

// ================================================================== MAPA
const VIEWS: Record<string, [number, number, number]> = {
  all: [2100, 2250, 3600],
  england: [2200, 2000, 2500],
  south: [2550, 2450, 1300],
  kent: [2560, 2440, 700],
  suffolk: [2850, 1980, 800],
  orford: [2930, 2020, 420],
  channel: [2650, 2900, 1900],
  normandy: [2750, 3450, 1200],
  wales: [1250, 1450, 1100],
  midlands: [1950, 1900, 1300],
  westminster: [2300, 2100, 2000],
  ewc: [2100, 2500, 3200],
};
const LABEL: Record<string, string> = {
  rochester: "Rochester", london: "London", orford: "Orford", framlingham: "Framlingham", bungay: "Bungay", dover: "Dover",
  gaillard: "Château Gaillard", rouen: "Rouen", caen: "Caen", conwy: "Conwy", caernarfon: "Caernarfon", harlech: "Harlech",
  beaumaris: "Beaumaris", rhuddlan: "Rhuddlan", flint: "Flint", kenilworth: "Kenilworth", paris: "Paris", york: "York",
  winchester: "Winchester", norwich: "Norwich", lincoln: "Lincoln", exeter: "Exeter", bristol: "Bristol", chester: "Chester",
};
export const MapScene: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const m = MAP as any;
  const v0 = VIEWS[p.from ?? p.view ?? "england"];
  const v1 = VIEWS[p.view ?? "england"];
  const k = ramp(t, 0, p.zoomT ?? Math.min(T, 3.2));
  const cx = lerp(v0[0], v1[0], k);
  const cy = lerp(v0[1], v1[1], k);
  const w = Math.exp(lerp(Math.log(v0[2]), Math.log(v1[2]), k)) * (1 - 0.04 * ramp(t, 0, T));
  const h = (w * 9) / 16;
  const sc = w / 1920;
  const pins: [string, number][] = (p.pins ?? []).map((x: any) => (Array.isArray(x) ? x : [x, 0.4]));
  const routes: [string, string, number, string?][] = p.routes ?? [];
  return (
    <AbsoluteFill style={{ background: "#2C3A40" }}>
      <svg width={1920} height={1080} viewBox={`${cx - w / 2} ${cy - h / 2} ${w} ${h}`} style={{ position: "absolute" }}>
        <defs>
          <pattern id="seaH" width={14 * sc} height={14 * sc} patternUnits="userSpaceOnUse" patternTransform="rotate(-30)">
            <line x1={0} y1={0} x2={0} y2={14 * sc} stroke="#56707A" strokeWidth={1.2 * sc} />
          </pattern>
          <filter id="lshadow" x="-10%" y="-10%" width="120%" height="120%">
            <feDropShadow dx={0} dy={6 * sc} stdDeviation={6 * sc} floodColor="#000" floodOpacity={0.45} />
          </filter>
        </defs>
        <rect x={-2000} y={-2000} width={8000} height={8000} fill="#3E525A" />
        <rect x={-2000} y={-2000} width={8000} height={8000} fill="url(#seaH)" opacity={0.5} />
        <path d={m.land} fill="#D9C9A3" stroke="#6B5A40" strokeWidth={2.2 * sc} filter="url(#lshadow)" />
        {Object.entries(m.rivers).map(([n, d]: any) => (
          <path key={n} d={d} stroke="#5E7E88" strokeWidth={(n === "seine" || n === "thames" ? 5 : 3.5) * sc} fill="none" strokeLinecap="round" opacity={p.rivers || p.riverHi === n ? 1 : 0.6} />
        ))}
        {p.glow && <circle cx={m.places[p.glow][0] - 40} cy={m.places[p.glow][1]} r={70} fill={C.red} opacity={0.14 + 0.05 * Math.sin(t * 2)} />}
        {p.flows && Object.keys(LABEL).slice(0, 18).map((n, i) => {
          const s = m.places[n];
          const d = m.places[p.flows];
          const kk = ((t * 0.35 + i / 18) % 1);
          return <circle key={n} cx={lerp(s[0], d[0], kk)} cy={lerp(s[1], d[1], kk)} r={9 * sc} fill={C.gold2} opacity={Math.sin(kk * PI)} />;
        })}
        {routes.map(([a, b, at, col], i) => {
          const A0 = m.places[a];
          const B0 = m.places[b];
          const mx = (A0[0] + B0[0]) / 2 - (B0[1] - A0[1]) * 0.2;
          const my = (A0[1] + B0[1]) / 2 + (B0[0] - A0[0]) * 0.2;
          const len = Math.hypot(B0[0] - A0[0], B0[1] - A0[1]) * 1.2;
          const kk = ramp(t, at, at + 1.4);
          return <path key={i} d={`M${A0[0]},${A0[1]} Q${mx},${my} ${B0[0]},${B0[1]}`} stroke={col ?? C.red} strokeWidth={6 * sc} fill="none" strokeDasharray={`${len}`} strokeDashoffset={len * (1 - kk)} strokeLinecap="round" />;
        })}
        {pins.map(([n, at]) => {
          const pt = m.places[n];
          const kk = ramp(t, at, at + 0.5, easeOut);
          const pulse = 1 + 0.4 * ((t * 1.2) % 1);
          return (
            <g key={n} opacity={kk} transform={`translate(${pt[0]} ${pt[1]}) scale(${sc})`}>
              <circle r={22 * pulse} fill="none" stroke={C.red} strokeWidth={3} opacity={1 - ((t * 1.2) % 1)} />
              <circle r={11 * kk} fill={C.red} stroke="#F2E8D0" strokeWidth={3} />
              <text x={20} y={-16} fontFamily="Cinzel" fontWeight={700} fontSize={34} fill="#2B2118" stroke="#E8DCC0" strokeWidth={6} paintOrder="stroke">{LABEL[n]}</text>
            </g>
          );
        })}
        {p.region && (
          <g transform={`translate(${p.region[1]} ${p.region[2]}) scale(${sc})`} opacity={ramp(t, 0.5, 1.2)}>
            <text textAnchor="middle" fontFamily="Cinzel" fontSize={58} letterSpacing={14} fill="#6B1E16" opacity={0.75}>{p.region[0]}</text>
          </g>
        )}
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
      {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={p.labelAt ?? 0.8} />}
      {p.year && (
        <div style={{ position: "absolute", right: 130, top: 90, fontFamily: "Cormorant", fontWeight: 700, fontSize: 110, color: C.vellum, textShadow: "0 4px 24px #000", opacity: ramp(t, p.yearAt ?? 0.6, (p.yearAt ?? 0.6) + 0.5) }}>{p.year}</div>
      )}
    </AbsoluteFill>
  );
};

// ================================================================== TÍTULO / FRASE
export const Title: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  return (
    <AbsoluteFill style={{ background: "#0B0806", alignItems: "center", justifyContent: "center" }}>
      {p.land ? (
        <AbsoluteFill style={{ filter: "brightness(0.55)" }}>
          <svg width={1920} height={1080}>
            <Sky tod={p.tod ?? "dusk"} t={t} sun={false} />
            <Clouds t={t} tod={p.tod ?? "dusk"} />
            <Hill seed="tt1" base={760} amp={60} fill={PAL[(p.tod ?? "dusk") as "dusk"].hills[1]} />
            <Castle kind={p.castle ?? "keep"} x={960 + t * 6} y={780} s={0.55} tod={p.tod ?? "dusk"} t={t} />
            <Hill seed="tt2" base={980} amp={30} fill={PAL[(p.tod ?? "dusk") as "dusk"].hills[3]} />
          </svg>
        </AbsoluteFill>
      ) : (
        <ParchBg dark z={1.05 + t * 0.01} />
      )}
      <div style={{ textAlign: "center", transform: `scale(${lerp(1, 1.04, ramp(t, 0, T))})` }}>
        <div style={{ width: 300 * ramp(t, 0.2, 1), height: 2, background: C.gold, margin: "0 auto 30px" }} />
        {(p.text as string).split("\n").map((ln, i) => (
          <div key={i} style={{ fontFamily: "Cinzel", fontSize: p.size ?? 78, color: C.vellum, letterSpacing: 6, opacity: ramp(t, 0.3 + i * 0.5, 1 + i * 0.5), transform: `translateY(${(1 - ramp(t, 0.3 + i * 0.5, 1.1 + i * 0.5, easeOut)) * 20}px)`, textShadow: "0 4px 30px #000" }}>
            {ln}
          </div>
        ))}
        {p.sub && <div style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: 46, color: C.vellum2, marginTop: 20, opacity: ramp(t, 1.2, 1.8) }}>{p.sub}</div>}
      </div>
      <Particles t={t} n={40} kind="ember" />
    </AbsoluteFill>
  );
};

// ================================================================== CARTELA DE CAPÍTULO
export const Chapter: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const k = ramp(t, 0.2, 1.2, easeOut);
  return (
    <AbsoluteFill style={{ background: "#080605", alignItems: "center", justifyContent: "center" }}>
      <ParchBg dark z={1.12 - t * 0.01} />
      <AbsoluteFill style={{ background: "rgba(0,0,0,0.45)" }} />
      <div style={{ textAlign: "center", opacity: fade(t, 0, 0.6, T - 0.6, T) }}>
        <div style={{ fontFamily: "Cinzel", fontSize: 44, color: C.gold, letterSpacing: 16 }}>{p.num}</div>
        <div style={{ width: 520 * k, height: 2, background: C.gold, margin: "26px auto" }} />
        <div style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: 84, color: C.vellum, transform: `translateY(${(1 - k) * 20}px)` }}>{p.title}</div>
      </div>
      <Particles t={t} n={50} kind="ember" />
    </AbsoluteFill>
  );
};

// ================================================================== IDENTIDAD DEL CANAL
export const Ident: React.FC<SP> = () => {
  const { t, T } = useT();
  const k = ramp(t, 0.2, 1.4, easeOut);
  return (
    <AbsoluteFill style={{ background: "#070605", alignItems: "center", justifyContent: "center" }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <Defs2 />
        <g transform={`translate(960 400) scale(${lerp(0.6, 1, k)})`}>
          <circle r={140 + 30 * (1 - k)} fill="url(#glow)" opacity={0.5 * k} />
          <g transform={`scale(${Math.cos((1 - k) * PI * 2)} 1)`}>
            <circle r={110} fill="url(#goldG)" />
            <circle r={96} fill="none" stroke="#7A5B1F" strokeWidth={4} strokeDasharray="5 7" />
            <path d="M-56,0 Q0,-44 56,0 Q0,44 -56,0Z" fill="#2B2118" />
            <circle r={18} fill="#C9A24A" />
            <circle r={8} fill="#2B2118" />
          </g>
        </g>
      </svg>
      <div style={{ position: "absolute", top: 600, textAlign: "center", opacity: fade(t, 0.8, 1.6, T - 0.5, T) }}>
        <div style={{ fontFamily: "Cinzel", fontSize: 92, letterSpacing: 18, color: C.vellum }}>THE HIDDEN ECONOMY</div>
        <div style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: 40, color: C.gold2, marginTop: 10 }}>Every era had a price.</div>
      </div>
      <Particles t={t} n={60} kind="ember" />
    </AbsoluteFill>
  );
};

// ================================================================== PANTALLA FINAL
export const End: React.FC<SP> = () => {
  const { t } = useT();
  return (
    <AbsoluteFill style={{ background: "#070605" }}>
      <ParchBg dark z={1.06 + t * 0.003} />
      <AbsoluteFill style={{ background: "rgba(0,0,0,0.5)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 110, textAlign: "center", opacity: ramp(t, 0.3, 1.2) }}>
        <div style={{ fontFamily: "Cinzel", fontSize: 64, letterSpacing: 14, color: C.vellum }}>THE HIDDEN ECONOMY</div>
        <div style={{ fontFamily: "Cormorant", fontStyle: "italic", fontSize: 40, color: C.gold2 }}>Next ledger: what did a medieval blacksmith take home?</div>
      </div>
      {/* zonas de pantalla final de YouTube */}
      {[[220, 360], [1060, 360]].map(([x, y], i) => (
        <div key={i} style={{ position: "absolute", left: x, top: y, width: 640, height: 360, border: `2px solid ${C.gold}`, opacity: ramp(t, 0.8 + i * 0.3, 1.4 + i * 0.3), background: "rgba(0,0,0,0.35)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Inter", letterSpacing: 6, color: C.vellum2, fontSize: 24 }}>
          {i ? "BEST FOR YOU" : "NEXT EPISODE"}
        </div>
      ))}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 70, textAlign: "center", fontFamily: "Inter", fontSize: 20, letterSpacing: 2, color: C.vellum2, opacity: ramp(t, 1.5, 2.5) }}>
        Sources: Pipe Rolls (PRS) · Historic England · R. Allen Brown · Magna Carta (British Library trans.) · full list in the description
      </div>
    </AbsoluteFill>
  );
};

export const Hold: React.FC<SP> = () => <AbsoluteFill style={{ background: "#000" }} />;
export { Horse, Banner };
