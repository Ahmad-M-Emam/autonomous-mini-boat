"""
Run the waste detector from this repo on a camera or a video file.

    python detect.py --weights best.pt --source 0 --img 320

--source 0 is the Raspberry Pi camera. Pass a file path to run on a video instead.
Press q to quit.
"""
import argparse

import cv2
from ultralytics import YOLO

CLASSES = {0: "GLASS", 1: "METAL", 2: "PLASTIC"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", default="best.pt")
    ap.add_argument("--source", default="0", help="camera index (0) or a video file path")
    ap.add_argument("--img", type=int, default=320, help="inference size, matches training")
    ap.add_argument("--conf", type=float, default=0.4, help="confidence threshold")
    args = ap.parse_args()

    model = YOLO(args.weights)
    source = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise SystemExit(f"could not open source: {args.source}")

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        result = model.predict(frame, imgsz=args.img, conf=args.conf, verbose=False)[0]

        for box in result.boxes:
            x1, y1, x2, y2 = (int(v) for v in box.xyxy[0])
            cls = int(box.cls[0])
            label = f"{CLASSES.get(cls, cls)} {float(box.conf[0]):.2f}"
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, label, (x1, max(y1 - 8, 12)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)

        cv2.imshow("waste detector", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
