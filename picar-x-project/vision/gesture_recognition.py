"""
Hand gesture recognition for PiCar-X using MediaPipe Hands.

Detects a hand in frame and classifies a small set of simple gestures
based on finger landmark positions: open_palm, fist, thumbs_up,
peace_sign, pointing.
"""

import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

_hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.5,
)

# Landmark indices for fingertips and their corresponding lower joints
_FINGER_TIPS = [4, 8, 12, 16, 20]
_FINGER_PIPS = [3, 6, 10, 14, 18]


def _fingers_up(landmarks):
    """Returns a list of 5 booleans (thumb, index, middle, ring, pinky) for whether each is extended."""
    fingers = []

    # Thumb: compare x-position (assumes right hand, palm facing camera)
    fingers.append(landmarks[4].x < landmarks[3].x)

    # Other 4 fingers: tip above (lower y) than pip joint = extended
    for tip, pip in zip(_FINGER_TIPS[1:], _FINGER_PIPS[1:]):
        fingers.append(landmarks[tip].y < landmarks[pip].y)

    return fingers


def classify_gesture(fingers_up):
    thumb, index, middle, ring, pinky = fingers_up
    count = sum(fingers_up)

    if count == 5:
        return "open_palm"
    if count == 0:
        return "fist"
    if thumb and not any([index, middle, ring, pinky]):
        return "thumbs_up"
    if index and middle and not any([thumb, ring, pinky]):
        return "peace_sign"
    if index and not any([thumb, middle, ring, pinky]):
        return "pointing"
    return "unknown"


def detect_gesture(frame):
    """
    Args:
        frame: BGR image (numpy array) from the camera.

    Returns:
        dict with keys: found (bool), gesture (str or None), hand_center (x, y) or None.
    """
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = _hands.process(rgb)

    if not results.multi_hand_landmarks:
        return {"found": False, "gesture": None, "hand_center": None}

    landmarks = results.multi_hand_landmarks[0].landmark
    fingers_up = _fingers_up(landmarks)
    gesture = classify_gesture(fingers_up)

    height, width = frame.shape[:2]
    cx = int(landmarks[9].x * width)   # middle finger MCP joint as hand center
    cy = int(landmarks[9].y * height)

    return {"found": True, "gesture": gesture, "hand_center": (cx, cy)}


if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    print("Press 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        result = detect_gesture(frame)
        if result["found"]:
            cv2.putText(frame, result["gesture"], (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Gesture Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()
