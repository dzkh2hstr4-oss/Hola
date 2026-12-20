import React from "react";
import { AbsoluteFill } from "remotion";
import { C, PAL, Tod, Sky, Clouds, Hill, Fog, Birds, Particles, Smoke, Fire, Stage, Cam, L, useT, ridgeY, rnd, clamp, ramp, fade, lerp, PI, LowerThird, Caption } from "./lib";
import { Figure, Horse, Pig, Cart, Boat, Water, Tree, Tent, Trebuchet, Crane, Banner, Penny, Building, Ox, Kit, CoinStack } from "./actors";
import { Castle, CastleKind } from "./castles";

type SP = { p: any };
const arr = (v: any, t: number, T: number, d = 1) => (Array.isArray(v) ? lerp(v[0], v[1], ramp(t, v[2] ?? 0, v[3] ?? T)) : v ?? d);

// ================================================================== PAISAJE CON CASTILLO
export const Land: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const tod: Tod = p.tod ?? "dusk";
  const P = PAL[tod];
  const kind: CastleKind | "none" = p.castle ?? "keep";
  const cx = p.cx ?? 960;
  const cy = p.cy ?? 700;
  const cs = p.cs ?? 0.75;
  const built = arr(p.built, t, T, 1);
  const ruin = arr(p.ruin, t, T, 0);
  const sea = p.sea;
  const seed = String(p.seed ?? kind);
  const figCol = P.fig;
  return (
    <Stage>
      <Cam cam={p.cam}>
        <L d={0.03}>
          <Sky tod={tod} t={t} />
        </L>
        <L d={0.1}>
          <Clouds t={t} tod={tod} n={p.clouds ?? 7} y={p.cloudY ?? 140} speed={p.wind ?? 10} op={tod === "night" ? 0.35 : 0.45} />
          {p.birds !== false && <Birds t={t} n={p.birdsN ?? 5} y={220} col={tod === "day" ? "#2b2a26" : "#0b0b0b"} dir={p.birdDir ?? 1} />}
        </L>
        <L d={0.3}>
          <Hill seed={seed + "f1"} base={620} amp={50} fill={P.hills[0]} />
          {p.rival && <Castle kind="fram" x={1580} y={ridgeY(seed + "f1", 620, 50, 1580) + 18} s={0.16} tod={tod} t={t} flags="bigod" />}
          <Fog t={t} y={640} col={P.fog} op={0.22} />
        </L>
        <L d={0.55}>
          {sea ? <Water t={t} y={680} col={tod === "day" ? "#6E8791" : tod === "night" ? "#141A26" : "#3B3440"} hi={tod === "day" ? "#E9F0EE" : "#8A90A8"} /> : <Hill seed={seed + "m1"} base={700} amp={60} fill={P.hills[1]} hatch />}
          {p.ships && [0, 1].map((i) => <Boat key={i} x={((300 + i * 900 + t * 12) % 2400) - 200} y={712 + i * 10} s={0.22} t={t + i} load={false} col={P.hills[3]} sail={tod === "day" ? "#EFE6CF" : "#8a7f70"} />)}
          {p.river && <path d={`M-900,800 Q400,${760 + Math.sin(t) * 2} 960,790 T2820,770 L2820,830 Q1400,850 960,840 T-900,860Z`} fill={tod === "day" ? "#7E97A0" : "#2B3448"} opacity={0.9} />}
        </L>
        <L d={1}>
          {/* colina del castillo */}
          {p.cliff ? (
            <g>
              <path d={`M${cx - 900},${cy + 10} L${cx + 700},${cy + 10} L${cx + 760},${cy + 120} L${cx + 700},1400 L${cx - 900},1400Z`} fill={tod === "day" ? "#E9E4D6" : "#8F8A86"} />
              <path d={`M${cx - 900},${cy + 10} L${cx + 700},${cy + 10} L${cx + 760},${cy + 120} L${cx + 700},1400 L${cx - 900},1400Z`} fill="url(#hatch2)" opacity={0.12} />
              <path d={`M${cx - 900},${cy + 10} L${cx + 700},${cy + 10} L${cx + 700},${cy + 30} L${cx - 900},${cy + 30}Z`} fill={P.hills[2]} />
            </g>
          ) : p.rock ? (
            <g>
              <path d={`M${cx - 700},${cy + 20} Q${cx - 300},${cy - 10} ${cx + 200},${cy + 10} L${cx + 330},${cy + 40} L${cx + 380},${cy + 380} L${cx - 700},${cy + 380}Z`} fill={P.hills[2]} />
              <path d={`M${cx + 200},${cy + 10} L${cx + 330},${cy + 40} L${cx + 380},${cy + 380} L${cx + 240},${cy + 380}Z`} fill={tod === "day" ? "#C9C2AE" : P.stoneD} />
            </g>
          ) : (
            <path d={`M-900,1300 L-900,${cy + 120} Q${cx - 600},${cy + 40} ${cx - 380},${cy + 10} Q${cx},${cy - 25} ${cx + 380},${cy + 10} Q${cx + 600},${cy + 40} 2820,${cy + 130} L2820,1300Z`} fill={P.hills[2]} />
          )}
          {kind !== "none" && (
            <Castle kind={kind} x={cx} y={cy + 20} s={cs} tod={tod} t={t} built={built} collapseAt={p.collapse} fallen={p.fallen} fire={p.fire} flags={p.flags ?? "england"} ruin={ruin} lit={p.lit} />
          )}
          {p.wallmen && Array.from({ length: p.wallmen }).map((_, i) => (
            <Figure key={i} x={cx - 300 * cs + i * 130 * cs + ((t * 12) % 60) * (i % 2 ? 1 : -1)} y={cy + 20 - 112 * cs} s={0.3 * cs} face={i % 2 ? 1 : -1} act={i % 2 ? "walk" : "guard"} ph={t * 3 + i} t={t} kit={{ hat: "kettle", tool: tod === "night" ? "torch" : "spear", col: figCol }} />
          ))}
          {p.siege && (
            <g>
              <Trebuchet x={cx - 640} y={cy + 150} s={0.55} t={t + (p.trePh ?? 0)} period={p.trePeriod ?? 5} col={figCol} target={[cx + 60, cy - 120]} />
              {p.tre2 && <Trebuchet x={cx + 700} y={cy + 160} s={0.5} face={-1} t={t + 2.2} period={5.5} col={figCol} target={[cx + 40, cy - 80]} />}
            </g>
          )}
          {p.market && (
            <g>
              {[0, 1, 2, 3].map((i) => (
                <g key={i} transform={`translate(${cx - 520 + i * 140} ${cy + 150})`}>
                  <rect x={-50} y={-50} width={100} height={50} fill={figCol} />
                  <path d="M-62,-50 L62,-50 L50,-80 L-50,-80Z" fill={i % 2 ? C.red : "#7A6A44"} />
                </g>
              ))}
            </g>
          )}
          {p.barns && [0, 1].map((i) => <Building key={i} x={cx + 480 + i * 170} y={cy + 160} w={130} h={80} col={figCol} roof="#5A4632" />)}
          {p.bridge && <path d={`M${cx + 250},${cy + 200} q120,-40 240,0`} stroke={figCol} strokeWidth={16} fill="none" />}
        </L>
        <L d={1.35}>
          {p.road !== false && <path d={`M-900,1000 Q600,${940} 960,960 T2820,930 L2820,1000 Q1500,1010 960,1020 T-900,1080Z`} fill={P.hills[3]} opacity={0.6} />}
          {p.tents && [0, 1, 2, 3].map((i) => <Tent key={i} x={160 + i * 260 + (i % 2) * 40} y={1000 + (i % 2) * 20} s={0.9} t={t + i} col={P.hills[3]} flag={i === 1 ? C.gold : C.red} />)}
          {p.campfire && <Fire t={t} x={p.campfireX ?? 1460} y={1010} s={0.8} />}
          {p.campfire && <Smoke t={t} x={p.campfireX ?? 1460} y={940} s={0.6} col="#2a2522" op={0.35} />}
          {p.eaters && [0, 1, 2, 3].map((i) => <Figure key={i} x={(p.campfireX ?? 1460) - 190 + i * 120 + (i > 1 ? 80 : 0)} y={1040} s={0.9} face={i < 2 ? 1 : -1} act="sit" ph={t * 2 + i} t={t} kit={{ hat: i % 2 ? "hood" : "kettle", col: figCol }} />)}
          {p.walkers > 0 && Array.from({ length: p.walkers }).map((_, i) => {
            const dir = p.walkDir ?? 1;
            const x = dir > 0 ? -150 + ((i * 260 + t * 70) % 2300) : 2100 - ((i * 260 + t * 70) % 2300);
            const kit: Kit = (p.walkKits ?? [{ hat: "hood", tool: "sack" }, { hat: "cap", tool: "staff" }, { hat: "veil" }])[i % 3];
            return <Figure key={i} x={x} y={990 + (i % 3) * 14} s={0.8} face={dir} act={kit.tool === "sack" ? "carry" : "walk"} ph={t * 5.5 + i} t={t} kit={{ ...kit, col: figCol }} />;
          })}
          {p.riders > 0 && Array.from({ length: p.riders }).map((_, i) => {
            const dir = p.rideDir ?? 1;
            const x = dir > 0 ? -300 + ((i * 230 + t * 150) % 2600) : 2200 - ((i * 230 + t * 150) % 2600);
            return <Horse key={i} x={x} y={1000 + (i % 2) * 18} s={0.85} face={dir} ph={t * 7 + i} t={t} gallop={p.gallop} rider riderKit={{ hat: "helm", tool: i === 0 && p.riderBanner ? "banner" : "spear", bannerCol: p.riderBanner === "bigod" ? C.gold : C.red, col: figCol }} col={figCol} />;
          })}
          {p.army && Array.from({ length: 14 }).map((_, i) => (
            <Figure key={i} x={((i % 7) * 120 + t * 45) % 2400 - 200 + Math.floor(i / 7) * 60} y={1000 + Math.floor(i / 7) * 30} s={0.75} act="walk" ph={t * 5 + i * 0.3} t={t} kit={{ hat: "helm", tool: i % 4 === 0 ? "banner" : "spear", bannerCol: p.army === "rebel" ? C.gold : C.red, col: figCol }} />
          ))}
          {p.lord && <Figure x={p.lordX ?? 400} y={1030} s={1.3} act="idle" ph={t} t={t} kit={{ hat: p.lordHat ?? "none", cloak: true, col: figCol }} />}
          {p.peasants && [0, 1, 2].map((i) => <Figure key={i} x={300 + i * 180} y={1030} s={1.05} face={1} act={p.peasantAct ?? "idle"} ph={t * 2 + i} t={t} kit={{ hat: i === 1 ? "veil" : "hood", tool: i === 2 ? "staff" : undefined, col: figCol }} />)}
          {p.surrender && [0, 1, 2, 3].map((i) => <Figure key={i} x={lerp(cx - 120, cx - 600 + i * 60, ramp(t, 0.5 + i * 0.4, T))} y={1000} s={0.75} face={-1} act="walk" ph={t * 3 + i} t={t} kit={{ hat: "hood", col: figCol }} />)}
        </L>
        <L d={1.9}>
          {p.fg !== false && (
            <g>
              <path d={`M-900,1120 Q-200,${1040} 300,1060 Q500,1068 700,1110 L700,1300 L-900,1300Z`} fill={P.hills[3]} />
              <Tree x={p.treeX ?? -60} y={1090} s={2.4} t={t} col={P.hills[3]} kind={p.tree ?? (tod === "night" || p.snow ? "bare" : "oak")} />
              {Array.from({ length: 40 }).map((_, i) => {
                const gx = -300 + i * 30;
                const sw = Math.sin(t * 2 + i) * 6;
                return <path key={i} d={`M${gx},1110 q${4 + sw},-30 ${8 + sw * 1.4},-${44 + (i % 4) * 10}`} stroke={P.hills[3]} strokeWidth={3} fill="none" />;
              })}
            </g>
          )}
        </L>
      </Cam>
      {p.rain && <Particles t={t} n={160} kind="rain" />}
      {p.snow && <Particles t={t} n={140} kind="snow" />}
      {p.embers && <Particles t={t} n={60} kind="ember" area={[200, 300, 1800, 1100]} />}
      {p.ash && <Particles t={t} n={70} kind="ash" />}
      <rect x={-10} y={-10} width={1940} height={1100} fill={tod === "night" ? "#0a1020" : "#000"} opacity={p.dark ?? 0} />
    </Stage>
  );
};

