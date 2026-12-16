"""Cover checks. python -m cover_atelier.check OUTDIR [--spec spec.json]

16x9 must be exactly 1280x720 JPEG under 2 MB; 9x16 must be 1080x1920; the spec must have
no em or en dash, no trailing period, no empty line, and every line at most 28 characters.
Exit code 1 on any violation. It does not judge the face: that stays with a human eye.
"""
import json
import sys
from pathlib import Path

from PIL import Image


def main():
    d = Path(sys.argv[1])
    bad = []
    for f in sorted(d.glob("*-16x9.jpg")):
        if Image.open(f).size != (1280, 720):
            bad.append("%s: size is not 1280x720" % f.name)
        if f.stat().st_size > 2_000_000:
            bad.append("%s: over 2 MB" % f.name)
        if f.read_bytes()[:3] != b"\xff\xd8\xff":
            bad.append("%s: not a JPEG" % f.name)
    for f in sorted(d.glob("*-9x16.jpg")):
        if Image.open(f).size != (1080, 1920):
            bad.append("%s: size is not 1080x1920" % f.name)
    if "--spec" in sys.argv:
        spec = json.loads(Path(sys.argv[sys.argv.index("--spec") + 1]).read_text(encoding="utf-8"))
        for lang, t in spec["languages"].items():
            for ln in t["lines"]:
                if not ln.strip():
                    bad.append("%s: empty line" % lang)
                if "—" in ln or "–" in ln:
                    bad.append("%s: long dash in '%s'" % (lang, ln))
                if len(ln) > 28:
                    bad.append("%s: line over 28 characters '%s'" % (lang, ln))
            if t["lines"] and t["lines"][-1].rstrip().endswith("."):
                bad.append("%s: trailing period in a headline" % lang)
    n = len(list(d.glob("*.jpg")))
    print("files:", n, "| violations:", len(bad))
    for b in bad:
        print(" -", b)
    sys.exit(1 if bad or n == 0 else 0)


if __name__ == "__main__":
    main()
