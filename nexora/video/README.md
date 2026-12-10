# NEXORA AI — vídeo promocional (Remotion)

Vídeo vertical 1080×1920, 25 s, 30 fps, en español (`NexoraPromoES`) e inglés (`NexoraPromoEN`). Usa los colores, las fuentes y el logo de la marca. Los números del dashboard están marcados como datos de ejemplo ficticios.

```bash
npm install
npm run studio   # vista previa editable en el navegador
npm run render   # genera out/nexora-promo-es.mp4 y out/nexora-promo-en.mp4
```

Los textos están en `src/copy.ts` y las escenas en `src/Promo.tsx`. Para la música, añade un sonido de la biblioteca de TikTok/Instagram al publicar.
Licencia de Remotion: gratuita para particulares y empresas de hasta 3 personas (https://www.remotion.dev/docs/license).

## 10 vídeos cortos + voz, música y efectos

- Guiones: `content/videos.json` (10 vídeos `v01`…`v10` y los textos de voz del promo en `promos`).
- Audio: `python3 tools/make_audio.py --model kokoro.onnx --voices voices.bin` genera la voz (Kokoro TTS, local y gratuito; modelos en https://github.com/thewh1teagle/kokoro-onnx), una música original distinta para cada vídeo y los efectos de sonido (`public/sfx`). Escribe `public/gen/manifest.json` con la duración de cada escena.
- Render: `npx remotion render v01-visto out/shorts/v01-visto.mp4` (o el id de cualquier vídeo). Después se normaliza el volumen a -14 LUFS con `ffmpeg -af loudnorm=I=-14:TP=-1.5`.