// ================================================================== MINA BAJO LA TORRE (sección)
export const Mine: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const ph: string = p.phase ?? "dig";
  const ground = 470;
  const tunnelY = 700;
  const props = [560, 720, 880, 1040, 1200, 1360];
  const burn = ph === "fire" || ph === "collapse";
  const fallK = ph === "collapse" ? clamp((t - (p.at ?? 0.6)) / 1.2) : 0;
  return (
    <Stage bg="#0B0A0F">
      <Cam cam={p.cam ?? [0, -140, 1.0, 0, 60, 1.06]}>
        <L d={0.05}>
          <Sky tod="night" t={t} moon={false} />
        </L>
        <L d={1}>
          {/* torre (base) */}
          <g transform={`translate(${fallK * 40} ${fallK * fallK * 120}) rotate(${fallK * 6} 1100 ${ground})`}>
            <rect x={760} y={ground - 600} width={720} height={600} fill="#2A2D38" />
            <rect x={760} y={ground - 600} width={720} height={600} fill="url(#stones)" opacity={0.8} />
            <rect x={1380} y={ground - 660} width={100} height={660} fill="#232631" />
            {[0, 1, 2].map((r) => <path key={r} d={`M${900 + r * 180},${ground - 420} v-30 a8,8 0 0 1 16,0 v30Z`} fill="#FFB24A" opacity={0.6} />)}
          </g>
          {/* tierra */}
          <rect x={-600} y={ground} width={3200} height={900} fill="#2B2018" />
          <rect x={-600} y={ground} width={3200} height={900} fill="url(#hatch)" opacity={0.3} />
          {Array.from({ length: 50 }).map((_, i) => <circle key={i} cx={rnd(`st${i}`) * 2400 - 200} cy={ground + 30 + rnd(`sty${i}`) * 500} r={4 + rnd(`str${i}`) * 10} fill="#3A2C22" />)}
          {/* túnel */}
          <path d={`M300,${tunnelY - 140} L1500,${tunnelY - 140} L1500,${tunnelY} L300,${tunnelY}Z`} fill="#120D0A" />
          {/* pozo de entrada */}
          <rect x={300} y={ground} width={90} height={tunnelY - ground - 140} fill="#120D0A" />
          {props.map((x, i) => {
            const fire = burn && t > 0.2 + i * 0.25;
            const broken = fallK > 0 && i > 1;
            return (
              <g key={x} transform={broken ? `rotate(${fallK * (i % 2 ? 20 : -16)} ${x} ${tunnelY})` : undefined}>
                <rect x={x - 9} y={tunnelY - 140} width={18} height={140} fill={fire ? "#3A1D10" : "#6B4A2C"} />
                <rect x={x - 60} y={tunnelY - 152} width={120} height={16} fill={fire ? "#3A1D10" : "#6B4A2C"} />
                {fire && <Fire t={t + i} x={x} y={tunnelY} s={0.7} />}
              </g>
            );
          })}
          {/* grasa y leña apilada */}
          {(ph === "fat" || burn) && [0, 1, 2, 3, 4].map((i) => <ellipse key={i} cx={620 + i * 170} cy={tunnelY - 18} rx={46} ry={18} fill={burn ? "#4A2A18" : "#C9B08A"} />)}
          {/* mineros */}
          {ph === "dig" && (
            <g>
              <Figure x={1430} y={tunnelY} s={0.72} act="dig" ph={t * 3.2} t={t} kit={{ hat: "coif", tool: "pick", col: "#050404" }} />
              <Figure x={1300} y={tunnelY} s={0.72} face={-1} act="carryF" ph={t * 5} t={t} kit={{ hat: "hood", tool: "basket", col: "#050404" }} />
              <Figure x={1180} y={tunnelY} s={0.72} act="dig" ph={t * 3.2 + 2} t={t} kit={{ hat: "hood", tool: "shovel", col: "#050404" }} />
              <circle cx={1360} cy={tunnelY - 90} r={70} fill="url(#glow)" opacity={0.6} />
            </g>
          )}
          {ph === "props" && (
            <g>
              <Figure x={900 + ((t * 40) % 300)} y={tunnelY} s={0.72} act="carry" ph={t * 5} t={t} kit={{ hat: "hood", tool: "timber", col: "#050404" }} />
              <Figure x={1250} y={tunnelY} s={0.72} act="hammer" ph={t * 4} t={t} kit={{ hat: "coif", tool: "hammer", col: "#050404" }} />
            </g>
          )}
          {ph === "fat" && (
            <g>
              <Figure x={460 + ((t * 50) % 500)} y={tunnelY} s={0.72} act="pull" ph={t * 4} t={t} kit={{ hat: "hood", col: "#050404" }} />
              <Pig x={400 + ((t * 50) % 500)} y={tunnelY} s={0.9} face={1} col="#3A2620" />
              <Figure x={1120} y={tunnelY} s={0.72} act="idle" t={t} kit={{ hat: "kettle", tool: "torch", col: "#050404" }} />
            </g>
          )}
          {burn && <Smoke t={t} x={345} y={ground - 20} s={1.6} col="#1c1612" op={0.7} wind={10} />}
          {ph === "collapse" && fallK > 0 && Array.from({ length: 30 }).map((_, i) => (
            <rect key={i} x={800 + rnd(`mc${i}`) * 600} y={ground - 40 + fallK * (60 + rnd(`mcy${i}`) * 200)} width={30} height={20} fill="#2A2D38" />
          ))}
        </L>
      </Cam>
      {burn && <Particles t={t} n={50} kind="ember" area={[400, 400, 1500, 720]} />}
      {fallK > 0 && <AbsoluteFill style={{ background: "#9a8a70", opacity: 0.35 * Math.sin(fallK * PI) }} />}
    </Stage>
  );
};

