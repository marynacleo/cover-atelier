"""Face similarity guard: is the cover still the same person as the real photos?

python -m cover_atelier.similarity --portrait cover.png --refs real1.jpg,real2.png
       [--threshold 0.363] [--models models]

Models (download yourself into --models, verify size and SHA-256 against the
Git LFS pointer in the opencv_zoo repository, see docs/SIMILARITY.md):
  face_detection_yunet_2023mar.onnx   (MIT)
  face_recognition_sface_2021dec.onnx (Apache-2.0)

Prints the cosine similarity with each reference and the mean. Exit 0 when the mean is at
or above the threshold, 1 below, 2 when no face is found. It measures identity only,
never age, roundness or beauty.
"""
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np


def load(folder):
    det = cv2.FaceDetectorYN_create(str(folder / "face_detection_yunet_2023mar.onnx"), "", (320, 320), 0.6, 0.3, 5000)
    rec = cv2.FaceRecognizerSF_create(str(folder / "face_recognition_sface_2021dec.onnx"), "")
    return det, rec


def feature(det, rec, path):
    img = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return None
    h, w = img.shape[:2]
    det.setInputSize((w, h))
    _, faces = det.detect(img)
    if faces is None or len(faces) == 0:
        return None
    biggest = max(faces, key=lambda r: r[2] * r[3])
    return rec.feature(rec.alignCrop(img, biggest))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--portrait", required=True)
    ap.add_argument("--refs", required=True)
    ap.add_argument("--threshold", type=float, default=0.363)
    ap.add_argument("--models", default="models")
    o = ap.parse_args()
    det, rec = load(Path(o.models))
    p = feature(det, rec, o.portrait)
    if p is None:
        print("no face found in the portrait")
        sys.exit(2)
    vals = []
    for r in [x for x in o.refs.split(",") if x.strip()]:
        t = feature(det, rec, r)
        if t is None:
            print("  reference without a face:", r)
            continue
        s = float(rec.match(p, t, cv2.FaceRecognizerSF_FR_COSINE))
        vals.append(s)
        print("  %.3f  %s" % (s, Path(r).name))
    if not vals:
        print("no reference with a face")
        sys.exit(2)
    m = sum(vals) / len(vals)
    ok = m >= o.threshold
    print("mean %.3f, best %.3f, threshold %.3f -> %s" % (m, max(vals), o.threshold, "SAME PERSON" if ok else "DIFFERENT PERSON"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
