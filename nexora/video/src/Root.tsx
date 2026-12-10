import React from 'react';
import { Composition } from 'remotion';
import './theme';
import { Promo, TOTAL } from './Promo';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="NexoraPromoES" component={Promo} durationInFrames={TOTAL} fps={30} width={1080} height={1920} defaultProps={{ lang: 'es' as const }} />
    <Composition id="NexoraPromoEN" component={Promo} durationInFrames={TOTAL} fps={30} width={1080} height={1920} defaultProps={{ lang: 'en' as const }} />
  </>
);