// ================================================================== CERDOS CONDUCIDOS DE NOCHE
export const Pigs: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const tod: Tod = p.tod ?? "night";
  const P = PAL[tod];
  return (
    <Stage>
      <Cam cam={p.cam ?? "panR"}>
        <L d={0.05}>
          <Sky tod={tod} t={t} />
        </L>
        <L d={0.3}>
          <Hill seed="pg1" base={640} amp={40} fill={P.hills[0]} />
          {p.castle && <Castle kind="rochester" x={1500} y={640} s={0.22} tod={tod} t={t} lit />}
        </L>
        <L d={0.6}>
          <Hill seed="pg2" base={760} amp={50} fill={P.hills[1]} />
          {p.camp && [0, 1, 2].map((i) => <Fire key={i} t={t + i} x={500 + i * 420} y={760} s={0.35} />)}
        </L>
        <L d={1}>
          <rect x={-900} y={880} width={3800} height={600} fill={tod === "night" ? "#151826" : P.hills[3]} />
          <circle cx={960} cy={700} r={900} fill="url(#softw)" opacity={tod === "night" ? 0.06 : 0} />
          {Array.from({ length: p.n ?? 12 }).map((_, i) => {
            const x = -300 + ((i * 150 + rnd(`px${i}`) * 80 + t * 60) % 2500);
            return <Pig key={i} x={x} y={900 + (i % 3) * 26} s={1.5} fat={1.25} ph={t * 8 + i} col={tod === "night" ? "#5A4640" : "#3A2A24"} />;
          })}
          <Figure x={((t * 60 + 1600) % 2500) - 300} y={930} s={1.15} act="walk" ph={t * 5} t={t} kit={{ hat: "hood", tool: "staff", col: P.fig }} />
          <Figure x={((t * 60 + 700) % 2500) - 300} y={940} s={1.15} act="walk" ph={t * 5 + 1} t={t} kit={{ hat: "kettle", tool: "torch", col: P.fig }} />
        </L>
      </Cam>
      {p.count && (
        <div style={{ position: "absolute", right: 140, top: 110, fontFamily: "Cormorant", fontSize: 150, color: C.vellum, opacity: fade(t, 0.3, 0.8, 99, 100), textShadow: "0 4px 30px #000" }}>
          {Math.min(40, Math.floor(ramp(t, 0.3, 2.5) * 40))}
          <span style={{ fontSize: 40, fontFamily: "Inter", letterSpacing: 6, marginLeft: 16 }}>PIGS</span>
        </div>
      )}
    </Stage>
  );
};

// ================================================================== OBRA EN CONSTRUCCIÓN
export const Build: React.FC<SP> = ({ p }) => {
  const { t, T } = useT();
  const tod: Tod = p.tod ?? "day";
  const P = PAL[tod];
  const built = arr(p.built ?? [0.35, 0.6], t, T, 1);
  const kind: CastleKind = p.castle ?? "keep";
  return (
    <Stage>
      <Cam cam={p.cam ?? "drift"}>
        <L d={0.05}>
          <Sky tod={tod} t={t} />
        </L>
        <L d={0.12}>
          <Clouds t={t} tod={tod} speed={p.fast ? 120 : 10} />
        </L>
        <L d={0.35}>
          <Hill seed="bd1" base={640} amp={40} fill={P.hills[0]} />
          {p.sea && <Water t={t} y={660} col="#6E8791" hi="#E9F0EE" />}
        </L>
        <L d={1}>
          <path d="M-900,1300 L-900,760 Q960,690 2820,760 L2820,1300Z" fill={P.hills[1]} />
          <Castle kind={kind} x={960} y={760} s={0.72} tod={tod} t={t} built={built} flags="none" />
          {p.ditch && <path d={`M300,820 Q960,${860} 1620,820 L1620,850 Q960,890 300,850Z`} fill="#3A3025" opacity={ramp(t, 0.2, 1)} />}
          {p.palisade && Array.from({ length: 34 }).map((_, i) => <path key={i} d={`M${260 + i * 42},860 v-70 l8,-10 l8,10 v70Z`} fill={P.fig} opacity={ramp(t, 0.4 + i * 0.03, 0.8 + i * 0.03)} />)}
          {p.bridgeHi && <rect x={1500} y={800} width={200} height={14} fill="#5A4430" opacity={ramp(t, 1, 1.5)} />}
          <Crane x={p.craneX ?? 1460} y={790} s={0.9} t={t} col={P.fig} />
          {/* rampa de trabajadores */}
          {Array.from({ length: p.workers ?? 6 }).map((_, i) => {
            const k = ((t * 0.12 + i / (p.workers ?? 6)) % 1);
            return <Figure key={i} x={lerp(200, 700, k)} y={lerp(900, 800, k)} s={0.62} act="carry" ph={t * 5 + i} t={t} kit={{ hat: "hood", tool: i % 2 ? "stone" : "sack", col: P.fig }} />;
          })}
          {[0, 1].map((i) => <Figure key={`m${i}`} x={1080 + i * 160} y={900} s={0.7} face={-1} act={i ? "chisel" : "hammer"} ph={t * 4 + i} t={t} kit={{ hat: "coif", tool: i ? "chisel" : "hammer", col: P.fig }} />)}
          {[0, 1, 2].map((i) => <rect key={`b${i}`} x={1110 + i * 70} y={880} width={56} height={34} fill="#8A8170" />)}
          {p.cart && <Cart x={((t * 40) % 1400) - 300} y={980} s={0.7} t={t} load="stone" col={P.fig} />}
        </L>
        <L d={1.6}>
          <path d="M-900,1300 L-900,1060 Q300,1010 900,1060 L900,1300Z" fill={P.hills[3]} />
          {[0, 1, 2, 3].map((i) => <rect key={i} x={-100 + i * 140} y={1000 - (i % 2) * 30} width={110} height={70} fill="#6F6655" stroke={P.hills[3]} strokeWidth={4} />)}
        </L>
      </Cam>
      {p.labels &&
        (p.labels as [string, number, number, number][]).map(([txt, x, y, at], i) => (
          <div key={i} style={{ position: "absolute", left: x, top: y, opacity: fade(t, at, at + 0.4, 99, 100), fontFamily: "Inter", fontWeight: 600, fontSize: 28, letterSpacing: 6, color: C.vellum, textShadow: "0 2px 12px #000", borderLeft: `3px solid ${C.gold}`, paddingLeft: 14 }}>
            {txt}
          </div>
        ))}
    </Stage>
  );
};

