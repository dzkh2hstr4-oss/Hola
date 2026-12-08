import sys, torch, soundfile as sf
import types; _s = types.ModuleType("spaces"); _s.GPU = lambda f=None, **k: f if f else (lambda g: g); sys.modules["spaces"] = _s
sys.path.insert(0, "/tmp/claude-0/s/062106279584/seedvc")
from seed_vc_wrapper import SeedVCWrapper
src, ref, out, steps = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
vc = SeedVCWrapper(device=torch.device("cpu"))
audio = vc.convert_voice(src, ref, diffusion_steps=steps, length_adjust=1.0, inference_cfg_rate=0.7, f0_condition=False, stream_output=True)
import numpy as np
full=None
for _mp3, fa in audio:
    if fa is not None: full=fa
if isinstance(full, tuple): full=full[1]
full=np.asarray(full).squeeze()
sf.write(out, full, 22050); print("VCDONE", out, len(full)/22050, flush=True)
