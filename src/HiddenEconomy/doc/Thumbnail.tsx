import React from "react";
import { AbsoluteFill } from "remotion";
import { C, ShotCtx, Vignette, Grain } from "./lib";
import { Land } from "./scenes1";

// Miniatura EP01 — concepto A "The Red Ledger": torre al atardecer + libro de cuentas con la línea en rojo.
const rows = [
  ["Orford, built 1165–73", "£1,414"],
  ["Garrison", "every year"],
  ["Repairs", "every year"],
  ["Food & servants", "every year"],
];

export const HiddenEconomyEP01Thumb: React.FC = () => (
  <AbsoluteFill style={{ background: C.ink }}>
    {/* castillo: ocupa la izquierda y se funde con el libro */}
    <AbsoluteFill style={{ left: -260, width: 1920 }}>
      <ShotCtx.Provider value={{ T: 6, seed: 3 }}>
        <Land p={{ castle: "orford", tod: "dusk", cx: 900, cy: 760, cs: 1.15, siege: false, birds: true, cam: [0, 0, 1, 0, 0, 1], seed: "thumb", lit: true }} />
      </ShotCtx.Provider>
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(14,13,11,0) 45%, rgba(14,13,11,0.85) 62%, #0E0D0B 70%)" }} />
    {/* página del libro de cuentas */}
    <div
      style={{
        position: "absolute", left: 1170, top: 110, width: 690, height: 860, transform: "rotate(3deg)",
        backgroundColor: "#E6D7B4", boxShadow: "0 30px 80px #000, inset 0 0 90px rgba(120,80,30,0.35)",
        borderRadius: 6, padding: "70px 60px", boxSizing: "border-box",
        backgroundImage: "repeating-linear-gradient(180deg, transparent 0 63px, rgba(90,60,30,0.18) 63px 65px), linear-gradient(180deg, #EFE3C6, #D6C397)",
      }}
    >
      <div style={{ fontFamily: "Cinzel", fontSize: 34, color: C.red, letterSpacing: 3, marginBottom: 26 }}>Castellum · Rationes</div>
      {rows.map(([a, b]) => (
        <div key={a} style={{ display: "flex", justifyContent: "space-between", fontFamily: "Cormorant", fontStyle: "italic", fontSize: 40, color: C.inkText, height: 64, alignItems: "center", opacity: 0.9 }}>
          <span>{a}</span>
          <span>{b}</span>
        </div>
      ))}
      <div style={{ marginTop: 70, borderTop: `5px solid ${C.red}`, paddingTop: 20 }}>
        <div style={{ fontFamily: "Inter", fontWeight: 900, fontSize: 150, lineHeight: 1, color: C.red, letterSpacing: -2 }}>
          PROFIT<span style={{ color: C.gold }}>?</span>
        </div>
        <div style={{ height: 8, background: C.red, width: "86%", marginTop: 14 }} />
        <div style={{ height: 8, background: C.red, width: "86%", marginTop: 10 }} />
      </div>
    </div>
    <Vignette s={0.22} />
    <Grain />
  </AbsoluteFill>
);
