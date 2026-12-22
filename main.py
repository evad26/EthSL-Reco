from datetime import datetime
import cv2 as cv
import os

def process_sign(frame):
    if frame is None:
        return
    try:
        dt = datetime.now()
        cv.imwrite(f"{os.getcwd()}/captures/img-{dt.strftime("%H_%M_%S-%d_%m_%Y")}.png", frame)
    except Exception as e:
        print(e)
    else:
        print("sign_captured")

def main():
    _latest_frame = None
    cap = cv.VideoCapture(0)
    cv.namedWindow('EthSL Capture')
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        _latest_frame = frame
        cv.imshow('EthSL Capture', frame)
        key = cv.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('p'):
            process_sign(_latest_frame)
    cap.release()
    cv.destroyAllWindows()
from datetime import datetime
from pathlib import Path
import os
import cv2 as cv

def process_sign(frame, bg_frame=None):
    if frame is None:
        return
    try:
        dt = datetime.now()
        timestamp = dt.strftime("%H_%M_%S-%d_%m_%Y")
        capture_dir = Path(os.getcwd()) / "captures"
        capture_dir.mkdir(parents=True, exist_ok=True)

        if bg_frame is not None:
            diff = cv.absdiff(frame, bg_frame)
            gray_diff = cv.cvtColor(diff, cv.COLOR_BGR2GRAY)
            blurred = cv.GaussianBlur(gray_diff, (7, 7), 0)
            _, mask = cv.threshold(blurred, 30, 255, cv.THRESH_BINARY)
        else:
            gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
            blurred = cv.GaussianBlur(gray, (7, 7), 0)
            _, mask = cv.threshold(blurred, 0, 255, cv.THRESH_BINARY_INV + cv.THRESH_OTSU)

        base = cv.getStructuringElement(cv.MORPH_ELLIPSE, (5, 5))
        mask = cv.morphologyEx(mask, cv.MORPH_OPEN, base)
        mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, base)

        fingers_only = cv.bitwise_and(frame, frame, mask=mask)
        negative_mask = cv.bitwise_not(mask)

        cv.imwrite(str(capture_dir / f"img-{timestamp}.png"), frame)
        cv.imwrite(str(capture_dir / f"fingers-{timestamp}.png"), fingers_only)
        cv.imwrite(str(capture_dir / f"mask-{timestamp}.png"), mask)

        cv.imshow("Isolated Fingers", fingers_only)
        cv.imshow("Negative Subtraction Mask", negative_mask)

    except Exception as e:
        print(f"Error processing sign: {e}")
    else:
        print(f"Sign captured and fingers isolated at {timestamp}")

def main():
    _latest_frame = None
    _bg_frame = None

    cap = cv.VideoCapture(0)
    cv.namedWindow('EthSL Capture')

    print("Controls:")
    print("  [b] - Set/update background (keep hand away from camera)")
    print("  [p] - Capture sign & perform finger subtraction")
    print("  [q] - Quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        _latest_frame = frame

        display_frame = frame.copy()
        status_text = "BG Set (Ready)" if _bg_frame is not None else "Press 'b' to set BG"
        color = (0, 255, 0) if _bg_frame is not None else (0, 0, 255)
        cv.putText(display_frame, status_text, (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv.imshow('EthSL Capture', display_frame)

        key = cv.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('b'):
            _bg_frame = _latest_frame.copy()
            print("Background (negative reference) captured.")
        elif key == ord('p'):
            process_sign(_latest_frame, _bg_frame)

    cap.release()
    cv.destroyAllWindows()

if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
