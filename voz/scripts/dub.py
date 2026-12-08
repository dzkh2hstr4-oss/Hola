import sys, os, soundfile as sf
from huggingface_hub import hf_hub_download
from f5_tts.api import F5TTS
from f5_tts.infer.utils_infer import preprocess_ref_audio_text
d = "/tmp/claude-0/s/062106279584/scratchpad"; out = f"{d}/tren/gen"; os.makedirs(out, exist_ok=True)
REF_TEXT = "Tu poste enseña los votos. El cuatro votó por ti, cada hora. Su trato era mentira, solo que no sabía la regla. ¿O es lo que la torre quiere que creas? Son las cinco cincuenta y seis."
ckpt = hf_hub_download("jpgallegoar/F5-Spanish", "model_1250000.safetensors")
vocab = hf_hub_download("jpgallegoar/F5-Spanish", "vocab.txt")
tts = F5TTS(model="F5TTS_Base", ckpt_file=ckpt, vocab_file=vocab, device="cpu")
ref_path, ref_text = preprocess_ref_audio_text(f"{d}/ref.wav", REF_TEXT)
a, sr = sf.read(ref_path); ref_len = len(a)/sr
print("ref_len", ref_len, flush=True)
for i, line in enumerate(open(f"{d}/tren/segs.tsv", encoding="utf-8")):
    s, e, text = line.rstrip("\n").split("\t")
    target = float(e) - float(s)
    f = f"{out}/{i:02d}.wav"
    if os.path.exists(f): continue
    tts.infer(ref_file=ref_path, ref_text=ref_text, gen_text=text, file_wave=f, seed=23, nfe_step=32, fix_duration=ref_len + target)
    g, gsr = sf.read(f); print(i, round(target,2), round(len(g)/gsr,2), text, flush=True)
print("ALLDONE", flush=True)
