import os, soundfile as sf
from huggingface_hub import hf_hub_download
from f5_tts.api import F5TTS
from f5_tts.infer.utils_infer import preprocess_ref_audio_text, transcribe
d = "/tmp/claude-0/s/062106279584/scratchpad"; out = f"{d}/tren/pieces"; os.makedirs(out, exist_ok=True)
REF_TEXT = "Tu poste enseña los votos. El cuatro votó por ti, cada hora. Su trato era mentira, solo que no sabía la regla. ¿O es lo que la torre quiere que creas? Son las cinco cincuenta y seis."
tts = F5TTS(model="F5TTS_Base", ckpt_file=hf_hub_download("jpgallegoar/F5-Spanish", "model_1250000.safetensors"), vocab_file=hf_hub_download("jpgallegoar/F5-Spanish", "vocab.txt"), device="cpu")
ref_path, ref_text = preprocess_ref_audio_text(f"{d}/ref.wav", REF_TEXT)
a, sr = sf.read(ref_path); rl = len(a)/sr
P = [("regla","Solo hay una regla.",1.5),("tres16","Tres y dieciséis. Llueve.",2.2),("carretera","En la carretera de la montaña hay un coche parado con los faros encendidos.",4.3),
     ("todas","Todas.",0.8),("otra","Y otra.",0.75),("baja","Baja.",0.75),("quehaces","¿Qué haces?",0.9)]
for name, text, dur in P:
    f = f"{out}/{name}.wav"
    tts.infer(ref_file=ref_path, ref_text=ref_text, gen_text=text, file_wave=f, seed=7, nfe_step=32, fix_duration=rl+dur)
    print(name, "->", transcribe(f, language="es"), flush=True)
print("ALLDONE", flush=True)
