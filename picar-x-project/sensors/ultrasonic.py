"""
Ultrasonic distance sensor wrapper for PiCar-X.

Wraps the picarx library's built-in ultrasonic sensor so the rest of the
project can work with simple, well-named functions instead of raw readings.
"""

import time

try:
    from picarx import Picarx
except ImportError:
    Picarx = None  # Allows this module to be imported on non-Pi machines for testing


DEFAULT_SAFE_DISTANCE_CM = 30.0


class UltrasonicSensor:
    def __init__(self, px=None, safe_distance_cm=DEFAULT_SAFE_DISTANCE_CM):
        """
        Args:
            px: an existing Picarx() instance to reuse. If None, a new one is created.
            safe_distance_cm: distance below which an obstacle is considered "too close".
        """
        self.px = px if px is not None else (Picarx() if Picarx else None)
        self.safe_distance_cm = safe_distance_cm

    def read_distance(self, retries=3):
        """Return distance in cm. Retries a few times since ultrasonic readings
        can occasionally return -1 or 0 due to noise."""
        if self.px is None:
            raise RuntimeError("Picarx hardware not available")

        for _ in range(retries):
            distance = self.px.ultrasonic.read()
            if distance and distance > 0:
                return round(distance, 1)
            time.sleep(0.02)
        return -1  # No valid reading

    def is_obstacle_ahead(self, threshold_cm=None):
        """Returns True if an object is closer than threshold_cm (default: safe_distance_cm)."""
        threshold = threshold_cm if threshold_cm is not None else self.safe_distance_cm
        distance = self.read_distance()
        return 0 < distance < threshold


if __name__ == "__main__":
    sensor = UltrasonicSensor()
    print("Reading ultrasonic sensor (Ctrl+C to stop)...")
    try:
        while True:
            d = sensor.read_distance()
            print(f"Distance: {d} cm | Obstacle ahead: {sensor.is_obstacle_ahead()}")
            time.sleep(0.3)
    except KeyboardInterrupt:
        print("\nStopped.")