// ================================================================== OFICIOS
export const Trades: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const who: string = p.who ?? "smith";
  const warm = who === "smith" || who === "lime" || who === "roof";
  const bg = warm ? "#140C08" : "#2A241C";
  const fig = "#0A0806";
  const label = p.label;
  const strikeHit = (k: number) => {
    const c = ((t * 4) / (2 * PI)) % 1;
    return c > 0.74 && c < 0.82 ? 1 : 0;
  };
  return (
    <Stage bg={bg}>
      <Cam cam={p.cam ?? "push"}>
        <L d={0.2}>
          <rect x={-600} y={-400} width={3200} height={1900} fill={warm ? "#1E130C" : who === "quarry" || who === "labour" ? "#9FA6A0" : "#5E5446"} />
          {(who === "quarry" || who === "labour") && <Sky tod="day" t={t} />}
          {!(who === "quarry" || who === "labour") && <rect x={-600} y={-400} width={3200} height={1900} fill="url(#stones)" opacity={0.5} />}
          {who === "smith" && <circle cx={760} cy={700} r={500} fill="url(#glow)" opacity={0.7 + 0.1 * Math.sin(t * 6)} />}
        </L>
        <L d={0.6}>
          {(who === "quarry" || who === "labour") && <Hill seed="qr" base={720} amp={60} fill="#7E8865" />}
          {who === "quarry" && <path d="M-200,1100 L-200,520 L300,420 L700,560 L760,1100Z" fill="#B9B09A" />}
          {who === "quarry" && <path d="M-200,1100 L-200,520 L300,420 L700,560 L760,1100Z" fill="url(#hatch2)" opacity={0.2} />}
        </L>
        <L d={1}>
          <rect x={-600} y={900} width={3200} height={500} fill="#18120D" />
          {who === "smith" && (
            <g>
              <path d="M500,900 L520,660 L760,660 L780,900Z" fill="#2A1E16" />
              <Fire t={t} x={640} y={680} s={0.9} />
              <path d="M1020,900 L1040,800 L980,790 L1000,770 L1180,770 L1200,790 L1140,800 L1160,900Z" fill="#111" />
              <rect x={1060} y={758} width={70} height={10} fill={strikeHit(0) ? "#FFD27A" : "#E3822B"} />
              <Figure x={1250} y={900} s={1.6} face={-1} act="hammer" ph={t * 4} t={t} kit={{ hat: "none", tool: "hammer", col: fig }} />
              {strikeHit(0) > 0 && Array.from({ length: 18 }).map((_, i) => {
                const a = -PI * rnd(`sp${i}${Math.floor(t * 4)}`);
                return <line key={i} x1={1100} y1={758} x2={1100 + Math.cos(a) * 90} y2={758 + Math.sin(a) * 90} stroke="#FFD27A" strokeWidth={2} />;
              })}
              {p.items && (
                <g fill="#2E2A26" stroke="#8A8278" strokeWidth={2}>
                  <rect x={860} y={860} width={8} height={40} /> <rect x={880} y={864} width={8} height={36} /> <rect x={900} y={858} width={8} height={42} />
                  <path d="M1320,880 h80 v12 h-80Z M1320,880 a14,14 0 1 1 0,12" />
                </g>
              )}
            </g>
          )}
          {who === "hewer" && (
            <g>
              <rect x={760} y={760} width={300} height={140} fill="#B4AB94" />
              <path d={`M760,760 L1060,760 L${1060 - (t * 20) % 60},790 L760,790Z`} fill="#CFC6AE" />
              <Figure x={1220} y={900} s={1.6} face={-1} act="chisel" ph={t * 4} t={t} kit={{ hat: "coif", tool: "chisel", col: fig }} />
              {Array.from({ length: 12 }).map((_, i) => {
                const k = (t * 2 + i / 12) % 1;
                return <rect key={i} x={1040 - k * 200 * rnd(`ch${i}`)} y={760 - Math.sin(k * PI) * 120} width={6} height={5} fill="#E0D8C2" opacity={1 - k} />;
              })}
            </g>
          )}
          {who === "layer" && (
            <g>
              {Array.from({ length: 6 }).map((_, r) =>
                Array.from({ length: 7 }).map((__, c) => {
                  const idx = r * 7 + c;
                  const shown = idx < 20 + t * 3;
                  return shown ? <rect key={idx} x={500 + c * 110 + (r % 2) * 55} y={860 - r * 62} width={104} height={58} fill="#A99F86" stroke="#4E473A" strokeWidth={3} /> : null;
                })
              )}
              <Figure x={1400} y={900} s={1.6} face={-1} act="lay" ph={t * 2} t={t} kit={{ hat: "cap", col: fig }} />
            </g>
          )}
          {who === "carpenter" && (
            <g>
              <rect x={600} y={780} width={600} height={30} fill="#7A5A38" />
              <path d="M640,810 l-30,90 M1160,810 l30,90 M700,810 l-20,90 M1100,810 l20,90" stroke="#3A2A1A" strokeWidth={14} />
              <Figure x={980} y={900} s={1.6} act="saw" ph={t * 6} t={t} kit={{ hat: "hood", tool: "saw", col: fig }} />
              {Array.from({ length: 16 }).map((_, i) => {
                const k = (t * 1.5 + i / 16) % 1;
                return <circle key={i} cx={1080 + rnd(`sd${i}`) * 30} cy={810 + k * 90} r={2.5} fill="#D9B98A" opacity={1 - k} />;
              })}
            </g>
          )}
          {who === "lime" && (
            <g>
              <path d="M500,900 Q500,560 760,560 Q1020,560 1020,900Z" fill="#3A2E24" />
              <path d="M700,900 Q700,800 760,800 Q820,800 820,900Z" fill="#000" />
              <Fire t={t} x={760} y={900} s={0.7} />
              <Smoke t={t} x={760} y={540} s={1.8} col="#9A948A" op={0.5} />
              <Figure x={1180} y={900} s={1.6} face={-1} act="dig" ph={t * 3} t={t} kit={{ hat: "hood", tool: "shovel", col: fig }} />
            </g>
          )}
          {who === "roof" && (
            <g>
              <path d="M300,900 L960,420 L1620,900Z" fill="#3A3028" />
              {Array.from({ length: 6 }).map((_, i) => (
                <path key={i} d={`M${420 + i * 90},${812 - i * 66} L${960},${420} L${980},${440} L${440 + i * 90},${830 - i * 66}Z`} fill="#7E848A" opacity={t > i * 0.5 ? 1 : 0} />
              ))}
              <Figure x={1200} y={590} s={1.2} face={-1} act="hammer" ph={t * 4} t={t} kit={{ hat: "coif", tool: "hammer", col: fig }} />
              <Fire t={t} x={1500} y={900} s={0.5} />
            </g>
          )}
          {(who === "master" || who === "mason") && (
            <g>
              <rect x={560} y={560} width={560} height={340} fill="#C9BB98" />
              <g stroke={C.inkText} strokeWidth={3} fill="none" strokeDasharray="1600" strokeDashoffset={1600 * (1 - ramp(t, 0.2, 2.6))}>
                <path d="M640,860 V700 A200,200 0 0 1 1040,700 V860" />
                <path d="M700,860 V710 A140,140 0 0 1 980,710 V860" />
                <line x1={840} y1={560} x2={840} y2={900} strokeDasharray="8 8" />
                <circle cx={840} cy={700} r={200} strokeDasharray="6 10" />
              </g>
              <Figure x={1280} y={900} s={1.7} face={-1} act="point" t={t} kit={{ hat: "cap", cloak: true, col: fig }} />
              <Figure x={420} y={900} s={1.5} act="idle" ph={t} t={t} kit={{ hat: "coif", col: fig }} />
            </g>
          )}
          {who === "carver" && (
            <g>
              <path d="M640,900 V650 A220,220 0 0 1 1080,650 V900 H1010 V660 A150,150 0 0 0 710,660 V900Z" fill="#CFC4A8" />
              {Array.from({ length: 9 }).map((_, i) => {
                const a = PI + (i * PI) / 8;
                return <line key={i} x1={860 + Math.cos(a) * 150} y1={650 + Math.sin(a) * 150} x2={860 + Math.cos(a) * 220} y2={650 + Math.sin(a) * 220} stroke="#7A705C" strokeWidth={3} />;
              })}
              <Figure x={1200} y={900} s={1.5} face={-1} act="chisel" ph={t * 4} t={t} kit={{ hat: "coif", tool: "chisel", col: fig }} />
            </g>
          )}
          {who === "quarry" && (
            <g>
              <Figure x={420} y={900} s={1.5} act="hammer" ph={t * 3.5} t={t} kit={{ hat: "hood", tool: "hammer", col: fig }} />
              <Figure x={640} y={900} s={1.5} face={-1} act="pull" ph={t * 2} t={t} kit={{ hat: "coif", col: fig }} />
              <rect x={480} y={820} width={140} height={80} fill="#B4AB94" />
              <Cart x={1300} y={960} s={0.95} face={1} t={t} speed={p.cartSpeed ?? 0} load="stone" col={fig} />
              {p.castle && <Castle kind="keep" x={1700} y={730} s={0.25} tod="day" t={t} built={0.5} flags="none" />}
            </g>
          )}
          {who === "labour" && (
            <g>
              {Array.from({ length: 7 }).map((_, i) => {
                const k = ((t * 0.18 + i / 7) % 1);
                const acts: any[] = ["carry", "push", "dig", "pull"];
                const a = acts[i % 4];
                const x = a === "dig" || a === "pull" ? 300 + i * 220 : lerp(-100, 2000, k);
                return <Figure key={i} x={x} y={900 + (i % 2) * 20} s={1.2} act={a} ph={t * 5 + i} t={t} kit={{ hat: i % 2 ? "hood" : "coif", tool: a === "carry" ? "sack" : a === "dig" ? "shovel" : undefined, col: fig }} />;
              })}
              <rect x={1300} y={880} width={600} height={30} fill="#3A2E22" />
            </g>
          )}
        </L>
      </Cam>
      {who === "smith" && <Particles t={t} n={40} kind="ember" area={[500, 400, 1300, 900]} />}
      {label && <LowerThird text={label} sub={p.sub} t={t} a={0.15} />}
    </Stage>
  );
};

