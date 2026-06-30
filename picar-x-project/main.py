"""
Main entry point for the PiCar-X project.

Lets you pick a mode interactively or pass it as a command-line argument.

Usage:
    python3 main.py                     # interactive menu
    python3 main.py line_following
    python3 main.py obstacle_avoidance
    python3 main.py object_following
    python3 main.py assistant
"""

import sys

try:
    from picarx import Picarx
except ImportError:
    Picarx = None

MODES = {
    "1": ("line_following", "Line Following"),
    "2": ("obstacle_avoidance", "Obstacle Avoidance"),
    "3": ("object_following", "Object Following"),
    "4": ("assistant", "Voice + AI Assistant"),
}


def run_mode(mode_name, px):
    if mode_name == "line_following":
        from modes.line_following import run
        run(px)
    elif mode_name == "obstacle_avoidance":
        from modes.obstacle_avoidance import run
        run(px)
    elif mode_name == "object_following":
        from modes.object_following import run
        run(px)
    elif mode_name == "assistant":
        from assistant import run
        run()
    else:
        print(f"Unknown mode: {mode_name}")
        sys.exit(1)


def interactive_menu():
    print("PiCar-X Mode Selector")
    print("----------------------")
    for key, (_, label) in MODES.items():
        print(f"  {key}. {label}")
    choice = input("Select a mode (1-4): ").strip()
    if choice not in MODES:
        print("Invalid choice.")
        sys.exit(1)
    return MODES[choice][0]


def main():
    px = Picarx() if Picarx else None

    if len(sys.argv) > 1:
        mode_name = sys.argv[1]
    else:
        mode_name = interactive_menu()

    try:
        run_mode(mode_name, px)
    finally:
        if px:
            px.stop()


if __name__ == "__main__":
    main()
