"""
Grayscale (line-tracking) sensor wrapper for PiCar-X.

The PiCar-X has 3 grayscale sensors on the underside (left, middle, right)
used for line-following. This module interprets the raw readings into
simple line-position states.
"""

try:
    from picarx import Picarx
except ImportError:
    Picarx = None


class LinePosition:
    ON_LINE_CENTER = "center"
    OFF_LINE_LEFT = "left"        # line is to the left, robot drifted right
    OFF_LINE_RIGHT = "right"      # line is to the right, robot drifted left
    LINE_LOST = "lost"


class GrayscaleSensor:
    def __init__(self, px=None, line_reference=None):
        """
        Args:
            px: existing Picarx() instance, or None to create a new one.
            line_reference: list of 3 threshold values [left, middle, right]
                used to distinguish line vs. background. Run calibration.py
                to generate accurate values for your floor surface/lighting.
        """
        self.px = px if px is not None else (Picarx() if Picarx else None)
        # Defaults work reasonably on light floors with a dark line; recalibrate as needed.
        self.line_reference = line_reference or [1200, 1200, 1200]
        if self.px:
            self.px.set_line_reference(self.line_reference)

    def read_raw(self):
        """Returns the raw [left, middle, right] grayscale values."""
        if self.px is None:
            raise RuntimeError("Picarx hardware not available")
        return self.px.get_grayscale_data()

    def get_line_status(self):
        """Returns one of [0,0,0] style binary list interpreted via picarx,
        and a simplified LinePosition string."""
        raw = self.read_raw()
        status = self.px.get_line_status(raw)  # e.g. [0, 1, 0] = line under middle sensor

        left, middle, right = status
        if middle == 1 and left == 0 and right == 0:
            position = LinePosition.ON_LINE_CENTER
        elif left == 1 and middle == 0:
            position = LinePosition.OFF_LINE_LEFT
        elif right == 1 and middle == 0:
            position = LinePosition.OFF_LINE_RIGHT
        elif left == 0 and middle == 0 and right == 0:
            position = LinePosition.LINE_LOST
        else:
            position = LinePosition.ON_LINE_CENTER

        return position, status


if __name__ == "__main__":
    import time

    sensor = GrayscaleSensor()
    print("Reading grayscale sensors (Ctrl+C to stop)...")
    try:
        while True:
            position, status = sensor.get_line_status()
            print(f"Raw: {sensor.read_raw()} | Status: {status} | Position: {position}")
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nStopped.")
