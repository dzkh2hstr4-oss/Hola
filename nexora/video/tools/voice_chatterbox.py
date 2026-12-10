"""Natural voice-overs with Chatterbox Multilingual (MIT licence), best-of-N checked by Whisper.

Run in a Python 3.11 env with `chatterbox-tts faster-whisper soundfile "setuptools<81"` installed:
  HF_HUB_DISABLE_XET=1 python tools/voice_chatterbox.py [--only v01-visto] [--takes 3]
Writes public/gen/<id>/sNN.wav (then run make_audio.py --skip-tts to rebuild timings and music).
"""
import argparse, difflib, json, os, re, unicodedata
import numpy as np
import soundfile as sf
import torch

ROOT = os.path.join(os.path.dirname(__file__), '..')
REF = os.path.join(os.path.dirname(__file__), 'voice_ref_es.wav')


def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]+', ' ', s).split()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only')
    ap.add_argument('--takes', type=int, default=3)
    ap.add_argument('--lines', help='comma list of id:scene to redo, e.g. v01-visto:5,NexoraPromoES:2')
    args = ap.parse_args()
    torch.set_num_threads(os.cpu_count() or 4)

    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    from faster_whisper import WhisperModel
    tts = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
    asr = WhisperModel('small', compute_type='int8')
    cfg = json.load(open(os.path.join(ROOT, 'content/videos.json'), encoding='utf-8'))

    jobs = []
    for v in cfg['videos']:
        for i, s in enumerate(v['scenes']):
            jobs.append((v['id'], i, s.get('tts', s['say']), 'es'))
    for pid, pv in cfg.get('promos', {}).items():
        lang = 'es' if pv['lang'].startswith('es') else 'en'
        for i, l in enumerate(pv['lines']):
            jobs.append((pid, i, l.get('tts', l['say']), lang))

    report = []
    for vid, i, text, lang in jobs:
        if args.only and vid != args.only:
            continue
        if args.lines and f'{vid}:{i}' not in args.lines.split(','):
            continue
        target = norm(text)
        best = (-1.0, None, '')
        for take in range(args.takes):
            torch.manual_seed(1000 * i + take)
            wav = tts.generate(text, language_id=lang, audio_prompt_path=REF, exaggeration=0.5, cfg_weight=0.5, temperature=0.7)
            a = wav.squeeze(0).numpy().astype(np.float32)
            # Whisper wants 16 kHz mono
            idx = np.linspace(0, len(a) - 1, int(len(a) * 16000 / tts.sr)).astype(int)
            segs, _ = asr.transcribe(a[idx], language=lang)
            heard = ' '.join(s.text for s in segs)
            score = difflib.SequenceMatcher(None, target, norm(heard)).ratio()
            if score > best[0]:
                best = (score, a, heard)
            if score >= 0.95:
                break
        score, a, heard = best
        nz = np.where(np.abs(a) > 0.01)[0]
        if len(nz):
            a = a[max(0, nz[0] - int(0.03 * tts.sr)): nz[-1] + int(0.1 * tts.sr)]
        a = a / max(1e-6, np.abs(a).max()) * 0.92
        d = os.path.join(ROOT, 'public/gen', vid)
        os.makedirs(d, exist_ok=True)
        sf.write(os.path.join(d, f's{i:02d}.wav'), a, tts.sr)
        report.append({'id': vid, 'scene': i, 'score': round(score, 3), 'text': text, 'heard': heard})
        print(f'{vid} s{i:02d} {score:.2f} | {heard}', flush=True)
    rp = os.path.join(ROOT, 'public/gen/voice_report.json')
    if args.lines and os.path.exists(rp):
        old = {(r['id'], r['scene']): r for r in json.load(open(rp, encoding='utf-8'))}
        for r in report:
            old[(r['id'], r['scene'])] = r
        report = list(old.values())
    json.dump(report, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
