import { loadFont } from "@remotion/fonts";
import { AbsoluteFill, Audio, interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import captions from "./captions.json";

// The 3D picture is rendered by blender/el-like (see its README); this
// composition adds the word-by-word captions and the final audio mix.
export const EL_LIKE_FPS = 24;
export const EL_LIKE_DURATION = 2849;

loadFont({ family: "Montserrat Black", url: staticFile("fonts/montserrat-900.woff2"), weight: "900" });

type Caption = { text: string; from: number; to: number; hot: boolean; speaker: string };

const COLORS: Record<string, string> = { M: "#D9A6FF", K: "#9CCBFF", E: "#FFC2D6", C: "#FFB199", P: "#FFF3DC", N: "#FFF3DC" };

const Word: React.FC<{ c: Caption }> = ({ c }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = frame - c.from * fps;
  const pop = spring({ frame: local + 1, fps, config: { damping: 13, stiffness: 260, mass: 0.5 } });
  const scale = interpolate(pop, [0, 1], [0.72, c.hot ? 1.12 : 1]);
  const size = Math.min(118, 900 / (c.text.length * 0.7));
  // SVG text, because CSS text strokes ignore round joins and spike on accents.
  return (
    <svg width={1080} height={320} style={{ position: "absolute", top: 1170, overflow: "visible" }}>
      <g transform={`translate(540 160) rotate(${c.hot ? -2.5 : 0}) scale(${scale})`}>
        {[9, 0].map((dy) => (
          <text
            key={dy}
            y={dy}
            textAnchor="middle"
            dominantBaseline="central"
            fontFamily="Montserrat Black"
            fontWeight={900}
            fontSize={size}
            fill={dy ? "#1B1A33" : c.hot ? "#FFD23F" : COLORS[c.speaker]}
            stroke="#1B1A33"
            strokeWidth={28}
            strokeLinejoin="round"
            paintOrder="stroke fill"
          >
            {c.text}
          </text>
        ))}
      </g>
    </svg>
  );
};

export const ElLike: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = (frame + 0.5) / fps;
  const active = (captions as Caption[]).find((c) => t >= c.from && t < c.to);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <OffthreadVideo src={staticFile("el-like/base.mp4")} muted />
      {active ? <Word key={active.from} c={active} /> : null}
      <Audio src={staticFile("el-like/mix.wav")} />
    </AbsoluteFill>
  );
};
