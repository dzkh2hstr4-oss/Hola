import os, soundfile as sf
from huggingface_hub import hf_hub_download
from f5_tts.api import F5TTS
from f5_tts.infer.utils_infer import preprocess_ref_audio_text, transcribe
d = "/tmp/claude-0/s/062106279584/scratchpad"; out = f"{d}/tren/relax"; os.makedirs(out, exist_ok=True)
REF_TEXT = "Tu poste enseña los votos. El cuatro votó por ti, cada hora. Su trato era mentira, solo que no sabía la regla. ¿O es lo que la torre quiere que creas? Son las cinco cincuenta y seis."
tts = F5TTS(model="F5TTS_Base", ckpt_file=hf_hub_download("jpgallegoar/F5-Spanish", "model_1250000.safetensors"), vocab_file=hf_hub_download("jpgallegoar/F5-Spanish", "vocab.txt"), device="cpu")
ref_path, ref_text = preprocess_ref_audio_text(f"{d}/ref.wav", REF_TEXT)
a, sr = sf.read(ref_path); rl = len(a)/sr
rb = len(REF_TEXT.encode())
L = [l.split("\t") for l in open(f"{d}/tren/segs.tsv", encoding="utf-8").read().splitlines()]
over = {25: "¿Qué haces? La A: subes al tren,", 26: "o la B: entras en la fábrica."}
for i in (9, 12, 15, 17, 22, 24, 25, 26):
    s, e, t = L[i]; t = over.get(i, t)
    nxt = float(L[i+1][0]) if i+1 < len(L) else 110.3
    natural = 11.45 / rb * len(t.encode())
    dur = min(nxt - float(s) - 0.12, natural * 1.10)
    f = f"{out}/{i:02d}.wav"
    tts.infer(ref_file=ref_path, ref_text=ref_text, gen_text=t, file_wave=f, seed=23, nfe_step=32, fix_duration=rl + dur)
    print(i, f"dur={dur:.2f}", "->", transcribe(f, language="es"), flush=True)
print("ALLDONE", flush=True)
