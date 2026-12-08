# Voz clonada (narrador)

- `referencia.wav`: 11,45 s de la voz original (24 kHz, mono).
- Texto de la referencia: "Tu poste enseña los votos. El 4 votó por ti, cada hora. Su trato era mentira, solo que no sabía la regla. ¿O es lo que la torre quiere que creas? Son las 5.56."
- Modelo: F5-TTS en español (`jpgallegoar/F5-Spanish`, `model_1250000.safetensors`, arquitectura `F5TTS_Base`), `nfe_step=32`, `speed=0.95`, semilla 23.

## Reinstalar (CPU)
    python3 -m venv venv && venv/bin/pip install torch torchaudio f5-tts
    export HF_HUB_DISABLE_XET=1   # las descargas por xet fallan en este entorno

## Cambiar la voz de un vídeo
1. Separar la voz original de la música/efectos (demucs).
2. Transcribir con tiempos por frase (whisper, `scripts/words.py`).
3. Regenerar cada frase con esta voz y ajustarla a la duración del tramo original.
4. Mezclar la voz nueva con la música/efectos y volver a montar el vídeo.
