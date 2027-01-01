# Autonomous Mini Boat — Detecting and Collecting Floating Waste

An autonomous small-scale boat that finds floating waste on the water and collects it. A YOLO detector that sorts waste into three materials runs on board a Raspberry Pi 4 — no laptop, no network, no cloud.

Graduation project for the BSc in Computer and Software Engineering, Misr University for Science and Technology, 2025. Built by a team of six.

My part: I trained the detector, deployed it to the Raspberry Pi 4, and built and integrated the boat's hardware — the camera, the distance sensor and the paddle drive — until it all worked together.

Repository: https://github.com/Ahmad-M-Emam/autonomous-mini-boat

**mAP@0.5 0.607 · precision 0.699 · recall 0.533 · 3 classes: glass, metal, plastic**

## Why I built it

Floating waste — bottles, cans, packaging — damages aquatic life and disrupts fishing and tourism. Collecting it by hand is slow, labour-intensive and limited in reach, and it is risky in polluted or hard-to-reach water. This project asks whether a small, cheap robot can do the seeing and the fetching instead, and specifically whether an object detector can run fast enough on a 35-dollar single-board computer to work in real time on open water.

## What it does

- The camera scans the water from on board the Pi.
- YOLO detects the waste and returns its (x, y) position in the frame.
- A* pathfinding computes the route to it, and optical flow estimates how objects are moving between frames.
- A motors driver navigates the boat, a distance sensor watches the water ahead, and a servo-driven paddle mechanism collects the waste.
- Everything runs on the Pi itself, with no network.

## Dataset

- **3 classes, in this order:** `GLASS`, `METAL`, `PLASTIC` (indices 0, 1, 2). `nc: 3` in `data.yaml`.
- **5,056 images:** 3,537 train (70%), 1,012 validation (20%), 507 test (10%).
- Built from the public Roboflow project `garbage-classification-3` by Material Identification (CC BY 4.0), with the classes that were hurting accuracy kept out. An earlier version of this project trained on the full set; dropping to three materials is what made the model usable.
- Labelled instances, approximately, as the run's labels plot shows them: glass about 5,700, metal about 3,350, plastic about 4,200. Glass is over-represented, which is worth knowing when reading the per-class results.
- Input resolution: 320 × 320.

## Model and training

| Setting | Value |
| --- | --- |
| Detector | YOLOv5nu (`yolov5nu.pt`) |
| Input size | 320 |
| Batch size | 32 |
| Epochs | 50, with early stopping from a 200-epoch budget (patience 10) |
| Best checkpoint | epoch 49 of 50 |
| Optimizer | auto, pretrained weights |
| Training time | about 25 minutes |

## Results

Validation figures at the best checkpoint, read from the run's own `results.csv`:

| Metric | Value |
| --- | --- |
| Precision | **0.699** |
| Recall | **0.533** |
| mAP@0.5 | **0.607** |
| mAP@0.5:0.95 | **0.420** |
| Test set | **none reported — a 507-image test split exists in `data.yaml` but was never evaluated** |

![Confusion matrix on the validation set](confusion_matrix.png)
![Precision-recall curve on the validation set](PR_curve.png)

Every number above is validation, not test. The 507 test images are defined in `data.yaml` and were never scored, so the model has not been measured on data it never saw. Saying otherwise would be the first thing a careful interviewer catches.

Read the pair honestly: precision 0.699 with recall 0.533 means that when the boat decides it has found waste it is right about seven times in ten, and it finds about half of what is there. For a collection robot that is a defensible starting trade — a false positive sends it chasing a ripple — and the obvious next step is raising recall without giving that up.

## Hardware and build

- Raspberry Pi 4 with a camera on board, running the detector locally
- Motors driver for navigation, a distance sensor, and a servo-driven paddle mechanism for collection
- Hull 3D printed from an open-source design (Drew Builds Stuff), adjusted to fit in Tinkercad
- Tested on the water: the boat went in and it ran.

## Limitations

- Detection accuracy is affected by waves, lighting and the type of waste.
- Hardware limits: battery life and the processing power of the Raspberry Pi.
- No test-set evaluation was run: the 507-image test split was never scored, so every number above is validation.
- A complete autonomous collection run, from detection through to pickup, was a design goal of the project rather than something demonstrated end to end, so do not claim a full collection test.

## Run it

```bash
pip install -r requirements.txt
python detect.py --weights best.pt --source 0 --img 320
```

`--source 0` is the camera on the Pi; pass a video path instead to run on a file. Press `q` to quit. `--conf` defaults to 0.4.

## What I would do next

- Score the 507 test images and report it, so the headline number stops being validation-only.
- Measure the frame rate on the Pi at 320 and publish it, so the real-time claim has a number behind it.
- Raise recall: more images of waste half-submerged, a lower confidence threshold with tracking to reject flicker, and more plastic.
- Track detections across frames so a single missed frame does not abort a collection run.
