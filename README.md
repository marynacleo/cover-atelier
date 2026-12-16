# cover-atelier

A local toolkit for **podcast and video covers** built from weak video frames. It
retouches a recognisable portrait, lays your headline over it in a palette you
choose per episode, exports **16:9 and 9:16**, and runs a **face-similarity
guard** so a cover that no longer looks like the person never ships.

It started as a replacement for a closed custom GPT that stopped being
available. The rule is simple: the person stays recognisable, the picture is
beautiful, and a wrong face never reaches the cover.

![A video frame, the retouched portrait and the finished cover](docs/img/before-after.jpg)

## The pipeline at a glance

```mermaid
flowchart LR
  A[Video frame<br/>+ face profile] --> B[Retouch<br/>edit mode] --> C[Similarity guard<br/>same person?] --> D[Compose<br/>text, palette] --> E[Checks<br/>size, typography] --> F[Cover<br/>16:9 + 9:16]
  classDef key fill:#dcfce7,stroke:#16a34a,color:#14532d;
  class C key
```

The guard is the node that matters: it turns "does this still look like her?"
from a hope into a number, and it fails loudly with an exit code.

## What it does

- **Retouches in edit mode.** The weak frame goes in as photo 1 with a profile of
  face rules, so identity is kept far better than when a new image is generated
  from a description. Output: one 1536x1024 portrait.
- **Keeps the palette a parameter.** Colours live in the spec, so each episode
  can have its own look. Several languages in one spec, one cover per language.
- **Exports both formats.** 1280x720 JPEG under 2 MB for YouTube, 1080x1920 for
  Reels and Shorts with text and logo inside the safe zone (y 270 to 1440).
- **Checks the boring things.** Exact sizes, file weight, no trailing period in a
  headline, no long dashes, no empty line, at most 28 characters per line.
- **Guards the face.** OpenCV YuNet and SFace compare the cover with real photos.
  Exit code 1 means a different person.

## Quick start

```bash
pip install -r requirements.txt
python demo/make_demo.py --font fonts/Jost.ttf
```

The demo draws a synthetic silhouette, no real person. Put a font such as Jost
(SIL OFL) into `fonts/` first.

A real run:

```bash
python -m cover_atelier.retouch --profile profiles/example.json --frame frame.png \
  --out out/portrait.png --palette "warm cream and deep plum"
python -m cover_atelier.similarity --portrait out/portrait.png --refs real1.jpg,real2.jpg
python -m cover_atelier.compose --portrait out/portrait.png --spec specs/example.json \
  --out out --name ep01 --font fonts/Jost.ttf
python -m cover_atelier.check out --spec specs/example.json
```

## Profiles

A profile is a JSON file with the rules the retouch follows for one person: face
shape, features to keep or remove, where the hair colour comes from. See
`profiles/example.json` and `docs/METHOD.md`. Real profiles and photos belong in
`private/`, which git ignores.

## Limits, stated plainly

- The retouch needs the Codex CLI and a ChatGPT subscription. Run it locally:
  OpenAI documents that subscription sign-in should not be used in CI of public
  repositories.
- Retouch only people who agree to it. Provider usage policies restrict
  generating a person's likeness without consent.
- The guard measures identity only. It does not see "older", "rounder" or "less
  flattering". A human eye is the last step.
- The threshold 0.363 comes from OpenCV's SFace documentation and was checked on
  three people (`docs/SIMILARITY.md`).

## Layout

```
cover-atelier/
├── cover_atelier/   # retouch, compose, check, similarity
├── profiles/        # face rules per person (example only)
├── specs/           # headline, languages, palette per episode
├── demo/            # synthetic demo, no real person
└── docs/            # method, similarity calibration, images
```

## Author and license

Created by **Maryna Skachek** (MariCleo Studio), 2026. Released under the MIT
License (see `LICENSE`). Third-party models and fonts are not bundled, see
`NOTICE`.

Studio: [MariCleo Studio](https://maricleo-studio.vercel.app/)
