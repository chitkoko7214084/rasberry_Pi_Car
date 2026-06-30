"""
Color recognition for PiCar-X using OpenCV HSV thresholding.

Detects the largest blob of a target color in a frame and returns its
center point and size, which other modules (e.g. object_following) use
to steer toward it.
"""

import cv2
import numpy as np

# Common HSV ranges; tune for your lighting conditions.
COLOR_RANGES = {
    "red": [((0, 120, 70), (10, 255, 255)), ((170, 120, 70), (180, 255, 255))],
    "green": [((40, 70, 70), (80, 255, 255))],
    "blue": [((100, 120, 70), (130, 255, 255))],
    "yellow": [((20, 100, 100), (35, 255, 255))],
}


def detect_color(frame, color_name="red", min_area=500):
    """
    Args:
        frame: BGR image (numpy array) from the camera.
        color_name: one of COLOR_RANGES keys.
        min_area: minimum contour area in pixels to count as a detection.

    Returns:
        dict with keys: found (bool), center (x, y) or None, area (float),
        frame_width, frame_height. Center coordinates are in pixels.
    """
    if color_name not in COLOR_RANGES:
        raise ValueError(f"Unknown color '{color_name}'. Options: {list(COLOR_RANGES)}")

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)

    for lower, upper in COLOR_RANGES[color_name]:
        mask |= cv2.inRange(hsv, np.array(lower), np.array(upper))

    mask = cv2.erode(mask, None, iterations=2)
    mask = cv2.dilate(mask, None, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    height, width = frame.shape[:2]

    if not contours:
        return {"found": False, "center": None, "area": 0, "frame_width": width, "frame_height": height}

    largest = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest)

    if area < min_area:
        return {"found": False, "center": None, "area": area, "frame_width": width, "frame_height": height}

    M = cv2.moments(largest)
    cx = int(M["m10"] / M["m00"])
    cy = int(M["m01"] / M["m00"])

    return {"found": True, "center": (cx, cy), "area": area, "frame_width": width, "frame_height": height}


if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    print("Press 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        result = detect_color(frame, "red")
        if result["found"]:
            cv2.circle(frame, result["center"], 10, (0, 255, 0), 2)
        cv2.imshow("Color Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()
