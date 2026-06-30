"""
Obstacle Avoidance mode for PiCar-X.

Drives forward and uses the ultrasonic sensor to detect obstacles ahead.
When one is detected, it stops, scans left/right by panning the camera
servo (which is mechanically linked to the ultrasonic sensor on PiCar-X),
and steers toward the more open direction.
"""

import time
import random
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sensors.ultrasonic import UltrasonicSensor

try:
    from picarx import Picarx
except ImportError:
    Picarx = None

FORWARD_SPEED = 35
SAFE_DISTANCE_CM = 30
TURN_ANGLE = 30
SCAN_ANGLES = [-45, 0, 45]


def scan_for_opening(px, sensor):
    """Pans across SCAN_ANGLES, reads distance at each, and returns the
    angle with the most open space."""
    best_angle, best_distance = 0, -1

    for angle in SCAN_ANGLES:
        px.set_cam_pan_angle(angle)
        time.sleep(0.3)
        distance = sensor.read_distance()
        print(f"  Scan angle {angle}: {distance} cm")
        if distance > best_distance:
            best_distance = distance
            best_angle = angle

    px.set_cam_pan_angle(0)
    return best_angle, best_distance


def run(px=None):
    px = px if px is not None else (Picarx() if Picarx else None)
    if px is None:
        raise RuntimeError("Picarx hardware not available")

    sensor = UltrasonicSensor(px=px, safe_distance_cm=SAFE_DISTANCE_CM)
    print("Obstacle avoidance started. Ctrl+C to stop.")

    try:
        while True:
            if sensor.is_obstacle_ahead():
                print("Obstacle detected! Stopping and scanning...")
                px.stop()
                time.sleep(0.2)

                best_angle, best_distance = scan_for_opening(px, sensor)

                if best_distance < 0 or best_distance < SAFE_DISTANCE_CM:
                    print("No clear path found. Backing up.")
                    px.set_dir_servo_angle(random.choice([-TURN_ANGLE, TURN_ANGLE]))
                    px.backward(FORWARD_SPEED)
                    time.sleep(0.6)
                    px.stop()
                else:
                    print(f"Steering toward opening at angle {best_angle} ({best_distance} cm clear).")
                    steer = TURN_ANGLE if best_angle > 0 else (-TURN_ANGLE if best_angle < 0 else 0)
                    px.set_dir_servo_angle(steer)
                    px.forward(FORWARD_SPEED)
                    time.sleep(0.5)
                    px.set_dir_servo_angle(0)
            else:
                px.set_dir_servo_angle(0)
                px.forward(FORWARD_SPEED)

            time.sleep(0.05)

    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        px.stop()
        px.set_dir_servo_angle(0)
        px.set_cam_pan_angle(0)


if __name__ == "__main__":
    run()
