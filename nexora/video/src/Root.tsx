import React from 'react';
import { Composition } from 'remotion';
import './theme';
import { Promo, promoMeta } from './Promo';
import { SHORTS, Short } from './Shorts';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="NexoraPromoES" component={Promo} durationInFrames={promoMeta('es').total} fps={30} width={1080} height={1920} defaultProps={{ lang: 'es' as const }} />
    <Composition id="NexoraPromoEN" component={Promo} durationInFrames={promoMeta('en').total} fps={30} width={1080} height={1920} defaultProps={{ lang: 'en' as const }} />
    {SHORTS.map((s: { id: string; total: number }) => (
      <Composition key={s.id} id={s.id} component={Short} durationInFrames={s.total} fps={30} width={1080} height={1920} defaultProps={{ id: s.id }} />
    ))}
  </>
);
