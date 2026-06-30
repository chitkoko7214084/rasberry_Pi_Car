"""
Face detection for PiCar-X using OpenCV's Haar Cascade classifier.

Note: this performs face *detection* (finding faces in a frame), not
identity recognition of specific people. For identity recognition, swap in
the `face_recognition` pip package (dlib-based) if your Pi has the
compute budget for it.
"""

import cv2

_face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def detect_faces(frame, scale_factor=1.1, min_neighbors=5):
    """
    Args:
        frame: BGR image (numpy array) from the camera.

    Returns:
        dict with keys: found (bool), faces (list of (x, y, w, h)),
        largest_face_center (x, y) or None, frame_width, frame_height.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = _face_cascade.detectMultiScale(
        gray, scaleFactor=scale_factor, minNeighbors=min_neighbors, minSize=(40, 40)
    )

    height, width = frame.shape[:2]

    if len(faces) == 0:
        return {
            "found": False,
            "faces": [],
            "largest_face_center": None,
            "frame_width": width,
            "frame_height": height,
        }

    largest = max(faces, key=lambda f: f[2] * f[3])
    x, y, w, h = largest
    center = (x + w // 2, y + h // 2)

    return {
        "found": True,
        "faces": [tuple(f) for f in faces],
        "largest_face_center": center,
        "frame_width": width,
        "frame_height": height,
    }


if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    print("Press 'q' to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        result = detect_faces(frame)
        for (x, y, w, h) in result["faces"]:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.imshow("Face Detection", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()
