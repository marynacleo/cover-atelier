"""Builds a synthetic placeholder portrait (an abstract silhouette, no real person)
and composes the demo covers from it.

python demo/make_demo.py --font fonts/Jost.ttf
"""
import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def silhouette(path):
    W, H = 1536, 1024
    im = Image.new("RGB", (W, H))
    px = im.load()
    assert px is not None
    for y in range(H):
        for x in range(W):
            t = x / W
            px[x, y] = (int(238 - 40 * t), int(226 - 50 * t), int(214 - 55 * t))
    d = ImageDraw.Draw(im)
    d.ellipse((760, 90, 1160, 480), fill=(150, 120, 110))
    d.ellipse((620, 520, 1300, 1280), fill=(110, 80, 96))
    d.rounded_rectangle((900, 420, 1020, 560), 40, fill=(150, 120, 110))
    im = im.filter(ImageFilter.GaussianBlur(3))
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    o = ap.parse_args()
    out = ROOT / "out" / "demo"
    out.mkdir(parents=True, exist_ok=True)
    portrait = out / "portrait-synthetic.png"
    silhouette(portrait)
    subprocess.run([sys.executable, "-m", "cover_atelier.compose", "--portrait", str(portrait),
                    "--spec", str(ROOT / "specs" / "example.json"), "--out", str(out),
                    "--name", "demo", "--font", o.font], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "-m", "cover_atelier.check", str(out),
                    "--spec", str(ROOT / "specs" / "example.json")], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
