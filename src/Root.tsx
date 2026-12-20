import { Composition } from "remotion";
import { Anuncio, ANUNCIO_DURATION } from "./Anuncio/Anuncio";
import { QP_DURATION, QuePrefieres } from "./QuePrefieres/QuePrefieres";
import { defaultReelProps, Reel, ReelProps } from "./Reel/Reel";
import { defaultReel2Props, Reel2, Reel2Props, reel2Duration } from "./Reel2/Reel2";
import { DURATION, FPS, H, W } from "./Lumora/common";
import { Video1 } from "./Lumora/Video1";
import { Video2 } from "./Lumora/Video2";
import { HiddenEconomyPilot, PILOT_DURATION, PILOT_FPS } from "./HiddenEconomy/Pilot";
import { HiddenEconomyEP01Thumb } from "./HiddenEconomy/doc/Thumbnail";
import { HiddenEconomyEP01, DOC_DURATION, DOC_FPS } from "./HiddenEconomy/doc/Documentary";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Reel2"
        component={Reel2}
        durationInFrames={200}
        fps={FPS}
        width={W}
        height={H}
        defaultProps={defaultReel2Props}
        calculateMetadata={({ props }: { props: Reel2Props }) => ({ durationInFrames: reel2Duration(props.beats) })}
      />
      <Composition
        id="Reel"
        component={Reel}
        durationInFrames={300}
        fps={FPS}
        width={W}
        height={H}
        defaultProps={defaultReelProps}
        calculateMetadata={({ props }: { props: ReelProps }) => ({
          durationInFrames: props.scenes.length ? props.scenes[props.scenes.length - 1].to : 300,
        })}
      />
      <Composition
        id="Que-Prefieres"
        component={QuePrefieres}
        durationInFrames={QP_DURATION}
        fps={FPS}
        width={W}
        height={H}
      />
      <Composition
        id="Anuncio-Navidad"
        component={Anuncio}
        durationInFrames={ANUNCIO_DURATION}
        fps={FPS}
        width={W}
        height={H}
      />
      <Composition
        id="Video1-CambiaTuCuarto"
        component={Video1}
        durationInFrames={DURATION}
        fps={FPS}
        width={W}
        height={H}
      />
      <Composition id="HiddenEconomy-EP01-Thumb" component={HiddenEconomyEP01Thumb} durationInFrames={1} fps={24} width={1920} height={1080} />
      <Composition
        id="Video2-RegaloNavidad"
        component={Video2}
        durationInFrames={DURATION}
        fps={FPS}
        width={W}
        height={H}
      />
      <Composition
        id="HiddenEconomy-EP01-Full"
        component={HiddenEconomyEP01}
        durationInFrames={DOC_DURATION}
        fps={DOC_FPS}
        width={1920}
        height={1080}
      />
      <Composition
        id="HiddenEconomy-Pilot-EP01"
        component={HiddenEconomyPilot}
        durationInFrames={PILOT_DURATION}
        fps={PILOT_FPS}
        width={1920}
        height={1080}
      />
    </>
  );
};
