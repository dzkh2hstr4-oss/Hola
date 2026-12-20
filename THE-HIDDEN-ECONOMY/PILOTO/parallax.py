#!/usr/bin/env python3
"""Parallax 2.5D: convierte una imagen fija + su mapa de profundidad en un plano
de cámara con volumen (dolly in/out, travelling, push hacia un punto).

    python3 parallax.py img.webp depth.png out.mp4 --dur 6 --move dolly_in --amp 0.035

Movimientos con curva ease-in-out (nunca lineal). Sin dependencias raras:
numpy + Pillow + ffmpeg.
"""
import argparse
import subprocess

import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

W, H, FPS = 1920, 1080, 24


def ease(t):
    return t * t * (3 - 2 * t)


def bilinear(img, x, y):
    h, w = img.shape[:2]
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = x.astype(np.int32), y.astype(np.int32)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    a = img[y0, x0]
    b = img[y0, x0 + 1]
    c = img[y0 + 1, x0]
    d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("img")
    ap.add_argument("depth")
    ap.add_argument("out")
    ap.add_argument("--dur", type=float, default=6)
    ap.add_argument("--move", default="dolly_in",
                    choices=["dolly_in", "dolly_out", "truck_right", "truck_left", "push_to"])
    ap.add_argument("--amp", type=float, default=0.035, help="intensidad del parallax")
    ap.add_argument("--zoom", type=float, default=0.06, help="zoom total (0.06 = 6%%)")
    ap.add_argument("--cx", type=float, default=0.5, help="punto de interés x (0-1) para push_to")
    ap.add_argument("--cy", type=float, default=0.5)
    ap.add_argument("--crop", default="", help="x0,y0,x1,y1 en fracciones para reencuadrar")
    a = ap.parse_args()

    im = Image.open(a.img).convert("RGB")
    dp = Image.open(a.depth).convert("L")
    if a.crop:
        x0, y0, x1, y1 = [float(v) for v in a.crop.split(",")]
        box = (int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height))
        im, dp = im.crop(box), dp.crop(box)
    # base con margen (10 %) para que el movimiento nunca muestre bordes
    BW, BH = int(W * 1.12), int(H * 1.12)
    im = im.resize((BW, BH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    im = ImageEnhance.Contrast(im).enhance(1.03)
    dp = dp.resize((BW, BH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
    src = np.asarray(im, np.float32)
    depth = np.asarray(dp, np.float32) / 255.0  # 1 = cerca

    n = int(round(a.dur * FPS))
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    ox, oy = (BW - W) / 2, (BH - H) / 2

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
         "-crf", "14", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)

    # profundidad muestreada en la rejilla de salida (aprox. warping inverso)
    d_out = bilinear(depth[..., None], gx + ox, gy + oy)[..., 0]
    for i in range(n):
        t = ease(i / max(1, n - 1))
        if a.move == "dolly_in":
            z, px, py, cx, cy = 1 + a.zoom * t, 0, 0, 0.5, 0.5
            par = a.amp * t
        elif a.move == "dolly_out":
            z, px, py, cx, cy = 1 + a.zoom * (1 - t), 0, 0, 0.5, 0.5
            par = a.amp * (1 - t)
        elif a.move == "push_to":
            z, px, py, cx, cy = 1 + a.zoom * t, 0, 0, a.cx, a.cy
            par = a.amp * t
        else:
            s = 1 if a.move == "truck_right" else -1
            z, cx, cy = 1 + a.zoom * 0.5, 0.5, 0.5
            px, py, par = s * (t - 0.5), 0, 0
        # zoom alrededor del punto de interés (en coords de salida)
        fx, fy = cx * W, cy * H
        sx = fx + (gx - fx) / z
        sy = fy + (gy - fy) / z
        if a.move in ("truck_right", "truck_left"):
            # travelling: lo cercano se desplaza más que lo lejano
            shift = px * W * (0.02 + a.amp * d_out)
            sx = sx + shift
        else:
            # dolly: lo cercano crece más rápido que el fondo
            k = par * (d_out - 0.35)
            sx = sx + (sx - fx) * (-k)
            sy = sy + (sy - fy) * (-k)
        frame = bilinear(src, sx + ox, sy + oy)
        ff.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    ff.wait()
    print("ok", a.out, n, "frames")


if __name__ == "__main__":
    main()
