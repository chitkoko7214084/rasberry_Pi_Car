"""
Line Following mode for PiCar-X.

Drives forward while using the 3 grayscale sensors to stay centered on a
dark line against a lighter floor (or vice versa, depending on calibration).
"""

import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sensors.grayscale import GrayscaleSensor, LinePosition

try:
    from picarx import Picarx
except ImportError:
    Picarx = None

FORWARD_SPEED = 30
TURN_ANGLE = 25
LOST_LINE_TIMEOUT = 1.5  # seconds before giving up search and stopping


def run(px=None):
    px = px if px is not None else (Picarx() if Picarx else None)
    if px is None:
        raise RuntimeError("Picarx hardware not available")

    sensor = GrayscaleSensor(px=px)
    print("Line following started. Ctrl+C to stop.")

    last_seen_position = LinePosition.ON_LINE_CENTER
    lost_since = None

    try:
        while True:
            position, status = sensor.get_line_status()

            if position == LinePosition.ON_LINE_CENTER:
                px.set_dir_servo_angle(0)
                px.forward(FORWARD_SPEED)
                last_seen_position = position
                lost_since = None

            elif position == LinePosition.OFF_LINE_LEFT:
                # Line drifted left of center -> steer left to recover
                px.set_dir_servo_angle(-TURN_ANGLE)
                px.forward(FORWARD_SPEED)
                last_seen_position = position
                lost_since = None

            elif position == LinePosition.OFF_LINE_RIGHT:
                px.set_dir_servo_angle(TURN_ANGLE)
                px.forward(FORWARD_SPEED)
                last_seen_position = position
                lost_since = None

            elif position == LinePosition.LINE_LOST:
                if lost_since is None:
                    lost_since = time.time()

                # Keep turning toward the side the line was last seen on
                if last_seen_position == LinePosition.OFF_LINE_LEFT:
                    px.set_dir_servo_angle(-TURN_ANGLE)
                elif last_seen_position == LinePosition.OFF_LINE_RIGHT:
                    px.set_dir_servo_angle(TURN_ANGLE)
                px.forward(FORWARD_SPEED // 2)

                if time.time() - lost_since > LOST_LINE_TIMEOUT:
                    print("Line lost for too long. Stopping.")
                    px.stop()
                    break

            time.sleep(0.05)

    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        px.stop()
        px.set_dir_servo_angle(0)


if __name__ == "__main__":
    run()
