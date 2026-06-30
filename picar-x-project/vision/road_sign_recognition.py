"""
Road sign recognition for PiCar-X.

Lightweight shape + color based detector for common mini road signs used
in robotics kits (stop, left turn, right turn, speed limit / generic
circular sign). For higher accuracy, replace `classify_sign_shape` with a
small trained CNN (e.g. MobileNet) -- this rule-based version is meant to
run comfortably on a Raspberry Pi without a model file.
"""

import cv2
import numpy as np

RED_RANGES = [((0, 120, 70), (10, 255, 255)), ((170, 120, 70), (180, 255, 255))]
BLUE_RANGE = ((100, 120, 70), (130, 255, 255))


def _largest_contour(mask, min_area=800):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < min_area:
        return None
    return largest


def _classify_shape(contour):
    peri = cv2.arcLength(contour, True)
    approx = cv2.approxPolyDP(contour, 0.03 * peri, True)
    sides = len(approx)

    if sides == 8:
        return "stop_sign"        # octagon
    if sides == 3:
        return "yield_sign"       # triangle
    if sides >= 8:
        return "circular_sign"    # near-circular: speed limit / mandatory direction
    return "unknown_sign"


def detect_sign(frame, min_area=800):
    """
    Args:
        frame: BGR image (numpy array) from the camera.

    Returns:
        dict with keys: found (bool), sign_type (str or None), center (x, y) or None.
    """
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    red_mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for lower, upper in RED_RANGES:
        red_mask |= cv2.inRange(hsv, np.array(lower), np.array(upper))
    blue_mask = cv2.inRange(hsv, np.array(BLUE_RANGE[0]), np.array(BLUE_RANGE[1]))

    for mask, palette in [(red_mask, "red"), (blue_mask, "blue")]:
        mask = cv2.erode(mask, None, iterations=2)
        mask = cv2.dilate(mask, None, iterations=2)
        contour = _largest_contour(mask, min_area)
        if contour is not None:
            sign_type = _classify_shape(contour)
            M = cv2.moments(contour)
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
            return {"found": True, "sign_type": sign_type, "color": palette, "center": (cx, cy)}

    return {"found": False, "sign_type": None, "color": None, "center": None}


if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    print("Press 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        result = detect_sign(frame)
        if result["found"]:
            cv2.circle(frame, result["center"], 10, (0, 255, 255), 2)
            cv2.putText(frame, result["sign_type"], (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.imshow("Road Sign Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()