// ================================================================== TRANSPORTE (carro / barco)
export const Transport: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const mode = p.mode ?? "cart";
  const P = PAL.day;
  return (
    <Stage>
      <Cam cam={p.cam ?? (mode === "boat" ? "panR" : "drift")}>
        <L d={0.05}>
          <Sky tod={p.tod ?? "day"} t={t} />
        </L>
        <L d={0.12}>
          <Clouds t={t} tod="day" />
          <Birds t={t} n={4} y={200} col="#2b2a26" />
        </L>
        <L d={0.35}>
          <Hill seed="tr1" base={620} amp={50} fill={P.hills[0]} />
          {p.castle && <Castle kind={p.castle} x={1550} y={630} s={0.2} tod="day" t={t} built={0.6} flags="none" />}
        </L>
        <L d={0.7}>
          {mode !== "cart" ? (
            <g>
              <Hill seed="tr2" base={700} amp={30} fill={P.hills[1]} />
              <Water t={t} y={740} col="#6E8791" hi="#E9F0EE" />
              <Boat x={((t * (p.boatSpeed ?? 55) + 700) % 2600) - 300} y={800} s={0.75} t={t} col={P.fig} />
              {mode === "both" && <Boat x={((t * 55 + 1300) % 2600) - 300} y={770} s={0.45} t={t + 2} col={P.fig} />}
              <path d="M-900,900 Q960,860 2820,900 L2820,1300 L-900,1300Z" fill={P.hills[2]} />
            </g>
          ) : (
            <Hill seed="tr2" base={760} amp={40} fill={P.hills[1]} hatch />
          )}
        </L>
        {mode !== "boat" && (
          <L d={1}>
            <path d="M-900,1300 L-900,900 Q960,870 2820,900 L2820,1300Z" fill={mode === "both" ? P.hills[2] : "#5A4A38"} />
            {Array.from({ length: 30 }).map((_, i) => <ellipse key={i} cx={-300 + i * 90} cy={930 + (i % 3) * 30} rx={30} ry={6} fill="#3A3026" opacity={0.6} />)}
            <Cart x={200 + t * (p.cartSpeed ?? 14)} y={980} s={1.1} t={t} speed={p.cartSpeed ?? 14} load={p.load ?? "stone"} col={P.fig} />
            <Figure x={560 + t * (p.cartSpeed ?? 14)} y={990} s={1.1} act="walk" ph={t * 2.2} t={t} kit={{ hat: "hood", tool: "staff", col: P.fig }} />
            {p.stuck && <Figure x={80 + t * 14} y={990} s={1.1} act="push" ph={t * 2} t={t} kit={{ hat: "coif", col: P.fig }} />}
          </L>
        )}
        <L d={1.8}>
          <path d="M-900,1300 L-900,1080 Q-100,1040 500,1090 L500,1300Z" fill={P.hills[3]} />
          <Tree x={1900} y={1100} s={2.6} t={t} col={P.hills[3]} />
        </L>
      </Cam>
      {p.note && <Caption text={p.note} t={t} a={0.4} y={900} size={40} font="Cormorant" italic />}
    </Stage>
  );
};

// ================================================================== ESTACIONES
export const Seasons: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const s = p.season ?? "winter";
  const tod: Tod = s === "winter" ? "grey" : s === "autumn" ? "dusk" : "day";
  const P = PAL[tod];
  return (
    <Stage>
      <Cam cam={p.cam ?? "drift"}>
        <L d={0.05}>
          <Sky tod={tod} t={t} sun={false} />
        </L>
        <L d={0.12}>
          <Clouds t={t} tod={tod} n={9} op={0.6} />
        </L>
        <L d={0.35}>
          <Hill seed="se1" base={640} amp={40} fill={s === "winter" ? "#C9CCCB" : P.hills[0]} />
        </L>
        <L d={1}>
          <path d="M-900,1300 L-900,800 Q960,740 2820,800 L2820,1300Z" fill={s === "winter" ? "#DADCD8" : s === "spring" ? "#7E8B5A" : P.hills[1]} />
          <Castle kind="keep" x={960} y={790} s={0.7} tod={tod} t={t} built={0.55} flags="none" />
          {s === "winter" && <path d="M790,600 Q960,560 1130,600 L1130,620 L790,620Z" fill="#C2A86A" />}
          {s === "winter" && <path d="M770,598 Q960,550 1150,598" stroke="#EDEDE8" strokeWidth={14} fill="none" />}
          {s !== "winter" && Array.from({ length: s === "spring" ? 6 : 3 }).map((_, i) => (
            <Figure key={i} x={s === "spring" ? lerp(-200 + i * 80, 500 + i * 120, clamp(t / 4)) : 400 + i * 300} y={920 + (i % 2) * 20} s={0.8} act={s === "spring" && t < 4 ? "walk" : "hammer"} ph={t * 5 + i} t={t} kit={{ hat: "hood", tool: s === "spring" && t < 4 ? "sack" : "hammer", col: P.fig }} />
          ))}
          {s === "spring" && p.pay && (
            <g>
              <Figure x={1400} y={930} s={0.9} face={-1} act="pay" ph={t} t={t} kit={{ hat: "cap", tool: "coin", cloak: true, col: P.fig }} />
              <rect x={1250} y={880} width={120} height={50} fill={P.fig} />
              <CoinStack x={1310} y={872} n={6} r={14} />
            </g>
          )}
          {s === "winter" && <Birds t={t} n={4} y={500} />}
        </L>
        <L d={1.7}>
          <Tree x={-40} y={1100} s={2.6} t={t} kind={s === "winter" || s === "autumn" ? "bare" : "oak"} col={P.hills[3]} />
          <path d="M-900,1300 L-900,1090 Q-100,1050 400,1100 L400,1300Z" fill={s === "winter" ? "#EEEEE9" : P.hills[3]} />
        </L>
      </Cam>
      {s === "winter" && <Particles t={t} n={160} kind="snow" />}
      {s === "autumn" && <Particles t={t} n={40} kind="ash" col="#A8572A" />}
      {p.label && <LowerThird text={p.label} t={t} a={0.3} />}
    </Stage>
  );
};

// ================================================================== GUARNICIÓN EN LA MURALLA
export const Garrison: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const tod: Tod = p.tod ?? "dusk";
  const P = PAL[tod];
  const roles: string[] = p.roles ?? ["constable"];
  const has = (r: string) => roles.includes(r);
  const wallTop = 520;
  const sh = { L: P.stoneL, D: P.stoneD };
  return (
    <Stage>
      <Cam cam={p.cam ?? "drift"}>
        <L d={0.05}>
          <Sky tod={tod} t={t} />
        </L>
        <L d={0.15}>
          <Clouds t={t} tod={tod} />
          <Hill seed="gr1" base={760} amp={30} fill={P.hills[0]} />
        </L>
        <L d={1}>
          {/* muralla de frente con puerta */}
          <rect x={-600} y={wallTop} width={3200} height={900} fill={sh.L} />
          <rect x={-600} y={wallTop} width={3200} height={900} fill="url(#stones)" />
          {Array.from({ length: 70 }).map((_, i) => <rect key={i} x={-600 + i * 46} y={wallTop - 34} width={28} height={34} fill={sh.L} />)}
          <rect x={780} y={wallTop - 160} width={360} height={1100} fill={sh.D} />
          {Array.from({ length: 8 }).map((_, i) => <rect key={i} x={780 + i * 46} y={wallTop - 194} width={28} height={34} fill={sh.D} />)}
          <path d={`M860,1080 V860 A100,100 0 0 1 1060,860 V1080Z`} fill="#0b0a09" />
          {/* rastrillo / puerta */}
          <g transform={`translate(0 ${has("porter") ? -ramp(t, 0.4, 2.2) * 200 : 0})`}>
            {Array.from({ length: 6 }).map((_, i) => <line key={i} x1={880 + i * 36} y1={780} x2={880 + i * 36} y2={1080} stroke="#3A332A" strokeWidth={8} />)}
            {Array.from({ length: 6 }).map((_, i) => <line key={`h${i}`} x1={860} y1={820 + i * 48} x2={1060} y2={820 + i * 48} stroke="#3A332A" strokeWidth={8} />)}
          </g>
          {has("constable") && <Figure x={700} y={1080} s={1.5} act={p.constableAct ?? "talk"} ph={t * 2} t={t} kit={{ hat: "none", cloak: true, tool: p.constableTool ?? "staff", col: P.fig }} />}
          {has("porter") && <Figure x={1220} y={1080} s={1.4} face={-1} act="crank" ph={t * 3} t={t} kit={{ hat: "hood", col: P.fig }} />}
          {has("watch") && [0, 1].map((i) => (
            <Figure key={i} x={(i ? 1500 : 200) + ((t * 40) % 400) * (i ? -1 : 1)} y={wallTop} s={0.9} face={i ? -1 : 1} act="walk" ph={t * 4 + i} t={t} kit={{ hat: "kettle", tool: tod === "day" ? "spear" : "torch", col: P.fig }} />
          ))}
          {has("servants") && [0, 1].map((i) => (
            <Figure key={i} x={lerp(i ? 1900 : 0, 960, clamp(t / 3))} y={1080} s={1.3} face={i ? -1 : 1} act="carry" ph={t * 4 + i} t={t} kit={{ hat: "veil", tool: i ? "basket" : "sack", col: P.fig }} />
          ))}
          {has("soldiers") && Array.from({ length: p.many ? 10 : 5 }).map((_, i) => (
            <Figure key={i} x={-100 + i * (p.many ? 200 : 380)} y={wallTop} s={0.9} face={i % 2 ? 1 : -1} act={i % 3 === 0 ? "idle" : "guard"} ph={t * 2 + i} t={t} kit={{ hat: "kettle", tool: i % 3 === 0 ? "crossbow" : "spear", col: P.fig }} />
          ))}
          {has("knight") && <Figure x={600} y={wallTop} s={1} act="guard" ph={t} t={t} kit={{ hat: "helm", tool: "spear", cloak: true, col: P.fig }} />}
          {has("beacon") && <Fire t={t} x={1800} y={wallTop - 30} s={1} />}
        </L>
      </Cam>
      {p.days && (
        <div style={{ position: "absolute", right: 130, top: 100, textAlign: "right", opacity: fade(t, 0.3, 0.7, 99, 100) }}>
          <div style={{ fontFamily: "Inter", fontSize: 26, letterSpacing: 8, color: C.vellum2 }}>{p.daysLabel ?? "DAY"}</div>
          <div style={{ fontFamily: "Cormorant", fontSize: 140, color: C.vellum, lineHeight: 1, textShadow: "0 4px 24px #000" }}>{Math.max(1, Math.floor(ramp(t, 0.3, p.daysT ?? 4) * p.days))}</div>
        </div>
      )}
      {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={0.15} />}
    </Stage>
  );
};

