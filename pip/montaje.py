"""Etalonaje, resplandor de Pip, grano y montaje final a 1080x1920.
Uso: python montaje.py CARPETA_PNG audio.wav salida.mp4"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageFilter
from multiprocessing import Pool
src, wav, out = sys.argv[1:4]; W, H = 1080, 1920
yy, xx = np.mgrid[0:H, 0:W]; VIG = 1 - .34 * np.clip(np.hypot((xx - W / 2) / W * 1.25, (yy - H / 2) / H * 1.35) - .25, 0, 1)[..., None] ** 1.3
def grade(p):
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 2))
    a = np.asarray(im).astype('f') / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip((r - np.maximum(g, b) - .16) / .22, 0, 1)[..., None]  # solo lo coral
    lum = a @ np.array([.3, .59, .11], 'f'); lum = lum[..., None]
    a = lum + (a - lum) * (1.14 + .16 * k); a[..., 2] += .03 * k[..., 0]
    a = np.clip(a, 0, 1); a = a * .55 + .45 * (a * a * (3 - 2 * a))                 # contraste suave
    a = a * 1.05 * (1 + np.array([.035, .0, -.035], 'f') * (lum - .35) * 2)       # luces cálidas, sombras frías
    glow = np.asarray(Image.fromarray((np.clip(a * k, 0, 1) * 255).astype('u1')).resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(11)).resize((W, H), Image.BICUBIC)).astype('f') / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - .55 * glow); a *= VIG
    R = np.random.default_rng(int(os.path.basename(p)[:4])); a += np.asarray(Image.fromarray((R.normal(128, 26, (H // 2, W // 2))).clip(0, 255).astype('u1')).resize((W, H), Image.BICUBIC)).astype('f')[..., None] / 255 * .05 - .0251
    return (np.clip(a, 0, 1) * 255).astype('u1').tobytes()
if __name__ == '__main__':
    fs = [os.path.join(src, f) for f in sorted(os.listdir(src)) if f.endswith('.png')]; fps = float(os.environ.get('FPS', 12))
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', wav, '-vf', 'fps=24,format=yuv420p', '-c:v', 'libx264', '-crf', os.environ.get('CRF', '17'), '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with Pool(4) as po:
        for b in po.imap(grade, fs, 4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print(len(fs), 'fotogramas ->', out)
