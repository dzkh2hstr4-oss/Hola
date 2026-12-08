import os, soundfile as sf
from huggingface_hub import hf_hub_download
from f5_tts.api import F5TTS
from f5_tts.infer.utils_infer import preprocess_ref_audio_text, transcribe
d = "/tmp/claude-0/s/062106279584/scratchpad"; out = f"{d}/tren/final"; os.makedirs(out, exist_ok=True)
REF_TEXT = "Tu poste enseña los votos. El cuatro votó por ti, cada hora. Su trato era mentira, solo que no sabía la regla. ¿O es lo que la torre quiere que creas? Son las cinco cincuenta y seis."
tts = F5TTS(model="F5TTS_Base", ckpt_file=hf_hub_download("jpgallegoar/F5-Spanish", "model_1250000.safetensors"), vocab_file=hf_hub_download("jpgallegoar/F5-Spanish", "vocab.txt"), device="cpu")
ref_path, ref_text = preprocess_ref_audio_text(f"{d}/ref.wav", REF_TEXT)
a, sr = sf.read(ref_path); rl = len(a)/sr
JOBS = [("quehaces","¿Qué haces?",1.15,(23,7,41)),("laA","La A: subes al tren,",1.95,(23,7)),
        ("ytu","Y tú no la has abierto.",1.75,(7,41)),("ylleva","Y lleva toda la noche esperando.",2.3,(7,41)),
        ("llueve","Llueve.",0.95,(23,41))]
for name, text, dur, seeds in JOBS:
    for sd in seeds:
        f = f"{out}/{name}_{sd}.wav"
        tts.infer(ref_file=ref_path, ref_text=ref_text, gen_text=text, file_wave=f, seed=sd, nfe_step=32, fix_duration=rl+dur)
        print(name, sd, "->", transcribe(f, language="es"), flush=True)
print("ALLDONE", flush=True)
