import os, json, soundfile as sf
from huggingface_hub import hf_hub_download
from f5_tts.api import F5TTS
from f5_tts.infer.utils_infer import preprocess_ref_audio_text
from transformers import pipeline
d = "/tmp/claude-0/s/062106279584/scratchpad"; out = f"{d}/tren/final"
REF_TEXT = "Tu poste enseña los votos. El cuatro votó por ti, cada hora. Su trato era mentira, solo que no sabía la regla. ¿O es lo que la torre quiere que creas? Son las cinco cincuenta y seis."
tts = F5TTS(model="F5TTS_Base", ckpt_file=hf_hub_download("jpgallegoar/F5-Spanish", "model_1250000.safetensors"), vocab_file=hf_hub_download("jpgallegoar/F5-Spanish", "vocab.txt"), device="cpu")
asr = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device="cpu")
ref_path, ref_text = preprocess_ref_audio_text(f"{d}/ref.wav", REF_TEXT)
JOBS = [("ctx_quehaces", "Esperándote. Entonces, ¿qué haces?", 3.0), ("ctx_ytu", "Está abierta. Y tú no la has abierto.", 3.1)]
for name, text, dur in JOBS:
    for sd in (7, 23):
        f = f"{out}/{name}_{sd}.wav"
        a, sr = sf.read(ref_path); rl = len(a)/sr
        tts.infer(ref_file=ref_path, ref_text=ref_text, gen_text=text, file_wave=f, seed=sd, nfe_step=32, fix_duration=rl+dur)
        r = asr(f, return_timestamps="word", generate_kwargs={"language": "es"})
        w = [(c["text"].strip(), c["timestamp"]) for c in r["chunks"]]
        json.dump(w, open(f + ".json", "w"), ensure_ascii=False)
        print(name, sd, "->", w, flush=True)
print("ALLDONE", flush=True)