// ================================================================== CABALLEROS (tierra, servicio, pago)
export const Knight: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const mode = p.mode ?? "land";
  const P = PAL.day;
  if (mode === "pay" || mode === "refuse") {
    const k = ramp(t, 0.6, 2.2);
    return (
      <Stage bg="#1A140E">
        <Cam cam={p.cam ?? "push"}>
          <L d={0.3}>
            <rect x={-600} y={-400} width={3200} height={1900} fill="#2A2018" />
            <rect x={-600} y={-400} width={3200} height={1900} fill="url(#stones)" opacity={0.4} />
            <circle cx={960} cy={420} r={600} fill="url(#glow)" opacity={0.35} />
          </L>
          <L d={1}>
            <rect x={600} y={760} width={720} height={40} fill="#4A3826" />
            <rect x={640} y={800} width={30} height={200} fill="#3A2A1A" />
            <rect x={1250} y={800} width={30} height={200} fill="#3A2A1A" />
            <Figure x={480} y={1000} s={1.9} act="pay" ph={t} t={t} kit={{ hat: "none", cloak: true, tool: "coin", col: "#0A0806" }} />
            <Figure x={1440} y={1000} s={1.9} face={-1} act={mode === "refuse" ? "talk" : "idle"} ph={t} t={t} kit={{ hat: "none", cloak: true, col: "#0A0806" }} />
            {mode === "pay" && Array.from({ length: 6 }).map((_, i) => {
              const kk = clamp(k * 1.4 - i * 0.08);
              return <Penny key={i} x={lerp(640, 1180 - i * 18, kk)} y={lerp(700, 744 - i * 3, kk) - Math.sin(kk * PI) * 80} r={18} a={kk * 720} />;
            })}
            {mode === "pay" && <CoinStack x={1180} y={756} n={Math.floor(k * 6)} r={18} />}
            {mode === "refuse" && (
              <g>
                <Penny x={720} y={700} r={22} a={t * 120} />
                <path d="M1240,520 l60,60 M1300,520 l-60,60" stroke={C.red} strokeWidth={10} opacity={ramp(t, 1, 1.4)} />
              </g>
            )}
          </L>
        </Cam>
        {p.label && <LowerThird text={p.label} t={t} a={0.3} />}
      </Stage>
    );
  }
  // land / ride
  const plots = 14;
  return (
    <Stage>
      <Cam cam={p.cam ?? "drift"}>
        <L d={0.05}>
          <Sky tod="day" t={t} />
        </L>
        <L d={0.12}>
          <Clouds t={t} tod="day" />
        </L>
        <L d={0.35}>
          <Hill seed="kn1" base={620} amp={40} fill={P.hills[0]} />
          <Castle kind="keep" x={mode === "ride" ? 1500 : 1600} y={610} s={mode === "ride" ? 0.34 : 0.22} tod="day" t={t} />
        </L>
        <L d={0.8}>
          {Array.from({ length: plots }).map((_, i) => {
            const row = Math.floor(i / 7);
            const col = i % 7;
            const x = -300 + col * 380 + row * 120;
            const y = 700 + row * 120;
            const hi = mode === "land" && p.grant && i % 3 === 1 ? ramp(t, 0.8 + i * 0.12, 1.3 + i * 0.12) : 0;
            return (
              <g key={i}>
                <path d={`M${x},${y} L${x + 370},${y - 10} L${x + 400},${y + 112} L${x + 20},${y + 120}Z`} fill={i % 2 ? "#8E9566" : "#A59E6A"} />
                {Array.from({ length: 6 }).map((_, j) => <line key={j} x1={x + 10} y1={y + 16 + j * 17} x2={x + 385} y2={y + 6 + j * 17} stroke="#6E7448" strokeWidth={2} />)}
                {hi > 0 && <path d={`M${x},${y} L${x + 370},${y - 10} L${x + 400},${y + 112} L${x + 20},${y + 120}Z`} fill={C.gold} opacity={0.45 * hi} stroke={C.gold2} strokeWidth={4} />}
              </g>
            );
          })}
        </L>
        <L d={1.2}>
          <Horse x={mode === "ride" ? lerp(-200, 1300, ramp(t, 0, 6, (x) => x)) : ((t * 140) % 2600) - 300} y={1040} s={1.25} ph={t * 7} t={t} rider riderKit={{ hat: "helm", tool: "banner", bannerCol: C.red, cloak: true, col: P.fig }} col={P.fig} />
          {p.lord && <Figure x={1650} y={1050} s={1.5} face={-1} act="point" t={t} kit={{ hat: "none", cloak: true, col: P.fig }} />}
        </L>
      </Cam>
      {p.label && <LowerThird text={p.label} t={t} a={0.3} />}
    </Stage>
  );
};

