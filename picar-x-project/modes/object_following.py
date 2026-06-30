"""
Object Following mode for PiCar-X.

Uses the camera + color_recognition module to find a target-colored object
and steers/drives to keep it centered and at a consistent distance
(approximated by blob size in frame).
"""

import time
import sys
import os

import cv2

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vision.color_recognition import detect_color

try:
    from picarx import Picarx
except ImportError:
    Picarx = None

TARGET_COLOR = "red"
FORWARD_SPEED = 25
MAX_STEER_ANGLE = 30
TARGET_AREA = 6000          # blob area (px) considered "ideal" following distance
AREA_TOLERANCE = 1500
CENTER_TOLERANCE_PX = 40


def run(px=None, target_color=TARGET_COLOR):
    px = px if px is not None else (Picarx() if Picarx else None)
    if px is None:
        raise RuntimeError("Picarx hardware not available")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not open camera")

    print(f"Object following started (color: {target_color}). Ctrl+C to stop.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            result = detect_color(frame, target_color)

            if not result["found"]:
                px.stop()
                px.set_dir_servo_angle(0)
                time.sleep(0.05)
                continue

            cx, cy = result["center"]
            frame_center_x = result["frame_width"] // 2
            offset_x = cx - frame_center_x

            # Steering: proportional to horizontal offset from frame center
            if abs(offset_x) > CENTER_TOLERANCE_PX:
                steer = max(-MAX_STEER_ANGLE, min(MAX_STEER_ANGLE, offset_x / frame_center_x * MAX_STEER_ANGLE))
            else:
                steer = 0
            px.set_dir_servo_angle(int(steer))

            # Speed: drive forward if object is far (small blob), stop/back up if too close (large blob)
            area = result["area"]
            if area < TARGET_AREA - AREA_TOLERANCE:
                px.forward(FORWARD_SPEED)
            elif area > TARGET_AREA + AREA_TOLERANCE:
                px.backward(FORWARD_SPEED // 2)
            else:
                px.stop()

            time.sleep(0.05)

    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        px.stop()
        px.set_dir_servo_angle(0)
        cap.release()


if __name__ == "__main__":
    run()
