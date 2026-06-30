"""
Calibration utility for PiCar-X servos, motors, and grayscale sensors.

Run this once after assembly (and any time steering drifts or line-following
becomes unreliable) to save correct offsets/thresholds to config.txt, which
the picarx library reads automatically on startup.

Usage:
    python3 calibration.py steering
    python3 calibration.py camera
    python3 calibration.py grayscale
    python3 calibration.py all
"""

import sys
import time

try:
    from picarx import Picarx
except ImportError:
    Picarx = None


def calibrate_steering(px):
    print("\n--- Steering Servo Calibration ---")
    print("Wheels should point straight ahead. Use +/- to adjust, 's' to save.")
    offset = 0
    px.set_dir_servo_angle(offset)
    while True:
        cmd = input(f"Current offset: {offset} | (+/-/s/q): ").strip().lower()
        if cmd == "+":
            offset += 1
        elif cmd == "-":
            offset -= 1
        elif cmd == "s":
            px.dir_servo_calibrate(offset)
            print(f"Saved steering offset: {offset}")
            break
        elif cmd == "q":
            break
        px.set_dir_servo_angle(offset)


def calibrate_camera(px):
    print("\n--- Camera Pan/Tilt Calibration ---")
    print("Camera should face forward/level. Use w/s for tilt, a/d for pan, 'save' to save.")
    pan, tilt = 0, 0
    px.set_cam_pan_angle(pan)
    px.set_cam_tilt_angle(tilt)
    while True:
        cmd = input(f"Pan: {pan} Tilt: {tilt} | (a/d/w/s/save/q): ").strip().lower()
        if cmd == "a":
            pan -= 1
        elif cmd == "d":
            pan += 1
        elif cmd == "w":
            tilt += 1
        elif cmd == "s":
            tilt -= 1
        elif cmd == "save":
            px.cam_pan_servo_calibrate(pan)
            px.cam_tilt_servo_calibrate(tilt)
            print(f"Saved camera pan={pan}, tilt={tilt}")
            break
        elif cmd == "q":
            break
        px.set_cam_pan_angle(pan)
        px.set_cam_tilt_angle(tilt)


def calibrate_grayscale(px):
    print("\n--- Grayscale Sensor Calibration ---")
    print("Place the car so all 3 sensors are over plain floor (no line), then press Enter.")
    input()
    floor_readings = [px.get_grayscale_data() for _ in range(10)]
    floor_avg = [sum(vals) / len(vals) for vals in zip(*floor_readings)]
    print(f"Floor baseline: {floor_avg}")

    print("Now place all 3 sensors directly over the line, then press Enter.")
    input()
    line_readings = [px.get_grayscale_data() for _ in range(10)]
    line_avg = [sum(vals) / len(vals) for vals in zip(*line_readings)]
    print(f"Line baseline: {line_avg}")

    reference = [(f + l) / 2 for f, l in zip(floor_avg, line_avg)]
    px.set_line_reference(reference)
    print(f"Saved grayscale reference thresholds: {reference}")
    print("Add these values to GrayscaleSensor(line_reference=...) in sensors/grayscale.py")


def main():
    if Picarx is None:
        print("Error: picarx library not found. Run this on the Raspberry Pi with picar-x installed.")
        sys.exit(1)

    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    target = sys.argv[1].lower()
    px = Picarx()
    time.sleep(0.5)

    try:
        if target in ("steering", "all"):
            calibrate_steering(px)
        if target in ("camera", "all"):
            calibrate_camera(px)
        if target in ("grayscale", "all"):
            calibrate_grayscale(px)
        if target not in ("steering", "camera", "grayscale", "all"):
            print(__doc__)
    finally:
        px.stop()


if __name__ == "__main__":
    main()