// ================================================================== SEÑORÍO: campos, molino, mercado, tribunal
export const Manor: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const mode = p.mode ?? "overview";
  const tod: Tod = p.tod ?? "day";
  const P = PAL[tod];
  const fig = P.fig;
  if (mode === "court" || mode === "rents" || mode === "hall" || mode === "quern" || mode === "millin") {
    const items: [string, number][] = p.items ?? [];
    return (
      <Stage bg="#120D09">
        <Cam cam={p.cam ?? "push"}>
          <L d={0.3}>
            <rect x={-600} y={-400} width={3200} height={1900} fill="#2B2119" />
            <rect x={-600} y={-400} width={3200} height={1900} fill="url(#stones)" opacity={0.45} />
            {mode !== "quern" && [300, 1620].map((x) => <path key={x} d={`M${x - 40},700 V420 A40,40 0 0 1 ${x + 40},420 V700Z`} fill="#E3B46A" opacity={0.35} />)}
            <circle cx={960} cy={500} r={700} fill="url(#glow)" opacity={0.28} />
          </L>
          <L d={1}>
            <rect x={-600} y={1000} width={3200} height={400} fill="#1A130E" />
            {mode === "court" && (
              <g>
                <rect x={760} y={700} width={400} height={50} fill="#4A3826" />
                <Figure x={960} y={1000} s={2} act="sit" ph={t} t={t} kit={{ hat: "none", cloak: true, robe: true, col: "#0A0806" }} />
                <Figure x={1180} y={1000} s={1.7} face={-1} act="write" ph={t * 2} t={t} kit={{ hat: "coif", tool: "quill", robe: true, col: "#0A0806" }} />
                {[0, 1].map((i) => <Figure key={i} x={380 + i * 170} y={1000} s={1.7} act={i ? "talk" : "point"} ph={t * 2 + i} t={t} kit={{ hat: "hood", col: "#0A0806" }} />)}
                {p.fine && <Penny x={lerp(560, 900, ramp(t, 0.5, 1.4))} y={lerp(800, 690, ramp(t, 0.5, 1.4))} r={20} a={t * 200} />}
              </g>
            )}
            {mode === "rents" && (
              <g>
                <rect x={1100} y={760} width={420} height={40} fill="#4A3826" />
                <Figure x={1500} y={1000} s={1.8} face={-1} act="write" ph={t * 2} t={t} kit={{ hat: "cap", tool: "quill", robe: true, col: "#0A0806" }} />
                {[0, 1, 2].map((i) => (
                  <Figure key={i} x={lerp(200 + i * 230, 420 + i * 230, clamp(t / 4))} y={1000} s={1.6} act={i === 2 ? "pay" : i === 1 ? "carryF" : "walk"} ph={t * 3 + i} t={t} kit={{ hat: i === 1 ? "veil" : "hood", tool: i === 2 ? "coin" : i === 1 ? "basket" : "scythe", col: "#0A0806" }} />
                ))}
                <CoinStack x={1200} y={756} n={4 + Math.floor(t)} r={16} />
              </g>
            )}
            {mode === "hall" && (
              <g>
                <rect x={660} y={740} width={600} height={40} fill="#4A3826" />
                <Figure x={960} y={1000} s={2} act="sit" ph={t} t={t} kit={{ hat: "none", cloak: true, robe: true, col: "#0A0806" }} />
                {[0, 1, 2, 3].map((i) => (
                  <Figure key={i} x={lerp(-100 - i * 160, 400 - i * 120, clamp(t / 3.5))} y={1000} s={1.5} act="carry" ph={t * 4 + i} t={t} kit={{ hat: "hood", tool: i % 2 ? "sack" : "basket", col: "#0A0806" }} />
                ))}
              </g>
            )}
            {mode === "quern" && (
              <g>
                <ellipse cx={960} cy={900} rx={110} ry={30} fill="#6E6656" />
                <rect x={850} y={870} width={220} height={30} fill="#7E7666" />
                <ellipse cx={960} cy={870} rx={110} ry={30} fill="#8E8676" />
                <line x1={960 + Math.cos(t * 3) * 80} y1={870 + Math.sin(t * 3) * 20} x2={960 + Math.cos(t * 3) * 80} y2={820 + Math.sin(t * 3) * 20} stroke="#3A2A1A" strokeWidth={8} />
                <Figure x={760} y={1000} s={1.7} act={p.seize ? "idle" : "crank"} ph={t * 3} t={t} kit={{ hat: "veil", col: "#0A0806" }} />
                {p.seize && <Figure x={lerp(1800, 1180, ramp(t, 0, 1.6))} y={1000} s={1.8} face={-1} act={t > 1.6 ? "point" : "walk"} ph={t * 4} t={t} kit={{ hat: "cap", tool: "staff", cloak: true, col: "#0A0806" }} />}
              </g>
            )}
            {mode === "millin" && (
              <g>
                <ellipse cx={760} cy={820} rx={200} ry={50} fill="#7E7666" />
                <g transform={`rotate(${t * 40} 760 800)`}><line x1={600} y1={800} x2={920} y2={800} stroke="#5E5646" strokeWidth={8} /></g>
                <ellipse cx={1300} cy={900} rx={70} ry={90} fill="#8A7558" />
                {/* el peaje: una parte del grano pasa al molinero */}
                <path d={`M1300,820 Q${1300 + 200 * ramp(t, 0.6, 1.8)},${700} ${1300 + 330 * ramp(t, 0.6, 1.8)},${880}`} stroke="#D9B98A" strokeWidth={10} strokeDasharray="4 8" fill="none" />
                <ellipse cx={1640} cy={920} rx={44} ry={54} fill="#8A7558" opacity={ramp(t, 1.2, 2)} />
                <Figure x={1780} y={1000} s={1.6} face={-1} act="idle" ph={t} t={t} kit={{ hat: "cap", col: "#0A0806", belly: 6 }} />
                <Figure x={1080} y={1000} s={1.6} act="idle" ph={t} t={t} kit={{ hat: "hood", col: "#0A0806" }} />
              </g>
            )}
          </L>
        </Cam>
        <Particles t={t} n={40} kind="dust" />
        {items.map(([txt, at], i) => (
          <div key={i} style={{ position: "absolute", left: 140 + i * 420, top: 120, opacity: fade(t, at, at + 0.4, 99, 100), fontFamily: "Cormorant", fontStyle: "italic", fontSize: 50, color: C.vellum, textShadow: "0 3px 18px #000", transform: `translateY(${(1 - ramp(t, at, at + 0.6)) * 20}px)` }}>
            {txt}
          </div>
        ))}
        {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={0.25} />}
      </Stage>
    );
  }
  return (
    <Stage>
      <Cam cam={p.cam ?? "drift"}>
        <L d={0.05}>
          <Sky tod={tod} t={t} />
        </L>
        <L d={0.12}>
          <Clouds t={t} tod={tod} />
          <Birds t={t} n={4} y={180} col="#2b2a26" />
        </L>
        <L d={0.35}>
          <Hill seed="mn1" base={600} amp={40} fill={P.hills[0]} />
          {p.castle !== false && <Castle kind="keep" x={p.castleX ?? 1450} y={600} s={p.castleS ?? 0.26} tod={tod} t={t} />}
        </L>
        <L d={0.7}>
          <path d="M-900,1300 L-900,700 Q960,660 2820,700 L2820,1300Z" fill={P.hills[1]} />
          {/* parcelas en franjas */}
          {Array.from({ length: 18 }).map((_, i) => (
            <path key={i} d={`M${-400 + i * 160},710 L${-260 + i * 160},706 L${-200 + i * 190},900 L${-380 + i * 190},904Z`} fill={i % 3 === 0 ? "#B3A56C" : i % 3 === 1 ? "#9A9A62" : "#8A8E5C"} opacity={0.8} />
          ))}
          {(mode === "overview" || mode === "village") && Array.from({ length: mode === "village" ? 14 : 6 }).map((_, i) => <Building key={i} x={200 + i * (mode === "village" ? 120 : 260)} y={760 + (i % 2) * 20} w={70} h={44} col="#4A3A2A" roof="#6E5A3A" />)}
          {p.flows && Array.from({ length: 16 }).map((_, i) => {
            const k = (t * 0.4 + i / 16) % 1;
            const sx = 200 + (i % 8) * 140;
            return <circle key={i} cx={lerp(sx, p.castleX ?? 1450, k)} cy={lerp(770, 560, k) - Math.sin(k * PI) * 60} r={7} fill={C.gold2} opacity={Math.sin(k * PI)} />;
          })}
        </L>
        <L d={1.1}>
          {mode === "demesne" && Array.from({ length: 5 }).map((_, i) => <Figure key={i} x={200 + i * 300} y={1000 + (i % 2) * 20} s={1.1} act="reap" ph={t * 2.5 + i} t={t} kit={{ hat: i % 2 ? "veil" : "hood", tool: "scythe", col: fig }} />)}
          {mode === "demesne" && Array.from({ length: 30 }).map((_, i) => <path key={`g${i}`} d={`M${100 + i * 60},1040 q4,-60 ${8 + Math.sin(t * 2 + i) * 6},-90`} stroke="#C9B06A" strokeWidth={5} fill="none" />)}
          {mode === "plough" && (
            <g>
              <Ox x={lerp(200, 900, ramp(t, 0, 6, (x) => x))} y={1020} s={1.1} ph={t * 2.4} col={fig} />
              <Ox x={lerp(60, 760, ramp(t, 0, 6, (x) => x))} y={1030} s={1.1} ph={t * 2.4 + 1} col={fig} />
              <Figure x={lerp(-160, 540, ramp(t, 0, 6, (x) => x))} y={1040} s={1.2} act="plough" ph={t * 2.4} t={t} kit={{ hat: "hood", col: fig }} />
              <path d={`M-300,1040 L${lerp(-160, 540, ramp(t, 0, 6, (x) => x))},1040`} stroke="#3A2E20" strokeWidth={10} />
            </g>
          )}
          {(mode === "market" || mode === "toll") && (
            <g>
              {Array.from({ length: 5 }).map((_, i) => (
                <g key={i} transform={`translate(${160 + i * 380} 1000)`}>
                  <rect x={-120} y={-110} width={240} height={110} fill={fig} />
                  <path d={`M-150,-110 L150,-110 L130,-170 L-130,-170Z`} fill={i % 2 ? C.red : "#7A6A44"} />
                  {[0, 1, 2].map((j) => <ellipse key={j} cx={-60 + j * 60} cy={-120} rx={22} ry={14} fill={["#6E5E45", "#9A8A5A", "#B87A3A"][j]} />)}
                </g>
              ))}
              {Array.from({ length: 9 }).map((_, i) => {
                const dir = i % 2 ? 1 : -1;
                const x = dir > 0 ? ((i * 240 + t * 50) % 2400) - 200 : 2200 - ((i * 240 + t * 50) % 2400);
                return <Figure key={i} x={x} y={1060 + (i % 3) * 12} s={1.1} face={dir} act={i % 4 === 0 ? "carry" : "walk"} ph={t * 4 + i} t={t} kit={{ hat: (["hood", "veil", "cap"] as const)[i % 3], tool: i % 4 === 0 ? "sack" : undefined, col: fig }} />;
              })}
              {mode === "toll" && (
                <g>
                  <rect x={1500} y={820} width={200} height={220} fill="#2A2018" />
                  <Figure x={1600} y={1040} s={1.3} face={-1} act="pay" ph={t} t={t} kit={{ hat: "cap", tool: "coin", col: fig }} />
                  {Array.from({ length: 4 }).map((_, i) => {
                    const k = ((t * 0.6 + i / 4) % 1);
                    return <Penny key={i} x={lerp(1400, 1600, k)} y={900 - Math.sin(k * PI) * 60} r={12} a={k * 500} />;
                  })}
                </g>
              )}
            </g>
          )}
          {mode === "mill" && (
            <g>
              <rect x={900} y={720} width={420} height={300} fill="#3A2E24" />
              <path d="M880,720 L1110,560 L1340,720Z" fill="#5A4632" />
              <rect x={-900} y={1000} width={3800} height={300} fill="#6E8791" />
              <Water t={t} y={1000} col="#6E8791" hi="#E9F0EE" h={300} />
              <g transform={`translate(860 900) rotate(${t * 50})`}>
                <circle r={150} fill="none" stroke="#2A2018" strokeWidth={14} />
                {Array.from({ length: 12 }).map((_, i) => (
                  <g key={i} transform={`rotate(${i * 30})`}>
                    <line x1={0} y1={0} x2={150} y2={0} stroke="#2A2018" strokeWidth={8} />
                    <rect x={140} y={-22} width={40} height={44} fill="#3A2E24" />
                  </g>
                ))}
              </g>
              {Array.from({ length: 20 }).map((_, i) => <circle key={i} cx={760 + rnd(`ms${i}`) * 200} cy={1010 + ((t * 80 + i * 13) % 40)} r={3} fill="#fff" opacity={0.5} />)}
              {p.queue && [0, 1, 2, 3].map((i) => <Figure key={i} x={1500 + i * 150 - Math.min(t * 15, 60)} y={1000} s={1.1} face={-1} act={i === 0 ? "idle" : "carry"} ph={t * 3 + i} t={t} kit={{ hat: i % 2 ? "veil" : "hood", tool: "sack", col: fig }} />)}
            </g>
          )}
          {(mode === "overview" || mode === "village") && Array.from({ length: 4 }).map((_, i) => <Figure key={i} x={((i * 500 + t * 30) % 2400) - 200} y={1020 + (i % 2) * 20} s={1} act={i % 2 ? "walk" : "carry"} ph={t * 4 + i} t={t} kit={{ hat: "hood", tool: i % 2 ? "staff" : "sack", col: fig }} />)}
          {(mode === "overview" || mode === "demesne") && p.sheep && Array.from({ length: 6 }).map((_, i) => <ellipse key={i} cx={1400 + i * 70 + Math.sin(t + i) * 6} cy={960 + (i % 2) * 20} rx={30} ry={18} fill="#E8E2D0" />)}
        </L>
        <L d={1.7}>
          <path d="M-900,1300 L-900,1090 Q-100,1050 400,1100 L400,1300Z" fill={P.hills[3]} />
          <Tree x={-50} y={1100} s={2.4} t={t} col={P.hills[3]} />
        </L>
      </Cam>
      {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={0.25} />}
    </Stage>
  );
};

