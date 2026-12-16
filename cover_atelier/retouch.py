"""Turn a weak video frame into a magazine-cover portrait of the same person.

Uses the Codex CLI in edit mode (billed to your ChatGPT subscription, no API key).
Run it locally only: the Codex docs advise against subscription auth in CI of public repos.

python -m cover_atelier.retouch --profile profiles/example.json --frame frame.png --out portrait.png
       [--refs a.png,b.png] [--palette "warm cream, deep plum and a touch of orange"]

Exit code 1 when the file is missing or not 1536x1024, so a failed run is never silent.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

SIZE = (1536, 1024)


def build_prompt(rules, palette, out_name):
    return (
        "Edit the attached photo (photo 1, a low-quality video frame) into a polished, "
        "magazine-cover quality portrait of the SAME real person. "
        "Keep the person unmistakably recognisable. Remove the video-call look: no webcam blur, "
        "no compression artefacts. Replace the busy room with a soft blurred plain studio "
        "background in %s, no text, no logos, no frames. "
        "Framing: head and shoulders, WHOLE head with air above, face slightly right of centre, "
        "left third calm. Photorealistic, %dx%d. " % (palette, SIZE[0], SIZE[1])
        + rules
        + " Save the PNG as %s in the current working directory. Reply only with the path." % out_name
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--frame", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--refs", default="")
    ap.add_argument("--palette", default="warm cream, deep plum and a touch of orange")
    ap.add_argument("--timeout", type=int, default=900)
    o = ap.parse_args()

    prof = json.loads(Path(o.profile).read_text(encoding="utf-8"))
    out = Path(o.out).resolve()
    if out.exists():
        print("already there:", out)
        return 0
    work = out.parent
    work.mkdir(parents=True, exist_ok=True)

    refs = [Path(o.frame).resolve()]
    box = prof.get("reference_crop")
    for i, p in enumerate(prof.get("reference_faces", [])):
        im = Image.open(p).convert("RGB")
        if box:
            im = im.crop(tuple(box))
        im.thumbnail((1100, 1100))
        cp = work / ("_ref_%s_%d.jpg" % (prof["name"], i))
        im.save(cp, quality=93)
        refs.append(cp)
    refs += [Path(r).resolve() for r in o.refs.split(",") if r.strip()]

    prompt = build_prompt(prof["rules"], o.palette, out.name)
    (work / (out.name + ".prompt.txt")).write_text(prompt, encoding="utf-8")
    cmd = ["codex", "exec", "--sandbox", "workspace-write", "--skip-git-repo-check",
           "-i", ",".join(str(r) for r in refs), "-"]
    with open(work / (out.name + ".log"), "w", encoding="utf-8") as log:
        try:
            subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", stdout=log,
                           stderr=subprocess.STDOUT, cwd=work, shell=(sys.platform == "win32"),
                           timeout=o.timeout)
        except subprocess.TimeoutExpired:
            print("TIMEOUT")
            return 1
    if not out.exists():
        print("NO FILE, see log:", work / (out.name + ".log"))
        return 1
    w, h = Image.open(out).size
    print("ok", out, "%dx%d" % (w, h))
    return 0 if (w, h) == SIZE else 1


if __name__ == "__main__":
    sys.exit(main())
