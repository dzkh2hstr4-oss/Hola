import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { FPS, ShotCtx, Grain, Vignette, Paper, clamp, LowerThird, C, ramp, fade } from "./lib";
import { useCurrentFrame } from "remotion";
import * as S1 from "./scenes1";
import * as S2 from "./scenes2";
import SHOTS from "./shots.json";

// EP01 completo (~20 min), animado íntegramente por código.
// shots.json lo genera THE-HIDDEN-ECONOMY/EPISODIO-01/tools/shots.py a partir de la narración.

type Shot = { s: number; e: number; k: string; p: any; x: number };
const SH = (SHOTS as any).shots as Shot[];
export const DOC_FPS = FPS;
export const DOC_DURATION = Math.round((SHOTS as any).total * FPS);

const REG: Record<string, React.FC<{ p: any }>> = {
  land: S1.Land, mine: S1.Mine, pigs: S1.Pigs, build: S1.Build, trades: S1.Trades, transport: S1.Transport,
  seasons: S1.Seasons, garrison: S1.Garrison, knight: S1.Knight, manor: S1.Manor, armies: S1.Armies, king: S1.King, camp: S1.Camp,
  writ: S2.Writ, ledger: S2.Ledger, coins: S2.Coins, units: S2.Units, noconv: S2.NoConv, portrait: S2.Portrait,
  exchequer: S2.Exchequer, tally: S2.Tally, pipe: S2.Pipe, bars: S2.Bars, charter: S2.Charter, calc: S2.Calc,
  machine: S2.Machine, plan: S2.Plan, cutaway: S2.Cutaway, scale: S2.Scale, three: S2.Three, map: S2.MapScene,
  title: S2.Title, chapter: S2.Chapter, ident: S2.Ident, end: S2.End, hold: S2.Hold,
};

const Fader: React.FC<{ fin: number; children: React.ReactNode }> = ({ fin, children }) => {
  const f = useCurrentFrame();
  const o = fin > 0 ? clamp(f / fin) : 1;
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

const LtOverlay: React.FC<{ lt: string[] }> = ({ lt }) => {
  const f = useCurrentFrame();
  return <LowerThird text={lt[0]} sub={lt[1] || undefined} t={f / FPS} a={0.4} />;
};
const DayCount: React.FC<{ n: number }> = ({ n }) => {
  const t = useCurrentFrame() / FPS;
  return (
    <div style={{ position: "absolute", right: 130, top: 100, textAlign: "right", opacity: fade(t, 0.2, 0.6, 99, 100) }}>
      <div style={{ fontFamily: "Inter", fontSize: 26, letterSpacing: 8, color: C.vellum2 }}>SIEGE · DAY</div>
      <div style={{ fontFamily: "Cormorant", fontSize: 140, color: C.vellum, lineHeight: 1, textShadow: "0 4px 24px #000" }}>{Math.max(1, Math.floor(ramp(t, 0.2, 3.5) * n))}</div>
    </div>
  );
};

export const HiddenEconomyEP01: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {SH.map((sh, i) => {
        const fin = Math.round(sh.x * FPS);
        const next = SH[i + 1];
        const tail = next ? Math.round(next.x * FPS) : 0;
        const from = Math.round(sh.s * FPS) - fin;
        const dur = Math.max(1, Math.round(sh.e * FPS) - Math.round(sh.s * FPS) + fin + tail);
        const C = REG[sh.k] ?? S2.Hold;
        return (
          <Sequence key={i} from={from} durationInFrames={dur} name={`${i} ${sh.k}`}>
            <ShotCtx.Provider value={{ T: dur / FPS, seed: i }}>
              <Fader fin={fin}>
                <C p={sh.p} />
                {sh.p.lt && <LtOverlay lt={sh.p.lt} />}
                {sh.p.days && sh.k === "land" && <DayCount n={sh.p.days} />}
              </Fader>
            </ShotCtx.Provider>
          </Sequence>
        );
      })}
      <Paper op={0.1} />
      <Vignette s={0.5} />
      <Grain />
    </AbsoluteFill>
  );
};
