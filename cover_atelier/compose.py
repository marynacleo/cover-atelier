"""Lay text and an optional logo over a portrait: 16:9 (1280x720 JPEG) and 9:16 (1080x1920).

python -m cover_atelier.compose --portrait p.png --spec specs/example.json --out out --name ep01
       --font fonts/Jost.ttf [--logo logo.png]

The palette lives in the spec, so every episode can use its own colours.
The 9:16 text and logo stay inside y 270-1440, the Reels safe zone.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Maker:
    def __init__(self, font_path, logo_path=None):
        self.font_path = str(font_path)
        self.logo = Image.open(logo_path).convert("RGBA") if logo_path else None

    def font(self, size):
        f = ImageFont.truetype(self.font_path, size)
        try:
            f.set_variation_by_name("Black")
        except Exception:
            pass
        return f

    def fit(self, lines, size, maxw):
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        while size > 40 and max(d.textlength(l, font=self.font(size)) for l in lines) > maxw:
            size -= 4
        return size

    def logo_at(self, w):
        return self.logo.resize((w, int(self.logo.height * w / self.logo.width)), Image.LANCZOS)


def gradient(w, h, rgb, side, a0=235):
    g = Image.new("RGBA", (w, h), rgb + (0,))
    px = g.load()
    for x in range(w):
        for y in range(h):
            t = (1 - x / w) if side == "left" else (y / h)
            px[x, y] = rgb + (int(a0 * max(0, min(1, t)) ** 1.4),)
    return g


def draw_lines(mk, img, lines, accent, pal, x, y, size, anchor="l"):
    d = ImageDraw.Draw(img)
    f = mk.font(size)
    lh = int(size * 1.08)
    for i, ln in enumerate(lines):
        parts = [(w, hexrgb(pal["accent"]) if accent and accent in w else hexrgb(pal["text"]))
                 for w in ln.split(" ")]
        total = sum(d.textlength(p[0] + " ", font=f) for p in parts)
        cx = x if anchor == "l" else x - total / 2
        for word, col in parts:
            d.text((cx + 3, y + i * lh + 3), word, font=f, fill=(0, 0, 0, 120))
            d.text((cx, y + i * lh), word, font=f, fill=col)
            cx += d.textlength(word + " ", font=f)


def make16(mk, portrait, t, pal, out):
    W, H = 1920, 1080
    p = portrait.convert("RGB").resize((1920, 1280), Image.LANCZOS).crop((0, 80, 1920, 1160)).convert("RGBA")
    p.alpha_composite(gradient(W, H, hexrgb(pal["background"]), "left", 240))
    size = mk.fit(t["lines"], 150, 800)
    y0 = int(H * 0.5 - len(t["lines"]) * size * 1.08 / 2)
    draw_lines(mk, p, t["lines"], t.get("accent"), pal, 90, y0, size)
    if mk.logo:
        p.alpha_composite(gradient(W, 260, hexrgb(pal["background"]), "bottom", 215), (0, H - 260))
        lg = mk.logo_at(330)
        p.alpha_composite(lg, (W - 90 - lg.width, H - 60 - lg.height))
    p.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, "JPEG", quality=92)
    return out


def make9(mk, portrait, t, pal, out):
    W, H = 1080, 1920
    pw, ph = portrait.size
    cw = int(ph * 9 / 16)
    x0 = max(0, min(pw - cw, int(pw * 0.62) - cw // 2))
    p = portrait.convert("RGB").crop((x0, 0, x0 + cw, ph)).resize((W, H), Image.LANCZOS).convert("RGBA")
    p.alpha_composite(gradient(W, 1020, hexrgb(pal["background"]), "bottom", 245), (0, 900))
    size = mk.fit(t["lines"], 130, 900)
    y0 = 1290 - int(len(t["lines"]) * size * 1.08)
    draw_lines(mk, p, t["lines"], t.get("accent"), pal, W // 2, y0, size, anchor="c")
    if mk.logo:
        lg = mk.logo_at(300)
        p.alpha_composite(lg, ((W - lg.width) // 2, 1330))
    p.convert("RGB").save(out, "JPEG", quality=92)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--portrait", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--font", required=True)
    ap.add_argument("--logo")
    o = ap.parse_args()
    spec = json.loads(Path(o.spec).read_text(encoding="utf-8"))
    pal = spec["palette"]
    mk = Maker(o.font, o.logo)
    portrait = Image.open(o.portrait)
    out = Path(o.out)
    out.mkdir(parents=True, exist_ok=True)
    for lang, t in spec["languages"].items():
        print(make16(mk, portrait, t, pal, out / ("%s-%s-16x9.jpg" % (o.name, lang))))
        print(make9(mk, portrait, t, pal, out / ("%s-%s-9x16.jpg" % (o.name, lang))))


if __name__ == "__main__":
    main()
