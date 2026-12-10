import { continueRender, delayRender, staticFile } from 'remotion';

export const C = {
  navy: '#111827',
  deep: '#0B1020',
  violet: '#6366F1',
  cyan: '#22D3EE',
  lavender: '#A5B4FC',
  white: '#F8FAFC',
  muted: '#94A3B8',
  red: '#F87171',
  green: '#34D399',
  amber: '#FBBF24',
};

export const GRAD = `linear-gradient(120deg, ${C.violet}, ${C.cyan})`;
export const HEAD = '"Space Grotesk", system-ui, sans-serif';
export const BODY = 'Inter, system-ui, sans-serif';

// Load the self-hosted brand fonts (same files as the website) before the first frame renders.
const handle = delayRender('fonts');
Promise.all([
  new FontFace('Space Grotesk', `url(${staticFile('fonts/space-grotesk.woff2')})`, { weight: '300 700' }).load(),
  new FontFace('Inter', `url(${staticFile('fonts/inter.woff2')})`, { weight: '100 900' }).load(),
])
  .then((fonts) => {
    fonts.forEach((f) => document.fonts.add(f));
    continueRender(handle);
  })
  .catch(() => continueRender(handle));
