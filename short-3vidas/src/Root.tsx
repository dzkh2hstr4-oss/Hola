import {Composition} from 'remotion';
import {Corriente} from './Corriente';
export const FPS = 30;
export const Root = () => (
  <Composition id="Corriente" component={Corriente} durationInFrames={Math.round(41.4 * FPS)} fps={FPS} width={1080} height={1920} />
);
