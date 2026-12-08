import sys, os
from huggingface_hub import hf_hub_download
from f5_tts.api import F5TTS
d = "/tmp/claude-0/s/062106279584/scratchpad"
ckpt = hf_hub_download("jpgallegoar/F5-Spanish", "model_1250000.safetensors")
vocab = hf_hub_download("jpgallegoar/F5-Spanish", "vocab.txt")
tts = F5TTS(model="F5TTS_Base", ckpt_file=ckpt, vocab_file=vocab, device="cpu")
ref_text = tts.transcribe(f"{d}/ref.wav", language="es")
print("REF:", ref_text, flush=True)
gen = sys.argv[1]
for seed in (11, 23):
    tts.infer(ref_file=f"{d}/ref.wav", ref_text=ref_text, gen_text=gen, file_wave=f"{d}/out_{seed}.wav", seed=seed, nfe_step=32, speed=0.95)
    print("done", seed, flush=True)