// ================================================================== EJÉRCITOS EN MARCHA
export const Armies: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const tod: Tod = p.tod ?? "grey";
  const P = PAL[tod];
  const defeat = p.defeat;
  return (
    <Stage>
      <Cam cam={p.cam ?? "panR"}>
        <L d={0.05}>
          <Sky tod={tod} t={t} />
        </L>
        <L d={0.15}>
          <Clouds t={t} tod={tod} n={10} op={0.6} speed={20} />
        </L>
        <L d={0.4}>
          <Hill seed="ar1" base={650} amp={50} fill={P.hills[0]} />
        </L>
        <L d={0.8}>
          <Hill seed="ar2" base={780} amp={30} fill={P.hills[1]} />
          {Array.from({ length: 30 }).map((_, i) => (
            <Figure key={i} x={((i % 15) * 130 + t * 30) % 2600 - 300 + Math.floor(i / 15) * 60} y={800 + Math.floor(i / 15) * 26} s={0.55} act={defeat ? "idle" : "walk"} ph={t * 5 + i * 0.4} t={t} kit={{ hat: "helm", tool: "spear", col: P.hills[3] }} />
          ))}
        </L>
        <L d={1.2}>
          <path d="M-900,1300 L-900,980 Q960,940 2820,980 L2820,1300Z" fill={P.hills[3]} />
          {Array.from({ length: 6 }).map((_, i) => {
            const fall = defeat ? ramp(t, 0.4 + i * 0.25, 1.2 + i * 0.25) : 0;
            return (
              <g key={i} transform={`rotate(${fall * 70} ${200 + i * 330} 1000)`}>
                <Banner x={200 + i * 330 + (defeat ? 0 : (t * 30) % 330)} y={1000} s={1.2} t={t + i} arms={i % 2 ? "bigod" : "plain"} col={i % 2 ? C.gold : "#3E4A6B"} pole={P.hills[3]} />
              </g>
            );
          })}
          {Array.from({ length: 8 }).map((_, i) => <Horse key={i} x={((i * 300 + t * (defeat ? 20 : 90)) % 2800) - 300} y={1060} s={0.9} face={defeat ? -1 : 1} ph={t * 6 + i} t={t} rider riderKit={{ hat: "helm", tool: "spear", col: P.fig }} col={P.fig} />)}
        </L>
      </Cam>
      {p.rain && <Particles t={t} n={150} kind="rain" />}
      {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={0.3} />}
    </Stage>
  );
};

// ================================================================== REY DICTANDO / PENSANDO
export const King: React.FC<SP> = ({ p }) => {
  const { t } = useT();
  const act = p.act ?? "dictate";
  return (
    <Stage bg="#0E0906">
      <Cam cam={p.cam ?? "push"}>
        <L d={0.2}>
          <rect x={-600} y={-400} width={3200} height={1900} fill={p.tent ? "#2E1E14" : "#22180F"} />
          {p.tent && <path d="M-200,1100 L960,-100 L2120,1100Z" fill="#3A281A" />}
          {!p.tent && <rect x={-600} y={-400} width={3200} height={1900} fill="url(#stones)" opacity={0.35} />}
        </L>
        <L d={1}>
          <circle cx={1060} cy={640} r={520 + 20 * Math.sin(t * 7)} fill="url(#glow)" opacity={0.55} />
          <rect x={720} y={760} width={680} height={40} fill="#4A3220" />
          <rect x={760} y={800} width={30} height={260} fill="#2A1C12" />
          <rect x={1330} y={800} width={30} height={260} fill="#2A1C12" />
          {/* vela */}
          <rect x={1060} y={690} width={16} height={70} fill="#E8DCC0" />
          <path d={`M1068,${684 - Math.sin(t * 9) * 3} q-8,-18 0,-34 q8,16 0,34Z`} fill="#FFD27A" />
          {p.map && <rect x={820} y={746} width={220} height={14} fill={C.vellum2} />}
          {p.map && <path d="M840,752 l40,-3 l30,4 l50,-2 l40,3" stroke={C.inkText} strokeWidth={2} fill="none" />}
          <Figure x={520} y={1060} s={2.3} act={act === "point" ? "point" : act === "think" ? "idle" : "talk"} ph={t * 1.6} t={t} kit={{ hat: "crown", cloak: true, robe: true, col: "#070504" }} />
          {act !== "think" && <Figure x={1520} y={1060} s={2.1} face={-1} act="write" ph={t * 2.5} t={t} kit={{ hat: "coif", tool: "quill", robe: true, col: "#070504" }} />}
          {act !== "think" && <rect x={1320} y={744} width={120} height={16} fill={C.vellum} transform="rotate(-4 1380 752)" />}
        </L>
      </Cam>
      <Particles t={t} n={30} kind="dust" col="#E3B46A" />
      {p.label && <LowerThird text={p.label} sub={p.sub} t={t} a={0.3} />}
    </Stage>
  );
};

// ================================================================== CAMPAMENTO (soldados comiendo)
export const Camp: React.FC<SP> = ({ p }) => <Land p={{ castle: "rochester", tod: "night", cx: 1500, cy: 640, cs: 0.45, tents: true, campfire: true, campfireX: 980, eaters: true, road: false, siege: false, fg: false, cam: p.cam ?? "push", birds: false, ...p }} />;
