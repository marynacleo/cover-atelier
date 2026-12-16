# Similarity guard

Models from the OpenCV model zoo, downloaded by you into `models/`:

- `face_detection_yunet_2023mar.onnx` (MIT)
- `face_recognition_sface_2021dec.onnx` (Apache-2.0)

## Verify before you trust the download

The repository stores the weights through Git LFS. Fetch the small pointer file first: it holds the official size and SHA-256. Download the weights, then compare size and SHA-256 with the pointer. Check that the file starts as a valid ONNX protobuf and holds no URLs or executable code. Do this on a disk and folder you chose, not by piping anything into a shell.

## Calibration

Cosine similarity, threshold 0.363 (OpenCV documentation for SFace). On three people and twelve covers: same person mean 0.50 to 0.74, other people at most 0.09 to 0.33. The tightest margin was 0.333 against the 0.363 threshold with a single reference photo.

- Give two or three references per person and judge the mean. A profile photo can drop to 0.25 to 0.38.
- The guard does not detect "older" or "rounder". Those stay with a human eye and the profile rules.

## Not verified

Three people only. Training-data terms of the SFace weights. Behaviour on people with similar faces.
