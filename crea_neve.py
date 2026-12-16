#!/usr/bin/env python3
"""Nevicata leggera sopra un video finito (quiz di Natale). Non tocca l'audio né l'originale.
  python crea_neve.py ingresso.mp4 uscita.mp4 [--fino SECONDI] [--prova INIZIO DURATA]
La neve si ferma a --fino (schermata finale con i riquadri di YouTube)."""
import argparse, math, os, random, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS, SEC = 960, 540, 30, 12          # ciclo perfetto di 12 s, ingrandito a 1920x1080
ap = argparse.ArgumentParser()
ap.add_argument("ingresso"); ap.add_argument("uscita"); ap.add_argument("--fino", type=float, default=1e9)
ap.add_argument("--prova", nargs=2)
a = ap.parse_args()
rnd = random.Random(7); N = FPS * SEC
fiocchi = [(rnd.random() * W, rnd.random() * (H + 20), rnd.choice([1, 1, 2]) , rnd.uniform(1.0, 3.2),
            rnd.uniform(5, 18), rnd.randint(1, 3), rnd.random() * 6.28, rnd.randint(110, 210)) for _ in range(75)]
neve = os.path.join(tempfile.gettempdir(), "neve-quiz.mp4")
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", neve], stdin=subprocess.PIPE)
for i in range(N):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); t = i / N
    for x, y, giri, r, amp, osc, f, luce in fiocchi:
        yy = (y + giri * t * (H + 20)) % (H + 20) - 10; xx = x + amp * math.sin(6.2832 * osc * t + f)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=luce)
    p.stdin.write(im.filter(ImageFilter.GaussianBlur(0.7)).tobytes())
p.stdin.close(); p.wait()
taglio = ["-ss", a.prova[0], "-t", a.prova[1]] if a.prova else []
subprocess.run(["ffmpeg", "-v", "error", "-y", *taglio, "-i", a.ingresso, "-stream_loop", "-1", "-i", neve, "-filter_complex",
    "[1]scale=1920:1080,format=gray[m];color=white:s=1920x1080:r=30[b];[b][m]alphamerge[n];"
    f"[0][n]overlay=shortest=1:enable='lt(t,{a.fino})'[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "fast",
    "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", a.uscita], check=True)
