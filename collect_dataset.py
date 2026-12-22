from datetime import datetime
from pathlib import Path
import json
import time
from profiling.sampling.live_collector import display

import cv2 as cv
import numpy as np

from labels import ETHSL_LETTERS

DATASET_DIR = Path("dataset")
SAMPLES_TARGET = 80
CAPTURE_INTERVAL  = 0.15
THRESHOLD_VAL = 30
MIN_HAND_PIXELS = 1200

ROI_X1, ROI_Y1, ROI_X2, ROI_Y2 = 340, 80, 620, 360

def subtract_hand(roi_frame , bg_roi):
    if bg_roi is not None:
        diff = cv.absdiff(roi_frame,bg_roi)
        gray_diff = cv.cvtColor(diff,cv.COLOR_BGR2GRAY)
        blurred = cv.GaussianBlur(gray_diff,(7,7),0)
        _, mask = cv.threshold(blurred,THRESHOLD_VAL,255,cv.THRESH_BINARY)
    else:
        gray = cv.cvtColor(roi_frame,cv.COLOR_BGR2GRAY)
        blurred = cv.GaussianBlur(gray,(7,7),0)
        _, mask = cv.threshold(blurred,0,255,cv.THRESH_BINARY_INV + cv.THRESH_OTSU)


    kernel  = cv.getStructuringElement(cv.MORPH_ELLIPSE,(5,5))
    mask = cv.morphologyEx(mask , cv.MORPH_OPEN, kernel)
    mask = cv.morphologyEx(mask,cv.MORPH_CLOSE, kernel)

    fingers_only = cv.bitwise_and(roi_frame,roi_frame,mask=mask )
    return mask,fingers_only


def count_samples(letter_dir: Path) ->int:
    masks_dir = letter_dir/"masks"
    if not masks_dir.exists():
        return 0
    return len(list(masks_dir.glob("*.png")))

def save_sample(letter_id: str , roi_frame , mask , fingers_only):
    letter_dir = DATASET_DIR / letter_id
    (letter_dir / "raw").mkdir(parents=True, exist_ok=True)
    (letter_dir/"masks").mkdir(parents=True, exist_ok=True)
    (letter_dir/"fingers").mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    cv.imwrite(str(letter_dir/"raw" / f"img-{timestamp}.png") , roi_frame)
    cv.imwrite(str(letter_dir/"masks" / f"mask-{timestamp}.png") , roi_frame)
    cv.imwrite(str(letter_dir/"fingers" / f"fingers-{timestamp}.png") , roi_frame)


def save_manifest():
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = DATASET_DIR / "manifest.json"
    with open(manifest_path , "w" , encoding ="utf-8") as f:
        json.dump(ETHSL_LETTERS,f,ensure_ascii=False , indent=2)


def main():
    global THRESHOLD_VAL
    save_manifest()
    cap = cv.VideoCapture(0)
    if not cap.isOpened():
        print("Error: could not open webcam")
        return
    current_idx = 0
    bg_roi = None
    recording = False
    last_capture_time = 0.0

    print("\nControls:")
    print("  [b] - Set/update background (keep hand OUT of box)")
    print("  [p] - Capture 1 sample")
    print("  [r] - Start/Stop continuous recording (burst mode)")
    print("  [n] - Next letter")
    print("  [v] - Previous letter")
    print("  [+]/[-] - Increase/decrease subtraction threshold")
    print("  [q] - Quit\n")

    while True:
        ret,frame = cap.read()
        if not ret:
            break


        frame = cv.flip(frame,1)
        h, w, _ = frame.shape

        x1, y1 = max(0, ROI_X1), max(0, ROI_Y1)
        x2, y2 = min(w, ROI_X2), min(h, ROI_Y2)
        roi = frame[y1:y2, x1:x2]

        mask, fingers_only = subtract_hand(roi, bg_roi)
        white_pixels = cv.countNonZero(mask)

        letter = ETHSL_LETTERS[current_idx]
        letter_id = letter["id"]
        saved_count = count_samples(DATASET_DIR / letter_id)


        now  = time.time()
        if recording and bg_roi is not None:
            if saved_count >= SAMPLES_TARGET:
                recording = False
                print(f"Reached{SAMPLES_TARGET} samples for {letter_id} ({letter['amharic']}).")
            elif now - last_capture_time >= SAMPLES_TARGET:
                if white_pixels >= MIN_HAND_PIXELS:
                    save_sample(letter_id,roi,mask,fingers_only)
                    saved_count += 1
                    last_capture_time = now


        display = frame.copy()
        if bg_roi is None:
            box_color = (0,0,255)
            status = "press 'b' with empty box to set background"
        elif recording:
            box_color = (0,0,255)
            status = f"RECORDING! ({saved_count}/{SAMPLES_TARGET})"
        else:
            box_color = (0, 255, 0)
            status = f"READY | 'p'=1 shot, 'r'=burst ({saved_count}/{SAMPLES_TARGET})"

        cv.rectangle(display , (x1, y1), (x2, y2), box_color ,2 )
        cv.putText(display, f"Letter [{current_idx + 1}/33]: {letter_id} [{letter['chart']}]",
                   (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        cv.putText(display, status, (10, 60),
                   cv.FONT_HERSHEY_SIMPLEX, 0.65, box_color, 2)
        cv.putText(display, f"Threshold: {THRESHOLD_VAL} | Mask px: {white_pixels}",
                   (10, h - 15), cv.FONT_HERSHEY_SIMPLEX, 0.55, (220, 220, 220), 1)

        cv.imshow("EthSL Dataset Collector", display)
        cv.imshow("Live Subtraction Mask", mask)
        cv.imshow("Live Isolated Hand", fingers_only)

        key = cv.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("b"):
            bg_roi = roi.copy()
            cv.imwrite(str(DATASET_DIR / "background.png"), bg_roi)
            print("Background updated.")
        elif key == ord("p"):
            if bg_roi is None:
                print("Set background first with 'b'.")
            elif white_pixels < MIN_HAND_PIXELS:
                print("Mask is nearly empty — place hand inside the box or lower threshold ('-').")
            else:
                save_sample(letter_id, roi, mask, fingers_only)
                print(f"Saved sample #{saved_count + 1} for {letter_id} ({letter['amharic']})")
        elif key == ord("r"):
            if bg_roi is None:
                print("Set background first with 'b'.")
            else:
                recording = not recording
                print("Burst recording:", "ON" if recording else "OFF")
        elif key == ord("n"):
            recording = False
            current_idx = (current_idx + 1) % len(ETHSL_LETTERS)
            next_l = ETHSL_LETTERS[current_idx]
            print(f"Switched to {next_l['id']} ({next_l['amharic']})")
        elif key == ord("v"):
            recording = False
            current_idx = (current_idx - 1) % len(ETHSL_LETTERS)
            prev_l = ETHSL_LETTERS[current_idx]
            print(f"Switched to {prev_l['id']} ({prev_l['amharic']})")
        elif key in (ord("+"), ord("=")):
            THRESHOLD_VAL
            THRESHOLD_VAL = min(120, THRESHOLD_VAL + 5)
        elif key == ord("-"):
            THRESHOLD_VAL = max(5, THRESHOLD_VAL - 5)

    cap.release()
    cv.destroyAllWindows()


if __name__ == "__main__":
    main()